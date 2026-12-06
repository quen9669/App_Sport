"""Mes records: medals, dates, and the metrics of each sport."""

from datetime import UTC, datetime
from typing import Any

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.db.models.enums import DataSource
from app.repositories import activities as activities_repo
from app.services.records import Entry, Kind, Metric, Sport, rank_entries
from app.services.stream_codec import encode_streams, point_count


def add(db: Session, ext: str, sport: str, day: int, **fields: Any) -> Any:
    activity, _ = activities_repo.upsert_activity(
        db,
        DataSource.GARMIN,
        ext,
        {
            "name": ext,
            "sport_type": sport,
            "start_time": datetime(2026, 11, day, 10, 0, tzinfo=UTC),
            "elapsed_time_s": fields.pop("elapsed_time_s", 3600),
            **fields,
        },
    )
    db.commit()
    return activity


def stream(db: Session, activity: Any, data: dict[str, list[Any]]) -> None:
    activities_repo.save_stream(db, activity, list(data), point_count(data), encode_streams(data))
    db.commit()


def test_three_best_get_gold_silver_bronze_and_ties_favour_the_earliest() -> None:
    metric = Metric("m", Sport.RIDE, "20 min", Kind.POWER, True)
    metric.entries = [
        Entry(datetime(2026, 1, d, tzinfo=UTC).date(), v)
        for d, v in [(1, 200), (2, 300), (3, 300), (4, 250), (5, 100)]
    ]
    rank_entries(metric)
    ranks = {e.day.day: e.rank for e in metric.entries}
    assert ranks == {1: None, 2: 1, 3: 2, 4: 3, 5: None}
    assert metric.best is not None and metric.best.day.day == 2


def test_lower_is_better_for_times() -> None:
    metric = Metric("m", Sport.RUN, "5 km", Kind.TIME, False)
    metric.entries = [
        Entry(datetime(2026, 1, d, tzinfo=UTC).date(), v) for d, v in [(1, 1500), (2, 1400)]
    ]
    rank_entries(metric)
    assert metric.best is not None and metric.best.value == 1400


def test_ride_records_use_the_watts_of_each_ride(client: TestClient, db: Session) -> None:
    for ext, day, watts in [("r1", 1, 200), ("r2", 20, 260), ("r3", 25, 230)]:
        ride = add(db, ext, "cycling", day)
        stream(db, ride, {"time": list(range(1300)), "watts": [watts] * 1300})
    body = client.get("/api/records/ride").json()
    twenty = next(m for m in body["metrics"] if m["key"] == "ride:1200")
    assert twenty["best"]["value"] == 260 and twenty["best"]["day"] == "2026-11-20"
    assert [e["rank"] for e in twenty["entries"]] == [3, 1, 2]


def test_run_records_come_from_the_streams_and_skip_treadmill(
    client: TestClient, db: Session
) -> None:
    # 6 km at 5:00 /km: time = distance / 3.333 m/s
    times = list(range(0, 1801))
    dist = [t * (1000 / 300) for t in times]
    outdoor = add(db, "run1", "running", 3, distance_m=6000.0)
    stream(db, outdoor, {"time": times, "distance": dist})
    belt = add(db, "run2", "treadmill_running", 4, distance_m=6000.0, is_trainer=True)
    stream(db, belt, {"time": times, "distance": dist})
    body = client.get("/api/records/run").json()
    five = next(m for m in body["metrics"] if m["key"] == "run:5000")
    assert len(five["entries"]) == 1
    assert abs(five["best"]["value"] - 1500) < 2
    assert next(m for m in body["metrics"] if m["key"] == "run:21097")["best"] is None


def test_swim_and_ski(client: TestClient, db: Session) -> None:
    add(db, "s1", "lap_swimming", 5, distance_m=1000.0, moving_time_s=1800)
    add(db, "s2", "lap_swimming", 6, distance_m=100.0, moving_time_s=100)  # too short for a pace
    add(db, "k1", "resort_skiing_snowboarding", 7, distance_m=30000.0, max_speed_mps=24.0)
    add(db, "k2", "resort_skiing_snowboarding", 8, max_speed_mps=90.0)  # glitch: 324 km/h
    swim = {m["key"]: m for m in client.get("/api/records/swim").json()["metrics"]}
    assert swim["swim:distance"]["best"]["value"] == 1000
    assert swim["swim:pace"]["best"]["value"] == 180  # 3:00 per 100 m
    assert len(swim["swim:pace"]["entries"]) == 1
    ski = {m["key"]: m for m in client.get("/api/records/ski").json()["metrics"]}
    assert abs(ski["ski:speed"]["best"]["value"] - 86.4) < 0.1
    assert len(ski["ski:speed"]["entries"]) == 1


def test_hidden_activities_do_not_count(client: TestClient, db: Session) -> None:
    ride = add(db, "h1", "lap_swimming", 5, distance_m=5000.0, hidden=True)
    assert ride.hidden
    body = client.get("/api/records/swim").json()
    assert body["metrics"][0]["best"] is None


def test_strength_records_per_exercise(client: TestClient) -> None:
    for day, weight in [("2026-11-01T10:00:00Z", 80), ("2026-11-15T10:00:00Z", 100)]:
        made = client.post(
            "/api/strength/sessions",
            json={
                "performed_at": day,
                "sets": [{"exercise": "Squat", "reps": 5, "weight_kg": weight}],
            },
        )
        assert made.status_code in (200, 201), made.text
    body = client.get("/api/records/strength").json()
    heavy = next(m for m in body["metrics"] if m["key"] == "strength:Squat:weight")
    assert heavy["group"] == "Squat" and heavy["best"]["value"] == 100
    assert heavy["best"]["day"] == "2026-11-15"


def test_overview_has_every_sport_headlines_and_no_history(client: TestClient) -> None:
    body = client.get("/api/records").json()
    assert [s["sport"] for s in body] == ["ride", "run", "strength", "swim", "ski"]
    ride = body[0]["metrics"]
    assert [m["label"] for m in ride] == ["5 s", "1 min", "20 min", "60 min"]
    assert all(m["entries"] == [] for s in body for m in s["metrics"])


def test_unknown_sport_is_refused(client: TestClient) -> None:
    assert client.get("/api/records/golf").status_code == 422


def test_records_are_kept_until_the_data_changes(client: TestClient, db: Session) -> None:
    add(db, "c1", "lap_swimming", 5, distance_m=1000.0, moving_time_s=1800)
    first = client.get("/api/records/swim").json()
    assert client.get("/api/records/swim").json() == first  # served from memory
    longer = add(db, "c2", "lap_swimming", 6, distance_m=2000.0, moving_time_s=3600)
    assert client.get("/api/records/swim").json()["metrics"][0]["best"]["value"] == 2000
    longer.hidden = True  # hiding an outing must take it out at once
    db.commit()
    assert client.get("/api/records/swim").json()["metrics"][0]["best"]["value"] == 1000
