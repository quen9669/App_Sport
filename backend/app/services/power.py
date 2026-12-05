"""Power of indoor rides: merge the two recordings of one session, then best efforts.

The gym's ICG bike sends the session to Strava (watts, cadence, no heart rate);
the Garmin watch records the same session (heart rate, no watts). Dedupe keeps
the Garmin row and hides the Strava twin (``duplicate_of_id``). Nothing is
copied in the database: the Strava twin's watts are read and laid over the
Garmin timeline when needed, so the merge fixes itself on every sync.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session, object_session

from app.db.models import Activity
from app.services.classification import RIDE_SPORTS
from app.services.stream_codec import StreamSet, decode_streams

# Best-effort durations: 1 s, 5 s, 1, 5, 10, 15, 20, 30 and 60 minutes.
EFFORT_SECONDS = (1, 5, 60, 300, 600, 900, 1200, 1800, 3600)
# Series taken from the power recording when the Garmin one does not have them.
_FROM_POWER = ("watts", "cadence")


@dataclass(frozen=True)
class Effort:
    seconds: int
    watts: float  # best average power over ``seconds``
    average_hr: float | None  # heart rate during that same effort


def _streams(activity: Activity) -> StreamSet:
    if activity.stream is None or not activity.stream.data:
        return {}
    return decode_streams(activity.stream.data)


def _by_second(streams: StreamSet, name: str, offset_s: int) -> dict[int, float]:
    """Values of one series keyed by second on the *Garmin* timeline."""
    times, values = streams.get("time") or [], streams.get(name) or []
    return {
        int(t) + offset_s: v
        for t, v in zip(times, values, strict=False)
        if t is not None and v is not None
    }


def merge_streams(base: StreamSet, power: StreamSet, offset_s: int) -> StreamSet:
    """``base`` plus the watts / cadence of ``power`` laid on its timeline.

    ``offset_s`` = start of the power recording minus start of the base one
    (the two devices never press "start" at the same second). Samples the
    power recording lacks stay ``None``.
    """
    merged = dict(base)
    times = base.get("time") or []
    for name in _FROM_POWER:
        if base.get(name) or not power.get(name):
            continue
        values = _by_second(power, name, offset_s)
        merged[name] = [values.get(int(t)) if t is not None else None for t in times]
    return merged


def power_twins(db: Session, activity: Activity) -> list[Activity]:
    """Hidden Strava copies of this activity (their watts are what we want)."""
    return list(db.scalars(select(Activity).where(Activity.duplicate_of_id == activity.id)))


def merged_streams(activity: Activity) -> StreamSet:
    """The activity's own streams, completed with its twin's watts if it has none."""
    streams = _streams(activity)
    db = object_session(activity)
    if db is None or streams.get("watts"):
        return streams
    for twin in power_twins(db, activity):
        offset = round((twin.start_time - activity.start_time) / timedelta(seconds=1))
        streams = merge_streams(streams, _streams(twin), offset)
        if streams.get("watts"):
            break
    return streams


def best_efforts(
    time_s: list[Any], watts: list[Any], heartrate: list[Any] | None = None
) -> list[Effort]:
    """Best average power for each duration that fits, with the heart rate at that time.

    The series are put on a 1-second grid (a missing watt sample counts as 0,
    which is what coasting is), then a sliding window is moved over prefix sums.
    """
    if not time_s or not watts:
        return []
    size = int(max(t for t in time_s if t is not None)) + 1
    grid: list[float] = [0.0] * size
    heart: list[float | None] = [None] * size
    for i, t in enumerate(time_s):
        if t is None or not 0 <= int(t) < size:
            continue
        w = watts[i] if i < len(watts) else None
        grid[int(t)] = float(w) if w is not None else 0.0
        h = heartrate[i] if heartrate and i < len(heartrate) else None
        heart[int(t)] = float(h) if h is not None else None
    return _windows(grid, heart)


def _windows(grid: list[float], heart: list[float | None]) -> list[Effort]:
    power_sum, hr_sum, hr_count = [0.0], [0.0], [0]
    for w, h in zip(grid, heart, strict=True):
        power_sum.append(power_sum[-1] + w)
        hr_sum.append(hr_sum[-1] + (h or 0.0))
        hr_count.append(hr_count[-1] + (h is not None))
    efforts = []
    for seconds in EFFORT_SECONDS:
        if seconds > len(grid):
            break
        start = max(
            range(len(grid) - seconds + 1), key=lambda i: power_sum[i + seconds] - power_sum[i]
        )
        end = start + seconds
        n = hr_count[end] - hr_count[start]
        efforts.append(
            Effort(
                seconds,
                round((power_sum[end] - power_sum[start]) / seconds, 1),
                round((hr_sum[end] - hr_sum[start]) / n) if n else None,
            )
        )
    return efforts


def activity_efforts(activity: Activity) -> list[Effort]:
    streams = merged_streams(activity)
    return best_efforts(
        streams.get("time") or [], streams.get("watts") or [], streams.get("heartrate")
    )


def power_records(db: Session, since: datetime | None = None) -> dict[int, tuple[Effort, Activity]]:
    """The best effort of each duration over all visible rides with power, and its ride."""
    query = select(Activity).where(Activity.sport_type.in_(RIDE_SPORTS), Activity.hidden.is_(False))
    if since is not None:
        query = query.where(Activity.start_time >= since)
    records: dict[int, tuple[Effort, Activity]] = {}
    for activity in db.scalars(query):
        if activity.duplicate_status == "confirmed":
            continue
        for effort in activity_efforts(activity):
            best = records.get(effort.seconds)
            if best is None or effort.watts > best[0].watts:
                records[effort.seconds] = (effort, activity)
    return records
