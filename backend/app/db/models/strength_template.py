"""Strength templates ("séances types"): a named list of exercises sent to the watch."""

from datetime import datetime
from typing import Any

from sqlalchemy import JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.types import UTCDateTime, utc_now


class StrengthTemplate(Base):
    __tablename__ = "strength_template"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80))
    # [{"name": "Soulevé de terre", "sets": 3, "reps": 10, "weight_kg": 100, "rest_s": 90}]
    # (validated by ``TemplateExercise``; a JSON list keeps the order and needs no 2nd table).
    exercises: Mapped[list[dict[str, Any]]] = mapped_column(JSON)
    # Set while the template is on the watch's calendar:
    # {"workout_id": ..., "scheduled_id": ..., "day": "2026-12-08", "sent_at": ...}.
    garmin: Mapped[dict[str, Any] | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now)
