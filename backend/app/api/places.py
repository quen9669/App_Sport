"""Places for activities without GPS (gyms): list, add, edit, delete.

Coordinates are checked like any input: a latitude outside -90..90 or a
longitude outside -180..180 is refused (422).
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db.models import Place
from app.db.session import get_db
from app.services import places as places_service
from app.services.places import PlaceRole

router = APIRouter(prefix="/places", tags=["places"])

Name = Annotated[str, Field(min_length=1, max_length=120)]
Latitude = Annotated[float, Field(ge=-90, le=90)]
Longitude = Annotated[float, Field(ge=-180, le=180)]
City = Annotated[str, Field(max_length=120)]


class PlaceIn(BaseModel):
    name: Name
    latitude: Latitude
    longitude: Longitude
    city: City | None = None  # town shown in the activity lists
    role: PlaceRole | None = None


class PlaceUpdate(BaseModel):
    # Every field is optional: only what is sent changes. "role": null removes the role.
    name: Name | None = None
    latitude: Latitude | None = None
    longitude: Longitude | None = None
    city: City | None = None  # "" removes it
    role: PlaceRole | None = None


class PlaceOut(BaseModel):
    id: int
    name: str
    latitude: float
    longitude: float
    city: str | None
    role: PlaceRole | None
    chosen_count: int  # activities placed here by hand


def _out(db: Session, place: Place) -> PlaceOut:
    return PlaceOut(
        id=place.id,
        name=place.name,
        latitude=place.latitude,
        longitude=place.longitude,
        city=place.city,
        role=PlaceRole(place.role) if place.role else None,
        chosen_count=places_service.chosen_count(db, place),
    )


def _get(db: Session, place_id: int) -> Place:
    place = places_service.get_place(db, place_id)
    if place is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Place not found")
    return place


@router.get("", response_model=list[PlaceOut])
def list_places(db: Session = Depends(get_db)) -> list[PlaceOut]:
    return [_out(db, place) for place in places_service.list_places(db)]


@router.post("", response_model=PlaceOut, status_code=status.HTTP_201_CREATED)
def create_place(payload: PlaceIn, db: Session = Depends(get_db)) -> PlaceOut:
    place = places_service.create_place(
        db,
        name=payload.name,
        latitude=payload.latitude,
        longitude=payload.longitude,
        city=payload.city,
        role=payload.role,
    )
    return _out(db, place)


@router.patch("/{place_id}", response_model=PlaceOut)
def update_place(place_id: int, payload: PlaceUpdate, db: Session = Depends(get_db)) -> PlaceOut:
    place = places_service.update_place(
        db, _get(db, place_id), payload.model_dump(exclude_unset=True)
    )
    return _out(db, place)


@router.delete("/{place_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_place(place_id: int, db: Session = Depends(get_db)) -> None:
    places_service.delete_place(db, _get(db, place_id))
