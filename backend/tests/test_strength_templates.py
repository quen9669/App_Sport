"""Strength templates ("séances types") and sending them to Garmin.

Garmin is never called: ``FakeGarmin`` (from the run tests) records what the app would send.
"""

import json
from pathlib import Path

import pytest
from alembic.config import Config
from fastapi.testclient import TestClient
from garminconnect.exercises import BY_NAME
from pydantic import ValidationError
from sqlalchemy import create_engine, text

from alembic import command
from app.api.plan_workouts import get_garmin_workout_login
from app.dependencies import get_now
from app.services.exercises import EXERCISES
from app.services.garmin_strength_workout import GARMIN_NAMES, TemplateExercise, garmin_payload
from tests.test_coach import NOW
from tests.test_migrations import BACKEND_DIR
from tests.test_plan_workouts import FakeGarmin

DEADLIFT = {"name": "Soulevé de terre", "sets": 3, "reps": 10, "weight_kg": 100, "rest_s": 90}
PLANK = {"name": "Gainage", "sets": 2, "duration_s": 45, "rest_s": 60}


def test_every_catalogue_exercise_has_a_real_garmin_movement() -> None:
    assert {e.name for e in EXERCISES} <= set(GARMIN_NAMES)  # a new exercise must be mapped
    assert [v for v in GARMIN_NAMES.values() if v not in BY_NAME] == []


def test_payload_names_the_movement_and_the_load() -> None:
    items = [TemplateExercise.model_validate(x) for x in (DEADLIFT, PLANK)]
    payload = garmin_payload("Full body", items)
    assert payload["sportType"]["sportTypeKey"] == "strength_training"
    deadlift, plank = payload["workoutSegments"][0]["workoutSteps"]
    work, rest = deadlift["workoutSteps"]
    assert deadlift["numberOfIterations"] == 3
    assert (work["category"], work["exerciseName"]) == ("DEADLIFT", "BARBELL_DEADLIFT")
    assert work["endCondition"]["conditionTypeKey"] == "reps" and work["endConditionValue"] == 10
    assert work["weightValue"] == 100_000  # grams
    assert rest["stepType"]["stepTypeKey"] == "rest" and rest["endConditionValue"] == 90
    timed = plank["workoutSteps"][0]
    assert timed["endCondition"]["conditionTypeKey"] == "time" and "weightValue" not in timed
    # Step numbers are unique, as Garmin wants.
    assert [s["stepOrder"] for s in (deadlift, *deadlift["workoutSteps"], plank)] == [1, 2, 3, 4]


def test_an_exercise_has_reps_or_time_and_a_known_name() -> None:
    for bad in (
        {"name": "Squat"},
        {"name": "Squat", "reps": 5, "duration_s": 30},
        {"name": "Inconnu", "reps": 5},
    ):
        with pytest.raises(ValidationError):
            TemplateExercise.model_validate(bad)


def test_five_starting_templates_are_valid(tmp_path: Path) -> None:
    """The migration seeds five templates; each must be accepted and buildable for Garmin."""
    url = f"sqlite:///{tmp_path / 'seeded.db'}"
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    config.set_main_option("sqlalchemy.url", url)
    command.upgrade(config, "head")
    engine = create_engine(url)
    with engine.connect() as connection:
        rows = connection.execute(text("SELECT name, exercises FROM strength_template")).all()
    engine.dispose()
    assert [r[0] for r in rows] == [
        "Full body",
        "Haut du corps",
        "Bas du corps",
        "Abdos",
        "Spécial ski",
    ]
    for name, exercises in rows:
        items = [TemplateExercise.model_validate(x) for x in json.loads(exercises)]
        garmin_payload(name, items)


def _new_template(client: TestClient) -> str:
    created = client.post("/api/strength/templates", json={"name": "Dos", "exercises": [DEADLIFT]})
    return f"/api/strength/templates/{created.json()['id']}"


def test_create_edit_delete(client: TestClient) -> None:
    created = client.post("/api/strength/templates", json={"name": "Dos", "exercises": [DEADLIFT]})
    assert created.status_code == 201
    url = f"/api/strength/templates/{created.json()['id']}"
    changed = client.put(url, json={"name": "Dos 2", "exercises": [DEADLIFT, PLANK]})
    assert changed.json()["name"] == "Dos 2" and len(changed.json()["exercises"]) == 2
    assert client.put(url, json={"name": "x", "exercises": []}).status_code == 422
    assert client.delete(url).status_code == 204
    assert client.delete(url).status_code == 404


def test_send_and_remove(client: TestClient) -> None:
    api = FakeGarmin()
    overrides = client.app.dependency_overrides  # type: ignore[attr-defined]
    overrides[get_garmin_workout_login] = lambda: lambda: api
    overrides[get_now] = lambda: NOW  # Sunday 2026-10-18
    url = _new_template(client)

    assert client.post(f"{url}/garmin", json={"day": "2026-10-17"}).status_code == 409  # past
    sent = client.post(f"{url}/garmin", json={"day": "2026-10-19"})
    assert sent.status_code == 200 and sent.json()["garmin"]["workout_id"] == 77
    assert api.calls[1] == ("schedule", (77, "2026-10-19"))

    # On the watch: no double send, no edit, no delete until it is taken back.
    assert client.post(f"{url}/garmin", json={"day": "2026-10-20"}).status_code == 409
    body = {"name": "x", "exercises": [DEADLIFT]}
    assert client.put(url, json=body).status_code == 409
    assert client.delete(url).status_code == 409

    removed = client.delete(f"{url}/garmin")
    assert removed.status_code == 200 and removed.json()["garmin"] is None
    assert api.calls[-2:] == [("unschedule", 88), ("delete", 77)]


def test_garmin_errors(client: TestClient) -> None:
    api = FakeGarmin()
    api.fail = "upload"
    overrides = client.app.dependency_overrides  # type: ignore[attr-defined]
    overrides[get_garmin_workout_login] = lambda: lambda: api
    overrides[get_now] = lambda: NOW
    url = f"{_new_template(client)}/garmin"
    assert client.post(url, json={"day": "2026-10-19"}).status_code == 502
    overrides[get_garmin_workout_login] = lambda: None
    answer = client.post(url, json={"day": "2026-10-19"})
    assert answer.status_code == 409 and "Sources" in answer.json()["detail"]


def test_guides_belong_to_catalogue_exercises_and_reach_the_api(client: TestClient) -> None:
    from app.services.exercise_guides import GUIDES

    assert set(GUIDES) <= {
        e.name for e in EXERCISES
    }  # a renamed exercise must not orphan its guide
    by_name = {e["name"]: e for e in client.get("/api/strength/exercises").json()}
    guide = by_name["Gainage"]["guide"]
    assert guide["steps"] and guide["avoid"][0]["why"]
    assert all(len(g.steps) == 3 and len(g.avoid) >= 3 for g in GUIDES.values())
