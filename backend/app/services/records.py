"""Personal records ("Mes records"): the best performances of each sport, with their dates.

Every metric (e.g. "20 min of power", "10 km", "squat load") is a list of
*entries*: one value per outing, with its date. From that list we derive:

- the **best** entry (the record);
- the **rank** 1-3 of the three best entries (gold, silver, bronze medals);
- the entries stay in date order, so the screen can draw how the level changes.

Read-only: nothing is stored, everything is computed from activities and
strength sessions on each request (single user, a few hundred outings).
"""

import logging
import threading
from dataclasses import dataclass, field
from datetime import date
from enum import StrEnum

from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from app.db.models import Activity, ActivityStream, StrengthSession
from app.repositories import activities as activities_repo
from app.services import strength as strength_service
from app.services.classification import RIDE_SPORTS, RUN_SPORTS, SKI_SPORTS, SWIM_SPORTS
from app.services.power import EFFORT_SECONDS, activity_efforts
from app.services.race.efforts import best_segment
from app.services.stream_codec import decode_streams

logger = logging.getLogger(__name__)

MEDALS = 3  # gold, silver, bronze


class Sport(StrEnum):
    RIDE = "ride"
    RUN = "run"
    STRENGTH = "strength"
    SWIM = "swim"
    SKI = "ski"


class Kind(StrEnum):
    """How the frontend writes the value (units and formats live there)."""

    POWER = "power"  # watts
    TIME = "time"  # seconds, h:mm:ss
    PACE = "pace"  # seconds per 100 m
    WEIGHT = "weight"  # kg
    DISTANCE = "distance"  # metres
    SPEED = "speed"  # km/h


@dataclass
class Entry:
    day: date
    value: float
    activity_id: int | None = None
    rank: int | None = None  # 1 = best ever, 2, 3; None beyond the podium


@dataclass
class Metric:
    key: str
    sport: Sport
    label: str
    kind: Kind
    higher_is_better: bool
    group: str | None = None  # strength: the exercise
    headline: bool = False  # shown on the sport's card of the overview
    entries: list[Entry] = field(default_factory=list)

    @property
    def best(self) -> Entry | None:
        return next((e for e in self.entries if e.rank == 1), None)


def rank_entries(metric: Metric) -> None:
    """Give rank 1-3 to the best entries (ties: the earliest one keeps the better medal)."""
    sign = -1 if metric.higher_is_better else 1
    podium = sorted(metric.entries, key=lambda e: (sign * e.value, e.day))[:MEDALS]
    for rank, entry in enumerate(podium, start=1):
        entry.rank = rank
    metric.entries.sort(key=lambda e: e.day)


def _visible(db: Session, sports: frozenset[str]) -> list[Activity]:
    """Activities of these sports, oldest first, without hidden ones or confirmed duplicates."""
    query = (
        select(Activity)
        .where(
            Activity.sport_type.in_(sports),
            Activity.hidden.is_(False),
            activities_repo.not_duplicate(),
        )
        .order_by(Activity.start_time)
    )
    return list(db.scalars(query))


def _day(activity: Activity) -> date:
    return activity.start_time.date()


# --- Cycling -----------------------------------------------------------------------

# Durations on the overview card (the others are in the detail).
RIDE_HEADLINE = (5, 60, 1200, 3600)


def _duration_label(seconds: int) -> str:
    return f"{seconds // 60} min" if seconds >= 60 else f"{seconds} s"


def ride_metrics(db: Session) -> list[Metric]:
    metrics = {
        s: Metric(
            f"ride:{s}",
            Sport.RIDE,
            _duration_label(s),
            Kind.POWER,
            True,
            headline=s in RIDE_HEADLINE,
        )
        for s in EFFORT_SECONDS
    }
    for activity in _visible(db, RIDE_SPORTS):
        for effort in activity_efforts(activity):
            if effort.watts > 0:
                metrics[effort.seconds].entries.append(
                    Entry(_day(activity), effort.watts, activity.id)
                )
    return list(metrics.values())


# --- Running -----------------------------------------------------------------------

RUN_DISTANCES = ((1000.0, "1 km"), (5000.0, "5 km"), (10000.0, "10 km"), (21097.5, "Semi"))


def run_metrics(db: Session) -> list[Metric]:
    metrics = {
        length: Metric(f"run:{int(length)}", Sport.RUN, label, Kind.TIME, False, headline=True)
        for length, label in RUN_DISTANCES
    }
    for activity in _visible(db, RUN_SPORTS):
        if activity.is_trainer or activity.stream is None:  # treadmill distances are not reliable
            continue
        streams = decode_streams(activity.stream.data)
        pairs = [
            (t, d)
            for t, d in zip(streams.get("time") or [], streams.get("distance") or [], strict=False)
            if t is not None and d is not None
        ]
        times, distances = [p[0] for p in pairs], [p[1] for p in pairs]
        for length, metric in metrics.items():
            seconds = best_segment(times, distances, length)
            if seconds is not None:
                metric.entries.append(Entry(_day(activity), round(seconds, 1), activity.id))
    return list(metrics.values())


# --- Swimming ----------------------------------------------------------------------

MIN_SWIM_PACE_M = 200.0  # a shorter dip says nothing about the pace


def swim_metrics(db: Session) -> list[Metric]:
    longest = Metric(
        "swim:distance", Sport.SWIM, "Plus longue séance", Kind.DISTANCE, True, headline=True
    )
    pace = Metric("swim:pace", Sport.SWIM, "Meilleure allure", Kind.PACE, False, headline=True)
    for activity in _visible(db, SWIM_SPORTS):
        distance = activity.distance_m or 0.0
        if distance > 0:
            longest.entries.append(Entry(_day(activity), distance, activity.id))
        seconds = activity.moving_time_s or activity.elapsed_time_s
        if distance >= MIN_SWIM_PACE_M and seconds > 0:
            pace.entries.append(
                Entry(_day(activity), round(seconds / distance * 100, 1), activity.id)
            )
    return [longest, pace]


# --- Alpine skiing -----------------------------------------------------------------

MAX_PLAUSIBLE_KMH = 160.0  # above: a watch glitch, not a skier


def ski_metrics(db: Session) -> list[Metric]:
    top = Metric("ski:speed", Sport.SKI, "Vitesse max", Kind.SPEED, True, headline=True)
    longest = Metric(
        "ski:distance", Sport.SKI, "Plus longue sortie", Kind.DISTANCE, True, headline=True
    )
    for activity in _visible(db, SKI_SPORTS):
        kmh = (activity.max_speed_mps or 0.0) * 3.6
        if 0 < kmh <= MAX_PLAUSIBLE_KMH:
            top.entries.append(Entry(_day(activity), round(kmh, 1), activity.id))
        if activity.distance_m:
            longest.entries.append(Entry(_day(activity), activity.distance_m, activity.id))
    return [top, longest]


# --- Strength ----------------------------------------------------------------------

STRENGTH_HEADLINE = 4  # exercises on the overview card: the most recent ones


def strength_metrics(db: Session) -> list[Metric]:
    metrics: list[Metric] = []
    # progress_by_exercise lists the most recently done exercises first.
    for index, row in enumerate(strength_service.progress_by_exercise(db)):
        name = row["exercise"]
        heavy = Metric(
            f"strength:{name}:weight",
            Sport.STRENGTH,
            "Charge max",
            Kind.WEIGHT,
            True,
            group=name,
            headline=index < STRENGTH_HEADLINE,
        )
        e1rm = Metric(
            f"strength:{name}:e1rm", Sport.STRENGTH, "1RM estimé", Kind.WEIGHT, True, group=name
        )
        for point in row["points"]:
            day = date.fromisoformat(point["date"])
            if point["max_weight_kg"]:
                heavy.entries.append(Entry(day, point["max_weight_kg"]))
            if point["e1rm_kg"]:
                e1rm.entries.append(Entry(day, point["e1rm_kg"]))
        metrics += [heavy, e1rm]
    return metrics


BUILDERS = {
    Sport.RIDE: ride_metrics,
    Sport.RUN: run_metrics,
    Sport.STRENGTH: strength_metrics,
    Sport.SWIM: swim_metrics,
    Sport.SKI: ski_metrics,
}


# --- Cache --------------------------------------------------------------------------
# Reading every stream (decompress + JSON) and sliding windows over each ride took
# 5 to 8 seconds on the VPS, at every visit. The result only changes when an activity,
# a stream or a typed session changes, so it is kept in memory under a "fingerprint"
# of those tables (a cheap query). Nothing is stored in the database.
_cache: dict[tuple[str, Sport], tuple[tuple[object, ...], list[Metric]]] = {}
_lock = threading.Lock()  # four identical requests at once compute once, not four times


def clear_cache() -> None:
    """Forget every kept result (tests)."""
    with _lock:
        _cache.clear()


def _fingerprint(db: Session) -> tuple[object, ...]:
    """Changes whenever the data behind the records changes."""
    return (
        db.execute(select(func.count(Activity.id), func.max(Activity.updated_at))).one().tuple(),
        db.execute(select(func.count(ActivityStream.id), func.max(ActivityStream.fetched_at)))
        .one()
        .tuple(),
        db.execute(select(func.count(StrengthSession.id), func.max(StrengthSession.updated_at)))
        .one()
        .tuple(),
    )


def sport_records(db: Session, sport: Sport) -> list[Metric]:
    """The metrics of one sport, medals given, entries in date order (kept until data changes)."""
    key = (str(db.get_bind().engine.url), sport)
    fingerprint = _fingerprint(db)
    with _lock:
        kept = _cache.get(key)
        if kept is not None and kept[0] == fingerprint:
            return kept[1]
        metrics = BUILDERS[sport](db)
        for metric in metrics:
            rank_entries(metric)
        _cache[key] = (fingerprint, metrics)
        return metrics


def warm_cache(session_factory: sessionmaker[Session]) -> None:
    """Compute every sport now, so the first visit of "Mes records" is instant.

    Called at start-up and after each scheduled sync (the data just changed).
    A failure only means the first visit computes them itself.
    """
    try:
        with session_factory() as db:
            for sport in Sport:
                sport_records(db, sport)
    except Exception:
        logger.exception("Could not warm the records cache")
