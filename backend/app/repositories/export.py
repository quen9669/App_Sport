"""Database reads for the CSV export: whole tables, oldest first."""

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import ActivityStream, StrengthSession, StrengthSet


def all_rows(db: Session, model: type[Any]) -> list[Any]:
    """Every row of a table, in primary-key order (one query)."""
    return list(db.scalars(select(model).order_by(model.id)))


def strength_set_rows(db: Session) -> list[tuple[StrengthSession, StrengthSet]]:
    """Each set with its session (sessions and sets in order)."""
    stmt = (
        select(StrengthSession, StrengthSet)
        .join(StrengthSet, StrengthSet.session_id == StrengthSession.id)
        .order_by(StrengthSession.performed_at, StrengthSession.id, StrengthSet.position)
    )
    return [(s, st) for s, st in db.execute(stmt).all()]


def streams(db: Session) -> list[ActivityStream]:
    return all_rows(db, ActivityStream)
