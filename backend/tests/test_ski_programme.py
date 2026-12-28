"""The ski programme 2027 (ten weekly plans), and what FRANKS can do with its sessions.

Garmin is never called: the same fake as the runs' tests records what would be sent.
"""

import json
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import pytest
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from alembic import command
from app.api.plan_workouts import get_garmin_workout_login
from app.coach.tools import ALL_TOOLS, ToolContext, run_tool
from app.coach.tools.plan import PlanInput, PlanSession
from app.config import get_settings
from app.db.models import CoachPlan
from app.dependencies import get_now
from app.repositories import coach as coach_repo
from app.services.exercises import EXERCISES
from tests.test_coach import NOW
from tests.test_migrations import BACKEND_DIR
from tests.test_plan_workouts import FakeGarmin

PROGRAMME = BACKEND_DIR / "app" / "programs" / "ski_2027.json"


# --- The programme file ---------------------------------------------------------------


def test_the_programme_is_valid_and_complete() -> None:
    weeks = json.loads(PROGRAMME.read_text(encoding="utf-8"))
    assert len(weeks) == 10
    catalogue = {e.name for e in EXERCISES}
    days: list[str] = []
    for week in weeks:
        # The coach's own schema accepts every week as it is stored (Monday, days inside it).
        plan = PlanInput.model_validate(week)
        days += [s.day.isoformat() for s in plan.sessions]
        for session in plan.sessions:
            assert all(item.name in catalogue for item in session.exercises)
            if session.kind in ("strength", "mobility"):
                assert session.exercises, session.title  # each one can go to the watch
    # One session per day from 16 Dec 2026 to 17 Feb 2027, no gap.
    first, last = date(2026, 12, 16), date(2027, 2, 17)
    assert days == [(first + timedelta(days=i)).isoformat() for i in range((last - first).days + 1)]
    runs = [s for w in weeks for s in w["sessions"] if s["kind"] == "run"]
    assert runs and all(s.get("workout") for s in runs)


def _migrate(tmp_path: Path, revision: str) -> Any:
    url = f"sqlite:///{tmp_path / 'ski.db'}"
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    config.set_main_option("sqlalchemy.url", url)
    command.upgrade(config, revision)
    return create_engine(url), config


def test_the_migration_adds_the_weeks_but_keeps_an_existing_plan(tmp_path: Path) -> None:
    engine, config = _migrate(tmp_path, "d7e3a5b2c914")  # just before the programme
    with engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO coach_plan (coach, week_start, summary, days, status, created_at)"
                " VALUES ('training', '2026-12-14', 'Mon plan', '[]', 'accepted', '2026-12-01')"
            )
        )
    command.upgrade(config, "head")
    with engine.connect() as connection:
        rows = connection.execute(
            text("SELECT week_start, summary FROM coach_plan ORDER BY week_start")
        ).all()
    assert len(rows) == 10
    assert rows[0][1] == "Mon plan"  # the week FRANKS already had is untouched
    command.downgrade(config, "d7e3a5b2c914")
    with engine.connect() as connection:
        left = connection.execute(text("SELECT summary FROM coach_plan")).all()
    engine.dispose()
    assert [r[0] for r in left] == ["Mon plan"]


# --- Sessions: push, tick, move, delete, calendar --------------------------------------

GYM = {
    "day": "2026-10-20",
    "kind": "strength",
    "title": "Renfo A",
    "duration_min": 50,
    "why": "Quads",
    "exercises": [
        {"name": "Chaise murale (wall sit)", "sets": 3, "duration_s": 45, "rest_s": 60},
        {"name": "Leg press linéaire", "sets": 4, "reps": 6, "weight_kg": 100, "rest_s": 120},
    ],
    "travel": "Contre un mur.",
}
MOBILITY = {**GYM, "day": "2026-10-21", "kind": "mobility", "title": "Mobilité"}
RIDE = {"day": "2026-10-22", "kind": "ride", "title": "Vélo", "duration_min": 60, "why": "Base"}
MOBILITY["exercises"] = [GYM["exercises"][0]]  # type: ignore[index]


def _range(client: TestClient, start: str, end: str) -> Any:
    return client.get("/api/coach/plans/range", params={"start": start, "end": end})


@pytest.fixture
def garmin(client: TestClient) -> FakeGarmin:
    api = FakeGarmin()
    overrides = client.app.dependency_overrides  # type: ignore[attr-defined]
    overrides[get_garmin_workout_login] = lambda: lambda: api
    overrides[get_now] = lambda: NOW
    return api


@pytest.fixture
def plan(db: Session) -> CoachPlan:
    sessions = [
        PlanSession.model_validate(s).model_dump(mode="json") for s in (GYM, MOBILITY, RIDE)
    ]
    created = coach_repo.propose_plan(
        db, "training", None, date(2026, 10, 19), "Semaine ski", sessions
    )
    coach_repo.decide_plan(db, created, True)
    db.commit()
    return created


def test_gym_and_mobility_go_to_the_watch_but_not_a_ride(
    client: TestClient, plan: CoachPlan, garmin: FakeGarmin
) -> None:
    base = f"/api/coach/plans/{plan.id}/sessions"
    assert client.post(f"{base}/0/garmin").status_code == 200
    payload = garmin.calls[0][1]
    assert payload["sportType"]["sportTypeKey"] == "strength_training"
    assert payload["workoutName"] == "Renfo A"
    assert client.post(f"{base}/1/garmin").status_code == 200  # mobility: same kind of workout
    refused = client.post(f"{base}/2/garmin")
    assert refused.status_code == 409 and "muscu" in refused.json()["detail"]


def test_tick_off_and_delete(client: TestClient, plan: CoachPlan, garmin: FakeGarmin) -> None:
    base = f"/api/coach/plans/{plan.id}/sessions"
    done = client.patch(f"{base}/2", json={"done": True})
    assert done.status_code == 200 and done.json()["sessions"][2]["done"] is True
    assert client.patch(f"{base}/2", json={}).status_code == 422  # nothing to change
    client.post(f"{base}/0/garmin")
    deleted = client.delete(f"{base}/0")
    assert deleted.status_code == 200
    assert [s["title"] for s in deleted.json()["sessions"]] == ["Mobilité", "Vélo"]
    assert ("delete", 77) in garmin.calls  # its copy on the watch went too
    assert client.delete(f"{base}/9").status_code == 409


def test_move_inside_the_week_and_to_another_week(
    client: TestClient, plan: CoachPlan, garmin: FakeGarmin
) -> None:
    base = f"/api/coach/plans/{plan.id}/sessions"
    same = client.patch(f"{base}/2", json={"day": "2026-10-19"})  # the ride goes first
    assert [s["title"] for s in same.json()["sessions"]] == ["Vélo", "Renfo A", "Mobilité"]
    # Another week: that week gets its own accepted plan, the first one loses the session.
    other = client.patch(f"{base}/0", json={"day": "2026-10-28"})
    assert other.status_code == 200 and other.json()["week_start"] == "2026-10-26"
    assert other.json()["id"] != plan.id
    old = _range(client, "2026-10-19", "2026-10-25")
    assert [s["title"] for s in old.json()["plans"][0]["sessions"]] == ["Renfo A", "Mobilité"]


def test_a_session_on_the_watch_is_sent_again_at_its_new_date(
    client: TestClient, plan: CoachPlan, garmin: FakeGarmin
) -> None:
    base = f"/api/coach/plans/{plan.id}/sessions"
    client.post(f"{base}/0/garmin")
    moved = client.patch(f"{base}/0", json={"day": "2026-10-23"})
    assert moved.status_code == 200
    names = [name for name, _ in garmin.calls]
    assert names == ["upload", "schedule", "unschedule", "delete", "upload", "schedule"]
    assert garmin.calls[-1] == ("schedule", (77, "2026-10-23"))
    assert moved.json()["sessions"][-1]["garmin"] is not None


def test_a_move_to_the_past_leaves_the_session_off_the_watch(
    client: TestClient, plan: CoachPlan, garmin: FakeGarmin
) -> None:
    base = f"/api/coach/plans/{plan.id}/sessions"
    client.post(f"{base}/0/garmin")
    answer = client.patch(f"{base}/0", json={"day": "2026-10-10"})  # before "today" (18 Oct)
    assert answer.status_code == 409 and "passé" in answer.json()["detail"]
    plans = client.get(
        "/api/coach/plans/range", params={"start": "2026-10-05", "end": "2026-10-25"}
    )
    moved = [s for p in plans.json()["plans"] for s in p["sessions"] if s["day"] == "2026-10-10"]
    assert moved and moved[0]["garmin"] is None  # moved, taken off the watch, not lost


def test_range_and_calendar_export(client: TestClient, plan: CoachPlan, garmin: FakeGarmin) -> None:
    bad = _range(client, "2026-10-25", "2026-10-19")
    assert bad.status_code == 422
    empty = client.get(
        "/api/coach/plans/range", params={"start": "2026-12-01", "end": "2026-12-31"}
    )
    assert empty.json()["plans"] == []
    ics = client.get("/api/coach/plans/calendar.ics")
    assert ics.headers["content-type"].startswith("text/calendar")
    body = ics.text
    assert body.startswith("BEGIN:VCALENDAR\r\n") and body.endswith("END:VCALENDAR\r\n")
    assert body.count("BEGIN:VEVENT") == 3
    assert "DTSTART;VALUE=DATE:20261020" in body and "SUMMARY:🏋️ Renfo A" in body
    assert "Chaise murale (wall sit) : 3 × 45 s" in body and "Version déplacement" in body


def test_the_coach_reads_the_accepted_plan_with_its_exercises(db: Session, plan: CoachPlan) -> None:
    ctx = ToolContext(db, get_settings(), "training", NOW)  # Sunday 18 Oct: the plan is next week
    result, is_error = run_tool(ALL_TOOLS["get_accepted_plan"], ctx, {"weeks": 2})
    assert not is_error
    sessions = json.loads(result)["weeks"][0]["sessions"]
    assert [s["title"] for s in sessions] == ["Renfo A", "Mobilité", "Vélo"]
    assert sessions[0]["exercises"][1] == "Leg press linéaire 4x6 @100kg"
