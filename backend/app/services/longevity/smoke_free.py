"""The smoke-free counters and the before / since comparison."""

from collections.abc import Callable
from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.repositories import profile as profile_repo
from app.repositories import smoking as smoking_repo
from app.services.health_dashboard import HealthDay, health_days
from app.services.longevity.helpers import average, present, rounded, sleep_hours
from app.services.longevity.model import RECENT_DAYS, Comparison, SmokeFree
from app.services.smoking import DEFAULT_QUIT_DATE, CigaretteDay, summarize

# The measures compared before / since the quit date: (key, unit, value of a day).
_COMPARED: list[tuple[str, str, Callable[[HealthDay], float | None]]] = [
    ("resting_hr", "bpm", lambda d: d.resting_hr),
    ("hrv_ms", "ms", lambda d: d.hrv_ms),
    ("sleep_h", "h", sleep_hours),
    ("steps", "pas/jour", lambda d: d.steps),
]


def smoke_free(db: Session, today: date, timezone: str) -> SmokeFree:
    saved = profile_repo.get_or_create_profile(db).smoke_free_since
    quit_date = saved or DEFAULT_QUIT_DATE
    # Notes stay out: the counters are enough here.
    entries = [CigaretteDay(r.day, r.cigarettes) for r in smoking_repo.list_days(db)]
    summary = summarize(quit_date, today, entries)

    before_start = quit_date - timedelta(days=RECENT_DAYS)
    before_end = quit_date - timedelta(days=1)
    # The last 30 days, but never before the quit date (they would mix both periods).
    after_start = max(quit_date, today - timedelta(days=RECENT_DAYS - 1))
    before = health_days(db, before_start, before_end, timezone)
    after = health_days(db, after_start, today, timezone) if after_start <= today else []

    comparisons = []
    for key, unit, pick in _COMPARED:
        before_values, after_values = present(before, pick), present(after, pick)
        digits = 1 if key == "sleep_h" else 0
        comparisons.append(
            Comparison(
                key=key,
                unit=unit,
                before=rounded(average(before_values), digits),
                after=rounded(average(after_values), digits),
                before_days=len(before_values),
                after_days=len(after_values),
            )
        )
    return SmokeFree(
        quit_date=quit_date,
        days_since_quit=summary.days_since_quit,
        smoke_free_days=summary.smoke_free_days,
        current_streak=summary.current_streak,
        cigarettes=summary.cigarettes,
        before_start=before_start,
        before_end=before_end,
        after_start=after_start,
        comparisons=comparisons,
    )
