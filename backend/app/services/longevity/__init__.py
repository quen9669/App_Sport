"""The Longévité overview: a few long-term health markers, and the smoke-free effect.

Two parts, both read-only and computed from data the app already has:

1. ``indicators``: one number per lever that matters over decades (cardio
   minutes, strength sessions, VO2max, daily steps, sleep, resting heart rate,
   weight). Each has a ``status`` against a public reference when one exists
   (WHO for activity, sleep societies for sleep) and an ``evidence`` level, so
   the screen and the coach can say how solid the link with health is.
2. ``smoke_free``: the counters since the quit date, and a "before / since"
   comparison of the watch's data: the 30 days before the quit date against
   the last 30 days. It shows what changed, not why: training, season and
   stress change these numbers too, and the screen says so.

The French texts live in the interface; here we only produce numbers and
codes (``met``, ``established``...), like the other services.
"""

from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.services.health_dashboard import health_days
from app.services.longevity.indicators import (
    intensity_indicator,
    resting_hr_indicator,
    sleep_indicators,
    steps_indicator,
    strength_indicator,
    vo2max_indicator,
    weight_indicators,
)
from app.services.longevity.model import RECENT_DAYS, Evidence, Indicator, Overview, Status
from app.services.longevity.smoke_free import smoke_free
from app.services.weeks import local_today, week_of


def overview(db: Session, timezone: str, now: datetime) -> Overview:
    """The whole Longévité screen in one call (a few queries, no external API)."""
    today = local_today(timezone, now)
    current = week_of(today)
    # Two windows of 30 days: the last 30 (today included) and the 30 before.
    days = health_days(db, today - timedelta(days=2 * RECENT_DAYS - 1), today, timezone)
    older, recent = days[:RECENT_DAYS], days[RECENT_DAYS:]
    indicators = [
        intensity_indicator(db, current),
        strength_indicator(db, current, timezone),
        vo2max_indicator(db, today),
        steps_indicator(recent, older),
        *sleep_indicators(recent, older),
        resting_hr_indicator(recent, older),
        *weight_indicators(db, today, timezone),
    ]
    return Overview(today, indicators, smoke_free(db, today, timezone))


__all__ = ["Evidence", "Indicator", "Overview", "Status", "overview"]
