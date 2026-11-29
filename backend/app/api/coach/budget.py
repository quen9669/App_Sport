"""Coach status: is the coach configured, which model, what the month cost so far."""

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.coach.costs import month_spent
from app.config import Settings, get_settings
from app.db.session import get_db
from app.db.types import utc_now

router = APIRouter()


class BudgetOut(BaseModel):
    """The month's estimated spending, for information: the limit lives in OmniRoute."""

    month: str
    spent_eur: float


class StatusOut(BaseModel):
    configured: bool  # the OmniRoute key is set
    model: str
    budget: BudgetOut


@router.get("/status", response_model=StatusOut)
def read_status(
    db: Session = Depends(get_db), settings: Settings = Depends(get_settings)
) -> StatusOut:
    month, spent = month_spent(db, utc_now())
    return StatusOut(
        configured=settings.coach_enabled,
        model=settings.main_model,
        budget=BudgetOut(month=month, spent_eur=round(spent, 4)),
    )
