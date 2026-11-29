"""One indicator per long-term lever (activity, strength, VO2max, steps, sleep, weight)."""

from datetime import date, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import DailyHealth
from app.repositories import activities as activities_repo
from app.repositories import profile as profile_repo
from app.repositories import strength as strength_repo
from app.services.classification import Category, effective_category
from app.services.health_dashboard import HealthDay, health_days, sleep_regularity, weekly_intensity
from app.services.longevity.helpers import average, band, present, rounded, sleep_hours
from app.services.longevity.model import (
    VO2_COMPARE_DAYS,
    VO2_LOOKBACK_DAYS,
    WEEKS,
    Evidence,
    Indicator,
    Status,
)
from app.services.strength import counts_on_its_own
from app.services.weeks import Week


def _weeks_before(week: Week, count: int) -> list[Week]:
    """The ``count`` weeks before ``week`` (not included), oldest first."""
    weeks = [week.previous()]
    while len(weeks) < count:
        weeks.insert(0, weeks[0].previous())
    return weeks


def intensity_indicator(db: Session, current: Week) -> Indicator:
    """WHO: 150 to 300 moderate minutes per week (a vigorous minute counts double)."""
    # 8 complete weeks: the last 4 are the value, the 4 before the trend.
    by_week = weekly_intensity(db, _weeks_before(current, 2 * WEEKS))
    # A week without any watch data is "unknown", not "zero minutes".
    recent = [w.total for w in by_week[WEEKS:] if w.days > 0]
    older = [w.total for w in by_week[:WEEKS] if w.days > 0]
    value = sum(recent) / len(recent) if recent else None
    return Indicator(
        key="intensity_minutes",
        value=rounded(value),
        previous=rounded(sum(older) / len(older)) if older else None,
        unit="min/sem",
        status=band(value, met=150, partly=75),
        evidence=Evidence.ESTABLISHED,
        samples=len(recent),
    )


def _strength_per_week(db: Session, weeks: list[Week], timezone: str) -> list[int] | None:
    """Strength sessions of each week: watch activities plus sessions typed on their own.

    None when nothing at all was recorded in the period: we can't tell "no
    strength" from "no data" then.
    """
    start, _ = weeks[0].utc_range(timezone)
    _, end = weeks[-1].utc_range(timezone)
    activities = activities_repo.activities_between(db, start, end)
    sessions = strength_repo.sessions_between(db, start, end)
    if not activities and not sessions:
        return None
    moments: list[datetime] = [
        a.start_time
        for a in activities
        if not a.hidden and effective_category(a) == Category.STRENGTH
    ]
    # A typed session already recorded by the watch must not count twice.
    moments += [s.performed_at for s in sessions if counts_on_its_own(s, activities)]
    counts = []
    for week in weeks:
        week_start, week_end = week.utc_range(timezone)
        counts.append(sum(1 for moment in moments if week_start <= moment < week_end))
    return counts


def strength_indicator(db: Session, current: Week, timezone: str) -> Indicator:
    """WHO: muscle strengthening on 2 days or more per week."""
    counts = _strength_per_week(db, _weeks_before(current, 2 * WEEKS), timezone)
    value = sum(counts[WEEKS:]) / WEEKS if counts else None
    return Indicator(
        key="strength_sessions",
        value=rounded(value, 1),
        previous=rounded(sum(counts[:WEEKS]) / WEEKS, 1) if counts else None,
        unit="séances/sem",
        status=band(value, met=2, partly=1),
        evidence=Evidence.ESTABLISHED,
        samples=WEEKS if counts else 0,
    )


def vo2max_indicator(db: Session, today: date) -> Indicator:
    """Garmin's latest VO2max and the one of about 3 months before.

    Fitness is one of the strongest markers of long-term health, but the
    watch's number is an estimate: no status, only the value and its trend.
    """
    rows = db.scalars(
        select(DailyHealth)
        .where(
            DailyHealth.day >= today - timedelta(days=VO2_LOOKBACK_DAYS),
            DailyHealth.day <= today,
            DailyHealth.vo2max.is_not(None),
        )
        .order_by(DailyHealth.day)
    ).all()
    latest = rows[-1] if rows else None
    older = [r for r in rows if r.day <= today - timedelta(days=VO2_COMPARE_DAYS)]
    return Indicator(
        key="vo2max",
        value=latest.vo2max if latest else None,
        previous=older[-1].vo2max if older else None,
        unit="ml/kg/min",
        status=None,
        evidence=Evidence.ESTABLISHED,
        samples=len(rows),
    )


def steps_indicator(recent: list[HealthDay], older: list[HealthDay]) -> Indicator:
    """Studies see the benefit grow up to about 8,000 steps a day (adults under 60)."""
    values = present(recent, lambda d: d.steps)
    value = average(values)
    return Indicator(
        key="steps",
        value=rounded(value),
        previous=rounded(average(present(older, lambda d: d.steps))),
        unit="pas/jour",
        status=band(value, met=8000, partly=5000),
        evidence=Evidence.LIKELY,
        samples=len(values),
    )


def sleep_indicators(recent: list[HealthDay], older: list[HealthDay]) -> list[Indicator]:
    """Duration (7 to 9 hours for adults) and regularity of the bedtime."""
    hours = present(recent, sleep_hours)
    value = average(hours)
    duration_status = None
    if value is not None:
        if 7 <= value <= 9:
            duration_status = Status.MET
        elif 6 <= value <= 10:
            duration_status = Status.PARTLY
        else:
            duration_status = Status.BELOW
    regularity = sleep_regularity(recent)
    spread = regularity.bedtime_sd_min
    spread_status = None
    if spread is not None:
        spread_status = (
            Status.MET if spread <= 30 else Status.PARTLY if spread <= 60 else Status.BELOW
        )
    return [
        Indicator(
            key="sleep_duration",
            value=rounded(value, 1),
            previous=rounded(average(present(older, sleep_hours)), 1),
            unit="h",
            status=duration_status,
            evidence=Evidence.ESTABLISHED,
            samples=len(hours),
        ),
        Indicator(
            key="sleep_regularity",
            value=spread,
            previous=sleep_regularity(older).bedtime_sd_min,
            unit="min",
            status=spread_status,
            evidence=Evidence.LIKELY,
            samples=regularity.nights,
        ),
    ]


def resting_hr_indicator(recent: list[HealthDay], older: list[HealthDay]) -> Indicator:
    """No target: the trend of one's own resting heart rate is what is useful."""
    values = present(recent, lambda d: d.resting_hr)
    return Indicator(
        key="resting_hr",
        value=rounded(average(values)),
        previous=rounded(average(present(older, lambda d: d.resting_hr))),
        unit="bpm",
        status=None,
        evidence=Evidence.LIKELY,
        samples=len(values),
    )


def weight_indicators(db: Session, today: date, timezone: str) -> list[Indicator]:
    """The last weigh-in, the one of 3 months ago, and the BMI when the height is known.

    BMI does not tell muscle from fat: a status, but only "likely" evidence.
    """
    old_day = today - timedelta(days=VO2_COMPARE_DAYS)
    now_point = health_days(db, today, today, timezone)[0]
    old_point = health_days(db, old_day, old_day, timezone)[0]
    weight = now_point.weight_kg
    indicators = [
        Indicator(
            key="weight",
            value=weight,
            previous=old_point.weight_kg,
            unit="kg",
            status=None,
            evidence=Evidence.LIKELY,
            samples=1 if weight is not None else 0,
        )
    ]
    height_cm = profile_repo.get_or_create_profile(db).height_cm
    if height_cm:
        metres = height_cm / 100

        def bmi(kg: float | None) -> float | None:
            return None if kg is None else round(kg / metres**2, 1)

        value = bmi(weight)
        status = None
        if value is not None:
            status = (
                Status.MET
                if 18.5 <= value < 25
                else Status.PARTLY
                if 25 <= value < 30
                else Status.BELOW
            )
        indicators.append(
            Indicator(
                key="bmi",
                value=value,
                previous=bmi(old_point.weight_kg),
                unit="kg/m²",
                status=status,
                evidence=Evidence.LIKELY,
                samples=1 if value is not None else 0,
            )
        )
    return indicators
