"""Strength templates ("séances types") as Garmin Connect workouts.

A template is a list of catalogue exercises, each with sets, reps (or a time for a
plank), a starting load and a rest chosen by FRANKS. On the watch each exercise
shows its real Garmin movement name ("Barbell Deadlift"), the target load (editable
on the watch) and the set count; a rep step ends when HE presses the lap button, so
nothing starts or stops by itself. The rest is only a countdown hint.

Garmin identifies a movement by a (category, exerciseName) pair. The French
catalogue (``services/exercises.py``) is mapped here to the display names of the
``garminconnect`` exercise list; ``tests/test_strength_templates.py`` checks that
every catalogue entry is mapped and that every target exists in that list.
"""

from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict, Field, model_validator

# French catalogue name -> Garmin display name (garminconnect.exercises.BY_NAME).
GARMIN_NAMES: dict[str, str] = {
    "Squat guidé (Smith)": "Barbell Back Squat",
    "Fentes à la barre": "Barbell Lunge",
    "Abducteurs machine": "Standing Hip Abduction",
    "Adducteurs machine": "Standing Adduction",
    "Soulevé de terre sumo": "Sumo Deadlift",
    "Good morning": "Good Morning",
    "Extension lombaire inversée": "Bent-knee Reverse Hyperextension",
    "Rowing barre en T": "T-Bar Row",
    "Développé couché guidé (Smith)": "Smith Machine Bench Press",
    "Curl biceps machine": "Cable Biceps Curl",
    "Extension triceps machine": "Triceps Extension",
    "Machine abdos lestée": "Weighted Crunch",
    "Crunch sur ballon": "Swiss Ball Crunch",
    "Relevés de genoux chaise romaine": "Hanging Knee Raise",
    "Squat": "Barbell Back Squat",
    "Squat avant": "Barbell Front Squat",
    "Squat gobelet": "Goblet Squat",
    "Squat au poids du corps": "Squat",
    "Leg press linéaire": "Leg Press",
    "Fentes bulgares": "Dumbbell Bulgarian Split Squat",
    "Belt squat": "Barbell Hack Squat",
    "Hack squat": "Barbell Hack Squat",
    "Fentes": "Alternating Dumbbell Lunge",
    "Montées sur banc": "Dumbbell Step-up",
    "Presse à cuisses": "Leg Press",
    "Leg extension": "Leg Extensions",
    "Leg curl": "Leg Curl",
    "Leg curl allongé": "Leg Curl",
    "Soulevé de terre roumain": "Romanian Deadlift",
    "Hip thrust": "Barbell Hip Thrust with Bench",
    "Pont fessier": "Barbell Hip Thrust on Floor",
    "Mollets debout": "Standing Calf Raise",
    "Mollets assis": "Seated Calf Raise",
    "Développé couché": "Barbell Bench Press",
    "Développé couché haltères": "Dumbbell Bench Press",
    "Développé incliné haltères": "Incline Dumbbell Bench Press",
    "Développé machine": "Bench Press",
    "Pec deck": "Fly",
    "Écarté à la poulie": "Cable Crossover",
    "Écarté haltères": "Dumbbell Fly",
    "Pompes": "Push-up",
    "Dips": "Body-weight Dip",
    "Soulevé de terre": "Barbell Deadlift",
    "Tractions": "Pull-up",
    "Tractions supination": "Chin-up",
    "Rowing barre": "Barbell Row",
    "Rowing haltère": "Alternating Dumbbell Row",
    "Tirage vertical": "Lat Pull-down",
    "Tirage poitrine prise serrée": "Close-grip Lat Pull-down",
    "Tirage horizontal": "Seated Cable Row",
    "Pull-over poulie": "Standing Cable Pull-over",
    "Lombaires au banc": "Hyperextension",
    "Rowing inversé": "Suspended Row",
    "Développé militaire": "Barbell Overhead Press",
    "Développé épaules haltères": "Dumbbell Shoulder Press",
    "Développé épaules machine": "Shoulder Press",
    "Développé Arnold": "Arnold Press",
    "Élévations latérales": "Dumbbell Lateral Raise",
    "Élévations frontales": "Dumbbell Front Raise",
    "Oiseau": "Bent-over Lateral Raise",
    "Oiseau machine": "Incline Reverse Fly",
    "Face pull": "Face Pull",
    "Rotation externe élastique": "Band External Rotation",
    "Rotation externe": "Cable External Rotation",
    "Rotation interne poulie": "Cable Internal Rotation",
    "Écartement d'élastique": "Band External Rotation",
    "Shrugs barre": "Barbell Shrug",
    "Shrugs haltères": "Dumbbell Shrug",
    "Curl barre": "Barbell Biceps Curl",
    "Curl biceps": "Barbell Biceps Curl",
    "Curl marteau": "Dumbbell Hammer Curl",
    "Curl pupitre": "EZ-Bar Preacher Curl",
    "Extension triceps à la poulie": "Triceps Press-down",
    "Extension triceps corde": "Rope Press-down",
    "Barre au front": "Lying EZ-Bar Triceps Extension",
    "Dips banc": "Bench Dip",
    "Développé serré": "Close-grip Barbell Bench Press",
    "Gainage": "Plank",
    "Gainage latéral": "Side Plank",
    "Crunch": "Crunch",
    "Crunch poulie": "Cable Crunch",
    "Relevés de jambes": "Hanging Leg Raise",
    "Russian twist": "Russian Twist",
    "Mountain climbers": "Mountain Climber",
    "Dead bug": "Dead Bug",
    "Roue abdominale": "Kneeling Ab Wheel",
    "Kettlebell swing": "Kettlebell Swing",
    "Marche du fermier": "Farmer's Walk",
    # Ski programme (poudreuse 2027): closest Garmin movements (no exact one exists for some).
    "Chaise murale (wall sit)": "Body-weight Wall Squat",
    "Gliding leg curl": "Leg Curl",
    "Drop landing": "Plyo",
    "Skater jumps": "Lateral Plyo Squats",
    "Sauts latéraux (ski hops)": "Plyo",
    "Leg blasters": "Squat Jumps In and Out",
    "McGill curl-up": "McGill Curl-up",
    "Mobilité cheville (genou au mur)": "Ankle Dorsiflexion with Band",
    "Mobilité hanches 90/90": "90/90 Stretch",
    "Mobilité psoas en fente": "Lunging Hip Flexor Stretch",
    "Mobilité thoracique (mains sur côtes)": "Thoracic Rotation",
    "Étirement ischios et mollets": "Hamstring Stretch",
}

MAX_EXERCISES = 30


class TemplateExercise(BaseModel):
    """One exercise of a template: ``sets`` × (``reps`` or ``duration_s``)."""

    model_config = ConfigDict(extra="forbid")
    name: Annotated[str, Field(min_length=1, max_length=64)]
    sets: Annotated[int, Field(ge=1, le=10)] = 3
    reps: Annotated[int, Field(ge=1, le=100)] | None = None
    duration_s: Annotated[int, Field(ge=5, le=600)] | None = None  # planks, carries
    weight_kg: Annotated[float, Field(ge=0, le=500)] | None = None  # starting load
    rest_s: Annotated[int, Field(ge=10, le=600)] = 90  # indicative countdown

    @model_validator(mode="after")
    def _reps_or_time(self) -> "TemplateExercise":
        if (self.reps is None) == (self.duration_s is None):
            raise ValueError("give exactly one of reps or duration_s")
        if self.name not in GARMIN_NAMES:
            raise ValueError(f"unknown exercise: {self.name}")
        return self


def _garmin_ref(name: str) -> tuple[str, str]:
    """(category, exerciseName) of a catalogue exercise, as Garmin wants them."""
    from garminconnect.exercises import BY_NAME  # imported lazily, like the rest of Garmin

    entry = BY_NAME[GARMIN_NAMES[name]]
    return entry["category"], entry["exercise"]


def estimated_duration_s(exercises: list[TemplateExercise]) -> int:
    """A rough total (Garmin shows it): ~3 s per rep, plus every rest."""
    total = 0
    for item in exercises:
        work = item.duration_s if item.duration_s is not None else (item.reps or 0) * 3
        total += item.sets * (work + item.rest_s)
    return total


def garmin_payload(
    name: str, exercises: list[TemplateExercise], description: str = ""
) -> dict[str, Any]:
    """The template as Garmin Connect stores it (``upload_workout``)."""
    from garminconnect import workout as gw

    steps: list[Any] = []
    order = 1  # every repeat group uses 3 consecutive step numbers
    for item in exercises:
        category, garmin_name = _garmin_ref(item.name)
        common: dict[str, Any] = {
            "category": category,
            "step_order": order,
            "sets": item.sets,
            "rest_seconds": item.rest_s,
            "exercise_name": garmin_name,
            "weight_kg": item.weight_kg,
        }
        if item.duration_s is not None:
            steps.append(gw.create_strength_timed_set(duration_seconds=item.duration_s, **common))
        else:
            steps.append(gw.create_strength_set(reps=item.reps or 1, **common))
        order += 3
    sport = {"sportTypeId": 5, "sportTypeKey": "strength_training", "displayOrder": 5}
    workout = gw.StrengthWorkout(
        workoutName=name[:80],
        estimatedDurationInSecs=estimated_duration_s(exercises),
        workoutSegments=[gw.WorkoutSegment(segmentOrder=1, sportType=sport, workoutSteps=steps)],
        description=description or None,
    )
    return workout.to_dict()
