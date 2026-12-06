"""Send a strength template to the Garmin watch, or take it back.

Same rules as the runs of the weekly plan (``garmin_push.py``): nothing is sent
without FRANKS's click, the Garmin ids are kept so "Retirer" deletes exactly what
the app created, and a template on the watch cannot be edited (remove it first).
"""

from collections.abc import Callable
from datetime import date, datetime

from sqlalchemy.orm import Session

from app.db.models import StrengthTemplate
from app.integrations.health import garmin_workouts
from app.integrations.health.garmin_workouts import GarminWorkoutApi
from app.services.garmin_push import PushError
from app.services.garmin_strength_workout import TemplateExercise, garmin_payload


def exercises_of(template: StrengthTemplate) -> list[TemplateExercise]:
    return [TemplateExercise.model_validate(item) for item in template.exercises]


def save(
    db: Session, template: StrengthTemplate, name: str, exercises: list[TemplateExercise]
) -> None:
    """Replace the name and exercises (a template on the watch must be removed first)."""
    if template.garmin:
        raise PushError("Retire d’abord la séance de ta Garmin, puis modifie-la.")
    template.name = name
    # model_dump gives plain JSON-ready dicts; a new list so SQLAlchemy sees the change.
    template.exercises = [item.model_dump() for item in exercises]
    db.commit()


def push(
    db: Session,
    template: StrengthTemplate,
    day: date,
    login: Callable[[], GarminWorkoutApi],
    today: date,
    now: datetime,
) -> None:
    """Create the workout on Garmin Connect and put it on ``day``."""
    if template.garmin:
        raise PushError("Cette séance est déjà sur ta Garmin.")
    if day < today:
        raise PushError("Ce jour est passé : choisis aujourd’hui ou plus tard.")
    payload = garmin_payload(template.name, exercises_of(template))
    workout_id, scheduled_id = garmin_workouts.create_and_schedule(
        login(), payload, day.isoformat()
    )
    template.garmin = {
        "workout_id": workout_id,
        "scheduled_id": scheduled_id,
        "day": day.isoformat(),
        "sent_at": now.isoformat(),
    }
    db.commit()


def remove(db: Session, template: StrengthTemplate, login: Callable[[], GarminWorkoutApi]) -> None:
    """Delete from Garmin Connect the workout this app created for the template."""
    garmin = template.garmin
    if not garmin:
        raise PushError("Cette séance n’est pas sur ta Garmin.")
    garmin_workouts.remove(login(), int(garmin["workout_id"]), garmin.get("scheduled_id"))
    template.garmin = None
    db.commit()
