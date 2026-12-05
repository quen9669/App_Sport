"""Rules about typed strength sessions that the goals need.

The same gym session can exist twice: as a strength activity recorded by the
watch (Garmin, or Strava) and as a session typed in the app (the sets). It must
count only once. A typed session is therefore counted on its own only when:
- it is not linked to an activity (a link to an activity hidden by hand does
  not count: that activity is ignored everywhere), and
- no visible strength activity started within MATCH_WINDOW of it (the watch recording
  may be synced after the session was typed, so the link can't always exist yet).
"""

from collections.abc import Callable
from datetime import datetime, timedelta
from typing import Any

from sqlalchemy.orm import Session

from app.db.models import Activity, StrengthSession
from app.integrations.health.garmin_connect import call_garmin
from app.integrations.health.garmin_strength import (
    GarminSet,
    GarminStrengthApi,
    parse_exercise_sets,
)
from app.repositories import activities as activities_repo
from app.repositories import strength as strength_repo
from app.services.classification import Category, effective_category
from app.services.exercises import muscles_of

MATCH_WINDOW = timedelta(hours=3)


def matching_activity(session: StrengthSession, activities: list[Activity]) -> Activity | None:
    """The strength activity that is most likely the same session, if any."""
    candidates = [
        activity
        for activity in activities
        if not activity.hidden
        and effective_category(activity) == Category.STRENGTH
        and abs(activity.start_time - session.performed_at) <= MATCH_WINDOW
    ]
    return min(
        candidates,
        key=lambda activity: abs(activity.start_time - session.performed_at),
        default=None,
    )


def counts_on_its_own(session: StrengthSession, activities: list[Activity]) -> bool:
    """True if the session adds to the goals by itself (see the module docstring)."""
    hidden_ids = {activity.id for activity in activities if activity.hidden}
    linked = session.activity_id is not None and session.activity_id not in hidden_ids
    return not linked and matching_activity(session, activities) is None


def unlogged_activities(db: Session, now: datetime, days: int = 60) -> list[Activity]:
    """Recent watch strength sessions with no typed exercises yet, newest first.

    These are the sessions the owner can still fill in ("what did I do on Friday?").
    A session counts as filled in when one is linked to the activity or typed
    within MATCH_WINDOW of it (same rule as `counts_on_its_own`).
    """
    start = now - timedelta(days=days)
    activities = activities_repo.activities_between(db, start, now + timedelta(days=1))
    sessions = strength_repo.sessions_between(db, start - MATCH_WINDOW, now + MATCH_WINDOW)
    typed = [
        a
        for a in activities
        if not a.hidden
        and effective_category(a) == Category.STRENGTH
        and not any(
            s.activity_id == a.id or abs(a.start_time - s.performed_at) <= MATCH_WINDOW
            for s in sessions
        )
    ]
    return list(reversed(typed))


def garmin_sets(
    db: Session, activity: Activity, login: Callable[[], GarminStrengthApi]
) -> list[GarminSet]:
    """Ask Garmin for the sets of one watch strength activity (empty if it has none).

    Raises HealthProviderError when Garmin does not answer. The raw answer is kept
    (like every other API answer) in case the parser needs to be fixed later.
    """
    payload = call_garmin(login().get_activity_exercise_sets, activity.external_id)
    if payload is None:
        return []
    activities_repo.upsert_raw_payload(
        db, activity.source, "exercise_sets", activity.external_id, payload
    )
    db.commit()
    return parse_exercise_sets(payload)


def session_detail(db: Session, session: StrengthSession) -> dict[str, Any]:
    """Totals of a session and the muscles it worked.

    A muscle is "main" if any exercise works it as a main muscle, and "helping"
    only if it is never a main one. Exercises typed freely have no muscles.
    """
    per_exercise: dict[str, int] = {}
    for item in session.sets:
        per_exercise[item.exercise] = per_exercise.get(item.exercise, 0) + 1
    counts = [(name, count, *muscles_of(name)) for name, count in per_exercise.items()]
    main = {m for _, _, primary, _ in counts for m in primary}
    helping = {m for _, _, _, secondary in counts for m in secondary} - main
    exercises = [
        {"exercise": name, "sets": count, "primary": list(primary), "secondary": list(secondary)}
        for name, count, primary, secondary in counts
    ]
    activity = db.get(Activity, session.activity_id) if session.activity_id else None
    return {
        "average_heartrate": activity.average_heartrate if activity else None,
        "volume_kg": round(sum(s.reps * (s.weight_kg or 0) for s in session.sets)),
        "primary_muscles": sorted(main),
        "secondary_muscles": sorted(helping),
        "exercises": exercises,
    }


def estimated_one_rep_max(weight_kg: float, reps: int) -> float:
    """Epley formula: the weight you could lift once, guessed from a set of ``reps``."""
    return weight_kg * (1 + reps / 30)


def progress_by_exercise(db: Session) -> list[dict[str, Any]]:
    """For each exercise, one point per session: heaviest set, estimated 1RM and volume.

    Sets without a weight (body weight) only count in the volume (reps). Exercises
    come most recently done first, so the screen opens on what was done lately.
    """
    per_exercise: dict[str, dict[str, dict[str, Any]]] = {}
    for performed_at, item in strength_repo.all_sets(db):
        day = performed_at.date().isoformat()
        point = per_exercise.setdefault(item.exercise, {}).setdefault(
            day, {"date": day, "max_weight_kg": None, "e1rm_kg": None, "volume_kg": 0.0, "reps": 0}
        )
        point["reps"] += item.reps
        if item.weight_kg:
            point["volume_kg"] += item.reps * item.weight_kg
            e1rm = round(estimated_one_rep_max(item.weight_kg, item.reps), 1)
            point["max_weight_kg"] = max(point["max_weight_kg"] or 0, item.weight_kg)
            point["e1rm_kg"] = max(point["e1rm_kg"] or 0, e1rm)
    result = [
        {
            "exercise": name,
            "points": [{**p, "volume_kg": round(p["volume_kg"])} for p in days.values()],
        }
        for name, days in per_exercise.items()
    ]
    return sorted(result, key=lambda row: row["points"][-1]["date"], reverse=True)
