"""CSV export: contents, anonymisation, period filter, and the API."""

import csv
import io
import zipfile
from datetime import UTC, date, datetime

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.db.models import (
    Activity,
    ActivityStream,
    BodyMetric,
    SmokingDay,
    StrengthSession,
    StrengthSet,
    UserProfile,
)
from app.services.export import CATEGORIES
from app.services.stream_codec import encode_streams


def seed(db: Session) -> None:
    activity = Activity(
        source="garmin", external_id="g-secret-1", name="Course avec Marie", sport_type="Run",
        start_time=datetime(2026, 12, 1, 7, 0, tzinfo=UTC), elapsed_time_s=3000,
        location_name="Luxembourg", start_latitude=49.6, start_longitude=6.1,
        average_heartrate=150.0,
    )  # fmt: skip
    db.add(activity)
    db.flush()
    db.add(
        ActivityStream(
            activity_id=activity.id, stream_types="time,heartrate,latlng", point_count=2,
            data=encode_streams({"time": [0, 1], "heartrate": [120, 121],
                                 "latlng": [[49.6, 6.1], [49.61, 6.11]]}),
        )
    )  # fmt: skip
    session = StrengthSession(
        performed_at=datetime(2026, 12, 2, 18, 0, tzinfo=UTC), notes="chez Paul"
    )
    session.sets = [StrengthSet(position=0, exercise="Squat", set_number=1, reps=5, weight_kg=80.0)]
    db.add(session)
    db.add(BodyMetric(measured_on=date(2026, 12, 1), source="manual", weight_kg=75.0))
    db.add(SmokingDay(day=date(2026, 11, 1), cigarettes=2, note="soirée chez Paul"))
    db.add(UserProfile(birth_date=date(1990, 1, 1), injuries="épaule gauche"))
    db.commit()


def download(
    client: TestClient, cats: list[str], **params: str | bool
) -> dict[str, list[dict[str, str]]]:
    response = client.get("/api/export/csv", params={"categories": cats, **params})
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/zip"
    archive = zipfile.ZipFile(io.BytesIO(response.content))
    out = {}
    for name in archive.namelist():
        text = archive.read(name).decode("utf-8-sig")
        out[name.removesuffix(".csv")] = list(csv.DictReader(io.StringIO(text), delimiter=";"))
    return out


def test_every_category_exports_even_on_an_empty_database(client: TestClient) -> None:
    files = download(client, [c.key for c in CATEGORIES])
    assert set(files) == {c.key for c in CATEGORIES}


def test_full_export_keeps_everything(client: TestClient, db: Session) -> None:
    seed(db)
    files = download(client, ["activities", "strength_sets", "smoking", "streams"], anonymise=False)
    assert files["activities"][0]["name"] == "Course avec Marie"
    assert files["activities"][0]["start_latitude"] == "49.6"
    assert files["strength_sets"][0]["exercise"] == "Squat"
    assert files["strength_sets"][0]["notes"] == "chez Paul"
    assert files["smoking"][0]["note"] == "soirée chez Paul"
    assert files["streams"][1]["latitude"] == "49.61"


def test_anonymised_export_has_no_identifying_field(client: TestClient, db: Session) -> None:
    seed(db)
    files = download(client, [c.key for c in CATEGORIES])  # anonymised by default
    everything = "\n".join(str(rows) for rows in files.values())
    for secret in ("Marie", "g-secret-1", "Luxembourg", "chez Paul", "épaule", "49.6", "1990"):
        assert secret not in everything
    assert files["activities"][0]["average_heartrate"] == "150.0"  # the useful data stays
    assert int(files["profile"][0]["age"]) >= 35


def test_since_filters_by_date(client: TestClient, db: Session) -> None:
    seed(db)
    files = download(client, ["smoking", "weight"], since="2026-11-15")
    assert files["smoking"] == []  # 1 November is older
    assert len(files["weight"]) == 1


def test_daily_summary_merges_sources(client: TestClient, db: Session) -> None:
    seed(db)
    rows = download(client, ["daily_summary"])["daily_summary"]
    by_day = {r["day"]: r for r in rows}
    assert by_day["2026-12-01"]["weight_kg"] == "75.0"
    assert by_day["2026-12-01"]["activities"] == "1"
    assert by_day["2026-12-01"]["activity_minutes"] == "50"
    assert by_day["2026-11-01"]["cigarettes"] == "2"


def test_unknown_category_and_missing_categories_are_refused(client: TestClient) -> None:
    assert client.get("/api/export/csv", params={"categories": ["nope"]}).status_code == 422
    assert client.get("/api/export/csv").status_code == 422


def test_categories_list(client: TestClient) -> None:
    body = client.get("/api/export/categories").json()
    assert {
        "key": "streams",
        "label": body[3]["label"],
        "group": "training",
        "default": False,
    } in body
