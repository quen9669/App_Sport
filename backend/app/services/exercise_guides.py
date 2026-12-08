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
    "Squat avant": Guide(
        focus="Coudes hauts et buste droit : la barre reste sur les épaules, tu descends droit comme dans un ascenseur.",
        steps=(
            Step(
                "Départ",
                "Barre sur l'avant des épaules, coudes pointés devant, pieds à largeur d'épaules.",
            ),
            Step(
                "Descente · 3 s",
                "Descends droit en gardant les coudes hauts, jusqu'aux cuisses parallèles.",
            ),
            Step("Montée · 1 s", "Pousse le sol et remonte d'un coup, coudes toujours hauts."),
        ),
        do=("Ventre serré, regard devant",),
        avoid=(
            Mistake("Coudes qui tombent", "La barre roule vers l'avant et le dos s'arrondit."),
            Mistake("Buste qui se penche", "Le dos encaisse la charge à la place des cuisses."),
            Mistake("Talons qui décollent", "Le poids part sur l'avant des pieds, reste à plat."),
        ),
    ),
    "Squat gobelet": Guide(
        focus="Un haltère contre la poitrine, buste droit : descends entre tes jambes, coudes à l'intérieur des genoux.",
        steps=(
            Step(
                "Départ",
                "Haltère tenu à deux mains contre la poitrine, pieds un peu plus larges que les épaules.",
            ),
            Step(
                "Descente · 3 s", "Descends droit, les coudes passent entre les genoux, dos droit."
            ),
            Step("Montée · 1 s", "Pousse le sol avec tout le pied et remonte."),
        ),
        do=("Garde l'haltère collé à toi",),
        avoid=(
            Mistake("Dos arrondi", "Le bas du dos est sollicité : redresse la poitrine."),
            Mistake(
                "Genoux qui rentrent",
                "Mauvais alignement : pousse-les vers l'extérieur avec les coudes.",
            ),
            Mistake("Talons qui décollent", "L'équilibre part vers l'avant : reste à plat."),
        ),
    ),
    "Squat au poids du corps": Guide(
        focus="Même geste que le squat, sans charge : apprends à garder le dos droit et les talons au sol.",
        steps=(
            Step("Départ", "Pieds à largeur d'épaules, bras tendus devant toi pour l'équilibre."),
            Step(
                "Descente · 3 s",
                "Fesses en arrière, genoux dans l'axe des pieds, cuisses parallèles.",
            ),
            Step("Montée · 1 s", "Pousse le sol et remonte, ventre serré."),
        ),
        do=("Regard droit devant",),
        avoid=(
            Mistake("Dos arrondi", "Le bas du dos travaille à la place des cuisses."),
            Mistake(
                "Genoux qui rentrent", "Ils perdent leur alignement : pousse-les vers l'extérieur."
            ),
            Mistake("Talons qui décollent", "Tu bascules vers l'avant : garde le pied à plat."),
        ),
    ),
    "Fentes bulgares": Guide(
        focus="Le poids reste sur la jambe avant : le pied arrière sert seulement d'appui.",
        steps=(
            Step("Départ", "Pied arrière sur le banc, pied avant assez loin devant, buste droit."),
            Step(
                "Descente · 3 s",
                "Fléchis le genou avant jusqu'à la cuisse parallèle, genou dans l'axe du pied.",
            ),
            Step(
                "Montée · 1 s",
                "Pousse dans le talon avant pour remonter. Fais tous les reps d'un côté, puis l'autre.",
            ),
        ),
        do=("Fais les deux jambes, même nombre de reps",),
        avoid=(
            Mistake("Pied avant trop près du banc", "Le genou part loin devant et souffre."),
            Mistake("Buste penché en avant", "Tu perds l'équilibre et le travail des cuisses."),
            Mistake(
                "Genou avant qui rentre", "Il perd son alignement : garde-le au-dessus du pied."
            ),
        ),
    ),
    "Belt squat": Guide(
        focus="Pousse le sol avec tout le pied : la ceinture charge le bassin, le dos reste libre.",
        steps=(
            Step(
                "Départ", "Ceinture réglée sur le bassin, pieds sur les plateformes, buste droit."
            ),
            Step("Descente · 3 s", "Fléchis les genoux jusqu'aux cuisses parallèles."),
            Step("Montée · 1 s", "Pousse le sol et remonte sans verrouiller les genoux."),
        ),
        do=("Mains sur les poignées, dos droit",),
        avoid=(
            Mistake("Dos arrondi", "Le bas du dos s'arrondit : réduis la profondeur."),
            Mistake("Genoux qui rentrent", "Mauvais alignement : pousse-les vers l'extérieur."),
            Mistake(
                "Genoux verrouillés en haut",
                "L'articulation encaisse la charge : garde-les légèrement fléchis.",
            ),
        ),
    ),
    "Hack squat": Guide(
        focus="Dos collé au dossier, pousse avec tout le pied sans verrouiller les genoux.",
        steps=(
            Step("Départ", "Dos et épaules calés, pieds à largeur d'épaules sur la plateforme."),
            Step(
                "Descente · 3 s",
                "Fléchis les genoux jusqu'à environ 90° ou un peu plus bas si tu es à l'aise.",
            ),
            Step("Montée · 1 s", "Pousse dans les talons jusqu'à presque tendre."),
        ),
        do=("Souffle en poussant",),
        avoid=(
            Mistake(
                "Bassin qui décolle du dossier",
                "Le bas du dos s'arrondit : arrête la descente avant.",
            ),
            Mistake("Genoux qui rentrent", "Mauvais alignement : pousse-les vers l'extérieur."),
            Mistake(
                "Genoux verrouillés en haut",
                "Ils encaissent toute la charge : garde-les légèrement fléchis.",
            ),
        ),
    ),
    "Montées sur banc": Guide(
        focus="Pousse avec la jambe du dessus, ne te fais pas aider par la jambe du bas.",
        steps=(
            Step("Départ", "Face à un banc stable à hauteur de genou, un pied posé dessus."),
            Step("Montée · 1 s", "Pousse dans le talon du pied posé et monte debout sur le banc."),
            Step(
                "Descente · 3 s",
                "Redescends lentement en contrôlant. Fais tous les reps d'un côté, puis l'autre.",
            ),
        ),
        do=("Buste droit, regard devant",),
        avoid=(
            Mistake("Pousser avec le pied du bas", "La jambe du dessus ne travaille pas assez."),
            Mistake(
                "Banc trop haut", "Le genou se plie trop et le dos s'arrondit : choisis plus bas."
            ),
            Mistake(
                "Se laisser tomber à la descente", "Impact sur le genou : contrôle chaque descente."
            ),
        ),
    ),
    "Presse à cuisses": Guide(
        focus="Pousse la plateforme avec tout le pied, sans verrouiller les genoux en haut.",
        steps=(
            Step("Départ", "Dos et fessiers collés au dossier, pieds à largeur d'épaules."),
            Step("Descente · 3 s", "Fléchis les genoux jusqu'à environ 90°."),
            Step(
                "Poussée · 1 s", "Pousse dans les talons jusqu'à presque tendre, sans verrouiller."
            ),
        ),
        do=("Mains sur les poignées",),
        avoid=(
            Mistake("Bassin qui décolle", "Le bas du dos s'arrondit sous la charge."),
            Mistake("Genoux verrouillés en haut", "L'articulation encaisse toute la charge."),
            Mistake("Genoux qui rentrent", "Mauvais alignement : pousse-les vers l'extérieur."),
        ),
    ),
    "Leg extension": Guide(
        focus="Tends les genoux avec les cuisses, sans élan, et contracte en haut.",
        steps=(
            Step("Départ", "Dos calé, rouleau sur le bas des jambes juste au-dessus des pieds."),
            Step("Extension · 2 s", "Tends les genoux jusqu'en haut, contracte 1 s."),
            Step("Retour · 3 s", "Redescends lentement, sans laisser tomber le poids."),
        ),
        do=("Règle le siège pour que les genoux soient alignés avec l'axe de la machine",),
        avoid=(
            Mistake("Lancer avec élan", "Tu surcharges le genou : mouvement lent et contrôlé."),
            Mistake("Bassin qui se soulève", "Tu triches : baisse la charge."),
            Mistake("Charge trop lourde", "Le genou souffre : mieux vaut plus léger et complet."),
        ),
    ),
    "Leg curl allongé": Guide(
        focus="Ramène les talons vers les fesses avec les ischios, bassin collé au banc.",
        steps=(
            Step(
                "Départ",
                "Allongé sur le ventre, rouleau juste au-dessus des talons, jambes tendues.",
            ),
            Step("Flexion · 2 s", "Ramène les talons vers les fesses, contracte 1 s."),
            Step("Retour · 3 s", "Redescends lentement, sans lâcher le poids."),
        ),
        do=("Hanches plaquées sur le banc",),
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
    "Hip thrust": Guide(
        focus="Pousse les hanches avec les fessiers, menton rentré et côtes basses.",
        steps=(
            Step(
                "Départ",
                "Haut du dos sur le banc, barre sur le bassin (avec une mousse), pieds à plat.",
            ),
            Step(
                "Montée · 1 s",
                "Pousse les talons et lève le bassin jusqu'à aligner genoux, bassin et épaules.",
            ),
            Step(
                "Descente · 3 s",
                "Redescends lentement sans toucher le sol de façon brusque. Serre les fessiers en haut.",
            ),
        ),
        do=("Menton rentré, regard devant",),
        avoid=(
            Mistake(
                "Cambrer le bas du dos en haut",
                "Le bas du dos fait le mouvement à la place des fessiers : côtes basses.",
            ),
            Mistake("Genoux qui rentrent", "Mauvais alignement : pousse-les vers l'extérieur."),
            Mistake("Pieds trop loin", "Les ischios prennent le relais : approche les talons."),
        ),
    ),
    "Pont fessier": Guide(
        focus="Serre les fessiers en haut : le bassin monte, le bas du dos reste neutre.",
        steps=(
            Step("Départ", "Allongé sur le dos, genoux fléchis, pieds à plat à largeur de bassin."),
            Step("Montée · 1 s", "Pousse dans les talons et lève le bassin jusqu'à l'alignement."),
            Step("Descente · 3 s", "Redescends lentement, vertèbre par vertèbre."),
        ),
        do=("Contracte 1 s en haut",),
        avoid=(
            Mistake("Cambrer le bas du dos", "Le bas du dos travaille à la place des fessiers."),
            Mistake(
                "Pousser sur les orteils", "Les ischios prennent le relais : appuie sur les talons."
            ),
            Mistake(
                "Genoux qui s'écartent ou rentrent", "Mauvais alignement : garde-les dans l'axe."
            ),
        ),
    ),
    "Mollets assis": Guide(
        focus="Monte haut, pause, descends jusqu'à l'étirement : mouvement lent.",
        steps=(
            Step("Départ", "Assis, genoux sous le coussin, pointes de pieds sur la plateforme."),
            Step("Montée · 1 s", "Monte les talons le plus haut possible, pause 1 s."),
            Step("Descente · 3 s", "Redescends lentement jusqu'à étirer le mollet."),
        ),
        do=("Pieds parallèles, orteils vers l'avant",),
        avoid=(
            Mistake("Petits rebonds", "Tu utilises le tendon, pas le muscle : sans rebond."),
            Mistake("Amplitude courte", "Le mollet travaille moins : va jusqu'à l'étirement."),
            Mistake(
                "Charge trop lourde", "L'amplitude se perd : mieux vaut plus léger et complet."
            ),
        ),
    ),
    "Développé couché": Guide(
        focus="Omoplates serrées et pieds au sol : la barre descend au milieu de la poitrine et monte droit.",
        steps=(
            Step(
                "Départ",
                "Allongé, omoplates serrées vers le bas, pieds à plat au sol, barre au-dessus des épaules.",
            ),
            Step(
                "Descente · 3 s",
                "Descends la barre au milieu de la poitrine, coudes à environ 45° du corps.",
            ),
            Step("Poussée · 1 s", "Pousse la barre vers le haut en gardant les poignets droits."),
        ),
        do=("Fais-toi aider par un pareur sur les séries lourdes",),
        avoid=(
            Mistake(
                "Fesses qui décollent du banc",
                "Le bas du dos se cambre excessivement : pieds bien calés.",
            ),
            Mistake("Coudes écartés à 90°", "L'épaule encaisse : rapproche-les à 45°."),
            Mistake("Rebond sur la poitrine", "Risque de blessure : touche sans rebondir."),
            Mistake(
                "Poignets cassés",
                "Les poignets souffrent : barre dans le prolongement de l'avant-bras.",
            ),
        ),
    ),
    "Développé couché haltères": Guide(
        focus="Omoplates serrées, haltères en arc de cercle : descends bas puis pousse vers le plafond.",
        steps=(
            Step(
                "Départ",
                "Allongé, omoplates serrées, haltères au-dessus de la poitrine, paumes vers l'avant.",
            ),
            Step(
                "Descente · 3 s",
                "Descends les haltères sur les côtés de la poitrine, coudes à environ 45°.",
            ),
            Step("Poussée · 1 s", "Pousse vers le haut en rapprochant légèrement les haltères."),
        ),
        do=("Pose les haltères sur les cuisses pour t'installer",),
        avoid=(
            Mistake("Coudes très écartés", "L'épaule encaisse : rapproche-les à 45°."),
            Mistake(
                "Descendre trop bas",
                "L'épaule est en tension excessive : arrête à hauteur de poitrine.",
            ),
            Mistake("Dos qui se cambre trop", "Le bas du dos est comprimé : pieds bien au sol."),
        ),
    ),
    "Développé incliné haltères": Guide(
        focus="Banc incliné modéré : haltères poussés vers le haut de la poitrine, omoplates serrées.",
        steps=(
            Step(
                "Départ",
                "Banc incliné à environ 30°, omoplates serrées, haltères à hauteur de poitrine.",
            ),
            Step("Descente · 3 s", "Descends les haltères sur les côtés, coudes à 45°."),
            Step("Poussée · 1 s", "Pousse vers le haut en rapprochant les haltères."),
        ),
        do=("Inclinaison 30° (pas plus)",),
        avoid=(
            Mistake(
                "Banc trop incliné", "Ce sont les épaules qui travaillent à la place des pectoraux."
            ),
            Mistake("Coudes écartés", "L'épaule encaisse : rapproche-les."),
            Mistake(
                "Haltères qui partent vers l'avant",
                "L'équilibre se perd : pousse droit vers le plafond.",
            ),
        ),
    ),
    "Développé machine": Guide(
        focus="Dos calé, poignées à hauteur de poitrine : pousse sans décoller les épaules.",
        steps=(
            Step(
                "Départ",
                "Siège réglé pour que les poignées soient à hauteur de poitrine, dos calé.",
            ),
            Step("Poussée · 1 s", "Pousse devant toi sans verrouiller les coudes."),
            Step("Retour · 3 s", "Reviens lentement jusqu'à sentir l'étirement de la poitrine."),
        ),
        do=("Épaules basses, loin des oreilles",),
        avoid=(
            Mistake("Épaules qui montent", "Le haut des trapèzes prend le relais."),
            Mistake(
                "Coudes verrouillés", "L'articulation encaisse la charge : reste légèrement fléchi."
            ),
            Mistake("Lâcher la charge au retour", "Tu perds le travail : contrôle."),
        ),
    ),
    "Pec deck": Guide(
        focus="Les bras font un arc de cercle : rapproche les coudes devant la poitrine sans tirer avec les mains.",
        steps=(
            Step("Départ", "Dos calé, coudes à hauteur des épaules, avant-bras sur les coussins."),
            Step("Fermeture · 2 s", "Rapproche les coudes devant la poitrine, contracte 1 s."),
            Step("Retour · 3 s", "Rouvre lentement sans dépasser la ligne des épaules."),
        ),
        do=("Poitrine ouverte, épaules basses",),
        avoid=(
            Mistake("Épaules qui avancent", "L'épaule est sollicitée à la place des pectoraux."),
            Mistake("Ouvrir trop loin en arrière", "L'épaule est étirée de façon excessive."),
            Mistake("Charge trop lourde", "Tu tires avec les bras : mieux vaut plus léger."),
        ),
    ),
    "Écarté à la poulie": Guide(
        focus="Bras légèrement fléchis, mouvement en arc : rapproche les mains comme pour serrer un arbre.",
        steps=(
            Step(
                "Départ",
                "Debout entre les poulies, un pas devant, buste légèrement penché, bras ouverts un peu fléchis.",
            ),
            Step(
                "Fermeture · 2 s", "Rapproche les mains devant toi en arc de cercle, contracte 1 s."
            ),
            Step("Retour · 3 s", "Reviens lentement jusqu'à sentir l'étirement de la poitrine."),
        ),
        do=("Coudes légèrement fléchis tout le long",),
        avoid=(
            Mistake("Plier et tendre les coudes", "Ça devient un développé : garde l'angle fixe."),
            Mistake("Aller trop loin en arrière", "L'épaule est en tension excessive."),
            Mistake("Se balancer", "L'élan remplace les pectoraux."),
        ),
    ),
    "Écarté haltères": Guide(
        focus="Bras légèrement fléchis, ouvre en arc de cercle sans descendre sous la ligne des épaules.",
        steps=(
            Step(
                "Départ",
                "Allongé, haltères au-dessus de la poitrine, bras légèrement fléchis, paumes face à face.",
            ),
            Step(
                "Descente · 3 s",
                "Ouvre les bras en arc jusqu'à sentir l'étirement, sans descendre sous les épaules.",
            ),
            Step("Montée · 1 s", "Referme en arc, comme pour serrer un arbre."),
        ),
        do=("Charge légère",),
        avoid=(
            Mistake("Plier et tendre les coudes", "Ça devient un développé : garde l'angle fixe."),
            Mistake(
                "Descendre trop bas",
                "L'épaule est en tension excessive : arrête au niveau de la poitrine.",
            ),
            Mistake(
                "Charge trop lourde", "Le risque de blessure à l'épaule augmente : reste léger."
            ),
        ),
    ),
    "Pompes": Guide(
        focus="Corps gainé comme une planche : descends la poitrine, les coudes à 45°.",
        steps=(
            Step(
                "Départ",
                "Mains sous les épaules, corps aligné de la tête aux talons, ventre et fessiers serrés.",
            ),
            Step(
                "Descente · 2 s", "Descends la poitrine vers le sol, coudes à environ 45° du corps."
            ),
            Step("Montée · 1 s", "Repousse le sol jusqu'à bras tendus."),
        ),
        do=("Regard au sol, nuque neutre",),
        avoid=(
            Mistake("Bassin qui s'affaisse", "Le bas du dos se creuse : serre ventre et fessiers."),
            Mistake("Coudes écartés à 90°", "L'épaule encaisse : rapproche-les à 45°."),
            Mistake(
                "Amplitude courte", "La poitrine travaille moins : descends jusqu'à frôler le sol."
            ),
        ),
    ),
    "Dips": Guide(
        focus="Descente contrôlée et épaules basses : ne descends pas plus bas que les coudes à 90°.",
        steps=(
            Step(
                "Départ",
                "Bras tendus sur les barres, épaules basses, buste légèrement penché pour les pectoraux.",
            ),
            Step("Descente · 3 s", "Fléchis les coudes jusqu'à environ 90°, pas plus."),
            Step("Poussée · 1 s", "Repousse jusqu'à bras presque tendus."),
        ),
        do=("Épaules loin des oreilles",),
        avoid=(
            Mistake("Descendre trop bas", "L'épaule est en tension excessive : arrête à 90°."),
            Mistake("Épaules qui montent aux oreilles", "Tu perds la stabilité de l'épaule."),
            Mistake("Se balancer", "L'élan remplace le muscle."),
        ),
    ),
    "Soulevé de terre": Guide(
        focus="Dos plat et barre collée aux jambes : pousse le sol, hanches et épaules montent ensemble. Charge légère pour apprendre.",
        steps=(
            Step(
                "Départ",
                "Pieds sous la barre, mains à l'extérieur des jambes, dos plat, poitrine haute, ventre serré.",
            ),
            Step(
                "Montée · 1 s",
                "Pousse le sol avec les jambes, la barre glisse contre les jambes, hanches et épaules montent ensemble.",
            ),
            Step(
                "Descente · 3 s",
                "Recule les hanches, descends la barre en contrôle le long des jambes.",
            ),
        ),
        do=("Prends ta respiration et serre le ventre avant de tirer",),
        avoid=(
            Mistake(
                "Dos arrondi",
                "La colonne encaisse la charge : arrête la série si tu n'arrives pas à garder le dos plat.",
            ),
            Mistake("Barre loin des jambes", "Elle tire sur le dos : garde-la collée."),
            Mistake(
                "Hanches qui montent avant les épaules",
                "Le dos fait tout le travail : pousse le sol.",
            ),
            Mistake("Tirer d'un coup sec", "Risque pour le dos : monte la tension avant de lever."),
        ),
    ),
    "Tractions": Guide(
        focus="Épaules basses et poitrine vers la barre : monte avec le dos, pas en balançant.",
        steps=(
            Step(
                "Départ",
                "Suspendu bras tendus, prise un peu plus large que les épaules, épaules basses.",
            ),
            Step(
                "Montée · 1 s",
                "Tire les coudes vers le bas jusqu'à passer le menton au-dessus de la barre.",
            ),
            Step("Descente · 3 s", "Redescends lentement jusqu'à bras tendus."),
        ),
        do=("Serre les omoplates avant de tirer",),
        avoid=(
            Mistake(
                "Se balancer ou donner un élan", "Le dos ne travaille plus : mouvement contrôlé."
            ),
            Mistake(
                "Épaules qui remontent vers les oreilles",
                "L'épaule est mal protégée : garde-les basses.",
            ),
            Mistake("Demi-amplitude", "Le dos travaille moins : va jusqu'aux bras tendus."),
        ),
    ),
    "Tractions supination": Guide(
        focus="Comme les tractions, paumes vers toi : coudes vers le bas, biceps et dos ensemble.",
        steps=(
            Step("Départ", "Suspendu paumes vers toi, mains largeur d'épaules, épaules basses."),
            Step(
                "Montée · 1 s",
                "Tire les coudes vers les hanches jusqu'à passer le menton au-dessus de la barre.",
            ),
            Step("Descente · 3 s", "Redescends lentement jusqu'à bras tendus."),
        ),
        do=("Serre les omoplates avant de tirer",),
        avoid=(
            Mistake("Se balancer", "L'élan remplace les muscles."),
            Mistake("Descente incomplète", "Le dos travaille moins : va jusqu'aux bras tendus."),
            Mistake(
                "Coudes qui partent en avant",
                "Les biceps prennent tout : tire les coudes vers le bas.",
            ),
        ),
    ),
    "Rowing barre": Guide(
        focus="Dos plat, buste penché à 45° : tire la barre vers le bas du ventre, coudes près du corps.",
        steps=(
            Step(
                "Départ",
                "Penché à 45°, genoux légèrement fléchis, dos plat, barre devant les genoux.",
            ),
            Step(
                "Tirage · 1 s",
                "Tire la barre vers le bas du ventre, coudes près du corps, omoplates serrées.",
            ),
            Step("Descente · 3 s", "Redescends en contrôle, dos toujours plat."),
        ),
        do=("Regard au sol devant toi",),
        avoid=(
            Mistake("Dos arrondi", "La colonne encaisse la charge : charge plus légère."),
            Mistake("Se redresser pour tirer", "L'élan remplace le dos : buste fixe."),
            Mistake("Coudes écartés", "Le haut du dos travaille moins : garde-les près du corps."),
        ),
    ),
    "Rowing haltère": Guide(
        focus="Dos plat parallèle au sol : tire le coude vers la hanche, pas la main vers l'épaule.",
        steps=(
            Step("Départ", "Une main et un genou sur le banc, dos plat, haltère bras tendu."),
            Step(
                "Tirage · 1 s",
                "Tire le coude vers la hanche, omoplate serrée. Fais tous les reps d'un côté.",
            ),
            Step(
                "Descente · 3 s", "Redescends lentement jusqu'au bras tendu, puis change de côté."
            ),
        ),
        do=("Nuque dans le prolongement du dos",),
        avoid=(
            Mistake("Tourner le buste", "L'élan remplace le dos : buste parallèle au sol."),
            Mistake("Tirer avec le biceps", "Le dos travaille moins : tire avec le coude."),
            Mistake("Lâcher la descente", "Tu perds la moitié du travail : contrôle."),
        ),
    ),
    "Tirage vertical": Guide(
        focus="Poitrine sortie, coudes vers le bas : tire la barre vers le haut de la poitrine, pas derrière la nuque.",
        steps=(
            Step(
                "Départ",
                "Assis, cuisses calées, prise large, bras tendus, buste légèrement incliné en arrière.",
            ),
            Step(
                "Tirage · 1 s", "Tire la barre vers le haut de la poitrine en abaissant les coudes."
            ),
            Step("Retour · 3 s", "Remonte lentement jusqu'aux bras tendus."),
        ),
        do=("Épaules basses",),
        avoid=(
            Mistake("Tirer derrière la nuque", "L'épaule est en position à risque."),
            Mistake("Se pencher en arrière pour tirer", "L'élan remplace le dos."),
            Mistake("Épaules qui remontent", "Les trapèzes prennent le relais : garde-les basses."),
        ),
    ),
    "Tirage poitrine prise serrée": Guide(
        focus="Coudes près du corps : tire la poignée vers le haut de la poitrine, buste fixe.",
        steps=(
            Step("Départ", "Assis, cuisses calées, poignée étroite, bras tendus."),
            Step("Tirage · 1 s", "Tire vers le haut de la poitrine, coudes près du corps."),
            Step("Retour · 3 s", "Remonte lentement jusqu'aux bras tendus."),
        ),
        do=("Poitrine sortie, épaules basses",),
        avoid=(
            Mistake("Se pencher en arrière", "L'élan remplace le dos."),
            Mistake("Épaules qui remontent", "Les trapèzes prennent le relais."),
            Mistake("Retour incomplet", "Le dos travaille moins : va jusqu'aux bras tendus."),
        ),
    ),
    "Tirage horizontal": Guide(
        focus="Dos droit et poitrine haute : tire la poignée vers le ventre en serrant les omoplates.",
        steps=(
            Step(
                "Départ", "Assis, pieds calés, genoux légèrement fléchis, dos droit, bras tendus."
            ),
            Step(
                "Tirage · 1 s",
                "Tire la poignée vers le ventre, omoplates serrées, coudes près du corps.",
            ),
            Step("Retour · 3 s", "Reviens lentement jusqu'aux bras tendus, sans arrondir le dos."),
        ),
        do=("Poitrine ouverte",),
        avoid=(
            Mistake("Balancer le buste", "L'élan remplace le dos."),
            Mistake("Dos arrondi au retour", "La colonne encaisse : garde le dos droit."),
            Mistake("Épaules aux oreilles", "Les trapèzes prennent le relais : garde-les basses."),
        ),
    ),
    "Pull-over poulie": Guide(
        focus="Bras presque tendus : abaisse la barre en arc avec le dos, pas avec les triceps.",
        steps=(
            Step(
                "Départ",
                "Debout face à la poulie haute, bras tendus devant, léger pas en avant, ventre gainé.",
            ),
            Step(
                "Descente · 2 s", "Abaisse la barre en arc vers les cuisses, bras presque tendus."
            ),
            Step("Retour · 3 s", "Remonte lentement en gardant la tension."),
        ),
        do=("Buste légèrement penché, dos plat",),
        avoid=(
            Mistake("Plier les coudes", "Les triceps prennent le travail : bras presque tendus."),
            Mistake("Se pencher et arrondir", "Le bas du dos est sollicité."),
            Mistake("Charge trop lourde", "L'amplitude se perd : mieux vaut plus léger."),
        ),
    ),
    "Lombaires au banc": Guide(
        focus="Monte jusqu'à l'alignement, pas plus haut : le mouvement vient des hanches et du dos.",
        steps=(
            Step(
                "Départ",
                "Hanches calées sur le coussin, corps dans l'alignement des jambes, bras croisés sur la poitrine.",
            ),
            Step("Descente · 2 s", "Descends le buste lentement, dos droit."),
            Step("Montée · 1 s", "Remonte jusqu'à l'alignement du corps et serre les fessiers."),
        ),
        do=("Regard vers le sol",),
        avoid=(
            Mistake("Se cambrer en haut", "Le bas du dos est comprimé : arrête à l'alignement."),
            Mistake("Aller vite avec élan", "Les lombaires travaillent mal : mouvement lent."),
            Mistake("Charge trop lourde", "Le dos s'arrondit : commence sans charge."),
        ),
    ),
    "Rowing inversé": Guide(
        focus="Corps gainé comme une planche : tire la poitrine vers la barre, coudes près du corps.",
        steps=(
            Step(
                "Départ",
                "Sous la barre, prise un peu plus large que les épaules, corps aligné, talons au sol.",
            ),
            Step("Tirage · 1 s", "Tire la poitrine vers la barre, omoplates serrées."),
            Step("Descente · 3 s", "Redescends lentement jusqu'aux bras tendus."),
        ),
        do=("Ventre et fessiers serrés",),
        avoid=(
            Mistake("Bassin qui s'affaisse", "Le bas du dos se creuse : serre ventre et fessiers."),
            Mistake("Amplitude courte", "Le dos travaille moins : va jusqu'à toucher la barre."),
            Mistake("Tirer avec le cou", "La nuque se fatigue : garde-la dans l'alignement."),
        ),
    ),
    "Développé militaire": Guide(
        focus="Ventre et fessiers serrés : pousse la barre droit au-dessus de la tête sans cambrer.",
        steps=(
            Step(
                "Départ",
                "Debout, barre sur le haut de la poitrine, coudes un peu devant, ventre et fessiers serrés.",
            ),
            Step(
                "Poussée · 1 s",
                "Pousse la barre droit au-dessus de la tête, tête qui passe en avant à la fin.",
            ),
            Step("Descente · 3 s", "Redescends la barre en contrôle sur le haut de la poitrine."),
        ),
        do=("Regard devant",),
        avoid=(
            Mistake(
                "Cambrer le bas du dos", "La colonne est comprimée : serre ventre et fessiers."
            ),
            Mistake("Barre qui part devant", "L'équilibre se perd : trajet vertical."),
            Mistake("Aider avec les jambes", "C'est un autre exercice : reste stable."),
        ),
    ),
    "Développé épaules haltères": Guide(
        focus="Poids bien au-dessus des épaules : pousse droit, dos calé et poitrine haute.",
        steps=(
            Step(
                "Départ",
                "Assis dos calé, haltères à hauteur des épaules, coudes sous les poignets.",
            ),
            Step("Poussée · 1 s", "Pousse droit vers le haut sans claquer les haltères."),
            Step("Descente · 3 s", "Redescends lentement à hauteur des oreilles."),
        ),
        do=("Ventre serré, dos calé",),
        avoid=(
            Mistake("Dos qui se cambre", "Le bas du dos est comprimé : garde le dos au dossier."),
            Mistake(
                "Coudes très en arrière", "L'épaule est en tension : coudes légèrement devant."
            ),
            Mistake("Claquer les haltères en haut", "Impact inutile : arrête avant."),
        ),
    ),
    "Développé épaules machine": Guide(
        focus="Dos calé, poussée droite vers le haut sans verrouiller les coudes.",
        steps=(
            Step(
                "Départ", "Siège réglé pour que les poignées soient à hauteur d'épaules, dos calé."
            ),
            Step("Poussée · 1 s", "Pousse vers le haut sans verrouiller les coudes."),
            Step("Retour · 3 s", "Redescends lentement jusqu'à hauteur des épaules."),
        ),
        do=("Épaules loin des oreilles",),
        avoid=(
            Mistake("Dos qui se cambre", "Le bas du dos est comprimé : garde le dos au dossier."),
            Mistake("Coudes verrouillés", "L'articulation encaisse : reste légèrement fléchi."),
            Mistake("Lâcher la descente", "Tu perds le travail : contrôle."),
        ),
    ),
    "Développé Arnold": Guide(
        focus="Rotation lente des poignets pendant la montée : garde le dos calé et la charge légère.",
        steps=(
            Step("Départ", "Assis, haltères devant la poitrine, paumes vers toi, coudes devant."),
            Step("Poussée · 2 s", "Pousse vers le haut en tournant les paumes vers l'avant."),
            Step("Descente · 3 s", "Redescends en inversant la rotation, lentement."),
        ),
        do=("Charge légère pour apprendre",),
        avoid=(
            Mistake(
                "Rotation trop rapide", "L'épaule est sollicitée de façon brusque : mouvement lent."
            ),
            Mistake("Dos qui se cambre", "Le bas du dos est comprimé : garde le dos calé."),
            Mistake("Charge trop lourde", "La technique se perd : plus léger."),
        ),
    ),
    "Élévations latérales": Guide(
        focus="Charge légère : lève avec les épaules, coudes légèrement fléchis, jusqu'à l'horizontale.",
        steps=(
            Step(
                "Départ",
                "Debout, haltères le long du corps, coudes légèrement fléchis, ventre serré.",
            ),
            Step(
                "Montée · 2 s",
                "Lève les bras sur les côtés jusqu'à l'horizontale, coudes un peu plus hauts que les mains.",
            ),
            Step("Descente · 3 s", "Redescends lentement, sans te balancer."),
        ),
        do=("Charge légère : l'épaule est petite",),
        avoid=(
            Mistake("Balancer le buste", "L'élan remplace le muscle : charge plus légère."),
            Mistake("Monter au-dessus de l'horizontale", "Les trapèzes prennent le relais."),
            Mistake("Épaules aux oreilles", "Les trapèzes prennent le relais : épaules basses."),
        ),
    ),
    "Élévations frontales": Guide(
        focus="Charge légère : lève jusqu'à l'horizontale, sans balancer le buste.",
        steps=(
            Step("Départ", "Debout, haltères devant les cuisses, ventre serré."),
            Step("Montée · 2 s", "Lève les bras devant toi jusqu'à l'horizontale."),
            Step("Descente · 3 s", "Redescends lentement."),
        ),
        do=("Charge légère",),
        avoid=(
            Mistake("Balancer le buste", "L'élan remplace le muscle."),
            Mistake(
                "Monter plus haut que les épaules",
                "L'épaule est en tension : arrête à l'horizontale.",
            ),
            Mistake("Coudes verrouillés", "L'articulation encaisse : légèrement fléchis."),
        ),
    ),
    "Oiseau": Guide(
        focus="Dos plat, buste penché : ouvre les bras en arc avec l'arrière des épaules, charge légère.",
        steps=(
            Step(
                "Départ",
                "Buste penché à 45° dos plat, haltères sous la poitrine, coudes un peu fléchis.",
            ),
            Step("Montée · 2 s", "Ouvre les bras sur les côtés jusqu'à l'horizontale."),
            Step("Descente · 3 s", "Redescends lentement."),
        ),
        do=("Regard au sol",),
        avoid=(
            Mistake("Balancer le buste", "L'élan remplace le muscle."),
            Mistake("Dos arrondi", "La colonne est sollicitée : dos plat."),
            Mistake("Charge trop lourde", "Les trapèzes prennent le relais : plus léger."),
        ),
    ),
    "Oiseau machine": Guide(
        focus="Poitrine contre le dossier : ouvre les bras vers l'arrière sans pousser avec le dos.",
        steps=(
            Step(
                "Départ",
                "Assis face au dossier, poitrine contre le coussin, bras devant, poignées à hauteur d'épaules.",
            ),
            Step(
                "Ouverture · 2 s", "Ouvre les bras vers l'arrière jusqu'à l'alignement des épaules."
            ),
            Step("Retour · 3 s", "Reviens lentement sans lâcher."),
        ),
        do=("Épaules basses",),
        avoid=(
            Mistake("Se pencher en arrière", "L'élan remplace le muscle."),
            Mistake("Épaules qui remontent", "Les trapèzes prennent le relais."),
            Mistake("Aller trop loin en arrière", "L'épaule est en tension excessive."),
        ),
    ),
    "Face pull": Guide(
        focus="Tire vers le visage, coudes hauts, et sépare les mains à la fin : bon pour la posture.",
        steps=(
            Step(
                "Départ", "Poulie haute, corde tenue à deux mains, bras tendus, un pas en arrière."
            ),
            Step(
                "Tirage · 2 s", "Tire la corde vers le visage, coudes hauts, en écartant les mains."
            ),
            Step("Retour · 3 s", "Reviens lentement bras tendus."),
        ),
        do=("Charge légère, mouvement propre",),
        avoid=(
            Mistake("Coudes qui tombent", "Le dos travaille mal : coudes hauts."),
            Mistake("Se pencher en arrière", "L'élan remplace le muscle."),
            Mistake("Charge trop lourde", "L'épaule compense : plus léger."),
        ),
    ),
    "Rotation externe élastique": Guide(
        focus="Coude collé au corps : tourne l'avant-bras vers l'extérieur, lentement, charge très légère.",
        steps=(
            Step("Départ", "Debout, coude plié à 90° collé au corps, élastique dans la main."),
            Step("Rotation · 2 s", "Tourne l'avant-bras vers l'extérieur, le coude reste collé."),
            Step("Retour · 3 s", "Reviens lentement sans lâcher la tension."),
        ),
        do=("Si tu as mal à l'épaule, arrête et demande l'avis d'un professionnel",),
        avoid=(
            Mistake("Coude qui s'écarte du corps", "Le muscle visé ne travaille plus."),
            Mistake("Tension trop forte", "L'épaule compense : élastique plus léger."),
            Mistake("Mouvement rapide", "Le contrôle se perd : mouvement lent."),
        ),
    ),
    "Rotation externe": Guide(
        focus="Allongé sur le côté, coude collé : tourne l'avant-bras vers le haut avec un petit haltère.",
        steps=(
            Step(
                "Départ",
                "Allongé sur le côté, coude plié à 90° collé au corps, petit haltère en main.",
            ),
            Step("Montée · 2 s", "Tourne l'avant-bras vers le haut, le coude reste collé."),
            Step("Descente · 3 s", "Redescends lentement."),
        ),
        do=("Charge très légère. Douleur : arrête et demande un avis",),
        avoid=(
            Mistake("Coude qui décolle", "Le muscle visé ne travaille plus."),
            Mistake("Charge trop lourde", "L'épaule compense : plus léger."),
            Mistake("Mouvement rapide", "Le contrôle se perd : mouvement lent."),
        ),
    ),
    "Rotation interne poulie": Guide(
        focus="Coude collé au corps : tire la poignée vers le ventre, charge légère et mouvement lent.",
        steps=(
            Step("Départ", "Debout de côté à la poulie, coude plié à 90° collé au corps."),
            Step("Rotation · 2 s", "Tire la poignée vers le ventre, le coude reste collé."),
            Step("Retour · 3 s", "Reviens lentement."),
        ),
        do=("Charge légère. Douleur : arrête et demande un avis",),
        avoid=(
            Mistake("Coude qui s'écarte", "Le muscle visé ne travaille plus."),
            Mistake("Tourner le buste", "L'élan remplace le muscle."),
            Mistake("Charge trop lourde", "L'épaule compense : plus léger."),
        ),
    ),
    "Écartement d'élastique": Guide(
        focus="Bras tendus devant : écarte l'élastique jusqu'à la poitrine, omoplates serrées.",
        steps=(
            Step(
                "Départ",
                "Debout, bras tendus devant à hauteur d'épaules, élastique tendu entre les mains.",
            ),
            Step(
                "Écartement · 2 s",
                "Écarte les bras sur les côtés jusqu'à la poitrine, omoplates serrées.",
            ),
            Step("Retour · 3 s", "Reviens lentement sans lâcher la tension."),
        ),
        do=("Épaules basses",),
        avoid=(
            Mistake("Épaules qui remontent", "Les trapèzes prennent le relais."),
            Mistake("Cambrer le dos", "Le bas du dos compense : ventre serré."),
            Mistake("Retour rapide", "Tu perds la moitié de l'effet : contrôle."),
        ),
    ),
    "Shrugs barre": Guide(
        focus="Monte les épaules droit vers les oreilles, sans rouler : pause en haut.",
        steps=(
            Step("Départ", "Debout, barre devant les cuisses, bras tendus, ventre serré."),
            Step("Montée · 1 s", "Monte les épaules vers les oreilles, pause 1 s."),
            Step("Descente · 3 s", "Redescends lentement."),
        ),
        do=("Bras tendus, regard devant",),
        avoid=(
            Mistake("Rouler les épaules", "Mouvement inutile pour l'articulation."),
            Mistake("Plier les coudes", "Les bras travaillent à la place des trapèzes."),
            Mistake("Charge trop lourde", "L'amplitude se perd : plus léger."),
        ),
    ),
    "Shrugs haltères": Guide(
        focus="Monte les épaules droit vers les oreilles, sans rouler : pause en haut.",
        steps=(
            Step("Départ", "Debout, haltères le long du corps, bras tendus."),
            Step("Montée · 1 s", "Monte les épaules vers les oreilles, pause 1 s."),
            Step("Descente · 3 s", "Redescends lentement."),
        ),
        do=("Bras tendus, regard devant",),
        avoid=(
            Mistake("Rouler les épaules", "Mouvement inutile pour l'articulation."),
            Mistake("Plier les coudes", "Les bras travaillent à la place des trapèzes."),
            Mistake("Charge trop lourde", "L'amplitude se perd : plus léger."),
        ),
    ),
    "Curl biceps": Guide(
        focus="Coudes collés au corps : monte les haltères en contractant le biceps, sans balancer le dos.",
        steps=(
            Step(
                "Départ", "Debout, haltères le long du corps, coudes collés, paumes vers l'avant."
            ),
            Step("Montée · 1 s", "Plie les coudes pour monter les haltères vers les épaules."),
            Step("Descente · 3 s", "Redescends lentement jusqu'aux bras tendus."),
        ),
        do=("Épaules basses, dos droit",),
        avoid=(
            Mistake("Balancer le dos", "L'élan remplace le biceps : charge plus légère."),
            Mistake("Coudes qui avancent", "Le travail passe aux épaules."),
            Mistake("Descente rapide", "Tu perds la moitié de l'effet : contrôle."),
        ),
    ),
    "Curl barre": Guide(
        focus="Coudes collés au corps : monte la barre en contractant le biceps, sans balancer le dos.",
        steps=(
            Step(
                "Départ",
                "Debout, barre devant les cuisses, mains largeur d'épaules, coudes collés.",
            ),
            Step("Montée · 1 s", "Plie les coudes pour monter la barre vers les épaules."),
            Step("Descente · 3 s", "Redescends lentement jusqu'aux bras tendus."),
        ),
        do=("Épaules basses, dos droit",),
        avoid=(
            Mistake("Balancer le dos", "L'élan remplace le biceps : charge plus légère."),
            Mistake("Coudes qui avancent", "Le travail passe aux épaules."),
            Mistake("Poignets cassés", "Les poignets souffrent : garde-les dans l'alignement."),
        ),
    ),
    "Curl marteau": Guide(
        focus="Paumes face à face : monte l'haltère comme un marteau, coudes collés au corps.",
        steps=(
            Step("Départ", "Debout, haltères le long du corps, paumes face à face, coudes collés."),
            Step(
                "Montée · 1 s",
                "Plie les coudes pour monter vers les épaules, paumes toujours face à face.",
            ),
            Step("Descente · 3 s", "Redescends lentement."),
        ),
        do=("Épaules basses, dos droit",),
        avoid=(
            Mistake("Balancer le dos", "L'élan remplace le biceps."),
            Mistake("Coudes qui avancent", "Le travail passe aux épaules."),
            Mistake("Descente rapide", "Tu perds la moitié de l'effet : contrôle."),
        ),
    ),
    "Curl pupitre": Guide(
        focus="Bras calés sur le pupitre : monte sans décoller les coudes, descends complètement.",
        steps=(
            Step(
                "Départ",
                "Bras posés sur le pupitre, aisselles contre le haut, bras presque tendus.",
            ),
            Step("Montée · 1 s", "Plie les coudes pour monter la barre vers les épaules."),
            Step(
                "Descente · 3 s", "Redescends lentement sans verrouiller complètement les coudes."
            ),
        ),
        do=("Ne tends pas brutalement en bas",),
        avoid=(
            Mistake(
                "Tendre brutalement en bas",
                "Tension forte sur le tendon du biceps : descends en contrôle.",
            ),
            Mistake("Coudes qui décollent", "Le biceps travaille moins : garde les bras calés."),
            Mistake("Charge trop lourde", "Tu balances le dos : plus léger."),
        ),
    ),
    "Extension triceps à la poulie": Guide(
        focus="Coudes collés au corps : pousse vers le bas en tendant les bras, sans te pencher.",
        steps=(
            Step(
                "Départ",
                "Debout face à la poulie haute, coudes collés, avant-bras à l'horizontale.",
            ),
            Step("Poussée · 1 s", "Tends les bras vers le bas, contracte 1 s."),
            Step("Retour · 3 s", "Remonte lentement jusqu'à l'horizontale."),
        ),
        do=("Épaules basses",),
        avoid=(
            Mistake("Coudes qui s'écartent", "Les épaules prennent le relais : garde-les collés."),
            Mistake("Se pencher sur la barre", "Le dos compense : buste droit."),
            Mistake("Retour rapide", "Tu perds la moitié de l'effet : contrôle."),
        ),
    ),
    "Extension triceps corde": Guide(
        focus="Coudes collés au corps : tends les bras vers le bas et écarte la corde en bas.",
        steps=(
            Step(
                "Départ",
                "Debout face à la poulie haute, corde en main, coudes collés, avant-bras à l'horizontale.",
            ),
            Step(
                "Poussée · 1 s",
                "Tends les bras vers le bas et écarte la corde à la fin, contracte 1 s.",
            ),
            Step("Retour · 3 s", "Remonte lentement jusqu'à l'horizontale."),
        ),
        do=("Épaules basses",),
        avoid=(
            Mistake("Coudes qui s'écartent", "Les épaules prennent le relais."),
            Mistake("Se pencher sur la corde", "Le dos compense : buste droit."),
            Mistake("Retour rapide", "Tu perds la moitié de l'effet : contrôle."),
        ),
    ),
    "Barre au front": Guide(
        focus="Coudes fixes pointés vers le plafond : fléchis seulement les avant-bras, charge raisonnable.",
        steps=(
            Step("Départ", "Allongé, barre au-dessus de la poitrine, bras tendus, coudes fixes."),
            Step(
                "Descente · 3 s",
                "Fléchis les coudes pour descendre la barre vers le front, coudes fixes.",
            ),
            Step("Montée · 1 s", "Tends les bras sans bouger les coudes."),
        ),
        do=("Un pareur est utile sur les séries lourdes",),
        avoid=(
            Mistake("Coudes qui s'écartent", "L'épaule compense : garde-les serrés."),
            Mistake(
                "Barre qui descend sur le crâne",
                "Risque de blessure : descends vers le front en contrôle.",
            ),
            Mistake("Charge trop lourde", "Le coude souffre : plus léger."),
        ),
    ),
    "Dips banc": Guide(
        focus="Dos proche du banc, épaules basses : descends jusqu'à 90° maximum.",
        steps=(
            Step("Départ", "Mains sur le banc derrière toi, bras tendus, fesses devant le banc."),
            Step("Descente · 3 s", "Fléchis les coudes jusqu'à 90° maximum."),
            Step("Poussée · 1 s", "Repousse jusqu'aux bras presque tendus."),
        ),
        do=("Épaules basses",),
        avoid=(
            Mistake("Descendre trop bas", "L'épaule est en tension excessive : arrête à 90°."),
            Mistake("S'éloigner du banc", "L'épaule encaisse : reste proche."),
            Mistake("Coudes écartés", "L'épaule souffre : garde-les parallèles."),
        ),
    ),
    "Développé serré": Guide(
        focus="Mains un peu plus étroites que les épaules : coudes près du corps, la barre descend vers le bas de la poitrine.",
        steps=(
            Step(
                "Départ",
                "Allongé, omoplates serrées, mains largeur d'épaules, barre au-dessus de la poitrine.",
            ),
            Step("Descente · 3 s", "Descends vers le bas de la poitrine, coudes près du corps."),
            Step("Poussée · 1 s", "Pousse droit en tendant les bras."),
        ),
        do=("Pareur conseillé sur les séries lourdes",),
        avoid=(
            Mistake("Mains trop proches", "Les poignets souffrent : largeur d'épaules."),
            Mistake("Coudes écartés", "Le triceps travaille moins : garde-les près du corps."),
            Mistake("Fesses qui décollent", "Le bas du dos se cambre : pieds calés."),
        ),
    ),
    "Crunch": Guide(
        focus="Enroule les épaules vers le bassin : mouvement court, nuque détendue.",
        steps=(
            Step("Départ", "Allongé sur le dos, genoux fléchis, mains près des tempes."),
            Step(
                "Montée · 2 s",
                "Enroule les épaules vers le bassin en soufflant, décolle seulement le haut du dos.",
            ),
            Step("Retour · 3 s", "Redescends lentement sans relâcher le ventre."),
        ),
        do=("Regard au plafond",),
        avoid=(
            Mistake("Tirer sur la nuque", "La nuque souffre : mains légères."),
            Mistake(
                "Se redresser en entier",
                "Les fléchisseurs de hanche prennent le relais : mouvement court.",
            ),
            Mistake("Aller vite", "L'élan remplace les abdos."),
        ),
    ),
    "Mountain climbers": Guide(
        focus="Corps gainé en pompe : ramène les genoux vers la poitrine avec un rythme régulier.",
        steps=(
            Step("Départ", "Position de pompe, mains sous les épaules, corps aligné."),
            Step("Alterner · 1 s", "Ramène un genou vers la poitrine puis l'autre, en rythme."),
            Step("Fin", "Arrête si le bassin monte ou si le dos se creuse."),
        ),
        do=("Épaules au-dessus des mains",),
        avoid=(
            Mistake("Bassin qui monte", "Les abdos ne travaillent plus : bassin bas."),
            Mistake("Dos qui se creuse", "Le bas du dos souffre : serre ventre et fessiers."),
            Mistake("Mains trop avancées", "Les poignets souffrent : sous les épaules."),
        ),
    ),
    "Roue abdominale": Guide(
        focus="Dos rond léger et abdos serrés : roule vers l'avant sans creuser le dos. Exercice difficile : commence court.",
        steps=(
            Step("Départ", "À genoux, mains sur la roue, dos légèrement arrondi, ventre serré."),
            Step(
                "Aller · 3 s", "Roule vers l'avant en gardant le ventre serré, sans creuser le dos."
            ),
            Step("Retour · 2 s", "Reviens en tirant avec les abdos."),
        ),
        do=("Amplitude courte pour commencer",),
        avoid=(
            Mistake("Dos qui se creuse", "Le bas du dos souffre : arrête avant."),
            Mistake("Aller trop loin", "Tu perds le contrôle : amplitude courte."),
            Mistake("Retour avec les bras", "Les abdos ne travaillent pas : tire avec le ventre."),
        ),
    ),
    "Kettlebell swing": Guide(
        focus="Mouvement de hanches, pas de bras : pousse les hanches vers l'avant, la kettlebell monte seule.",
        steps=(
            Step("Départ", "Pieds largeur d'épaules, kettlebell devant, dos plat."),
            Step("Descente", "Recule les hanches, balance la kettlebell entre les jambes."),
            Step(
                "Poussée · 1 s",
                "Pousse les hanches vers l'avant d'un coup : la kettlebell monte à hauteur de poitrine.",
            ),
        ),
        do=("Fessiers serrés en haut",),
        avoid=(
            Mistake("Soulever avec les bras", "Le mouvement vient des hanches."),
            Mistake("Dos arrondi", "La colonne encaisse : dos plat."),
            Mistake(
                "Plier les genoux comme en squat",
                "Tu perds la puissance des hanches : seules les hanches reculent.",
            ),
        ),
    ),
    "Marche du fermier": Guide(
        focus="Corps droit et épaules basses : marche à pas réguliers avec une charge lourde dans chaque main.",
        steps=(
            Step("Départ", "Ramasse les charges avec le dos plat, debout, épaules basses."),
            Step("Marche", "Marche à petits pas réguliers en gardant le buste droit."),
            Step("Fin", "Pose les charges en contrôle, dos plat."),
        ),
        do=("Ventre serré, regard devant",),
        avoid=(
            Mistake("Épaules qui montent", "Les trapèzes se fatiguent : épaules basses."),
            Mistake("Buste qui penche d'un côté", "Charges mal réparties : garde le corps droit."),
            Mistake("Lâcher les charges", "Risque de blessure : pose en contrôle."),
        ),
    ),
    "Squat guidé (Smith)": Guide(
        focus="Pieds un peu devant la barre : descends droit, dos droit.",
        steps=(
            Step(
                "Départ", "Barre sur les trapèzes, pieds un peu devant la barre, largeur d'épaules."
            ),
            Step("Descente · 3 s", "Descends droit jusqu'aux cuisses parallèles."),
            Step("Montée · 1 s", "Pousse le sol et remonte, sans verrouiller les genoux."),
        ),
        do=("Pense à bien enclencher les crochets de sécurité",),
        avoid=(
            Mistake("Pieds trop reculés", "Le genou part trop en avant : avance les pieds."),
            Mistake("Dos arrondi", "Le bas du dos encaisse : ventre serré."),
            Mistake("Genoux qui rentrent", "Mauvais alignement : pousse-les vers l'extérieur."),
        ),
    ),
    "Fentes à la barre": Guide(
        focus="Buste droit, barre stable : grand pas, genou arrière vers le sol sans le poser.",
        steps=(
            Step("Départ", "Barre sur les trapèzes, grand pas en avant, buste droit."),
            Step("Descente · 3 s", "Fléchis les deux genoux, genou arrière vers le sol."),
            Step("Montée · 1 s", "Pousse dans le talon avant pour remonter."),
        ),
        do=("Fais les deux jambes",),
        avoid=(
            Mistake("Pas trop court", "Le genou avant part loin devant : fais un pas plus grand."),
            Mistake("Genou avant qui rentre", "Il perd son alignement."),
            Mistake("Buste penché", "L'équilibre se perd."),
        ),
    ),
    "Abducteurs machine": Guide(
        focus="Dos calé : écarte les genoux sans élan, contracte et reviens lentement.",
        steps=(
            Step("Départ", "Assis dos calé, genoux contre les coussins, bassin plaqué."),
            Step("Ouverture · 2 s", "Écarte les genoux contre la résistance, contracte 1 s."),
            Step("Retour · 3 s", "Reviens lentement."),
        ),
        do=("Dos collé au dossier",),
        avoid=(
            Mistake("Se pencher en avant", "Le dos s'arrondit."),
            Mistake("Aller vite", "L'élan remplace le muscle."),
            Mistake("Charge trop lourde", "L'amplitude se réduit : plus léger."),
        ),
    ),
    "Adducteurs machine": Guide(
        focus="Dos calé : rapproche les genoux sans élan, contracte et reviens lentement.",
        steps=(
            Step("Départ", "Assis dos calé, genoux ouverts contre les coussins, bassin plaqué."),
            Step("Fermeture · 2 s", "Rapproche les genoux, contracte 1 s."),
            Step("Retour · 3 s", "Reviens lentement sans laisser claquer la charge."),
        ),
        do=("Règle l'écartement pour rester confortable",),
        avoid=(
            Mistake(
                "Écart de départ trop grand", "L'adducteur est trop étiré : règle plus étroit."
            ),
            Mistake("Aller vite", "L'élan remplace le muscle."),
            Mistake("Charge trop lourde", "Risque de blessure : plus léger."),
        ),
    ),
    "Soulevé de terre sumo": Guide(
        focus="Pieds écartés, dos plat : pousse le sol, hanches et épaules montent ensemble. Charge légère pour apprendre.",
        steps=(
            Step(
                "Départ",
                "Pieds très écartés, pointes ouvertes, mains à l'intérieur des genoux, dos plat, poitrine haute.",
            ),
            Step(
                "Montée · 1 s",
                "Pousse le sol, genoux vers l'extérieur, hanches et épaules montent ensemble.",
            ),
            Step("Descente · 3 s", "Reviens lentement en contrôlant la barre le long des jambes."),
        ),
        do=("Ventre serré avant de tirer",),
        avoid=(
            Mistake("Dos arrondi", "La colonne encaisse : arrête si tu ne gardes pas le dos plat."),
            Mistake("Genoux qui rentrent", "Mauvais alignement : pousse-les vers l'extérieur."),
            Mistake("Barre loin des jambes", "Elle tire sur le dos : garde-la collée."),
        ),
    ),
    "Good morning": Guide(
        focus="Charge très légère : penche le buste dos plat en reculant les fesses, genoux à peine fléchis.",
        steps=(
            Step(
                "Départ", "Barre sur les trapèzes, pieds largeur d'épaules, genoux à peine fléchis."
            ),
            Step(
                "Descente · 3 s",
                "Recule les fesses et penche le buste dos plat jusqu'à sentir l'étirement des ischios.",
            ),
            Step("Montée · 1 s", "Pousse les hanches vers l'avant et redresse-toi."),
        ),
        do=("Charge très légère",),
        avoid=(
            Mistake("Dos arrondi", "La colonne encaisse : dos plat."),
            Mistake("Charge trop lourde", "Risque pour le dos : charge très légère."),
            Mistake("Plier les genoux comme en squat", "Les ischios ne travaillent plus."),
        ),
    ),
    "Extension lombaire inversée": Guide(
        focus="Monte les jambes jusqu'à l'alignement du corps, sans cambrer le dos.",
        steps=(
            Step(
                "Départ", "Allongé sur le ventre sur la machine, hanches au bord, jambes tendues."
            ),
            Step("Montée · 2 s", "Monte les jambes tendues jusqu'à l'alignement du corps."),
            Step("Descente · 3 s", "Redescends lentement."),
        ),
        do=("Serre les fessiers en haut",),
        avoid=(
            Mistake("Cambrer le bas du dos", "Le bas du dos est comprimé : arrête à l'alignement."),
            Mistake("Balancer les jambes", "L'élan remplace le muscle."),
            Mistake("Charge trop lourde", "Le dos souffre : plus léger."),
        ),
    ),
    "Rowing barre en T": Guide(
        focus="Dos plat, poitrine haute : tire la barre vers le ventre, coudes près du corps.",
        steps=(
            Step(
                "Départ",
                "Pieds de chaque côté de la barre, buste penché dos plat, genoux légèrement fléchis.",
            ),
            Step("Tirage · 1 s", "Tire vers le ventre, omoplates serrées, coudes près du corps."),
            Step("Descente · 3 s", "Redescends lentement, dos toujours plat."),
        ),
        do=("Regard au sol",),
        avoid=(
            Mistake("Dos arrondi", "La colonne encaisse : charge plus légère."),
            Mistake("Se redresser pour tirer", "L'élan remplace le dos."),
            Mistake("Coudes écartés", "Le dos travaille moins."),
        ),
    ),
    "Développé couché guidé (Smith)": Guide(
        focus="Omoplates serrées, pieds au sol : la barre guidée descend au milieu de la poitrine.",
        steps=(
            Step(
                "Départ",
                "Allongé, omoplates serrées, pieds à plat, barre au-dessus de la poitrine.",
            ),
            Step("Descente · 3 s", "Descends vers le milieu de la poitrine, coudes à 45°."),
            Step("Poussée · 1 s", "Pousse droit sans verrouiller les coudes."),
        ),
        do=("Enclenche les crochets de sécurité",),
        avoid=(
            Mistake("Fesses qui décollent", "Le bas du dos se cambre : pieds calés."),
            Mistake("Coudes écartés", "L'épaule encaisse : 45°."),
            Mistake("Rebondir sur la poitrine", "Risque de blessure : en contrôle."),
        ),
    ),
    "Curl biceps machine": Guide(
        focus="Bras calés sur le coussin : monte sans décoller les coudes, retour lent.",
        steps=(
            Step("Départ", "Assis, bras posés sur le coussin, bras presque tendus."),
            Step("Montée · 1 s", "Plie les coudes pour monter les poignées vers les épaules."),
            Step("Descente · 3 s", "Redescends lentement sans verrouiller les coudes."),
        ),
        do=("Règle le siège pour que les coudes soient alignés avec l'axe",),
        avoid=(
            Mistake("Coudes qui décollent", "Le biceps travaille moins : bras calés."),
            Mistake("Tendre brutalement", "Tension forte sur le tendon : en contrôle."),
            Mistake("Charge trop lourde", "Tu balances : plus léger."),
        ),
    ),
    "Extension triceps machine": Guide(
        focus="Coudes calés : tends les bras sans décoller les épaules.",
        steps=(
            Step("Départ", "Assis, coudes calés sur les coussins, poignées en main, bras pliés."),
            Step("Poussée · 1 s", "Tends les bras, contracte 1 s."),
            Step("Retour · 3 s", "Reviens lentement jusqu'au bras plié."),
        ),
        do=("Épaules basses",),
        avoid=(
            Mistake("Épaules qui remontent", "Les trapèzes prennent le relais."),
            Mistake("Coudes qui décollent", "Le triceps travaille moins : coudes calés."),
            Mistake("Retour rapide", "Tu perds la moitié de l'effet : contrôle."),
        ),
    ),
    "Machine abdos lestée": Guide(
        focus="Enroule le buste avec les abdos, pas avec les bras : retour lent.",
        steps=(
            Step("Départ", "Assis, dos calé, poignées en main, charge réglée."),
            Step("Enroulement · 2 s", "Enroule le buste vers l'avant en contractant les abdos."),
            Step("Retour · 3 s", "Reviens lentement sans lâcher la charge."),
        ),
        do=("Souffle en enroulant",),
        avoid=(
            Mistake("Tirer avec les bras", "Les abdos ne travaillent pas assez."),
            Mistake("Retour rapide", "La tension disparaît : contrôle."),
            Mistake("Charge trop lourde", "Le dos compense : plus léger."),
        ),
    ),
    "Crunch sur ballon": Guide(
        focus="Dos bien appuyé sur le ballon : enroule le buste en contractant les abdos.",
        steps=(
            Step("Départ", "Dos sur le ballon, pieds au sol, mains près des tempes."),
            Step("Montée · 2 s", "Enroule le buste en contractant les abdos."),
            Step("Retour · 3 s", "Redescends lentement en gardant la tension."),
        ),
        do=("Pieds écartés pour la stabilité",),
        avoid=(
            Mistake("Tirer sur la nuque", "La nuque souffre : mains légères."),
            Mistake("Aller vite", "L'élan remplace les abdos."),
            Mistake("Ballon instable", "Risque de chute : pieds plus larges."),
        ),
    ),
    "Relevés de genoux chaise romaine": Guide(
        focus="Dos collé au dossier : monte les genoux en enroulant le bassin, sans balancer.",
        steps=(
            Step("Départ", "Avant-bras appuyés, dos collé au dossier, jambes pendantes."),
            Step("Montée · 2 s", "Monte les genoux vers la poitrine en enroulant le bassin."),
            Step("Descente · 3 s", "Redescends lentement sans élan."),
        ),
        do=("Épaules basses",),
        avoid=(
            Mistake("Se balancer", "L'élan fait le travail : arrête-toi entre chaque répétition."),
            Mistake("Dos qui se décolle", "Le bas du dos compense : garde-le collé."),
            Mistake("Descente rapide", "La tension disparaît : contrôle."),
        ),
    ),
}
