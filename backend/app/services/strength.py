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
