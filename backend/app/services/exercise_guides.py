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
