"""Weekly plans proposed by the training coach: the current ones, accept or reject."""

from datetime import date, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.coach.plans import plan_data
from app.config import Settings, get_settings
from app.db.models import CoachPlan
from app.db.session import get_db
from app.dependencies import get_now
from app.repositories import coach as coach_repo
from app.services.race.predictor import race_report
from app.services.weeks import current_week
from app.services.workouts import RunWorkout, pace_targets

router = APIRouter()


class GarminSentOut(BaseModel):
    workout_id: int
    sent_at: datetime


class PaceRangeOut(BaseModel):
    slow_s_per_km: float
    fast_s_per_km: float


class PlanSessionOut(BaseModel):
    day: date
    kind: str  # run, ride, strength, class, walk, mobility, rest, other
    title: str
    duration_min: int
    intensity: str
    details: str
    why: str
    workout: RunWorkout | None = None  # runs: warm-up, blocks, cool-down (pace zones)
    garmin: GarminSentOut | None = None  # set once sent to Garmin Connect


class PlanOut(BaseModel):
    id: int
    coach: str
    week_start: date  # Monday
    summary: str
    sessions: list[PlanSessionOut]
    status: str  # proposed, accepted, rejected, replaced


class CurrentPlansOut(BaseModel):
    this_week: PlanOut | None  # the accepted plan of the current week
    next_week: PlanOut | None
    # Pace range of each zone ("easy", "threshold"...) from the current form, to show
    # the steps of the runs; empty while the form is unknown.
    pace_targets: dict[str, PaceRangeOut] = {}


class PlanDecision(BaseModel):
    accepted: bool


def _plan_out(plan: CoachPlan | None) -> PlanOut | None:
    return PlanOut.model_validate(plan_data(plan)) if plan else None


@router.get("/plans/current", response_model=CurrentPlansOut)
def read_current_plans(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
    now: datetime = Depends(get_now),
) -> CurrentPlansOut:
    """The accepted plans of this week and the next one (Accueil page)."""
    monday = current_week(settings.app_timezone, now).monday
    zones = race_report(db, settings.app_timezone, now).zones
    return CurrentPlansOut(
        this_week=_plan_out(coach_repo.accepted_plan(db, monday)),
        next_week=_plan_out(coach_repo.accepted_plan(db, monday + timedelta(days=7))),
        pace_targets={
            key: PaceRangeOut(slow_s_per_km=slow, fast_s_per_km=fast)
            for key, (slow, fast) in pace_targets(zones).items()
        },
    )


@router.patch("/plans/{plan_id}", response_model=PlanOut)
def decide_plan(plan_id: int, payload: PlanDecision, db: Session = Depends(get_db)) -> PlanOut:
    """Accept a proposed plan (it replaces the week's previous one) or reject it."""
    plan = coach_repo.get_plan(db, plan_id)
    if plan is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Plan not found")
    coach_repo.decide_plan(db, plan, payload.accepted)
    db.commit()
    return PlanOut.model_validate(plan_data(plan))
