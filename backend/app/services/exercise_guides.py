# ruff: noqa: E501  (French coaching text: one line per cue reads better than wrapped text)
"""Coaching notes per exercise: the movement step by step, what to do and what to avoid (and why).

Shown in the "guide de séance" of a template (Muscu page) next to the photos, because the
Garmin watch cannot show animations for custom workouts. General technique advice only,
never medical: a pain is a reason to stop and ask a professional. Keyed by the catalogue
name (``services/exercises.py``); an exercise without a guide just shows its one-line tip.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Step:
    title: str  # "Descente · 3 s": the phase, with its speed when it has one
    text: str


@dataclass(frozen=True)
class Mistake:
    text: str
    why: str  # one short reason, so the cue is understood and not just obeyed


@dataclass(frozen=True)
class Guide:
    focus: str  # the one thing to think about
    steps: tuple[Step, ...]
    do: tuple[str, ...]  # extra reminders, shown with green checks
    avoid: tuple[Mistake, ...]


GUIDES: dict[str, Guide] = {
    "Squat": Guide(
        focus="Descends doucement, remonte d'un coup, le dos reste droit du début à la fin.",
        steps=(
            Step(
                "Départ",
                "Pieds à largeur d'épaules, pointes un peu ouvertes, ventre serré, regard devant.",
            ),
            Step(
                "Descente · 3 s",
                "Fesses en arrière, genoux dans l'axe des pieds, jusqu'aux cuisses parallèles.",
            ),
            Step(
                "Montée · 1 s", "Pousse le sol avec tout le pied et remonte d'un coup, dos droit."
            ),
        ),
        do=(
            "Ventre gonflé et serré avant de descendre",
            "Talons et avant-pied bien au sol",
            "Souffle en remontant",
        ),
        avoid=(
            Mistake("Dos arrondi", "Le bas du dos encaisse la charge : garde le ventre serré."),
            Mistake("Genoux qui rentrent", "Ils se fragilisent : pousse-les vers l'extérieur."),
            Mistake(
                "Talons qui décollent",
                "Le poids part sur l'avant des pieds : reste à plat, descends moins bas si besoin.",
            ),
            Mistake(
                "Pieds décalés ou pointes trop ouvertes",
                "La charge est mal répartie : place les deux pieds pareil.",
            ),
        ),
    ),
    "Soulevé de terre roumain": Guide(
        focus="Le mouvement part des hanches : recule les fesses, la barre reste collée aux jambes.",
        steps=(
            Step(
                "Départ",
                "Debout, barre contre les cuisses, genoux à peine fléchis, dos plat, épaules en arrière.",
            ),
            Step(
                "Descente · 3 s",
                "Recule les fesses, la barre glisse le long des jambes jusqu'à sentir les ischios s'étirer.",
            ),
            Step(
                "Montée · 1 s",
                "Pousse les hanches vers l'avant et redresse-toi, fessiers serrés en haut.",
            ),
        ),
        do=(
            "Regard au sol, à 2 m devant toi",
            "Genoux fixes après le départ",
            "Serre les omoplates pour garder la barre proche",
        ),
        avoid=(
            Mistake(
                "Dos arrondi",
                "La colonne encaisse la charge : réduis l'amplitude plutôt que d'arrondir.",
            ),
            Mistake("Barre loin des jambes", "Elle tire sur le dos : garde-la collée."),
            Mistake(
                "Plier les genoux comme en squat",
                "Tu perds le travail des ischios : seules les hanches reculent.",
            ),
            Mistake(
                "Se cambrer en haut",
                "Le bas du dos est comprimé : arrête-toi quand le corps est droit.",
            ),
        ),
    ),
    "Leg press linéaire": Guide(
        focus="Pousse avec tout le pied, sans jamais verrouiller les genoux en haut.",
        steps=(
            Step(
                "Départ",
                "Dos et fessiers collés au dossier, pieds à largeur d'épaules, au milieu de la plateforme.",
            ),
            Step(
                "Descente · 3 s", "Fléchis les genoux jusqu'à environ 90°, dans l'axe des orteils."
            ),
            Step(
                "Poussée · 1 s", "Pousse dans les talons jusqu'à presque tendre, sans verrouiller."
            ),
        ),
        do=(
            "Mains sur les poignées, nuque détendue",
            "Souffle en poussant",
        ),
        avoid=(
            Mistake(
                "Bassin qui décolle du siège",
                "Le bas du dos s'arrondit sous la charge : arrête la descente avant.",
            ),
            Mistake(
                "Genoux verrouillés en haut",
                "L'articulation encaisse tout le poids : garde-les légèrement fléchis.",
            ),
            Mistake("Genoux qui rentrent", "Mauvais alignement : pousse-les vers l'extérieur."),
            Mistake(
                "Pieds trop bas sur la plateforme",
                "Le genou part trop en avant : remonte les pieds.",
            ),
        ),
    ),
    "Fentes": Guide(
        focus="Le buste reste droit et le poids reste sur le talon de la jambe avant.",
        steps=(
            Step("Départ", "Debout, grand pas en avant, buste droit, bassin de face."),
            Step(
                "Descente · 2 s",
                "Fléchis les deux genoux : le genou arrière frôle le sol sans le poser.",
            ),
            Step("Montée · 1 s", "Pousse dans le talon avant pour remonter."),
        ),
        do=(
            "Regarde droit devant toi",
            "Ventre gainé",
        ),
        avoid=(
            Mistake(
                "Pas trop court",
                "Le genou avant part loin devant et souffre : fais un pas plus grand.",
            ),
            Mistake(
                "Genou avant qui rentre", "Il perd son alignement : garde-le au-dessus du pied."
            ),
            Mistake(
                "Buste penché ou qui se balance", "Tu perds l'équilibre et le travail des cuisses."
            ),
        ),
    ),
    "Leg curl": Guide(
        focus="Ramène les talons vers les fesses avec les ischios, sans coup de bassin.",
        steps=(
            Step("Départ", "Bassin calé, rouleau juste au-dessus du talon, jambes tendues."),
            Step("Flexion · 2 s", "Ramène les talons vers les fesses, contracte 1 s en haut."),
            Step("Retour · 3 s", "Redescends lentement, sans lâcher le poids."),
        ),
        do=(
            "Hanches plaquées sur le siège ou le banc",
            "Règle la machine à ta taille",
        ),
        avoid=(
            Mistake("Bassin qui se soulève", "Tu triches avec le dos : baisse la charge."),
            Mistake(
                "Poids lâché au retour", "Tu perds la moitié de l'effet : contrôle la descente."
            ),
            Mistake(
                "Charge trop lourde", "L'amplitude se réduit : mieux vaut plus léger et complet."
            ),
        ),
    ),
    "Mollets debout": Guide(
        focus="Monte haut sur la pointe des pieds, marque une pause, descends jusqu'à l'étirement.",
        steps=(
            Step(
                "Départ",
                "Pointes des pieds sur la plateforme, talons dans le vide, genoux presque tendus.",
            ),
            Step("Montée · 1 s", "Monte le plus haut possible, pause 1 s en haut."),
            Step("Descente · 3 s", "Redescends lentement jusqu'à étirer le mollet."),
        ),
        do=(
            "Pieds parallèles, orteils vers l'avant",
            "Épaules basses, buste stable",
        ),
        avoid=(
            Mistake("Petits rebonds", "Tu utilises l'élan du tendon, pas le muscle : sans rebond."),
            Mistake("Genoux qui plient", "Les cuisses font le travail à la place des mollets."),
            Mistake("Amplitude courte", "Le mollet travaille moins : va jusqu'à l'étirement."),
        ),
    ),
    "Crunch poulie": Guide(
        focus="Ce sont les abdos qui enroulent le buste, pas les bras.",
        steps=(
            Step("Départ", "À genoux sous la poulie, corde contre le front, hanches fixes."),
            Step(
                "Descente · 2 s", "Enroule le dos : le nombril va vers le bassin, coudes immobiles."
            ),
            Step("Retour · 3 s", "Remonte lentement en gardant la tension."),
        ),
        do=(
            "Souffle en descendant, contracte 1 s en bas",
            "Bassin immobile",
        ),
        avoid=(
            Mistake("Tirer avec les bras", "Les bras prennent le travail : coudes fixes."),
            Mistake(
                "Plier aux hanches",
                "Ce sont les fléchisseurs de hanche qui travaillent, pas les abdos : arrondis le dos.",
            ),
            Mistake("Remonter d'un coup", "La tension disparaît : contrôle le retour."),
        ),
    ),
    "Relevés de jambes": Guide(
        focus="Enroule le bassin vers l'avant : ne balance pas les jambes.",
        steps=(
            Step("Départ", "Suspendu bras tendus, épaules tirées vers le bas."),
            Step(
                "Montée · 2 s", "Monte les genoux (ou les jambes tendues) en basculant le bassin."
            ),
            Step("Descente · 3 s", "Redescends sans élan, jusqu'à bras tendus."),
        ),
        do=("Prise serrée, épaules actives",),
        avoid=(
            Mistake(
                "Se balancer", "L'élan fait le travail : marque un arrêt entre chaque répétition."
            ),
            Mistake(
                "Cambrer le bas du dos", "Le bas du dos est comprimé : garde le bassin enroulé."
            ),
            Mistake("Lâcher les épaules", "Tu te suspends aux articulations : épaules basses."),
        ),
    ),
    "Russian twist": Guide(
        focus="Tourne la cage thoracique, pas seulement les bras.",
        steps=(
            Step("Départ", "Assis, buste incliné en arrière, dos long, pieds au sol."),
            Step("Rotation · 1 s", "Tourne le buste d'un côté, regard sur les mains, pause 1 s."),
            Step("Retour · 1 s", "Reviens au centre, puis tourne de l'autre côté."),
        ),
        do=("Décolle les pieds seulement quand c'est facile",),
        avoid=(
            Mistake(
                "Balancer les bras sans tourner",
                "Les obliques ne travaillent pas : tourne les épaules.",
            ),
            Mistake("Dos arrondi", "La colonne est sous tension : redresse la poitrine."),
            Mistake("Aller vite", "L'élan remplace les muscles : rotation contrôlée."),
        ),
    ),
    "Dead bug": Guide(
        focus="Le bas du dos reste plaqué au sol, du début à la fin.",
        steps=(
            Step("Départ", "Sur le dos, bras tendus vers le plafond, genoux à 90°."),
            Step(
                "Extension · 3 s",
                "Étends le bras et la jambe opposés, en soufflant, ventre rentré.",
            ),
            Step("Retour · 2 s", "Reviens au départ, puis change de côté."),
        ),
        do=("Pousse le bas du dos vers le sol",),
        avoid=(
            Mistake("Cambrer le dos", "Le bas du dos décolle : réduis l'amplitude."),
            Mistake(
                "Aller vite ou retenir sa respiration",
                "Le ventre se relâche : souffle en étendant.",
            ),
            Mistake("Laisser tomber la jambe", "Elle reste au-dessus du sol, sans le toucher."),
        ),
    ),
    "Gainage": Guide(
        focus="Corps aligné de la tête aux talons, fessiers et ventre serrés.",
        steps=(
            Step("Position", "Coudes sous les épaules, avant-bras à plat, pieds serrés."),
            Step(
                "Tenir", "Serre les fessiers, rentre le ventre, respire normalement, regard au sol."
            ),
            Step(
                "Arrêter", "Arrête dès que le bassin monte ou descend : mieux vaut court et propre."
            ),
        ),
        do=("Nuque dans le prolongement du dos",),
        avoid=(
            Mistake("Bassin qui monte", "Les abdos ne travaillent plus."),
            Mistake("Ventre qui s'affaisse", "Le bas du dos se creuse : serre fessiers et ventre."),
            Mistake("Retenir sa respiration", "Tu te fatigues plus vite : respire."),
        ),
    ),
    "Gainage latéral": Guide(
        focus="Bassin haut : le corps forme une ligne droite de côté.",
        steps=(
            Step("Position", "Sur un avant-bras, coude sous l'épaule, pieds empilés."),
            Step(
                "Tenir",
                "Pousse la hanche vers le plafond : épaules, hanches et chevilles alignées.",
            ),
            Step("Changer", "Fais la même durée de l'autre côté."),
        ),
        do=("Bras libre le long du corps ou sur la hanche",),
        avoid=(
            Mistake("Hanche qui descend", "Le corps s'affaisse et l'effet disparaît."),
            Mistake("Buste qui bascule", "Tu perds l'alignement : reste de profil."),
            Mistake("Faire un seul côté", "Déséquilibre : fais les deux."),
        ),
    ),
}
