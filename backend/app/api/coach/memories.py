"""What the coach remembers: proposed by the coach, accepted or typed by the owner."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.coach.deps import CoachName
from app.db.models import CoachMemory
from app.db.session import get_db
from app.repositories import coach as coach_repo

router = APIRouter()

MAX_MEMORY_CHARS = 300


class MemoryOut(BaseModel):
    id: int
    text: str
    status: str  # "proposed" (by the coach) or "accepted"


class MemoryIn(BaseModel):
    text: Annotated[str, Field(min_length=1, max_length=MAX_MEMORY_CHARS)]


class MemoryUpdate(BaseModel):
    text: Annotated[str, Field(min_length=1, max_length=MAX_MEMORY_CHARS)] | None = None
    accepted: bool | None = None


def _memory_out(memory: CoachMemory) -> MemoryOut:
    return MemoryOut(id=memory.id, text=memory.text, status=memory.status)


def _memory(db: Session, memory_id: int) -> CoachMemory:
    memory = coach_repo.get_memory(db, memory_id)
    if memory is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Memory not found")
    return memory


@router.get("/{coach}/memories", response_model=list[MemoryOut])
def list_memories(coach: CoachName, db: Session = Depends(get_db)) -> list[MemoryOut]:
    return [_memory_out(m) for m in coach_repo.list_memories(db, coach)]


@router.post("/{coach}/memories", response_model=MemoryOut, status_code=status.HTTP_201_CREATED)
def add_memory(coach: CoachName, payload: MemoryIn, db: Session = Depends(get_db)) -> MemoryOut:
    memory = coach_repo.add_memory(db, coach, payload.text.strip())
    db.commit()
    return _memory_out(memory)


@router.patch("/memories/{memory_id}", response_model=MemoryOut)
def update_memory(
    memory_id: int, payload: MemoryUpdate, db: Session = Depends(get_db)
) -> MemoryOut:
    """Accept a proposal, or correct the text."""
    memory = _memory(db, memory_id)
    if payload.text is not None:
        memory.text = payload.text.strip()
    if payload.accepted:
        memory.status = "accepted"
    db.commit()
    return _memory_out(memory)


@router.delete("/memories/{memory_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_memory(memory_id: int, db: Session = Depends(get_db)) -> None:
    coach_repo.delete_memory(db, _memory(db, memory_id))
    db.commit()
