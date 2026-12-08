# ruff: noqa: E501  (French tips are prose: one line each reads better than wrapped text)
"""Catalogue of common gym exercises, in French, grouped by muscle group.

Each entry has a one-line tip (how it is done, what it works) and a `media`
folder name: two photos (start / end position) from the free-exercise-db
project (public domain, https://github.com/yuhonas/free-exercise-db), stored in
`frontend/public/exercises/<media>/0.webp` and `1.webp`. The screen alternates
them so you can check you picked the right exercise.

Anything else can still be typed freely: the catalogue only makes the usual
choices one tap away. Names are stored as text in the sets, so NEVER rename an
existing entry (history would stop matching).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Exercise:
    name: str
    group: str
    media: str | None  # folder of the two demo images (None: no photo yet)
    tip: str
    bodyweight: bool = False  # True: usually done without added load


EXERCISES: tuple[Exercise, ...] = (
    Exercise(
        "Squat",
        "Jambes",
        "Barbell_Squat",
        "Barre sur les trapèzes, descends les fesses en arrière jusqu'aux cuisses parallèles, dos droit.",
    ),
    Exercise(
        "Squat avant",
        "Jambes",
        "Front_Barbell_Squat",
        "Barre devant, sur les épaules, coudes hauts. Sollicite plus les cuisses.",
    ),
    Exercise(
        "Squat gobelet",
        "Jambes",
        "Goblet_Squat",
        "Un haltère tenu contre la poitrine. Idéal pour apprendre le squat.",
    ),
    Exercise(
        "Squat au poids du corps",
        "Jambes",
        "Bodyweight_Squat",
        "Sans charge, bras devant, descends en gardant le dos droit.",
        bodyweight=True,
    ),
    Exercise(
        "Leg press linéaire",
        "Jambes",
        "Leg_Press",
        "Presse où la plateforme coulisse en ligne droite (à plat, pas inclinée). Même mouvement que la presse à cuisses : tu pousses.",
    ),
    Exercise(
        "Fentes bulgares",
        "Jambes",
        "Split_Squat_with_Dumbbells",
        "Pied arrière posé sur un banc, descends sur la jambe avant. Une série = un côté (note chaque jambe).",
    ),
    Exercise(
        "Belt squat",
        "Jambes",
        None,
        "Machine avec une ceinture lestée autour du bassin : squat sans charge sur le dos. Cuisses et fessiers.",
    ),
    Exercise(
        "Hack squat",
        "Jambes",
        "Hack_Squat",
        "Machine inclinée : dos appuyé, pousse sur les pieds. Cible les cuisses.",
    ),
    Exercise(
        "Fentes",
        "Jambes",
        "Dumbbell_Lunges",
        "Un grand pas en avant, genou arrière vers le sol, haltères le long du corps.",
    ),
    Exercise(
        "Montées sur banc",
        "Jambes",
        "Dumbbell_Step_Ups",
        "Monte sur un banc avec une jambe, puis redescends. Très utile pour le trail et le ski.",
    ),
    Exercise(
        "Presse à cuisses",
        "Jambes",
        "Leg_Press",
        "Assis, dos calé : tu POUSSES la plateforme avec les deux pieds. Travaille cuisses et fessiers.",
    ),
    Exercise(
        "Leg extension",
        "Jambes",
        "Leg_Extensions",
        "Assis, un rouleau sur le bas des jambes : tu TENDS les genoux. Cible l'avant de la cuisse (quadriceps).",
    ),
    Exercise(
        "Leg curl",
        "Jambes",
        "Seated_Leg_Curl",
        "Assis, un rouleau derrière les chevilles : tu FLÉCHIS les genoux vers l'arrière. Cible l'arrière de la cuisse.",
    ),
    Exercise(
        "Leg curl allongé",
        "Jambes",
        "Lying_Leg_Curls",
        "Même mouvement que le leg curl, mais allongé sur le ventre.",
    ),
    Exercise(
        "Soulevé de terre roumain",
        "Jambes",
        "Romanian_Deadlift",
        "Jambes presque tendues, la barre glisse le long des cuisses, bassin vers l'arrière. Cible l'arrière des cuisses.",
    ),
    Exercise(
        "Hip thrust",
        "Jambes",
        "Barbell_Hip_Thrust",
        "Dos sur un banc, barre sur le bassin : pousse les hanches vers le haut. Cible les fessiers.",
    ),
    Exercise(
        "Pont fessier",
        "Jambes",
        "Barbell_Glute_Bridge",
        "Allongé au sol, pousse le bassin vers le haut. Version plus simple du hip thrust.",
    ),
    Exercise(
        "Mollets debout",
        "Jambes",
        "Standing_Calf_Raises",
        "Monte sur la pointe des pieds, talons bien bas en bas du mouvement.",
    ),
    Exercise(
        "Mollets assis",
        "Jambes",
        "Seated_Calf_Raise",
        "Assis, charge sur les genoux : monte les talons.",
    ),
    Exercise(
        "Développé couché",
        "Pectoraux",
        "Barbell_Bench_Press_-_Medium_Grip",
        "Allongé, descends la barre au milieu de la poitrine puis pousse. Omoplates serrées.",
    ),
    Exercise(
        "Développé couché haltères",
        "Pectoraux",
        "Dumbbell_Bench_Press",
        "Comme le développé couché, avec deux haltères : plus d'amplitude.",
    ),
    Exercise(
        "Développé incliné haltères",
        "Pectoraux",
        "Incline_Dumbbell_Press",
        "Banc incliné : cible le haut des pectoraux.",
    ),
    Exercise(
        "Développé machine",
        "Pectoraux",
        "Machine_Bench_Press",
        "Assis à la machine, pousse les poignées devant toi. Guidé, bien pour débuter.",
    ),
    Exercise(
        "Pec deck",
        "Pectoraux",
        "Butterfly",
        "Assis, bras écartés : ramène les poignées devant la poitrine.",
    ),
    Exercise(
        "Écarté à la poulie",
        "Pectoraux",
        "Cable_Crossover",
        "Debout entre deux poulies, rapproche les mains devant toi, bras légèrement fléchis.",
    ),
    Exercise(
        "Écarté haltères",
        "Pectoraux",
        "Dumbbell_Flyes",
        "Allongé, ouvre puis referme les bras en arc de cercle, coudes légèrement fléchis.",
    ),
    Exercise(
        "Pompes",
        "Pectoraux",
        "Pushups",
        "Mains sous les épaules, corps gainé, descends la poitrine vers le sol.",
        bodyweight=True,
    ),
    Exercise(
        "Dips",
        "Pectoraux",
        "Dips_-_Chest_Version",
        "Aux barres parallèles, descends en penchant le buste puis pousse. Pectoraux et triceps.",
        bodyweight=True,
    ),
    Exercise(
        "Soulevé de terre",
        "Dos",
        "Barbell_Deadlift",
        "Barre au sol, dos plat : pousse sur les jambes pour te redresser. Exercice complet, à apprendre avec une charge légère.",
    ),
    Exercise(
        "Tractions",
        "Dos",
        "Pullups",
        "Suspendu, prise pronation (paumes devant) : monte le menton au-dessus de la barre.",
        bodyweight=True,
    ),
    Exercise(
        "Tractions supination",
        "Dos",
        "Chin-Up",
        "Comme les tractions, paumes vers toi : plus de biceps.",
        bodyweight=True,
    ),
    Exercise(
        "Rowing barre",
        "Dos",
        "Bent_Over_Barbell_Row",
        "Buste penché, dos plat : tire la barre vers le ventre.",
    ),
    Exercise(
        "Rowing haltère",
        "Dos",
        "One-Arm_Dumbbell_Row",
        "Une main et un genou sur le banc, tire l'haltère vers la hanche.",
    ),
    Exercise(
        "Tirage vertical",
        "Dos",
        "Wide-Grip_Lat_Pulldown",
        "Assis, tire la barre large vers le haut de la poitrine. Alternative aux tractions.",
    ),
    Exercise(
        "Tirage poitrine prise serrée",
        "Dos",
        "Close-Grip_Front_Lat_Pulldown",
        "Comme le tirage vertical, avec une poignée étroite.",
    ),
    Exercise(
        "Tirage horizontal",
        "Dos",
        "Seated_Cable_Rows",
        "Assis, tire la poignée vers le ventre en serrant les omoplates.",
    ),
    Exercise(
        "Pull-over poulie",
        "Dos",
        "Straight-Arm_Pulldown",
        "Debout face à la poulie haute, bras tendus : abaisse la barre vers les cuisses.",
    ),
    Exercise(
        "Lombaires au banc",
        "Dos",
        "Hyperextensions_Back_Extensions",
        "Au banc à lombaires : monte le buste jusqu'à l'alignement, sans cambrer.",
        bodyweight=True,
    ),
    Exercise(
        "Rowing inversé",
        "Dos",
        "Inverted_Row",
        "Sous une barre basse, corps gainé : tire la poitrine vers la barre.",
        bodyweight=True,
    ),
    Exercise(
        "Développé militaire",
        "Épaules",
        "Barbell_Shoulder_Press",
        "Debout, pousse la barre au-dessus de la tête, abdos serrés.",
    ),
    Exercise(
        "Développé épaules haltères",
        "Épaules",
        "Dumbbell_Shoulder_Press",
        "Assis, pousse deux haltères au-dessus de la tête.",
    ),
    Exercise(
        "Développé épaules machine",
        "Épaules",
        "Machine_Shoulder_Military_Press",
        "Assis à la machine, pousse vers le haut. Guidé, bien pour débuter.",
    ),
    Exercise(
        "Développé Arnold",
        "Épaules",
        "Arnold_Dumbbell_Press",
        "Développé haltères avec rotation des poignets pendant la montée.",
    ),
    Exercise(
        "Élévations latérales",
        "Épaules",
        "Side_Lateral_Raise",
        "Debout, lève les haltères sur les côtés jusqu'à l'horizontale. Charge légère.",
    ),
    Exercise(
        "Élévations frontales",
        "Épaules",
        "Front_Dumbbell_Raise",
        "Lève les haltères devant toi jusqu'à l'horizontale.",
    ),
    Exercise(
        "Oiseau",
        "Épaules",
        "Reverse_Flyes",
        "Buste penché, ouvre les bras sur les côtés. Arrière de l'épaule.",
    ),
    Exercise(
        "Oiseau machine",
        "Épaules",
        "Reverse_Machine_Flyes",
        "Assis face au dossier de la machine, ouvre les bras vers l'arrière.",
    ),
    Exercise(
        "Face pull",
        "Épaules",
        "Face_Pull",
        "À la poulie haute avec une corde, tire vers le visage, coudes hauts. Bon pour la posture et l'épaule.",
    ),
    Exercise(
        "Rotation externe élastique",
        "Épaules",
        "External_Rotation_with_Band",
        "Coude collé au corps, tourne l'avant-bras vers l'extérieur contre un élastique. Exercice de rééducation classique.",
    ),
    Exercise(
        "Rotation externe",
        "Épaules",
        "External_Rotation",
        "Allongé sur le côté, tourne l'avant-bras vers le haut avec un petit haltère.",
    ),
    Exercise(
        "Rotation interne poulie",
        "Épaules",
        "Cable_Internal_Rotation",
        "Coude collé au corps, tire la poignée vers le ventre.",
    ),
    Exercise(
        "Écartement d'élastique",
        "Épaules",
        "Band_Pull_Apart",
        "Bras tendus devant, écarte un élastique jusqu'à la poitrine. Renforce le haut du dos et l'épaule.",
    ),
    Exercise(
        "Shrugs barre",
        "Épaules",
        "Barbell_Shrug",
        "Monte les épaules vers les oreilles, bras tendus. Trapèzes.",
    ),
    Exercise(
        "Shrugs haltères",
        "Épaules",
        "Dumbbell_Shrug",
        "Comme les shrugs avec la barre, avec des haltères.",
    ),
    Exercise(
        "Curl biceps",
        "Bras",
        "Dumbbell_Bicep_Curl",
        "Coudes collés, fléchis les bras pour monter les haltères.",
    ),
    Exercise("Curl barre", "Bras", "Barbell_Curl", "Même mouvement avec une barre droite ou EZ."),
    Exercise(
        "Curl marteau",
        "Bras",
        "Hammer_Curls",
        "Curl avec les paumes face à face. Biceps et avant-bras.",
    ),
    Exercise(
        "Curl pupitre", "Bras", "Preacher_Curl", "Bras calés sur un pupitre : isole le biceps."
    ),
    Exercise(
        "Extension triceps à la poulie",
        "Bras",
        "Triceps_Pushdown",
        "Coudes collés, pousse la barre vers le bas en tendant les bras.",
    ),
    Exercise(
        "Extension triceps corde",
        "Bras",
        "Triceps_Pushdown_-_Rope_Attachment",
        "Comme à la poulie, avec une corde que tu écartes en bas.",
    ),
    Exercise(
        "Barre au front",
        "Bras",
        "Lying_Triceps_Press",
        "Allongé, fléchis les coudes pour descendre la barre vers le front, puis tends.",
    ),
    Exercise(
        "Dips banc",
        "Bras",
        "Bench_Dips",
        "Mains sur un banc derrière toi, fléchis les coudes puis pousse. Triceps.",
        bodyweight=True,
    ),
    Exercise(
        "Développé serré",
        "Bras",
        "Close-Grip_Barbell_Bench_Press",
        "Développé couché avec les mains rapprochées : triceps.",
    ),
    Exercise(
        "Gainage",
        "Abdos",
        "Plank",
        "Sur les avant-bras, corps droit comme une planche. Tiens la position.",
        bodyweight=True,
    ),
    Exercise(
        "Gainage latéral",
        "Abdos",
        "Side_Bridge",
        "Sur un avant-bras, corps aligné de côté. Tiens la position.",
        bodyweight=True,
    ),
    Exercise(
        "Crunch",
        "Abdos",
        "Crunches",
        "Allongé, jambes fléchies : enroule les épaules vers le bassin.",
        bodyweight=True,
    ),
    Exercise(
        "Crunch poulie",
        "Abdos",
        "Cable_Crunch",
        "À genoux sous une poulie haute, enroule le buste vers le bas.",
    ),
    Exercise(
        "Relevés de jambes",
        "Abdos",
        "Hanging_Leg_Raise",
        "Suspendu à la barre, monte les jambes devant toi.",
        bodyweight=True,
    ),
    Exercise(
        "Russian twist",
        "Abdos",
        "Russian_Twist",
        "Assis, buste incliné, tourne le buste de gauche à droite.",
    ),
    Exercise(
        "Mountain climbers",
        "Abdos",
        "Mountain_Climbers",
        "En position de pompe, ramène les genoux vers la poitrine l'un après l'autre.",
        bodyweight=True,
    ),
    Exercise(
        "Dead bug",
        "Abdos",
        "Dead_Bug",
        "Sur le dos, étends bras et jambe opposés en gardant le bas du dos plaqué.",
        bodyweight=True,
    ),
    Exercise(
        "Roue abdominale",
        "Abdos",
        "Ab_Roller",
        "À genoux, fais rouler la roue vers l'avant puis reviens. Difficile.",
        bodyweight=True,
    ),
    Exercise(
        "Kettlebell swing",
        "Full body",
        "One-Arm_Kettlebell_Swings",
        "Balance la kettlebell entre les jambes puis propulse-la avec les hanches.",
    ),
    Exercise(
        "Marche du fermier",
        "Full body",
        "Farmers_Walk",
        "Marche en portant une charge lourde dans chaque main. Grip, gainage, jambes.",
    ),
    # Added 2026-12-08 (owner's request: machines and Smith, more gym exercises).
    Exercise(
        "Squat guidé (Smith)",
        "Jambes",
        "Smith_Machine_Squat",
        "Barre guidée sur rails (Smith machine) : pieds un peu devant, descends en gardant le dos droit. Cuisses et fessiers.",
    ),
    Exercise(
        "Fentes à la barre",
        "Jambes",
        "Barbell_Lunge",
        "Barre sur les épaules, grand pas en avant puis descends le genou arrière vers le sol. Une série = un côté.",
    ),
    Exercise(
        "Abducteurs machine",
        "Jambes",
        "Thigh_Abductor",
        "Assis, écarte les genoux contre la résistance. Cible l'extérieur de la hanche et les fessiers.",
    ),
    Exercise(
        "Adducteurs machine",
        "Jambes",
        "Thigh_Adductor",
        "Assis, rapproche les genoux contre la résistance. Cible l'intérieur des cuisses.",
    ),
    Exercise(
        "Soulevé de terre sumo",
        "Jambes",
        "Sumo_Deadlift",
        "Pieds très écartés, mains à l'intérieur des genoux, dos droit, pousse le sol. Cuisses, fessiers et dos.",
    ),
    Exercise(
        "Good morning",
        "Jambes",
        "Good_Morning",
        "Barre sur les trapèzes, penche le buste dos plat en poussant les fesses en arrière. Ischios et lombaires. Charge légère.",
    ),
    Exercise(
        "Extension lombaire inversée",
        "Dos",
        "Reverse_Hyperextension",
        "Allongé sur le ventre sur la machine, remonte les jambes tendues vers l'arrière. Fessiers et bas du dos.",
    ),
    Exercise(
        "Rowing barre en T",
        "Dos",
        "T-Bar_Row_with_Handle",
        "Penché, tire la barre en T vers le ventre en serrant les omoplates. Milieu du dos.",
    ),
    Exercise(
        "Développé couché guidé (Smith)",
        "Pectoraux",
        "Smith_Machine_Bench_Press",
        "Même mouvement que le développé couché, mais la barre est guidée sur rails. Pectoraux, épaules et triceps.",
    ),
    Exercise(
        "Curl biceps machine",
        "Bras",
        "Machine_Bicep_Curl",
        "Assis, bras calés, plie les coudes contre la résistance. Isole le biceps.",
    ),
    Exercise(
        "Extension triceps machine",
        "Bras",
        "Machine_Triceps_Extension",
        "Assis, coudes calés, tends les bras contre la résistance. Isole le triceps.",
    ),
    Exercise(
        "Machine abdos lestée",
        "Abdos",
        "Ab_Crunch_Machine",
        "Assis, charge réglée sur la pile : enroule le buste vers l'avant en contractant les abdos, puis reviens lentement.",
    ),
    Exercise(
        "Crunch sur ballon",
        "Abdos",
        "Exercise_Ball_Crunch",
        "Dos sur un gros ballon, pieds au sol : enroule le buste en contractant les abdos. Le ballon allonge l'amplitude.",
    ),
    Exercise(
        "Relevés de genoux chaise romaine",
        "Abdos",
        "Knee_Hip_Raise_On_Parallel_Bars",
        "Sur la chaise romaine (captain's chair), avant-bras appuyés, dos collé : monte les genoux vers la poitrine sans balancer.",
    ),
)

CUSTOM_GROUP = "Mes exercices"  # exercises typed freely in earlier sessions

# Muscles worked, by demo folder (`media`): (main muscles, helping muscles).
# Codes are the ones of the body-map drawing (frontend `utils/muscles.ts` gives the French names).
# Derived from free-exercise-db, then adjusted for the belt squat (no photo).
MUSCLES: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "Ab_Roller": (("abs",), ("front-deltoids",)),
    "Arnold_Dumbbell_Press": (("front-deltoids",), ("triceps",)),
    "Band_Pull_Apart": (("back-deltoids",), ("upper-back", "trapezius")),
    "Barbell_Bench_Press_-_Medium_Grip": (("chest",), ("front-deltoids", "triceps")),
    "Barbell_Curl": (("biceps",), ("forearm",)),
    "Barbell_Deadlift": (
        ("lower-back",),
        ("calves", "forearm", "gluteal", "hamstring", "upper-back", "quadriceps", "trapezius"),
    ),
    "Barbell_Glute_Bridge": (("gluteal",), ("calves", "hamstring")),
    "Barbell_Hip_Thrust": (("gluteal",), ("calves", "hamstring")),
    "Barbell_Shoulder_Press": (("front-deltoids",), ("chest", "triceps")),
    "Barbell_Shrug": (("trapezius",), ()),
    "Barbell_Squat": (("quadriceps",), ("calves", "gluteal", "hamstring", "lower-back")),
    "Bench_Dips": (("triceps",), ("chest", "front-deltoids")),
    "Bent_Over_Barbell_Row": (("upper-back",), ("biceps", "back-deltoids")),
    "Bodyweight_Squat": (("quadriceps",), ("gluteal", "hamstring")),
    "Butterfly": (("chest",), ()),
    "Cable_Crossover": (("chest",), ("front-deltoids",)),
    "Cable_Crunch": (("abs",), ()),
    "Cable_Internal_Rotation": (("front-deltoids",), ()),
    "Chin-Up": (("upper-back",), ("biceps", "forearm")),
    "Close-Grip_Barbell_Bench_Press": (("triceps",), ("chest", "front-deltoids")),
    "Close-Grip_Front_Lat_Pulldown": (("upper-back",), ("biceps", "front-deltoids")),
    "Crunches": (("abs",), ()),
    "Dead_Bug": (("abs",), ()),
    "Dips_-_Chest_Version": (("chest",), ("front-deltoids", "triceps")),
    "Dumbbell_Bench_Press": (("chest",), ("front-deltoids", "triceps")),
    "Dumbbell_Bicep_Curl": (("biceps",), ("forearm",)),
    "Dumbbell_Flyes": (("chest",), ()),
    "Dumbbell_Lunges": (("quadriceps",), ("calves", "gluteal", "hamstring")),
    "Dumbbell_Shoulder_Press": (("front-deltoids",), ("triceps",)),
    "Dumbbell_Shrug": (("trapezius",), ()),
    "Dumbbell_Step_Ups": (("quadriceps",), ("calves", "gluteal", "hamstring")),
    "External_Rotation": (("back-deltoids",), ()),
    "External_Rotation_with_Band": (("back-deltoids",), ()),
    "Face_Pull": (("back-deltoids",), ("upper-back",)),
    "Farmers_Walk": (
        ("forearm",),
        ("abs", "gluteal", "hamstring", "lower-back", "quadriceps", "trapezius"),
    ),
    "Front_Barbell_Squat": (("quadriceps",), ("calves", "gluteal", "hamstring")),
    "Front_Dumbbell_Raise": (("front-deltoids",), ()),
    "Goblet_Squat": (("quadriceps",), ("calves", "gluteal", "hamstring", "front-deltoids")),
    "Hack_Squat": (("quadriceps",), ("calves", "gluteal", "hamstring")),
    "Hammer_Curls": (("biceps",), ()),
    "Hanging_Leg_Raise": (("abs",), ()),
    "Hyperextensions_Back_Extensions": (("lower-back",), ("gluteal", "hamstring")),
    "Incline_Dumbbell_Press": (("chest",), ("front-deltoids", "triceps")),
    "Inverted_Row": (("upper-back",), ()),
    "Leg_Extensions": (("quadriceps",), ()),
    "Leg_Press": (("quadriceps",), ("calves", "gluteal", "hamstring")),
    "Lying_Leg_Curls": (("hamstring",), ()),
    "Lying_Triceps_Press": (("triceps",), ()),
    "Machine_Bench_Press": (("chest",), ("front-deltoids", "triceps")),
    "Machine_Shoulder_Military_Press": (("front-deltoids",), ("triceps",)),
    "Mountain_Climbers": (("quadriceps",), ("chest", "hamstring", "front-deltoids")),
    "One-Arm_Dumbbell_Row": (("upper-back",), ("biceps", "back-deltoids")),
    "One-Arm_Kettlebell_Swings": (
        ("hamstring",),
        ("calves", "gluteal", "lower-back", "front-deltoids"),
    ),
    "Plank": (("abs",), ()),
    "Preacher_Curl": (("biceps",), ()),
    "Pullups": (("upper-back",), ("biceps",)),
    "Pushups": (("chest",), ("front-deltoids", "triceps")),
    "Reverse_Flyes": (("back-deltoids",), ()),
    "Reverse_Machine_Flyes": (("back-deltoids",), ()),
    "Romanian_Deadlift": (("hamstring",), ("calves", "gluteal", "lower-back")),
    "Russian_Twist": (("abs",), ("lower-back",)),
    "Seated_Cable_Rows": (("upper-back",), ("biceps", "back-deltoids")),
    "Seated_Calf_Raise": (("calves",), ()),
    "Seated_Leg_Curl": (("hamstring",), ()),
    "Side_Bridge": (("abs",), ("front-deltoids",)),
    "Side_Lateral_Raise": (("front-deltoids",), ()),
    "Split_Squat_with_Dumbbells": (("quadriceps",), ("gluteal", "hamstring")),
    "Standing_Calf_Raises": (("calves",), ()),
    "Straight-Arm_Pulldown": (("upper-back",), ()),
    "Triceps_Pushdown": (("triceps",), ()),
    "Triceps_Pushdown_-_Rope_Attachment": (("triceps",), ()),
    "Wide-Grip_Lat_Pulldown": (("upper-back",), ("biceps", "front-deltoids")),
    "Smith_Machine_Squat": (("quadriceps",), ("calves", "gluteal", "hamstring", "lower-back")),
    "Barbell_Lunge": (("quadriceps",), ("calves", "gluteal", "hamstring")),
    "Thigh_Abductor": (("abductors",), ("gluteal",)),
    "Thigh_Adductor": (("adductor",), ("gluteal", "hamstring")),
    "Sumo_Deadlift": (
        ("hamstring",),
        ("adductor", "forearm", "gluteal", "lower-back", "upper-back", "quadriceps", "trapezius"),
    ),
    "Good_Morning": (("hamstring",), ("abs", "gluteal", "lower-back")),
    "Reverse_Hyperextension": (("hamstring",), ("calves", "gluteal")),
    "T-Bar_Row_with_Handle": (("upper-back",), ("biceps", "upper-back")),
    "Smith_Machine_Bench_Press": (("chest",), ("front-deltoids", "triceps")),
    "Machine_Bicep_Curl": (("biceps",), ()),
    "Machine_Triceps_Extension": (("triceps",), ()),
    "Ab_Crunch_Machine": (("abs",), ()),
    "Exercise_Ball_Crunch": (("abs",), ()),
    "Knee_Hip_Raise_On_Parallel_Bars": (("abs",), ()),
    "belt_squat": (("quadriceps", "gluteal"), ("hamstring", "adductor", "lower-back")),
}


def muscles_of(name: str) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """(main muscles, helping muscles) of a catalogue exercise; empty for a free-typed one."""
    for exercise in EXERCISES:
        if exercise.name == name:
            key = exercise.media or "belt_squat"
            return MUSCLES.get(key, ((), ()))
    return (), ()
