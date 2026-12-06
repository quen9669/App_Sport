"""Strength templates ("séances types"): edit them and send them to the Garmin watch.

Thin routes: the Garmin rules live in ``services/strength_templates.py``.
"""

from datetime import date, datetime
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.api.plan_workouts import GarminLogin, get_garmin_workout_login
from app.config import Settings, get_settings
from app.db.models import StrengthTemplate
from app.db.session import get_db
from app.dependencies import get_now
from app.integrations.health.provider import HealthProviderError
from app.repositories import strength_templates as repo
from app.services import strength_templates as service
from app.services.garmin_push import PushError
from app.services.garmin_strength_workout import MAX_EXERCISES, TemplateExercise
from app.services.weeks import local_today

router = APIRouter(prefix="/strength/templates", tags=["strength"])


class TemplateIn(BaseModel):
    name: Annotated[str, Field(min_length=1, max_length=80)]
    exercises: Annotated[list[TemplateExercise], Field(min_length=1, max_length=MAX_EXERCISES)]


class TemplateOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    exercises: list[TemplateExercise]
    garmin: dict[str, Any] | None


class SendIn(BaseModel):
    day: date


def _get(db: Session, template_id: int) -> StrengthTemplate:
    template = repo.get_template(db, template_id)
    if template is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Template not found")
    return template


def _require_login(login: GarminLogin | None) -> GarminLogin:
    if login is None:
        raise HTTPException(status.HTTP_409_CONFLICT, "Garmin n’est pas configuré (page Sources).")
    return login


def _conflict(exc: PushError) -> HTTPException:
    return HTTPException(status.HTTP_409_CONFLICT, str(exc))


def _garmin_failed() -> HTTPException:
    return HTTPException(
        status.HTTP_502_BAD_GATEWAY,
        "Garmin Connect n’a pas répondu comme prévu. Réessaie plus tard ; "
        "si ça dure, la bibliothèque Garmin a peut-être changé.",
    )


@router.get("", response_model=list[TemplateOut])
def list_templates(db: Session = Depends(get_db)) -> list[StrengthTemplate]:
    return repo.list_templates(db)


@router.post("", response_model=TemplateOut, status_code=status.HTTP_201_CREATED)
def create_template(body: TemplateIn, db: Session = Depends(get_db)) -> StrengthTemplate:
    template = StrengthTemplate(name=body.name, exercises=[], garmin=None)
    db.add(template)
    service.save(db, template, body.name, body.exercises)
    return template


@router.put("/{template_id}", response_model=TemplateOut)
def update_template(
    template_id: int, body: TemplateIn, db: Session = Depends(get_db)
) -> StrengthTemplate:
    template = _get(db, template_id)
    try:
        service.save(db, template, body.name, body.exercises)
    except PushError as exc:
        raise _conflict(exc) from None
    return template


@router.delete("/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_template(template_id: int, db: Session = Depends(get_db)) -> None:
    template = _get(db, template_id)
    if template.garmin:
        raise _conflict(PushError("Retire d’abord la séance de ta Garmin, puis supprime-la."))
    db.delete(template)
    db.commit()


@router.post("/{template_id}/garmin", response_model=TemplateOut)
def send_to_garmin(
    template_id: int,
    body: SendIn,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
    login: GarminLogin | None = Depends(get_garmin_workout_login),
    now: datetime = Depends(get_now),
) -> StrengthTemplate:
    """Create the workout on Garmin Connect, on ``day``: the watch gets it at its next sync."""
    template = _get(db, template_id)
    try:
        service.push(
            db,
            template,
            body.day,
            _require_login(login),
            local_today(settings.app_timezone, now),
            now,
        )
    except PushError as exc:
        raise _conflict(exc) from None
    except HealthProviderError:
        raise _garmin_failed() from None
    return template


@router.delete("/{template_id}/garmin", response_model=TemplateOut)
def remove_from_garmin(
    template_id: int,
    db: Session = Depends(get_db),
    login: GarminLogin | None = Depends(get_garmin_workout_login),
) -> StrengthTemplate:
    template = _get(db, template_id)
    try:
        service.remove(db, template, _require_login(login))
    except PushError as exc:
        raise _conflict(exc) from None
    except HealthProviderError:
        raise _garmin_failed() from None
    return template
