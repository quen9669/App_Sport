"""Read the sets a Garmin watch recorded during a strength activity.

Garmin Connect's ``/activity/<id>/exerciseSets`` answers with one entry per
set (and per rest). The watch is often wrong about WHICH exercise it was, but
the repetitions and the weight are usually right: the app keeps those and lets
the owner name the exercise. Field names follow the Garmin web app (``setType``,
``repetitionCount``, ``weight`` in GRAMS); they are unverified on real data,
so everything is read defensively.
"""

from typing import Any, Protocol

from pydantic import BaseModel


class GarminStrengthApi(Protocol):
    """The one library method used here (the real client has it; tests pass a fake)."""

    def get_activity_exercise_sets(self, activity_id: str) -> Any: ...


MAX_WEIGHT_KG = 500  # same bound as the typed sets (api/strength.py)


class GarminSet(BaseModel):
    reps: int
    weight_kg: float | None  # None = body weight / no weight recorded
    guess: str | None  # what the watch thought the exercise was, e.g. "LEG_PRESS"


def _guess(entry: dict[str, Any]) -> str | None:
    exercises = entry.get("exercises")
    if isinstance(exercises, list) and exercises and isinstance(exercises[0], dict):
        name = exercises[0].get("category") or exercises[0].get("name")
        return name if isinstance(name, str) else None
    return None


def parse_exercise_sets(payload: Any) -> list[GarminSet]:
    """The working sets (rests and empty sets are dropped), in the order done."""
    entries = payload.get("exerciseSets") if isinstance(payload, dict) else None
    result: list[GarminSet] = []
    for entry in entries if isinstance(entries, list) else []:
        if not isinstance(entry, dict) or entry.get("setType") == "REST":
            continue
        reps = entry.get("repetitionCount")
        if not isinstance(reps, int | float) or not 1 <= reps <= 100:
            continue
        grams = entry.get("weight")
        kilos = round(grams / 1000, 1) if isinstance(grams, int | float) and grams > 0 else None
        if kilos is not None and kilos > MAX_WEIGHT_KG:
            kilos = None  # an absurd value is worse than none: the owner types it
        result.append(GarminSet(reps=int(reps), weight_kg=kilos, guess=_guess(entry)))
    return result
