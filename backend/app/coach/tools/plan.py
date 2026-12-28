"""The weekly plan: the coach proposes a structured week, FRANKS accepts it or not.

The model has to fill a strict schema (checked by Pydantic): a day, a type of
session, a duration, an intensity and a reason for each session. A run also
gets its steps (``RunWorkout``: warm-up, blocks, cool-down) with pace ZONES,
which the app turns into paces and FRANKS can send to his Garmin watch. A plan is
only stored as "proposed"; the coach screen shows it as a card with
"Accepter" / "Modifier", and an accepted plan appears on the Accueil page.
It never changes the goals.
"""

from datetime import date, timedelta
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.coach.tools.base import Tool, ToolContext
from app.repositories import coach as coach_repo
from app.services.garmin_strength_workout import TemplateExercise
from app.services.workouts import RunWorkout

# How far ahead a plan can start. 10 weeks: the ski programme (to 17 Feb 2027) is stored week
# by week, and the coach must be able to rewrite any of them (injury, better shoulder...).
MAX_WEEKS_AHEAD = 10

SessionKind = Literal[
    "run", "ride", "strength", "class", "walk", "mobility", "rest", "ski", "other"
]


class PlanSession(BaseModel):
    model_config = ConfigDict(extra="forbid")
    day: date = Field(description="Date of the session (YYYY-MM-DD), inside the planned week.")
    kind: SessionKind = Field(
        description="run, ride, strength (gym), class (Body Pump, cross training), walk, "
        "mobility (stretching, yoga), rest, ski (days on snow), other."
    )
    title: str = Field(min_length=2, max_length=80, description="Short title in French.")
    duration_min: int = Field(ge=0, le=300, description="Planned duration; 0 for rest.")
    intensity: str = Field(
        default="",
        max_length=80,
        description="Pace or intensity in French, e.g. « 6:00-6:20 /km (endurance) » or « RPE 7 ».",
    )
    details: str = Field(
        default="", max_length=600, description="Content in French (intervals, exercises...)."
    )
    why: str = Field(min_length=3, max_length=200, description="Why this session, in French.")
    workout: RunWorkout | None = Field(
        default=None,
        description="Runs only, and required for them: the steps (warm-up, blocks of "
        "repeats with recovery, cool-down) with pace ZONES, not numbers.",
    )

    exercises: list[TemplateExercise] = Field(
        default_factory=list,
        max_length=30,
        description="Strength and mobility only: catalogue exercises (see get_exercise_catalogue) "
        "with sets and reps (or seconds). They go to the Garmin watch as they are.",
    )
    travel: str = Field(
        default="", max_length=300, description="Optional French variant without equipment."
    )

    @model_validator(mode="after")
    def _workout_for_runs_only(self) -> "PlanSession":
        if self.workout is not None and self.kind != "run":
            raise ValueError("workout is only for kind 'run'")
        if self.exercises and self.kind not in ("strength", "mobility"):
            raise ValueError("exercises are only for kind 'strength' or 'mobility'")
        return self


class PlanInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    week_start: date = Field(description="Monday of the planned ISO week (YYYY-MM-DD).")
    summary: str = Field(
        min_length=3, max_length=400, description="The week's idea in one or two French sentences."
    )
    sessions: list[PlanSession] = Field(min_length=1, max_length=14)

    @model_validator(mode="after")
    def _inside_the_week(self) -> "PlanInput":
        if self.week_start.weekday() != 0:
            raise ValueError("week_start must be a Monday")
        sunday = self.week_start + timedelta(days=6)
        for session in self.sessions:
            if not self.week_start <= session.day <= sunday:
                raise ValueError(f"{session.day} is not in the week of {self.week_start}")
        return self


def propose_weekly_plan(ctx: ToolContext, args: PlanInput) -> dict[str, Any]:
    this_monday = ctx.today - timedelta(days=ctx.today.weekday())
    latest = this_monday + timedelta(weeks=MAX_WEEKS_AHEAD)
    if not this_monday <= args.week_start <= latest:
        return {
            "error": f"week_start must be between {this_monday} (this week) and {latest}",
        }
    sessions = sorted(args.sessions, key=lambda s: s.day)
    plan = coach_repo.propose_plan(
        ctx.db,
        ctx.coach,
        ctx.conversation_id,
        args.week_start,
        args.summary.strip(),
        [s.model_dump(mode="json") for s in sessions],
    )
    return {
        "status": "proposed",
        "plan_id": plan.id,
        # So the model can see which weeks are done and carry on with the missing ones.
        "weeks_proposed_so_far": [
            d.isoformat() for d in coach_repo.proposed_weeks(ctx.db, ctx.conversation_id)
        ],
        "note": "The plan is shown to FRANKS as a card with Accept / Modify: do not repeat "
        "every session in your text, just explain the main idea.",
    }


class ReadPlans(BaseModel):
    model_config = ConfigDict(extra="forbid")
    weeks: int = Field(default=3, ge=1, le=MAX_WEEKS_AHEAD + 1, description="Weeks from this one.")


def _exercise_text(exercise: dict[str, Any]) -> str:
    """ "Squat 3x8 @60kg" instead of the full dict: the same facts in a quarter of the tokens."""
    amount = f"{exercise.get('reps')}" if exercise.get("reps") else f"{exercise.get('duration_s')}s"
    load = f" @{exercise['weight_kg']:g}kg" if exercise.get("weight_kg") else ""
    return f"{exercise.get('name')} {exercise.get('sets', 3)}x{amount}{load}"


def _session_out(session: dict[str, Any]) -> dict[str, Any]:
    """A session as the model needs it to rewrite a week (details cut, exercises one line each)."""
    out = {
        key: session[key]
        for key in ("day", "kind", "title", "duration_min", "intensity", "done")
        if session.get(key)
    }
    if session.get("details"):
        out["details"] = str(session["details"])[:160]
    if session.get("exercises"):
        out["exercises"] = [_exercise_text(e) for e in session["exercises"]]
    return out


def get_accepted_plan(ctx: ToolContext, args: ReadPlans) -> dict[str, Any]:
    """The accepted sessions of the next weeks (with exercises), to adapt them."""
    monday = ctx.today - timedelta(days=ctx.today.weekday())
    plans = coach_repo.accepted_plans_between(
        ctx.db, monday, monday + timedelta(weeks=args.weeks - 1)
    )
    return {
        "weeks": [
            {
                "week_start": plan.week_start.isoformat(),
                "summary": plan.summary,
                "sessions": [_session_out(session) for session in plan.days],
            }
            for plan in plans
        ]
    }


TOOLS = [
    Tool(
        "get_accepted_plan",
        "The sessions of FRANKS's accepted plan for the next weeks (the ski programme until "
        "mid-February 2027 included), with their exercises. Read it before changing a week: "
        "to adapt it (an injury, a better shoulder), propose the whole week again with "
        "propose_weekly_plan, keeping what still fits.",
        "relis ton plan en cours",
        ReadPlans,
        get_accepted_plan,
    ),
    Tool(
        "propose_weekly_plan",
        "Propose a structured plan for one ISO week (this week or the next two), when FRANKS "
        "asks for a plan or a week's schedule. Base it on his goals, recent load, recovery and "
        "pace zones (read them first). He will accept or modify it on screen.",
        "prépare un plan de semaine",
        PlanInput,
        propose_weekly_plan,
    ),
]
