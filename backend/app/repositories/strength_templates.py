"""Database access for strength templates."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import StrengthTemplate


def list_templates(db: Session) -> list[StrengthTemplate]:
    return list(db.scalars(select(StrengthTemplate).order_by(StrengthTemplate.id)))


def get_template(db: Session, template_id: int) -> StrengthTemplate | None:
    return db.get(StrengthTemplate, template_id)
