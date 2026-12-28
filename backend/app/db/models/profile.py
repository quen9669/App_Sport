"""The single user's profile (one row, id = 1) and body measurements over time."""

from datetime import date, datetime

from sqlalchemy import Date, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.models.enums import DataSource
from app.db.types import UTCDateTime, utc_now


class UserProfile(Base):
    """Personal data used to personalise charts, goals and (later) the coaches.

    Age is not stored: it is computed from ``birth_date``, otherwise it would
    silently become wrong after the next birthday.
    """

    __tablename__ = "user_profile"

    id: Mapped[int] = mapped_column(primary_key=True)
    timezone: Mapped[str] = mapped_column(String(64), default="Europe/Luxembourg")
    unit_system: Mapped[str] = mapped_column(String(16), default="metric")
    height_cm: Mapped[float | None] = mapped_column(Float)
    sex: Mapped[str | None] = mapped_column(String(16))  # "male", "female", "other"
    birth_date: Mapped[date | None] = mapped_column(Date)
    max_heartrate: Mapped[int | None] = mapped_column(Integer)
    resting_heartrate: Mapped[int | None] = mapped_column(Integer)
    experience_level: Mapped[str | None] = mapped_column(
        String(16)
    )  # beginner/intermediate/advanced
    # Free text: injuries and limitations the coaches must respect.
    injuries: Mapped[str | None] = mapped_column(Text)
    # Quit date of cigarettes (see app/db/models/smoking.py). None = the default
    # date in app/services/smoking.py, so a fresh database needs no setup.
    smoke_free_since: Mapped[date | None] = mapped_column(Date)
    # How many weeks a recalculation covers when there is no goal date (Réglages).
    plan_weeks: Mapped[int] = mapped_column(Integer, default=3, server_default="3")
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now)


class PlanGoal(Base):
    """A goal the weekly plan aims at, in FRANKS's words (free text, optional date).

    Several can exist at once (e.g. off-piste skiing in February, a 10 km later): the training
    coach receives them all when the plan is recomputed and balances them by priority.
    """

    __tablename__ = "plan_goal"

    id: Mapped[int] = mapped_column(primary_key=True)
    text: Mapped[str] = mapped_column(String(300))
    goal_date: Mapped[date | None] = mapped_column(Date)
    priority: Mapped[str] = mapped_column(String(16), default="main", server_default="main")
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now)


class BodyMetric(Base):
    """One body measurement per day: an entry on the same day replaces the previous one."""

    __tablename__ = "body_metric"

    id: Mapped[int] = mapped_column(primary_key=True)
    measured_on: Mapped[date] = mapped_column(Date, unique=True, index=True)
    # "manual" for entries typed in the app, "synthetic" for `make seed` test data.
    source: Mapped[str] = mapped_column(String(32), default=DataSource.MANUAL)
    weight_kg: Mapped[float] = mapped_column(Float)
    body_fat_pct: Mapped[float | None] = mapped_column(Float)
    waist_cm: Mapped[float | None] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now)
