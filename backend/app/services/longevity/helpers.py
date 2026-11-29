"""Small helpers shared by the indicators."""

from collections.abc import Callable

from app.services.health_dashboard import HealthDay
from app.services.longevity.model import MIN_DAYS, Status


def average(values: list[float]) -> float | None:
    """Mean of the values, or None when there are fewer than MIN_DAYS of them."""
    if len(values) < MIN_DAYS:
        return None
    return sum(values) / len(values)


def rounded(value: float | None, digits: int = 0) -> float | None:
    return None if value is None else round(value, digits)


def present(days: list[HealthDay], pick: Callable[[HealthDay], float | None]) -> list[float]:
    """The values of one measure, skipping the days without it."""
    return [v for v in (pick(d) for d in days) if v is not None]


def sleep_hours(day: HealthDay) -> float | None:
    return None if day.sleep_s is None else day.sleep_s / 3600


def band(value: float | None, met: float, partly: float) -> Status | None:
    """Status of a "more is better" measure: met from ``met``, partly from ``partly``."""
    if value is None:
        return None
    if value >= met:
        return Status.MET
    return Status.PARTLY if value >= partly else Status.BELOW
