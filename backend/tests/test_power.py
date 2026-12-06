"""Indoor bike: Strava watts merged on the Garmin heart-rate timeline, best efforts, records."""

from datetime import UTC, datetime, timedelta
from typing import Any

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.db.models import Activity, ActivityStream
from app.db.models.enums import DataSource
from app.repositories import activities as activities_repo
from app.services.dedupe import reconcile_duplicates
from app.services.power import best_efforts, merge_streams, merged_streams, power_records
from app.services.stream_codec import encode_streams, point_count

START = datetime(2026, 12, 5, 12, 0, tzinfo=UTC)


def ride(
    db: Session, source: str, ext: str, start: datetime, streams: dict[str, list[Any]]
) -> Activity:
    activity, _ = activities_repo.upsert_activity(
        db,
        source,
        ext,
        {
            "name": f"ICG {ext}",
            "sport_type": "VirtualRide" if source == DataSource.STRAVA else "indoor_cycling",
            "start_time": start,
            "elapsed_time_s": len(streams["time"]),
            "is_trainer": True,
        },
    )
    activities_repo.save_stream(
        db, activity, list(streams), point_count(streams), encode_streams(streams)
    )
    db.commit()
    return activity


def session(db: Session) -> tuple[Activity, Activity]:
    """Watch: HR only, starts at 12:00:00. ICG: watts only, starts 3 s later."""
    n = 600
    garmin = ride(
        db,
        DataSource.GARMIN,
        "g1",
        START,
        {"time": list(range(n)), "heartrate": [140] * 300 + [170] * 300},
    )
    # ICG time 0 = Garmin second 3: 200 W for 300 s, then 300 W.
    strava = ride(
        db,
        DataSource.STRAVA,
        "s1",
        START + timedelta(seconds=3),
        {"time": list(range(n - 3)), "watts": [200] * 297 + [300] * 300},
    )
    return garmin, strava


def test_best_efforts_with_the_heart_rate_of_the_effort() -> None:
    time = list(range(600))
    watts = [200] * 300 + [300] * 300
    hr = [140] * 300 + [170] * 300
    efforts = {e.seconds: e for e in best_efforts(time, watts, hr)}
    assert efforts[1].watts == 300
    assert efforts[300].watts == 300 and efforts[300].average_hr == 170
    assert efforts[600].watts == 250 and efforts[600].average_hr == 155
    assert 900 not in efforts  # the ride is shorter than 15 minutes


def test_strava_watts_are_laid_on_the_garmin_timeline(db: Session) -> None:
    garmin, strava = session(db)
    assert reconcile_duplicates(db).confirmed == 1  # the Strava copy is hidden...
    db.refresh(garmin)
    merged = merged_streams(garmin)
    # ...but its watts reach the Garmin ride, shifted by the 3 s start difference.
    assert merged["watts"][3] == 200 and merged["watts"][400] == 300
    assert merged["heartrate"][10] == 140


def test_records_use_the_merged_ride_once(db: Session) -> None:
    garmin, _ = session(db)
    reconcile_duplicates(db)
    records = power_records(db)
    effort, activity = records[300]
    assert activity.id == garmin.id and effort.watts == 300 and effort.average_hr == 170


def test_detail_and_records_endpoints(client: TestClient, db: Session) -> None:
    garmin, _ = session(db)
    reconcile_duplicates(db)
    detail = client.get(f"/api/activities/{garmin.id}").json()
    assert detail["series"]["watts"][3] == 200
    assert any(e["seconds"] == 300 and e["average_hr"] == 170 for e in detail["efforts"])
    records = client.get("/api/activities/power-records").json()
    assert records and records[0]["activity_id"] == garmin.id


def test_indoor_strava_ride_without_hr_nor_route_still_gets_streams(db: Session) -> None:
    _, strava = session(db)
    strava.has_heartrate = False
    strava.duplicate_status = "confirmed"  # hidden twin: streams are still wanted
    db.query(ActivityStream).filter_by(activity_id=strava.id).delete()
    db.commit()
    missing = activities_repo.activities_missing_streams(db, DataSource.STRAVA, 10)
    assert [a.id for a in missing] == [strava.id]


def test_watts_are_found_even_when_the_two_devices_do_not_sample_together() -> None:
    """Garmin: a point every 2.4 s; the bike: every second. Nearly no exact second matches."""
    garmin_time = [round(i * 2.4, 1) for i in range(500)]
    bike = {"time": list(range(1200)), "watts": [250] * 1200}
    merged = merge_streams({"time": garmin_time, "heartrate": [150] * 500}, bike, 0)
    assert all(w == 250 for w in merged["watts"])


def test_best_efforts_hold_the_last_reading_between_sparse_samples() -> None:
    time = list(range(0, 1800, 3))  # one sample every 3 s
    efforts = {e.seconds: e for e in best_efforts(time, [280] * len(time), [160] * len(time))}
    assert efforts[600].watts == 280 and efforts[1200].watts == 280
