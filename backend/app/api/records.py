"""Records routes ("Mes records"): the overview of every sport, and the detail of one."""

from datetime import date

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.records import Entry, Kind, Metric, Sport, sport_records

router = APIRouter(prefix="/records", tags=["records"])


class EntryOut(BaseModel):
    day: date
    value: float
    activity_id: int | None  # the outing, when it is an activity (not a typed strength session)
    rank: int | None  # 1 gold, 2 silver, 3 bronze, None otherwise


class MetricOut(BaseModel):
    key: str
    label: str
    kind: Kind  # how to write the value; units live in the frontend
    higher_is_better: bool
    group: str | None  # strength: the exercise
    headline: bool  # shown on the overview card
    best: EntryOut | None
    # All outings in date order. Empty on the overview (only `best` is needed there).
    entries: list[EntryOut]


class SportRecordsOut(BaseModel):
    sport: Sport
    metrics: list[MetricOut]


def _entry(entry: Entry) -> EntryOut:
    return EntryOut(
        day=entry.day, value=entry.value, activity_id=entry.activity_id, rank=entry.rank
    )


def _metric(metric: Metric, with_entries: bool) -> MetricOut:
    best = metric.best
    return MetricOut(
        key=metric.key,
        label=metric.label,
        kind=metric.kind,
        higher_is_better=metric.higher_is_better,
        group=metric.group,
        headline=metric.headline,
        best=_entry(best) if best else None,
        entries=[_entry(e) for e in metric.entries] if with_entries else [],
    )


@router.get("", response_model=list[SportRecordsOut])
def read_overview(db: Session = Depends(get_db)) -> list[SportRecordsOut]:
    """The card of each sport: its headline records and their dates, without the history."""
    return [
        SportRecordsOut(
            sport=sport,
            metrics=[_metric(m, False) for m in sport_records(db, sport) if m.headline],
        )
        for sport in Sport
    ]


@router.get("/{sport}", response_model=SportRecordsOut)
def read_sport(sport: Sport, db: Session = Depends(get_db)) -> SportRecordsOut:
    """Every record of one sport with each outing (for the curves) and the medals."""
    return SportRecordsOut(
        sport=sport, metrics=[_metric(m, True) for m in sport_records(db, sport)]
    )
