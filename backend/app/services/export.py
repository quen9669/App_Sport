"""CSV export of every kind of data, packed in one ZIP (one CSV per category).

Design choices (owner's request 2026-12-15):
- One CSV per category; columns come straight from the database tables, so a new
  column is exported without touching this file (unless it must be hidden).
- Excel-friendly: UTF-8 with BOM, ``;`` separator, ISO dates, SI units as stored.
- "Anonymise": drops everything that could identify the owner (names, free text,
  GPS, places, external ids, birth date -> age). Dates stay: analysis needs them.
- Secrets (tokens, credentials, sessions, coach chats) are never exportable.
"""

import csv
import io
import zipfile
from collections import defaultdict
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.db.models import (
    Activity,
    BodyMetric,
    DailyHealth,
    Goal,
    PlanGoal,
    RaceTarget,
    SleepNight,
    SmokingDay,
    UserProfile,
)
from app.repositories import export as repo
from app.services.stream_codec import decode_streams

Row = dict[str, Any]


@dataclass(frozen=True)
class Category:
    key: str
    label: str
    group: str  # "training", "health" or "other" (sections of the screen)
    build: Callable[[Session, bool, str], list[Row]]  # (db, anonymise, timezone) -> rows
    date_field: str | None = None  # column used by the period filter
    default: bool = True


@dataclass
class ExportOptions:
    categories: set[str]
    anonymise: bool = True
    since: date | None = None
    extra: dict[str, Any] = field(default_factory=dict)


# --- helpers -----------------------------------------------------------------


def _table_rows(rows: Iterable[Any], drop: set[str]) -> list[Row]:
    """ORM rows -> dicts of every column except `drop`."""
    out: list[Row] = []
    for row in rows:
        out.append(
            {c.name: getattr(row, c.name) for c in row.__table__.columns if c.name not in drop}
        )
    return out


def _cell(value: Any) -> Any:
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, bool):
        return int(value)
    return value


def _day(value: Any) -> date | None:
    if isinstance(value, datetime):
        return value.date()
    return value if isinstance(value, date) else None


def _to_csv(rows: list[Row]) -> str:
    """CSV text; columns are the union of the keys, in first-seen order."""
    columns: list[str] = []
    for row in rows:
        columns.extend(k for k in row if k not in columns)
    buffer = io.StringIO()
    writer = csv.writer(buffer, delimiter=";", lineterminator="\r\n")
    writer.writerow(columns)
    for row in rows:
        writer.writerow([_cell(row.get(c)) for c in columns])
    return buffer.getvalue()


# --- categories ---------------------------------------------------------------

# Free text and anything that points to a person or a place.
_ACTIVITY_IDENTIFYING = {
    "name", "external_id", "garmin_activity_id", "location_name", "start_latitude",
    "start_longitude", "place_id", "timezone", "duplicate_of_id",
}  # fmt: skip


def _activities(db: Session, anon: bool, _tz: str) -> list[Row]:
    drop = {"summary_polyline"} | (_ACTIVITY_IDENTIFYING if anon else set())
    return _table_rows(repo.all_rows(db, Activity), drop)


def _strength_sets(db: Session, anon: bool, _tz: str) -> list[Row]:
    rows: list[Row] = []
    for session, s in repo.strength_set_rows(db):
        rows.append(
            {
                "session_id": session.id,
                "performed_at": session.performed_at,
                "session_duration_min": session.duration_min,
                "activity_id": session.activity_id,
                "notes": None if anon else session.notes,
                "exercise_position": s.position,
                "exercise": s.exercise,
                "set_number": s.set_number,
                "reps": s.reps,
                "weight_kg": s.weight_kg,
                "rpe": s.rpe,
                "duration_s": s.duration_s,
                "rest_s": s.rest_s,
            }
        )
    if anon:
        for row in rows:
            del row["notes"]
    return rows


def _streams(db: Session, anon: bool, _tz: str) -> list[Row]:
    """One row per sample. GPS is split in two columns and left out when anonymous."""
    rows: list[Row] = []
    for stream in repo.streams(db):
        series = decode_streams(stream.data)
        length = max((len(v) for v in series.values()), default=0)
        for i in range(length):
            row: Row = {"activity_id": stream.activity_id, "index": i}
            for name, values in series.items():
                value = values[i] if i < len(values) else None
                if name == "latlng":
                    if not anon and value:
                        row["latitude"], row["longitude"] = value
                else:
                    row[name] = value
            rows.append(row)
    return rows


def _profile(db: Session, anon: bool, tz: str) -> list[Row]:
    rows = _table_rows(repo.all_rows(db, UserProfile), {"id", "created_at", "updated_at"})
    for row in rows:
        birth = row.get("birth_date")
        if anon:
            today = datetime.now(ZoneInfo(tz)).date()
            row["age"] = (
                today.year - birth.year - ((today.month, today.day) < (birth.month, birth.day))
                if birth
                else None
            )
            row.pop("birth_date", None)
            row.pop("injuries", None)
            row.pop("timezone", None)  # names a region
    return rows


def _simple(model: type[Any], anon_drop: set[str] = frozenset()) -> Callable[..., list[Row]]:  # type: ignore[assignment]
    def build(db: Session, anon: bool, _tz: str) -> list[Row]:
        drop = {"created_at", "updated_at"} | (set(anon_drop) if anon else set())
        return _table_rows(repo.all_rows(db, model), drop)

    return build


def _daily_summary(db: Session, _anon: bool, tz: str) -> list[Row]:
    """One row per day merging sleep, watch day, weight, cigarettes and sport."""
    zone = ZoneInfo(tz)
    days: dict[date, Row] = defaultdict(dict)

    def put(day: date, **values: Any) -> None:
        # Garmin is read last, so it wins over other sources when it has a value.
        days[day].update({k: v for k, v in values.items() if v is not None})

    for night in sorted(repo.all_rows(db, SleepNight), key=lambda r: r.source == "garmin"):
        put(night.night_date, sleep_hours=night.duration_s and round(night.duration_s / 3600, 2),
            sleep_score=night.score, sleep_hrv_ms=night.hrv_ms)  # fmt: skip
    for d in sorted(repo.all_rows(db, DailyHealth), key=lambda r: r.source == "garmin"):
        mins = (d.intensity_moderate_min or 0) + 2 * (d.intensity_vigorous_min or 0)
        put(d.day, steps=d.steps, floors_ascended=d.floors_ascended,
            resting_heartrate=d.resting_heartrate, vo2max=d.vo2max, stress_avg=d.stress_avg,
            intensity_minutes=mins or None)  # fmt: skip
    for w in repo.all_rows(db, BodyMetric):
        put(w.measured_on, weight_kg=w.weight_kg)
    for s in repo.all_rows(db, SmokingDay):
        put(s.day, cigarettes=s.cigarettes)
    for a in repo.all_rows(db, Activity):
        if a.hidden or a.duplicate_status == "confirmed":
            continue  # same rule as every count in the app
        day = a.start_time.astimezone(zone).date()
        current = days[day]
        put(
            day,
            activities=current.get("activities", 0) + 1,
            activity_minutes=current.get("activity_minutes", 0) + round(a.elapsed_time_s / 60),
        )
    return [{"day": d, **days[d]} for d in sorted(days)]


CATEGORIES: list[Category] = [
    Category("activities", "Activités", "training", _activities, "start_time"),
    Category(
        "strength_sets",
        "Séances de muscu (détail des séries)",
        "training",
        _strength_sets,
        "performed_at",
    ),  # fmt: skip
    Category("goals", "Objectifs", "training", _simple(Goal), "start_date"),  # fmt: skip
    Category(
        "streams",
        "Courbes détaillées par activité (FC, GPS…) — volumineux",
        "training",
        _streams,
        None,
        default=False,
    ),  # fmt: skip
    Category("sleep", "Sommeil (nuit par nuit)", "health", _simple(SleepNight), "night_date"),
    Category(
        "daily_health",
        "Journée : pas, étages, VFC, FC repos, stress, intensité",
        "health",
        _simple(DailyHealth),
        "day",
    ),  # fmt: skip
    Category("weight", "Poids", "health", _simple(BodyMetric), "measured_on"),
    Category(
        "smoking", "Tabac (jours avec cigarette)", "health", _simple(SmokingDay, {"note"}), "day"
    ),  # fmt: skip
    Category("profile", "Profil", "other", _profile, None, default=False),
    Category(
        "plan_goals", "Objectifs du plan", "other", _simple(PlanGoal, {"text"}), None, default=False
    ),  # fmt: skip
    Category("race", "Course cible", "other", _simple(RaceTarget, {"name"}), None, default=False),
    Category(
        "daily_summary",
        "Résumé journalier tout-en-un (une ligne par jour)",
        "other",
        _daily_summary,
        "day",
    ),  # fmt: skip
]
BY_KEY = {c.key: c for c in CATEGORIES}


def build_zip(db: Session, options: ExportOptions, timezone: str) -> bytes:
    """The ZIP file: one CSV per chosen category (empty ones are skipped)."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for category in CATEGORIES:
            if category.key not in options.categories:
                continue
            rows = category.build(db, options.anonymise, timezone)
            if options.since and category.date_field:
                rows = [
                    r for r in rows
                    if (d := _day(r.get(category.date_field))) is None or d >= options.since
                ]  # fmt: skip
            # "﻿" (BOM) makes Excel read the accents as UTF-8.
            archive.writestr(f"{category.key}.csv", "﻿" + _to_csv(rows))
    return buffer.getvalue()
