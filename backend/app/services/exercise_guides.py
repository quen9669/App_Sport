# ruff: noqa: E501  (French coaching text: one line per cue reads better than wrapped text)
"""Coaching notes per exercise: what to focus on, the tempo, what to do and what to avoid.

Shown in the "guide de séance" of a template (Muscu page) next to the photos, because the
Garmin watch cannot show animations for custom workouts. General technique advice only,
never medical: a pain is a reason to stop and ask a professional. Keyed by the catalogue
name (``services/exercises.py``); an exercise without a guide just shows its one-line tip.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Guide:
    focus: str  # the one thing to think about
    tempo: str  # speed of the movement, in words
    do: tuple[str, ...]
    avoid: tuple[str, ...]


GUIDES: dict[str, Guide] = {
    "Squat": Guide(
        focus="Descends en contrôle, genoux dans l'axe des pieds, et pousse le sol pour remonter.",
        tempo="Descente 3 s · montée 1 s (explosive mais contrôlée)",
        do=(
            "Pieds largeur d'épaules, pointes légèrement ouvertes",
            "Ventre gonflé et serré avant de descendre, regard devant toi",
            "Descends au moins jusqu'aux cuisses parallèles, talons au sol",
        ),
        avoid=(
            "Laisser les genoux rentrer vers l'intérieur",
            "Arrondir le bas du dos en bas du mouvement",
            "Décoller les talons ou piquer le buste vers l'avant",
        ),
    ),
    "Soulevé de terre roumain": Guide(
        focus="Le mouvement part des hanches : recule les fesses, la barre reste collée aux jambes.",
        tempo="Descente 3 s · montée 1 s",
        do=(
            "Genoux à peine fléchis, bloqués dans cette position",
            "Dos plat, épaules en arrière, regard au sol devant toi",
            "Descends jusqu'à sentir les ischios s'étirer (sous le genou, souvent)",
        ),
        avoid=(
            "Arrondir le dos : réduis l'amplitude plutôt",
            "Éloigner la barre des jambes",
            "Transformer le mouvement en squat en pliant les genoux",
        ),
    ),
    "Leg press linéaire": Guide(
        focus="Pousse avec tout le pied, sans jamais verrouiller les genoux en haut.",
        tempo="Descente 3 s · poussée 1 s",
        do=(
            "Dos et fessiers bien collés au dossier",
            "Pieds à largeur d'épaules, genoux dans l'axe des orteils",
            "Descends jusqu'à environ 90° de flexion",
        ),
        avoid=(
            "Décoller le bassin ou le bas du dos du siège en bas",
            "Tendre les jambes à fond et verrouiller les genoux",
            "Rentrer les genoux vers l'intérieur en poussant",
        ),
    ),
    "Fentes": Guide(
        focus="Le buste reste droit et le poids reste sur le talon de la jambe avant.",
        tempo="Descente 2 s · montée 1 s",
        do=(
            "Grand pas : le genou avant ne dépasse pas trop les orteils",
            "Descends droit, genou arrière vers le sol sans le poser",
            "Pousse dans le talon avant pour remonter",
        ),
        avoid=(
            "Faire un pas trop court (le genou part loin devant)",
            "Laisser le genou avant rentrer vers l'intérieur",
            "Se pencher en avant ou se balancer",
        ),
    ),
    "Leg curl": Guide(
        focus="Ramène les talons vers les fesses avec les ischios, sans coup de bassin.",
        tempo="Flexion 2 s · retour lent 3 s",
        do=(
            "Cale bien le bassin et règle le rouleau juste au-dessus du talon",
            "Contracte une seconde quand les jambes sont fléchies",
            "Garde les hanches plaquées sur le siège ou le banc",
        ),
        avoid=(
            "Soulever le bassin pour aider le mouvement",
            "Lâcher le poids au retour",
            "Charger trop lourd : l'amplitude se réduit",
        ),
    ),
    "Mollets debout": Guide(
        focus="Monte haut sur la pointe des pieds, marque une pause, descends jusqu'à l'étirement.",
        tempo="Montée 1 s · pause 1 s · descente 3 s",
        do=(
            "Amplitude complète : talon bien bas, puis le plus haut possible",
            "Genoux presque tendus, jambes stables",
            "Pose le pied à plat sur la plateforme, orteils vers l'avant",
        ),
        avoid=(
            "Faire des petits rebonds sans amplitude",
            "Plier les genoux pour aider",
            "Descendre d'un coup : l'étirement fait partie de l'exercice",
        ),
    ),
    "Crunch poulie": Guide(
        focus="Ce sont tes abdos qui enroulent le buste, pas tes bras.",
        tempo="Descente 2 s · retour lent 3 s",
        do=(
            "Corde tenue contre le front, coudes qui ne bougent pas",
            "Arrondis le dos : le nombril va vers le bassin",
            "Souffle en descendant, contracte une seconde en bas",
        ),
        avoid=(
            "Tirer avec les bras ou se laisser tomber avec le poids",
            "Plier les hanches : le bassin reste fixe",
            "Remonter d'un coup : contrôle le retour",
        ),
    ),
    "Relevés de jambes": Guide(
        focus="Enroule le bassin vers l'avant : ne balance pas les jambes.",
        tempo="Montée 2 s · descente lente 3 s",
        do=(
            "Épaules tirées vers le bas, comme pour s'éloigner des oreilles",
            "Monte les genoux (ou les jambes tendues) en basculant le bassin",
            "Redescends sans élan, jusqu'à bras tendus",
        ),
        avoid=(
            "Se balancer pour prendre de l'élan",
            "Cambrer le bas du dos en bas du mouvement",
            "Lâcher les épaules : le haut du corps ne bouge pas",
        ),
    ),
    "Russian twist": Guide(
        focus="Tourne ta cage thoracique, pas seulement les bras.",
        tempo="Rotation 1 s · pause 1 s de chaque côté",
        do=(
            "Buste incliné en arrière, dos long (pas rond)",
            "Regarde tes mains : la tête suit la rotation",
            "Pieds au sol pour commencer, puis décollés si c'est facile",
        ),
        avoid=(
            "Balancer les bras sans tourner le buste",
            "Arrondir le dos pour tenir la position",
            "Aller vite : la rotation est contrôlée",
        ),
    ),
    "Dead bug": Guide(
        focus="Le bas du dos reste plaqué au sol, du début à la fin.",
        tempo="Étends 3 s · reviens 2 s, en soufflant",
        do=(
            "Bras tendus vers le plafond, genoux à 90°",
            "Étends le bras et la jambe opposés, lentement",
            "Souffle en étendant, ventre rentré",
        ),
        avoid=(
            "Cambrer le dos en étendant la jambe : réduis l'amplitude",
            "Aller vite ou retenir sa respiration",
            "Laisser tomber la jambe : elle reste au-dessus du sol",
        ),
    ),
    "Gainage": Guide(
        focus="Corps aligné de la tête aux talons, fessiers et ventre serrés.",
        tempo="Statique : tiens la durée, respire normalement",
        do=(
            "Coudes sous les épaules, avant-bras à plat",
            "Serre les fessiers et rentre légèrement le ventre",
            "Regarde le sol, nuque dans le prolongement du dos",
        ),
        avoid=(
            "Laisser le bassin monter ou le ventre s'affaisser",
            "Bloquer sa respiration",
            "Tenir trop longtemps en perdant la position : arrête-toi",
        ),
    ),
    "Gainage latéral": Guide(
        focus="Bassin haut : le corps forme une ligne droite de côté.",
        tempo="Statique : tiens la durée, puis change de côté",
        do=(
            "Coude sous l'épaule, pieds empilés (ou un pied devant l'autre)",
            "Pousse la hanche vers le plafond",
            "Épaules, hanches et chevilles alignées",
        ),
        avoid=(
            "Laisser la hanche descendre vers le sol",
            "Basculer le buste vers l'avant ou l'arrière",
            "Faire un seul côté : fais les deux",
        ),
    ),
}
