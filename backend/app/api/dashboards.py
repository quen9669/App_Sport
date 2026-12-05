"""Read-only routes for the Santé screen: daily health series and training load."""

from datetime import date, timedelta

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.db.session import get_db
from app.db.types import utc_now
from app.services.activity_calendar import activity_calendar
from app.services.activity_map import SportGroup
from app.services.goals import GoalKind, GoalPeriod, goals_for_week
from app.services.health_dashboard import (
    health_days,
    sleep_regularity,
    weekly_intensity,
    weekly_steps,
)
from app.services.training_load import training_load
from app.services.weeks import Week, current_week, local_today

router = APIRouter(tags=["dashboards"])


class HealthDayOut(BaseModel):
    day: date
    sleep_s: int | None
    sleep_score: int | None
    bedtime_min: int | None  # minutes from midnight, negative the evening before
    wake_min: int | None
    resting_hr: int | None
    hrv_ms: float | None
    weight_kg: float | None  # last known weight, carried forward
    weight_measured_on: date | None  # when that weight was measured
    steps: int | None
    floors_ascended: int | None
    floors_descended: int | None


class RegularityOut(BaseModel):
    nights: int
    bedtime_sd_min: int | None  # standard deviation; None with fewer than 3 nights
    wake_sd_min: int | None


class HealthMetricsOut(BaseModel):
    days: list[HealthDayOut]  # oldest first, one per day (values may be None)
    regularity: RegularityOut


class WeekLoadOut(BaseModel):
    week: str
    monday: date
    load: float
    sessions: int
    with_heart_rate: int  # sessions whose load comes from heart rate (TRIMP)


class HeartRateParamsOut(BaseModel):
    max_hr: int | None
    resting_hr: int | None
    max_source: str | None  # "profile", "observed" (highest recorded) or "age" (220 - age)
    resting_source: str | None  # "profile" or "garmin"


class TrainingLoadOut(BaseModel):
    weeks: list[WeekLoadOut]  # oldest first, current week last
    acute: float  # load of the last 7 days
    chronic: float  # weekly average of the 4 weeks before
    acwr: float | None  # acute / chronic, None without history
    heart_rate: HeartRateParamsOut
    target: float | None  # weekly target of the current training load goal, if any


class WeekIntensityOut(BaseModel):
    week: str
    monday: date
    moderate: int  # minutes
    vigorous: int  # minutes
    total: int  # moderate + 2 x vigorous, like Garmin
    days: int  # days with data in the week


class IntensityMinutesOut(BaseModel):
    weeks: list[WeekIntensityOut]  # oldest first, current week last
    target: float | None  # weekly target of the intensity minutes goal, if any


def _goal_target(
    db: Session, week: Week, kind: GoalKind, period: GoalPeriod = GoalPeriod.WEEK
) -> float | None:
    """Target of the goal of this kind counted this week (the most recent one).

    ``period`` is what the chart shows (a week total or a day): a goal set the
    other way round is converted (x7 or /7) so the dashed line fits the bars.
    """
    goals = [g for g in goals_for_week(db, week) if g.kind == kind]
    if not goals:
        return None
    goal = goals[-1]
    if goal.period == period:
        return goal.target
    return goal.target * 7 if period == GoalPeriod.WEEK else round(goal.target / 7)


@router.get("/health-metrics", response_model=HealthMetricsOut)
def read_health_metrics(
    days: int = Query(default=30, ge=7, le=365),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> HealthMetricsOut:
    """The last ``days`` days (today included) of sleep, resting HR, HRV and weight."""
    today = local_today(settings.app_timezone)
    series = health_days(db, today - timedelta(days=days - 1), today, settings.app_timezone)
    regularity = sleep_regularity(series)
    return HealthMetricsOut(
        days=[HealthDayOut(**vars(point)) for point in series],
        regularity=RegularityOut(**vars(regularity)),
    )


@router.get("/training-load", response_model=TrainingLoadOut)
def read_training_load(
    weeks: int = Query(default=12, ge=4, le=52),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> TrainingLoadOut:
    now = utc_now()
    last = current_week(settings.app_timezone, now)
    summary = training_load(db, last, weeks, settings.app_timezone, now)
    params = summary.params
    return TrainingLoadOut(
        weeks=[
            WeekLoadOut(
                week=item.week.label,
                monday=item.week.monday,
                load=item.load,
                sessions=item.sessions,
                with_heart_rate=item.with_heart_rate,
            )
            for item in summary.weeks
        ],
        acute=summary.acute,
        chronic=summary.chronic,
        acwr=summary.acwr,
        heart_rate=HeartRateParamsOut(
            max_hr=params.max_hr,
            resting_hr=params.resting_hr,
            max_source=params.max_source,
            resting_source=params.resting_source,
        ),
        target=_goal_target(db, last, GoalKind.TRAINING_LOAD),
    )


@router.get("/intensity-minutes", response_model=IntensityMinutesOut)
def read_intensity_minutes(
    weeks: int = Query(default=12, ge=4, le=52),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> IntensityMinutesOut:
    """Garmin intensity minutes per week, and the weekly goal if there is one."""
    last = current_week(settings.app_timezone, utc_now())
    period = [last]
    while len(period) < weeks:
        period.insert(0, period[0].previous())
    return IntensityMinutesOut(
        weeks=[
            WeekIntensityOut(
                week=item.week.label,
                monday=item.week.monday,
                moderate=item.moderate,
                vigorous=item.vigorous,
                total=item.total,
                days=item.days,
            )
            for item in weekly_intensity(db, period)
        ],
        target=_goal_target(db, last, GoalKind.INTENSITY_MINUTES),
    )


class WeekStepsOut(BaseModel):
    week: str
    monday: date
    steps_per_day: int | None  # average of the days with data, None without data
    steps: int  # total of the week
    step_days: int
    floors_ascended: int
    floors_descended: int
    floor_days: int


class StepsAndFloorsOut(BaseModel):
    weeks: list[WeekStepsOut]  # oldest first, current week last
    steps_target: float | None  # steps per day of the steps goal, if any
    floors_target: float | None  # floors per week of the floors goal, if any


@router.get("/steps-floors", response_model=StepsAndFloorsOut)
def read_steps_and_floors(
    weeks: int = Query(default=12, ge=4, le=52),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> StepsAndFloorsOut:
    """Garmin steps and floors per week, and the goals if there are some.

    The daily values are in /api/health-metrics (one row per day).
    """
    last = current_week(settings.app_timezone, utc_now())
    period = [last]
    while len(period) < weeks:
        period.insert(0, period[0].previous())
    return StepsAndFloorsOut(
        weeks=[
            WeekStepsOut(
                week=item.week.label,
                monday=item.week.monday,
                steps_per_day=item.steps_per_day,
                steps=item.steps,
                step_days=item.step_days,
                floors_ascended=item.floors_ascended,
                floors_descended=item.floors_descended,
                floor_days=item.floor_days,
            )
            for item in weekly_steps(db, period)
        ],
        steps_target=_goal_target(db, last, GoalKind.STEPS, GoalPeriod.DAY),
        floors_target=_goal_target(db, last, GoalKind.FLOORS),
    )


class CalendarActivityOut(BaseModel):
    id: int
    day: date  # local day
    sport: SportGroup
    name: str
    duration_s: int


class ActivityCalendarOut(BaseModel):
    streak_weeks: int  # consecutive weeks with at least one activity
    today: date
    monday: date  # Monday of the current week
    activities: list[CalendarActivityOut]


@router.get("/activity-calendar", response_model=ActivityCalendarOut)
def get_activity_calendar(
    db: Session = Depends(get_db), settings: Settings = Depends(get_settings)
) -> ActivityCalendarOut:
    """Weeks-in-a-row streak and the activities of the last 30 days (and this week)."""
    calendar = activity_calendar(db, settings.app_timezone)
    return ActivityCalendarOut(
        streak_weeks=calendar.streak_weeks,
        today=calendar.today,
        monday=calendar.monday,
        activities=[
            CalendarActivityOut(
                id=e.activity.id,
                day=e.day,
                sport=e.sport,
                name=e.activity.name,
                duration_s=e.activity.moving_time_s or e.activity.elapsed_time_s,
            )
            for e in calendar.entries
        ],
    )
