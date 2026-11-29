"""Shapes and thresholds of the Longévité overview."""

from dataclasses import dataclass, field
from datetime import date
from enum import StrEnum

# Averages need enough days with data, otherwise one good day would look like a habit.
MIN_DAYS = 7
# Windows of the comparisons, in days or weeks.
RECENT_DAYS = 30
WEEKS = 4  # complete weeks: the current one is still in progress
VO2_LOOKBACK_DAYS = 180  # an older VO2max is not "current" any more
VO2_COMPARE_DAYS = 90  # "3 months ago"


class Status(StrEnum):
    """Where a number stands against its public reference."""

    MET = "met"  # the reference is reached
    PARTLY = "partly"  # on the way
    BELOW = "below"  # far from it


class Evidence(StrEnum):
    """How solid the link between this lever and long-term health is."""

    ESTABLISHED = "established"  # large studies and official guidelines agree
    LIKELY = "likely"  # consistent studies, but the dose or the cause is less clear
    UNCERTAIN = "uncertain"  # a useful signal, little proof as a target in itself


@dataclass
class Indicator:
    key: str  # "intensity_minutes", "strength_sessions"... (texts in the interface)
    value: float | None  # None: not enough data
    previous: float | None  # the same measure one period earlier, to show a trend
    unit: str
    status: Status | None  # None: no reference, or no value
    evidence: Evidence
    samples: int  # days, nights or weeks behind ``value``


@dataclass
class Comparison:
    """One measure before the quit date and since."""

    key: str  # "resting_hr", "hrv_ms", "sleep_h", "steps"
    unit: str
    before: float | None
    after: float | None
    before_days: int
    after_days: int


@dataclass
class SmokeFree:
    quit_date: date
    days_since_quit: int
    smoke_free_days: int
    current_streak: int
    cigarettes: int
    # The windows actually compared (the "after" one starts at the quit date at the earliest).
    before_start: date
    before_end: date
    after_start: date
    comparisons: list[Comparison] = field(default_factory=list)


@dataclass
class Overview:
    today: date
    indicators: list[Indicator]
    smoke_free: SmokeFree
