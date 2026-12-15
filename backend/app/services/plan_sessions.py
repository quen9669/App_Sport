"""Sessions of the accepted plans: tick them off, move them to another day, delete them.

A plan is one ISO week stored as a JSON list of sessions (``CoachPlan.days``), so moving
a session to another week means taking it out of one plan and putting it in the other.
A session already on the Garmin watch is taken off first (the watch holds a copy at the
OLD date), and put back on the watch at the new date when it was there.
"""

from collections.abc import Callable
from datetime import date, datetime, timedelta
from typing import Any

from sqlalchemy.orm import Session

from app.db.models import CoachPlan
from app.integrations.health.garmin_workouts import GarminWorkoutApi
from app.repositories import coach as coach_repo
from app.services import garmin_push
from app.services.garmin_push import PushError

Login = Callable[[], GarminWorkoutApi]


def _session(plan: CoachPlan, index: int) -> dict[str, Any]:
    if plan.status != "accepted":
        raise PushError("Accepte d’abord ce plan sur l’écran du coach.")
    if not 0 <= index < len(plan.days):
        raise PushError("Cette séance n’existe pas.")
    return plan.days[index]


def _take_off_watch(db: Session, plan: CoachPlan, index: int, login: Login | None) -> bool:
    """Remove the session from Garmin Connect if it is there. True when it was."""
    if not plan.days[index].get("garmin"):
        return False
    if login is None:
        raise PushError("Garmin n’est pas configuré (page Sources).")
    garmin_push.remove(db, plan, index, login)
    return True


def set_done(db: Session, plan: CoachPlan, index: int, done: bool) -> None:
    session = _session(plan, index)
    # A new list (not an edit in place) so SQLAlchemy sees that the JSON changed.
    plan.days = [*plan.days[:index], {**session, "done": done}, *plan.days[index + 1 :]]
    db.commit()


def delete(db: Session, plan: CoachPlan, index: int, login: Login | None) -> None:
    _session(plan, index)
    _take_off_watch(db, plan, index, login)
    plan.days = [*plan.days[:index], *plan.days[index + 1 :]]
    db.commit()


def move(
    db: Session,
    plan: CoachPlan,
    index: int,
    day: date,
    login: Login | None,
    targets: dict[str, tuple[float, float]],
    today: date,
    now: datetime,
) -> CoachPlan:
    """Put the session on ``day`` (any week); returns the plan that now holds it."""
    _session(plan, index)
    was_on_watch = _take_off_watch(db, plan, index, login)
    moved = {**{k: v for k, v in plan.days[index].items() if k != "garmin"}, "day": day.isoformat()}
    plan.days = [*plan.days[:index], *plan.days[index + 1 :]]
    monday = day - timedelta(days=day.weekday())
    target = (
        plan
        if plan.week_start == monday
        else coach_repo.accepted_plan(db, monday)
        or coach_repo.create_accepted_plan(db, plan.coach, monday, "Séances déplacées")
    )
    target.days = sorted([*target.days, moved], key=lambda item: item["day"])
    db.commit()
    if was_on_watch and login is not None:
        new_index = target.days.index(moved)
        garmin_push.push(db, target, new_index, login, targets, today, now)
    return target
