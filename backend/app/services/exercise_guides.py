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
    advice: str  # one specialist tip (hypertrophy, injury prevention)


GUIDES: dict[str, Guide] = {
    "Squat": Guide(
        focus="Gainage à 360° avant de descendre, descente contrôlée jusqu'à ta profondeur propre, poussée explosive sur tout le pied.",
        steps=(
            Step(
                "Départ",
                "Barre sur les trapèzes, pieds largeur d'épaules (pointes ouvertes 10-30° selon ta hanche), grande inspiration abdominale (bracing 360°).",
            ),
            Step(
                "Descente · 2-3 s",
                "Plie hanches et genoux ensemble, genoux dans l'axe des orteils, descends au moins à la parallèle (ou plus bas si le bas du dos reste neutre).",
            ),
            Step(
                "Montée · 1 s",
                "Pousse le sol sur 3 appuis (talon, base gros et petit orteil), hanches et épaules montent ensemble.",
            ),
        ),
        do=(
            "Pression abdominale à 360° (comme pour encaisser un coup), pas juste « rentrer le ventre »",
            "Les genoux peuvent avancer au-delà des orteils si le talon reste collé",
            "Utilise les barres de sécurité du rack",
        ),
        avoid=(
            Mistake(
                "Dos qui s'arrondit sous charge (butt wink excessif)",
                "Compression discale : arrête la descente juste avant que le bassin bascule.",
            ),
            Mistake(
                "Genoux qui rentrent (valgus)",
                "Stress ligamentaire : pousse-les activement dans l'axe des orteils.",
            ),
            Mistake(
                "Talons qui décollent",
                "Manque de mobilité de cheville : place des cales sous les talons ou utilise des chaussures de squat.",
            ),
            Mistake(
                "Relâcher le gainage en bas",
                "Perte de stabilité lombaire : garde l'air bloqué jusqu'à passer le point dur.",
            ),
        ),
        advice="Hypertrophie : une flexion profonde du genou stimule bien plus les quadriceps. Si tes talons décollent, surélève-les légèrement (cales 1-2 cm) plutôt que de limiter l'amplitude.",
    ),
    "Squat avant": Guide(
        focus="Coudes hauts et buste vertical : la barre repose sur les deltoïdes, pas dans les poignets.",
        steps=(
            Step(
                "Départ",
                "Barre calée sur l'avant des épaules (prise haltéro ou bras croisés), coudes pointés haut devant, bracing 360°.",
            ),
            Step(
                "Descente · 2-3 s",
                "Descends verticalement entre les jambes, genoux dans l'axe des orteils, amplitude maximale sans arrondir le dos.",
            ),
            Step(
                "Montée · 1 s", "Pousse le sol et remonte en poussant les coudes vers le plafond."
            ),
        ),
        do=(
            "Poitrine haute, coudes toujours parallèles au sol",
            "Talon collé au sol (cales utiles si mobilité de cheville limitée)",
        ),
        avoid=(
            Mistake(
                "Coudes qui tombent", "La barre roule vers l'avant et le haut du dos s'arrondit."
            ),
            Mistake(
                "Tenir la charge avec les poignets",
                "Douleurs de poignet : la barre doit reposer sur l'avant des épaules (2-3 doigts suffisent).",
            ),
            Mistake(
                "Talons qui décollent",
                "Perte d'équilibre vers l'avant : surélève légèrement les talons.",
            ),
        ),
        advice="Excellent choix pour les quadriceps avec moins de contrainte lombaire que le squat arrière. La prise bras croisés ou avec sangles est une super option si tes poignets manquent de souplesse.",
    ),
    "Squat gobelet": Guide(
        focus="Haltère collé contre le sternum, buste droit : idéal pour apprendre ou perfectionner une grande amplitude.",
        steps=(
            Step(
                "Départ",
                "Haltère tenu verticalement contre la poitrine, coudes sous l'haltère, pieds légèrement plus larges que les épaules.",
            ),
            Step(
                "Descente · 2-3 s",
                "Descends entre tes jambes, les coudes passent à l'intérieur des genoux, dos neutre.",
            ),
            Step(
                "Montée · 1 s",
                "Pousse sur tout le pied et remonte en contractant les fessiers en haut.",
            ),
        ),
        do=(
            "Garde l'haltère collé à la poitrine (ne le laisse pas s'éloigner)",
            "Bracing abdominal actif",
        ),
        avoid=(
            Mistake(
                "Dos arrondi en bas",
                "Le bas du dos encaisse : redresse la poitrine et limite la profondeur si besoin.",
            ),
            Mistake("Genoux qui rentrent", "Pousse-les dans l'axe des orteils."),
            Mistake(
                "Talons qui décollent", "Utilise une petite cale sous les talons si nécessaire."
            ),
        ),
        advice="Parfait en échauffement technique ou en séries longues (12-20 reps). Limité par la force des bras pour les charges lourdes : passe au squat barre, hack squat ou belt squat pour progresser en charge.",
    ),
    "Squat au poids du corps": Guide(
        focus="Geste propre et contrôlé : sert à maîtriser l'alignement, l'échauffement ou l'endurance musculaire.",
        steps=(
            Step(
                "Départ",
                "Pieds largeur d'épaules, pointes légèrement ouvertes, bras devant pour équilibrer.",
            ),
            Step(
                "Descente · 2-3 s",
                "Plie hanches et genoux en contrôle jusqu'à la profondeur maximale dos neutre.",
            ),
            Step("Montée · 1 s", "Pousse sur tout le pied pour remonter."),
        ),
        do=(
            "Appui réparti sur tout le pied (trépied)",
            "Mouvement fluide, sans rebond brutal en bas",
        ),
        avoid=(
            Mistake("Genoux qui rentrent", "Garde-les alignés avec le 2e/3e orteil."),
            Mistake(
                "Talons qui décollent",
                "Travaille ta mobilité de cheville ou écarte un peu plus les pieds.",
            ),
            Mistake("Aller trop vite", "L'élan réduit le contrôle moteur."),
        ),
        advice="Peu suffisant seul pour l'hypertrophie avancée, sauf en séries très proches de l'échec ou en variantes unilatérales. Excellent pour l'échauffement articulaire.",
    ),
    "Leg press linéaire": Guide(
        focus="Descends le plus bas possible tant que le bassin reste collé au siège, sans jamais hyperétendre les genoux en haut.",
        steps=(
            Step(
                "Départ",
                "Dos et fessiers plaqués au dossier, pieds largeur d'épaules sur la plateforme (plus bas = plus de quadriceps, plus haut = plus de fessiers/ischios).",
            ),
            Step(
                "Descente · 2-3 s",
                "Fléchis les genoux au maximum en gardant les talons posés et le bas du dos collé.",
            ),
            Step(
                "Poussée · 1 s",
                "Pousse avec tout le pied jusqu'à presque tendre, sans verrouiller brutalement.",
            ),
        ),
        do=(
            "Maintiens-toi fermement aux poignées pour plaquer le bassin",
            "Contrôle la fin de descente sans rebond",
        ),
        avoid=(
            Mistake(
                "Bassin qui décolle du siège",
                "Flexion lombaire sous charge = risque discal majeur : arrête la descente juste avant.",
            ),
            Mistake(
                "Hyperextension des genoux en haut",
                "Risque articulaire grave : garde un micro-fléchissement.",
            ),
            Mistake("Talons qui décollent", "Remonte légèrement les pieds sur la plateforme."),
            Mistake("Genoux qui rentrent", "Garde-les dans l'axe des orteils."),
        ),
        advice="Hypertrophie : ne t'arrête pas arbitrairement à 90° si ta mobilité te permet de descendre plus bas dos plaqué. L'étirement profond des quadriceps double presque le stimulus.",
    ),
    "Presse à cuisses": Guide(
        focus="Amplitude profonde sous contrôle, bassin verrouillé au dossier, aucune hyperextension des genoux.",
        steps=(
            Step(
                "Départ",
                "Dos et bassin plaqués, sécurité vérifiée, pieds largeur d'épaules (milieu-bas pour quadriceps, plus haut pour fessiers).",
            ),
            Step(
                "Descente · 2-3 s",
                "Descends les genoux vers les épaules jusqu'à l'étirement maximal sans décoller les fesses.",
            ),
            Step(
                "Poussée · 1 s",
                "Pousse sur tout le pied sans jamais verrouiller brutalement les genoux.",
            ),
        ),
        do=(
            "Tire sur les poignées vers le bas pour ancrer le bassin",
            "Enclenche bien les butées de sécurité",
        ),
        avoid=(
            Mistake(
                "Fesses qui décollent en bas",
                "Danger pour les lombaires sous forte charge : réduis légèrement l'amplitude ou la charge.",
            ),
            Mistake("Genoux verrouillés en hyperextension", "Risque de blessure grave au genou."),
            Mistake(
                "Pousser sur les genoux avec les mains",
                "Masque la vraie force et déséquilibre le buste.",
            ),
        ),
        advice="La presse à 45° permet de surcharger les jambes sans fatigue lombaire. Priorise une amplitude complète et contrôlée plutôt que d'empiler des disques en demi-amplitude.",
    ),
    "Fentes bulgares": Guide(
        focus="80-90 % du poids sur la jambe avant ; ajuste l'inclinaison du buste selon ton objectif (droit = quads, légèrement penché = fessiers).",
        steps=(
            Step(
                "Départ",
                "Cou-de-pied arrière posé sur un banc (pas trop haut : hauteur mi-tibia/genou), pied avant stable.",
            ),
            Step(
                "Descente · 2-3 s",
                "Fléchis le genou avant en contrôle jusqu'à frôler le sol avec le genou arrière. Buste droit (focus quads) ou incliné ~15-20° dos plat (focus fessiers).",
            ),
            Step(
                "Montée · 1 s",
                "Pousse sur tout le pied avant. Fais toutes les reps d'un côté puis change.",
            ),
        ),
        do=(
            "Commence toujours par ta jambe la plus faible",
            "Garde le bassin de face (ne laisse pas la hanche s'affaisser)",
        ),
        avoid=(
            Mistake(
                "Genou avant qui rentre (valgus)",
                "Surcharge le genou : garde-le aligné avec le pied.",
            ),
            Mistake(
                "Banc arrière trop haut",
                "Étire excessivement la hanche arrière et cambre le bas du dos.",
            ),
            Mistake("Pousser fort avec la jambe arrière", "Elle ne sert que d'équilibre."),
        ),
        advice="Un des meilleurs exercices unilatéraux pour l'hypertrophie et la prévention des déséquilibres. L'avancée du genou avant est normale et bénéfique pour les quadriceps si le talon reste au sol.",
    ),
    "Belt squat": Guide(
        focus="Squat lourd sans compression de la colonne : profite de la stabilité pour descendre profondément.",
        steps=(
            Step(
                "Départ",
                "Ceinture placée sur le haut des fessiers/hanches (pas sur les lombaires), pieds stables, buste gainé.",
            ),
            Step(
                "Descente · 2-3 s",
                "Descends profondément genoux dans l'axe des orteils, dos neutre.",
            ),
            Step("Montée · 1 s", "Pousse sur tout le pied sans hyperétendre les genoux."),
        ),
        do=(
            "Mains légèrement posées sur les poignées pour l'équilibre (ne tire pas avec les bras)",
            "Talons bien ancrés",
        ),
        avoid=(
            Mistake(
                "Tirer avec les bras sur les poignées", "Fausse la charge et limite la progression."
            ),
            Mistake("Genoux qui rentrent", "Aligne-les avec les orteils."),
            Mistake("Ceinture trop haute sur la taille", "Inconfort et perte d'alignement."),
        ),
        advice="Idéal pour accumuler du volume lourd sur les jambes quand le bas du dos est déjà fatigué (après un soulevé de terre ou en fin de semaine).",
    ),
    "Hack squat": Guide(
        focus="Dos et bassin collés au dossier, descends en flexion complète de genou pour un étirement maximal des quadriceps.",
        steps=(
            Step(
                "Départ",
                "Épaules calées, dos plaqué, pieds largeur d'épaules plutôt bas sur la plateforme (tant que les talons restent collés).",
            ),
            Step(
                "Descente · 2-3 s",
                "Fléchis les genoux le plus loin possible sans décoller le bassin ni les talons.",
            ),
            Step("Montée · 1 s", "Pousse sur tout le pied sans hyperétendre les genoux en haut."),
        ),
        do=(
            "Utilise les sécurités de la machine",
            "Contrôle la transition en bas (pas de rebond sec)",
        ),
        avoid=(
            Mistake(
                "Bassin qui décolle du dossier",
                "Flexion lombaire sous charge : arrête la descente juste avant.",
            ),
            Mistake("Talons qui se soulèvent", "Avance légèrement les pieds sur la plateforme."),
            Mistake("Hyperextension des genoux en haut", "Garde une légère flexion."),
        ),
        advice="Probablement la meilleure machine existante pour l'hypertrophie pure des quadriceps grâce à la stabilité totale et à la flexion complète du genou.",
    ),
    "Fentes": Guide(
        focus="Mouvement fluide et contrôlé, genou avant dans l'axe du pied, appui stable sur tout le pied avant.",
        steps=(
            Step(
                "Départ",
                "Debout, bassin de face, fais un pas stable (en avant ou en arrière ; les fentes arrière sont souvent plus douces pour les genoux).",
            ),
            Step(
                "Descente · 2 s",
                "Fléchis les deux genoux jusqu'à ce que le genou arrière frôle le sol sans taper.",
            ),
            Step("Montée · 1 s", "Pousse sur le pied avant pour revenir."),
        ),
        do=(
            "Pas légèrement écartés en largeur (sur « deux rails », pas sur une ligne droite) pour la stabilité",
            "Buste droit (quads) ou légèrement penché dos plat (fessiers)",
        ),
        avoid=(
            Mistake("Pieds alignés l'un devant l'autre", "Perte d'équilibre garantie."),
            Mistake("Genou avant qui rentre", "Garde-le aligné avec les orteils."),
            Mistake(
                "Taper le genou arrière au sol", "Risque de choc rotulien : contrôle la descente."
            ),
        ),
        advice="Si tu ressens une gêne au genou sur les fentes avant, passe aux fentes arrière : la décélération est moindre et le contrôle du genou bien meilleur.",
    ),
    "Montées sur banc": Guide(
        focus="Toute la poussée vient de la jambe du haut ; la descente lente est la clé pour protéger le genou.",
        steps=(
            Step(
                "Départ",
                "Face à une box/banc stable (hauteur genou max), pied entier posé dessus, buste légèrement incliné vers l'avant.",
            ),
            Step(
                "Montée · 1 s",
                "Pousse uniquement avec la jambe du dessus (pointe du pied arrière relevée pour ne pas tricher).",
            ),
            Step(
                "Descente · 2-3 s",
                "Redescends lentement en contrôlant le genou dans l'axe du pied.",
            ),
        ),
        do=(
            "Garde le pied arrière en flexion dorsale (orteils relevés) pour t'empêcher de rebondir",
            "Même nombre de reps de chaque côté",
        ),
        avoid=(
            Mistake("Pousser avec la jambe du bas", "Enlève tout le travail de la jambe cible."),
            Mistake(
                "Se laisser tomber à la descente",
                "Perte d'hypertrophie et stress sur le tendon rotulien.",
            ),
            Mistake("Banc trop haut", "Fait basculer le bassin et arrondir le dos."),
        ),
        advice="Excellent exercice de renforcement unilatéral et de rééducation/prévention genou (notamment pour les coureurs et skieurs).",
    ),
    "Leg extension": Guide(
        focus="Mouvement strict sans élan, extension complète contrôlée en haut et étirement complet en bas.",
        steps=(
            Step(
                "Départ",
                "Dossier réglé pour que l'axe de rotation de la machine soit aligné avec l'articulation du genou ; boudin juste au-dessus des chevilles.",
            ),
            Step(
                "Extension · 1-2 s",
                "Tends complètement les genoux sans à-coup, contraction nette 1 s en haut.",
            ),
            Step(
                "Retour · 2-3 s",
                "Redescends lentement jusqu'à l'étirement complet sans laisser claquer les plaques.",
            ),
        ),
        do=(
            "Tire sur les poignées pour garder les fesses collées au siège",
            "Siège légèrement incliné en arrière = meilleur étirement du droit fémoral",
        ),
        avoid=(
            Mistake("Lancer la charge avec élan", "Stress inutile sur le tendon rotulien."),
            Mistake("Fesses qui décollent", "Charge trop lourde : baisse le poids."),
            Mistake("S'arrêter à mi-descente", "Tu perds la zone d'étirement la plus efficace."),
        ),
        advice="Indispensable en complément des squats/presses : c'est le seul mouvement qui sollicite pleinement le droit fémoral (le chef central du quadriceps). Pas dangereux pour un genou sain si contrôlé.",
    ),
    "Leg curl": Guide(
        focus="Bassin bloqué par le coussin de cuisses : la flexion de hanche étire les ischios et booste l'hypertrophie.",
        steps=(
            Step(
                "Départ",
                "Axe du genou aligné avec l'axe de la machine, coussin bien serré sur les cuisses, boudin juste au-dessus des talons.",
            ),
            Step(
                "Flexion · 1-2 s",
                "Ramène les talons le plus loin possible sous le siège, contraction 1 s.",
            ),
            Step(
                "Retour · 2-3 s",
                "Remonte lentement jusqu'à l'extension quasi complète sans lâcher la tension.",
            ),
        ),
        do=(
            "Bloque fermement le boudin de cuisse pour éviter toute triche",
            "Légère flexion du buste en avant possible pour accentuer l'étirement",
        ),
        avoid=(
            Mistake("Lancer le mouvement avec le dos", "Réduis la charge."),
            Mistake(
                "Retour trop rapide",
                "Tu perds le contrôle excentrique (clé contre les claquages d'ischios).",
            ),
            Mistake("Amplitude incomplète en extension", "Étire bien les ischios en haut."),
        ),
        advice="Le leg curl assis génère significativement plus d'hypertrophie des ischios que le leg curl allongé grâce à l'étirement plus important à la hanche.",
    ),
    "Leg curl allongé": Guide(
        focus="Hanches plaquées contre le banc du début à la fin : si les fesses se soulèvent, la charge est trop lourde.",
        steps=(
            Step(
                "Départ",
                "Allongé sur le ventre, genoux juste au bord du banc, boudin au-dessus des talons, hanches pressées dans le banc.",
            ),
            Step(
                "Flexion · 1-2 s",
                "Ramène les talons vers les fesses sans décoller le bassin, pause 1 s en haut.",
            ),
            Step("Retour · 2-3 s", "Redescends lentement jusqu'à l'extension quasi complète."),
        ),
        do=(
            "Contracte légèrement les fessiers et les abdos pour garder le bassin plaqué",
            "Pieds neutres ou légèrement en flexion dorsale",
        ),
        avoid=(
            Mistake(
                "Bassin qui se soulève",
                "Compensation lombaire et réduction du travail des ischios.",
            ),
            Mistake("Poids lâché à la descente", "Risque tendineux et perte de stimulus."),
            Mistake("Hyperextension brutale du genou en bas", "Garde le contrôle."),
        ),
        advice="Complète très bien le leg curl assis et le soulevé de terre roumain. Priorise le contrôle excentrique pour la prévention des blessures aux ischio-jambiers.",
    ),
    "Soulevé de terre roumain": Guide(
        focus="Charnière de hanche pure : pousse les fesses loin en arrière, barre collée aux cuisses, arrête dès que les hanches ne reculent plus.",
        steps=(
            Step(
                "Départ",
                "Debout, barre ou haltères contre les cuisses, genoux légèrement fléchis (15-20°, angle fixe), dos neutre, dorsaux engagés (« serrer des oranges sous les aisselles »).",
            ),
            Step(
                "Descente · 3 s",
                "Pousse les hanches vers l'arrière en gardant la barre collée aux jambes jusqu'à l'étirement maximal des ischios (souvent mi-tibia).",
            ),
            Step(
                "Montée · 1 s", "Pousse les hanches vers l'avant pour revenir droit, sans cambrer."
            ),
        ),
        do=(
            "Arrête la descente dès que tes hanches cessent de reculer (descendre plus bas arrondit le dos)",
            "Sangles de tirage utiles si la prise limite les jambes",
        ),
        avoid=(
            Mistake("Dos qui s'arrondit", "Surcharge discale : réduis l'amplitude ou la charge."),
            Mistake(
                "Barre qui s'éloigne des jambes",
                "Augmente énormément le bras de levier sur les lombaires.",
            ),
            Mistake("Plier de plus en plus les genoux", "Transforme l'exercice en squat."),
            Mistake(
                "Hyperextension lombaire en haut", "Comprime les vertèbres : arrête-toi bien droit."
            ),
        ),
        advice="Exercice roi pour les ischios et les fessiers en position étirée. La majorité des gens n'ont pas besoin de toucher le sol : mi-tibia ou sous les genoux suffit largement si l'étirement est maximal.",
    ),
    "Hip thrust": Guide(
        focus="Pousse les hanches avec les fessiers en gardant les côtes basses et le menton rentré (bascule postérieure du bassin en haut).",
        steps=(
            Step(
                "Départ",
                "Bas des omoplates appuyé sur le banc (hauteur ~40 cm), mousse épaisse sous la barre, tibias verticaux en position haute.",
            ),
            Step(
                "Montée · 1 s",
                "Pousse dans les talons jusqu'à l'alignement genoux-hanches-épaules, serre fort les fessiers 1 s en haut.",
            ),
            Step(
                "Descente · 2-3 s",
                "Redescends en contrôle en basculant le buste d'un seul bloc (pivot sur le banc).",
            ),
        ),
        do=(
            "Regarde droit devant (menton rentré) pour empêcher la cambrure lombaire",
            "Garde les côtes abaissées en haut du mouvement",
        ),
        avoid=(
            Mistake(
                "Cambrer le bas du dos en haut",
                "Les lombaires font le mouvement à la place des fessiers.",
            ),
            Mistake(
                "Pieds trop loin (ischios) ou trop près (quadriceps)",
                "Vise des tibias verticaux en haut.",
            ),
            Mistake("Genoux qui rentrent", "Garde-les alignés avec les orteils."),
        ),
        advice="Complément idéal du squat et du soulevé de terre roumain : il charge les fessiers au maximum en position raccourcie sans fatigue axiale sur la colonne.",
    ),
    "Pont fessier": Guide(
        focus="Bas du dos neutre, pousse dans les talons et contracte les fessiers sans cambrer les lombaires.",
        steps=(
            Step("Départ", "Allongé sur le dos, genoux fléchis, pieds largeur de bassin à plat."),
            Step(
                "Montée · 1 s",
                "Pousse dans les talons pour aligner genoux, bassin et épaules ; contraction 1-2 s en haut.",
            ),
            Step("Descente · 2-3 s", "Redescends en contrôle jusqu'à frôler le sol."),
        ),
        do=(
            "Côtes basses et abdos engagés en haut",
            "Variante unilatérale ou lestée dès que c'est trop facile",
        ),
        avoid=(
            Mistake(
                "Monter trop haut en creusant les lombaires",
                "Douleurs de dos : arrête-toi à l'alignement.",
            ),
            Mistake("Pousser sur les orteils", "Transfère trop sur les ischios/mollets."),
            Mistake("Genoux qui s'écartent ou rentrent", "Garde-les parallèles."),
        ),
        advice="Très bon en activation avant le squat/hip thrust ou en rééducation lombaire. Pour l'hypertrophie, passe vite au hip thrust lesté ou au pont fessier unilatéral.",
    ),
    "Mollets debout": Guide(
        focus="Jambes tendues, pause obligatoire en bas en étirement maximal : pas de rebond sur le tendon d'Achille.",
        steps=(
            Step(
                "Départ",
                "Avant-pieds sur la cale, talons dans le vide, genoux tendus (non hyperétendus), buste gainé.",
            ),
            Step(
                "Montée · 1 s",
                "Monte le plus haut possible sur la base du gros orteil, contrôle 0,5-1 s.",
            ),
            Step(
                "Descente · 2-3 s",
                "Redescends jusqu'à l'étirement maximal et marque une PAUSE de 1-2 s en bas.",
            ),
        ),
        do=(
            "La pause en bas en étirement est la clé n°1 (coupe le rebond élastique du tendon)",
            "Pousse sur l'avant-pied (surtout gros orteil), évite de rouler sur l'extérieur",
        ),
        avoid=(
            Mistake(
                "Petits rebonds rapides en bas",
                "C'est le tendon d'Achille qui travaille, pas le muscle.",
            ),
            Mistake("Plier les genoux", "Réduit l'étirement des gastrocnémiens."),
            Mistake(
                "Amplitude partielle",
                "Charge trop lourde : baisse le poids et va au bout de l'étirement.",
            ),
        ),
        advice="L'entraînement des mollets jambes tendues avec emphase sur l'étirement maximal en bas produit nettement plus de croissance musculaire.",
    ),
    "Mollets assis": Guide(
        focus="Genoux fléchis à 90°, étirement profond avec pause en bas, montée contrôlée sans rebond.",
        steps=(
            Step(
                "Départ",
                "Assis, coussin calé juste au-dessus des genoux, avant-pieds sur la plateforme.",
            ),
            Step("Montée · 1 s", "Monte les talons au maximum, contrôle en haut."),
            Step(
                "Descente · 2-3 s",
                "Descends jusqu'à l'étirement complet et marque une PAUSE de 1-2 s en bas.",
            ),
        ),
        do=(
            "Pause en bas en étirement complet",
            "Pieds droits, poussée équilibrée sur l'avant-pied",
        ),
        avoid=(
            Mistake("Rebonds en bas", "Annule le travail musculaire et irrite le tendon."),
            Mistake("Charge excessive", "Réduit l'amplitude : privilégie l'amplitude totale."),
            Mistake("Décoller les fesses ou se balancer", "Reste stable."),
        ),
        advice="Cible presque uniquement le soléaire (car le genou fléchi détend les gastrocnémiens). Utile en complément, mais les mollets debout ou à la presse restent prioritaires pour le volume.",
    ),
    "Squat guidé (Smith)": Guide(
        focus="Barre guidée = stabilité maximale : avance légèrement les pieds pour cibler les quadriceps en gardant le dos droit.",
        steps=(
            Step(
                "Départ",
                "Barre sur les trapèzes, pieds largeur d'épaules placés 10-20 cm devant la ligne de la barre, bracing 360°.",
            ),
            Step(
                "Descente · 2-3 s",
                "Descends profondément en contrôle, genoux dans l'axe des orteils, dos neutre.",
            ),
            Step("Montée · 1 s", "Pousse sur tout le pied sans hyperétendre les genoux."),
        ),
        do=(
            "Règle toujours les butées basses de sécurité",
            "L'avancée des pieds dépend de la trajectoire de la Smith (verticale vs inclinée)",
        ),
        avoid=(
            Mistake(
                "Pieds trop reculés sous la barre",
                "Fait basculer le buste en avant contre le rail.",
            ),
            Mistake("Dos qui s'arrondit en bas", "Arrête la descente juste avant le butt wink."),
            Mistake("Genoux qui rentrent", "Garde-les dans l'axe des orteils."),
        ),
        advice="Très sous-estimé pour l'hypertrophie : la stabilité du rail permet de pousser très proche de l'échec sur les quadriceps en toute sécurité.",
    ),
    "Fentes à la barre": Guide(
        focus="Trajectoire contrôlée, deux rails pour les pieds, genou arrière vers le sol sans le frapper.",
        steps=(
            Step(
                "Départ",
                "Barre calée sur les trapèzes, gainage fort, fais un pas contrôlé (arrière recommandé pour la stabilité et les genoux).",
            ),
            Step("Descente · 2-3 s", "Fléchis les deux genoux jusqu'à frôler le sol."),
            Step("Montée · 1 s", "Pousse sur le pied avant pour revenir."),
        ),
        do=(
            "Garde les pieds espacés en largeur (stabilité)",
            "Utilise un rack avec sécurités ou passe aux haltères si l'équilibre est précaire",
        ),
        avoid=(
            Mistake("Perdre l'équilibre latéralement", "Pieds trop alignés sur une seule ligne."),
            Mistake("Genou avant qui rentre", "Aligne-le avec le pied."),
            Mistake("Taper le genou au sol", "Contrôle la fin de descente."),
        ),
        advice="Version plus exigeante en équilibre que les haltères ou la Smith. Si l'équilibre limite la charge, les fentes à la Smith ou aux haltères seront plus rentables pour l'hypertrophie.",
    ),
    "Abducteurs machine": Guide(
        focus="Bassin stable, ouverture contrôlée avec contraction en fin de course et retour lent.",
        steps=(
            Step(
                "Départ",
                "Assis (dos calé ou légèrement penché en avant dos plat en tenant les poignées pour accentuer les fessiers), coussins contre l'extérieur des genoux.",
            ),
            Step(
                "Ouverture · 1-2 s",
                "Écarte les genoux au maximum en contrôlant, pause 1 s en ouverture.",
            ),
            Step("Retour · 2-3 s", "Reviens lentement sans laisser les plaques claquer."),
        ),
        do=(
            "Garde le bassin immobile (ne rebondis pas sur le siège)",
            "Séries modérées à longues (12-20 reps)",
        ),
        avoid=(
            Mistake("Donner un à-coup avec le buste", "Baisse la charge."),
            Mistake("Retour brutal", "Perte de tension excentrique."),
            Mistake("Arrondir le dos en te penchant", "Si tu te penches, garde le dos plat."),
        ),
        advice="Bon exercice d'isolation pour le galbe latéral des fessiers et la stabilité du genou/bassin (utile en prévention pour les coureurs).",
    ),
    "Adducteurs machine": Guide(
        focus="Amplitude progressive et contrôle strict : les adducteurs sont puissants mais sensibles aux étirements brusques.",
        steps=(
            Step(
                "Départ",
                "Assis dos calé, règle l'ouverture de départ à un étirement confortable (pas douloureux).",
            ),
            Step("Fermeture · 1-2 s", "Rapproche les genoux en contrôle, contraction 1 s."),
            Step("Retour · 3 s", "Rouvre très lentement jusqu'à l'étirement complet sans à-coup."),
        ),
        do=(
            "Échauffe-toi progressivement avec 1-2 séries légères",
            "Le grand adducteur participe fortement au volume interne de la cuisse",
        ),
        avoid=(
            Mistake(
                "Ouverture de départ trop extrême à froid",
                "Risque d'élongation : augmente l'amplitude progressivement.",
            ),
            Mistake("Lâcher le retour", "Risque de claquage à l'étirement."),
            Mistake("Charge excessive avec à-coups", "Privilégie 10-15 reps très propres."),
        ),
        advice="Souvent négligé alors que le grand adducteur représente une part majeure de la masse des cuisses et protège l'aine (pubalgie).",
    ),
    "Soulevé de terre sumo": Guide(
        focus="Hanches proches de la barre, genoux poussés vers l'extérieur, mets la barre en tension avant de décoller.",
        steps=(
            Step(
                "Départ",
                "Pieds larges, pointes ouvertes (30-45°), tibias verticaux, mains à l'intérieur des genoux, dos neutre, dorsaux serrés, bracing 360°.",
            ),
            Step(
                "Montée · 1 s",
                "« Écarte le sol » avec les pieds, pousse les genoux dehors, barre collée aux tibias.",
            ),
            Step(
                "Descente · 1-2 s",
                "Contrôle la descente en reculant les hanches sans lâcher le dos.",
            ),
        ),
        do=(
            "Prends le « jeu » de la barre (pull the slack) avant de pousser",
            "Repose la barre à l'arrêt complet entre chaque rep si tu débutes",
        ),
        avoid=(
            Mistake(
                "Genoux qui rentrent",
                "Force les hanches et les genoux : pousse-les dans l'axe des orteils.",
            ),
            Mistake("Dos qui s'arrondit", "Arrête la série dès que la posture lâche."),
            Mistake("Hanches qui montent trop vite", "Pousse d'abord avec les jambes."),
        ),
        advice="Moins de contrainte sur les lombaires que le conventionnel, plus de travail sur les adducteurs et quadriceps. Exige une bonne mobilité de hanches.",
    ),
    "Good morning": Guide(
        focus="Charnière de hanche exigeante : barre calée bas sur les trapèzes, charge modérée et contrôle absolu.",
        steps=(
            Step(
                "Départ",
                "Barre sur les trapèzes (en sécurité dans un rack avec barres basses), pieds largeur d'épaules, genoux légèrement fléchis (angle fixe), bracing 360°.",
            ),
            Step(
                "Descente · 3 s",
                "Recule les fesses et penche le buste dos parfaitement neutre jusqu'à l'étirement des ischios.",
            ),
            Step("Montée · 1 s", "Pousse les hanches vers l'avant pour te redresser."),
        ),
        do=(
            "Utilise impérativement les barres de sécurité du rack",
            "Commence léger (barre à vide ou très léger) pour maîtriser le schéma",
        ),
        avoid=(
            Mistake(
                "Dos qui s'arrondit", "Haut risque lombaire vu le bras de levier : arrête avant."
            ),
            Mistake(
                "Barre trop haute sur la nuque",
                "Douleur cervicale : cale-la sur les trapèzes/deltoïdes postérieurs.",
            ),
            Mistake("Aller trop lourd trop tôt", "Privilégie 8-12 reps ultra propres."),
        ),
        advice="Exercice avancé très efficace pour la chaîne postérieure, mais le soulevé de terre roumain offre un stimulus similaire avec un risque bien moindre si tu débutes.",
    ),
    "Développé couché": Guide(
        focus="Omoplates serrées et abaissées, pieds ancrés au sol, trajectoire en léger arc (bas de poitrine → au-dessus des épaules).",
        steps=(
            Step(
                "Départ",
                "Yeux sous la barre, omoplates serrées et basses, légère cambrure naturelle, pieds plaqués au sol, prise ~1,5x largeur d'épaules.",
            ),
            Step(
                "Descente · 2-3 s",
                "Descends la barre en contrôle vers le bas de la poitrine (sternum), coudes à ~45-60° du buste, avant-bras verticaux.",
            ),
            Step(
                "Poussée · 1 s",
                "Pousse en léger arc vers le haut et légèrement vers la tête, sans décoller les épaules du banc.",
            ),
        ),
        do=(
            "Utilise les barres de sécurité ou un pareur sur les séries lourdes",
            "Poignets alignés avec les avant-bras (barre dans la paume, pas dans les doigts)",
        ),
        avoid=(
            Mistake("Coudes écartés à 90°", "Conflit d'épaule : rentre-les à ~45-60°."),
            Mistake(
                "Rebond sur la poitrine",
                "Perte de tension et risque costal : touche légèrement ou pause 0,5 s.",
            ),
            Mistake("Fesses qui décollent", "Surcharge lombaire : ancre les talons/pieds."),
            Mistake("Prise sans pouce (suicide grip)", "Risque de chute de barre."),
        ),
        advice="Pour l'hypertrophie, une légère pause (0,5-1 s) barre posée sur la poitrine supprime le rebond, sécurise l'épaule et maximise la tension en position étirée.",
    ),
    "Développé couché haltères": Guide(
        focus="Profite des haltères pour obtenir un étirement profond et confortable des pectoraux, coudes à ~45°.",
        steps=(
            Step(
                "Départ",
                "Omoplates serrées et basses, pieds au sol, haltères au-dessus de la poitrine, poignets neutres (légèrement orientés à ~30-45°).",
            ),
            Step(
                "Descente · 2-3 s",
                "Descends en contrôle jusqu'à un étirement profond (légèrement sous la ligne de la poitrine si ton épaule est 100 % confortable).",
            ),
            Step(
                "Poussée · 1 s",
                "Pousse vers le haut en rapprochant légèrement les haltères sans les claquer.",
            ),
        ),
        do=(
            "Utilise les genoux pour monter et reposer les haltères en sécurité",
            "Avant-bras verticaux en bas du mouvement",
        ),
        avoid=(
            Mistake("Coudes ouverts à 90°", "Tension excessive sur l'avant de l'épaule."),
            Mistake(
                "Forcer un étirement douloureux",
                "Descends profondément uniquement dans ta zone sans douleur.",
            ),
            Mistake(
                "Lâcher les haltères sur les côtés en fin de série",
                "Risque d'arrachement d'épaule : ramène-les sur les cuisses.",
            ),
        ),
        advice="Souvent supérieur à la barre pour l'hypertrophie des pectoraux grâce à l'amplitude supplémentaire en bas et à la liberté articulaire des épaules/poignets.",
    ),
    "Développé incliné haltères": Guide(
        focus="Banc incliné à 15-30° maximum : assez pour cibler le haut des pecs sans transformer l'exercice en développé épaules.",
        steps=(
            Step(
                "Départ", "Banc réglé à 15-30°, omoplates serrées et basses, pieds ancrés au sol."
            ),
            Step(
                "Descente · 2-3 s",
                "Descends les haltères sur les côtés de la poitrine, coudes à ~45°, jusqu'à un bel étirement contrôlé.",
            ),
            Step(
                "Poussée · 1 s", "Pousse verticalement vers le plafond en convergeant légèrement."
            ),
        ),
        do=(
            "Inclinaison 15-30° (au-delà de 45°, les deltoïdes antérieurs dominent)",
            "Garde les épaules collées au banc en haut",
        ),
        avoid=(
            Mistake("Banc à 45° ou plus", "Diminue le recrutement pectoral au profit des épaules."),
            Mistake("Coudes écartés à 90°", "Protège tes épaules à ~45°."),
            Mistake("Décoller le haut du dos en haut", "Garde la poitrine haute."),
        ),
        advice="L'un des exercices les plus rentables pour développer le haut des pectoraux. Combine-le avec un mouvement horizontal (développé couché ou machine).",
    ),
    "Développé machine": Guide(
        focus="Stabilité maximale : idéal pour pousser proche de l'échec en sécurité avec un étirement contrôlé.",
        steps=(
            Step(
                "Départ",
                "Règle le siège pour que les poignées soient alignées avec le milieu/bas de la poitrine, omoplates collées au dossier.",
            ),
            Step(
                "Poussée · 1 s",
                "Pousse devant toi en gardant les épaules basses et plaquées au dossier.",
            ),
            Step(
                "Retour · 2-3 s",
                "Reviens lentement jusqu'à un étirement confortable des pectoraux.",
            ),
        ),
        do=(
            "Épaules basses, loin des oreilles",
            "Ne laisse pas les plaques claquer entre les répétitions",
        ),
        avoid=(
            Mistake(
                "Siège trop bas (poignées aux épaules)", "Met les épaules en position vulnérable."
            ),
            Mistake("Épaules qui avancent en fin de poussée", "Les pecs perdent la tension."),
            Mistake("Retour trop rapide", "Perte de la phase excentrique."),
        ),
        advice="Grâce à la trajectoire guidée (surtout sur machines convergentes), c'est un outil redoutable pour l'hypertrophie en fin de séance pectoraux.",
    ),
    "Pec deck": Guide(
        focus="Pense à rapprocher tes coudes/biceps devant la poitrine plutôt que tes mains, épaules fixes contre le dossier.",
        steps=(
            Step(
                "Départ",
                "Dos plaqué, poignées réglées pour un étirement confortable (sans douleur antérieure d'épaule), coudes légèrement fléchis et fixes.",
            ),
            Step(
                "Fermeture · 1-2 s",
                "Rapproche les bras en arc de cercle, contraction 1 s devant la poitrine.",
            ),
            Step("Retour · 2-3 s", "Rouvre lentement jusqu'à sentir l'étirement des pecs."),
        ),
        do=(
            "Poitrine haute, épaules basses et collées au dossier",
            "Angle des coudes fixe du début à la fin",
        ),
        avoid=(
            Mistake("Épaules qui s'enroulent vers l'avant", "L'avant de l'épaule prend le relais."),
            Mistake(
                "Réglage trop reculé", "Étirement excessif sur la capsule antérieure de l'épaule."
            ),
            Mistake("Plier les coudes pour tricher", "Transforme l'isolation en développé."),
        ),
        advice="Excellent exercice d'isolation : la résistance reste constante sur toute l'amplitude, y compris en position contractée (contrairement aux écartés haltères).",
    ),
    "Écarté à la poulie": Guide(
        focus="Tension constante du début à la fin : aligne la hauteur des poulies avec les fibres que tu veux cibler.",
        steps=(
            Step(
                "Départ",
                "Poulies réglées à hauteur d'épaules/poitrine (milieu des pecs), un pas en avant stable, buste gainé, coudes légèrement fléchis (angle fixe).",
            ),
            Step(
                "Fermeture · 1-2 s",
                "Rapproche les mains devant le sternum en pensant à serrer les coudes, contraction 1 s.",
            ),
            Step("Retour · 2-3 s", "Rouvre en contrôle jusqu'à un bel étirement des pecs."),
        ),
        do=(
            "Garde le buste stable (ne balance pas d'avant en arrière)",
            "Poulies hautes = bas des pecs ; poulies basses = haut des pecs",
        ),
        avoid=(
            Mistake(
                "Plier et tendre les coudes",
                "Devient un développé : verrouille un léger angle au coude.",
            ),
            Mistake(
                "Laisser les bras partir trop loin derrière les épaules",
                "Risque d'irritation de l'épaule.",
            ),
            Mistake("Charge trop lourde", "Te force à tricher avec le dos."),
        ),
        advice="Meilleur profil de résistance que les écartés haltères car les câbles maintiennent la tension même quand les mains sont rapprochées devant toi.",
    ),
    "Écarté haltères": Guide(
        focus="Charge modérée, coudes légèrement fléchis et fixes : l'intérêt principal est l'étirement contrôlé en bas.",
        steps=(
            Step(
                "Départ",
                "Allongé, omoplates serrées, haltères au-dessus de la poitrine, coudes légèrement fléchis (15-20°), paumes face à face.",
            ),
            Step(
                "Descente · 3 s",
                "Ouvre en arc de cercle jusqu'à sentir un étirement profond des pecs (dans ta zone sans douleur).",
            ),
            Step(
                "Montée · 1 s",
                "Referme en arc jusqu'à ~3/4 de la montée (en haut à la verticale, la tension disparaît).",
            ),
        ),
        do=(
            "Charge légère à modérée : bras de levier long",
            "Garde les épaules abaissées, loin des oreilles",
        ),
        avoid=(
            Mistake("Charge trop lourde", "Risque de blessure au tendon pectoral/épaule."),
            Mistake("Descendre brutalement", "Contrôle total en bas obligatoire."),
            Mistake("Transformer en développé", "Garde l'angle du coude fixe."),
        ),
        advice="En haut du mouvement la gravité ne résiste plus aux pecs : arrête-toi juste avant que les haltères soient verticaux pour garder la tension continue, ou préfère la poulie/pec deck.",
    ),
    "Pompes": Guide(
        focus="Corps rigide comme une planche, coudes à ~45°, poitrine jusqu'au sol pour une amplitude complète.",
        steps=(
            Step(
                "Départ",
                "Mains légèrement plus larges que les épaules, doigts écartés, corps aligné tête-bassin-talons, abdos et fessiers serrés.",
            ),
            Step(
                "Descente · 2 s",
                "Descends en contrôle jusqu'à effleurer le sol avec la poitrine, coudes à ~45°.",
            ),
            Step(
                "Montée · 1 s",
                "Repousse le sol jusqu'à l'extension complète en laissant les omoplates s'écarter légèrement en haut (protraction).",
            ),
        ),
        do=(
            "Poignées de pompes (ou haltères) utiles pour augmenter l'étirement et soulager les poignets",
            "Nuque neutre, regard légèrement devant les mains",
        ),
        avoid=(
            Mistake(
                "Bassin qui s'affaisse", "Creuse les lombaires : serre fort abdos et fessiers."
            ),
            Mistake("Coudes ouverts à 90°", "Stress sur les épaules."),
            Mistake("Demi-amplitude", "Réduit fortement le gain musculaire."),
        ),
        advice="Contrairement au développé couché, les pompes laissent les omoplates bouger librement (excellent pour le dentelé antérieur et la santé de l'épaule). Surélève les mains sur poignées pour un super étirement.",
    ),
    "Dips": Guide(
        focus="Buste légèrement penché en avant pour les pecs, épaules basses, amplitude profonde uniquement si ton épaule est 100 % confortable.",
        steps=(
            Step(
                "Départ",
                "Bras tendus sur barres parallèles (largeur légèrement supérieure aux épaules), épaules abaissées, buste penché ~20-30° vers l'avant.",
            ),
            Step(
                "Descente · 2-3 s",
                "Fléchis les coudes en contrôle jusqu'à au moins 90° (ou légèrement plus bas si aucune douleur antérieure d'épaule).",
            ),
            Step("Poussée · 1 s", "Repousse jusqu'à presque tendre sans relâcher les épaules."),
        ),
        do=(
            "Arrête la descente immédiatement si tu sens un pincement à l'avant de l'épaule",
            "Utilise un élastique d'assistance si tu ne fais pas 6-8 reps propres",
        ),
        avoid=(
            Mistake(
                "Épaules qui montent aux oreilles", "Perte de stabilité scapulaire et pincement."
            ),
            Mistake(
                "Se laisser tomber en bas",
                "Haute contrainte sur la capsule articulaire et le sternum.",
            ),
            Mistake("Se balancer", "Mouvement strict et contrôlé."),
        ),
        advice="Exercice massif pour le bas des pecs et les triceps. Plus tu penches le buste en avant, plus tu cibles les pectoraux ; plus tu restes vertical, plus tu cibles les triceps.",
    ),
    "Développé couché guidé (Smith)": Guide(
        focus="Positionne le banc avec précision pour que la barre touche le bas de la poitrine, coudes à ~45°.",
        steps=(
            Step(
                "Départ",
                "Banc aligné sous la barre, omoplates serrées et basses, pieds au sol, butées de sécurité réglées juste sous la poitrine.",
            ),
            Step(
                "Descente · 2-3 s",
                "Descends la barre en contrôle jusqu'au sternum, légère pause possible.",
            ),
            Step("Poussée · 1 s", "Pousse droit sans décoller les épaules du banc."),
        ),
        do=(
            "Prends le temps de bien placer le banc avant de charger (sinon la barre arrive sur le cou ou le ventre)",
            "Sécurités engagées",
        ),
        avoid=(
            Mistake("Banc mal placé", "Force une trajectoire anormale sur les épaules/poignets."),
            Mistake("Coudes à 90°", "Rapproche-les à ~45°."),
            Mistake("Rebond sur la poitrine", "Contrôle total en bas."),
        ),
        advice="Très efficace pour l'hypertrophie en solo (sans pareur) grâce à la stabilité totale et aux crochets de sécurité.",
    ),
    "Soulevé de terre": Guide(
        focus="Barre au-dessus du milieu du pied, mets la barre en tension avant de tirer, pousse le sol avec les jambes.",
        steps=(
            Step(
                "Départ",
                "Milieu du pied sous la barre, tibias contre la barre, mains à l'extérieur des genoux, dos neutre, dorsaux serrés, bracing 360°.",
            ),
            Step(
                "Montée · 1 s",
                "Mets la barre en tension (« pull the slack »), pousse le sol avec les jambes puis verrouille les hanches en haut sans cambrer.",
            ),
            Step(
                "Descente · 1-2 s",
                "Recule d'abord les hanches, puis plie les genoux une fois la barre passée, pose en contrôle.",
            ),
        ),
        do=(
            "Repose la barre complètement au sol (dead stop) entre chaque rep",
            "Nuque neutre (regarde le sol ~2-3 m devant toi, pas le plafond)",
        ),
        avoid=(
            Mistake(
                "Dos qui s'arrondit sous charge",
                "Surcharge discale : baisse la charge ou arrête la série.",
            ),
            Mistake("Barre loin des tibias/cuisses", "Décuple la tension sur les lombaires."),
            Mistake(
                "Tirer d'un coup sec", "Risque de blessure au dos ou au biceps (en prise inversée)."
            ),
            Mistake("Se cambrer en arrière en haut", "Comprime les lombaires : arrête-toi droit."),
        ),
        advice="Ne force pas une descente ultra-lente de 3 s sur un deadlift lourd (fatigue lombaire excessive) : accompagne la descente en contrôle (1-2 s). Pour l'hypertrophie pure du dos/ischios, le RDL et les rowings sont souvent plus rentables.",
    ),
    "Tractions": Guide(
        focus="Départ en étirement contrôlé (épaules actives), initie en abaissant les épaules puis tire les coudes vers les hanches.",
        steps=(
            Step(
                "Départ",
                "Prise pronation légèrement plus large que les épaules, bras tendus, épaules légèrement étirées mais contrôlées.",
            ),
            Step(
                "Montée · 1 s",
                "Abaisse les omoplates puis tire les coudes vers le bas jusqu'à amener la poitrine/menton à la barre.",
            ),
            Step(
                "Descente · 2-3 s",
                "Redescends lentement jusqu'à l'étirement complet en bas sans te lâcher brutalement.",
            ),
        ),
        do=(
            "Pense à « écraser tes coudes dans tes poches arrière » plutôt qu'à tirer avec les mains",
            "Élastique ou machine assistée si tu fais moins de 5-6 reps propres",
        ),
        avoid=(
            Mistake("Se balancer (kipping)", "Retire le travail du dos et stresse les épaules."),
            Mistake(
                "Demi-amplitude (ne pas tendre les bras en bas)",
                "Tu rates la zone d'étirement la plus efficace.",
            ),
            Mistake(
                "Enrouler les épaules en haut pour passer le menton",
                "Arrête-toi dès que les coudes ne descendent plus.",
            ),
        ),
        advice="L'amplitude complète en bas (bras tendus en contrôle) maximise l'hypertrophie du grand dorsal. La prise neutre (paumes face à face) est excellente si tes coudes ou épaules sont sensibles.",
    ),
    "Tractions supination": Guide(
        focus="Paumes vers toi (largeur d'épaules), tire les coudes vers le bas et l'arrière, descente complète contrôlée.",
        steps=(
            Step(
                "Départ",
                "Prise supination largeur d'épaules, bras tendus en contrôle, buste gainé.",
            ),
            Step(
                "Montée · 1 s",
                "Abaisse les épaules et tire les coudes vers les hanches jusqu'au menton/poitrine à la barre.",
            ),
            Step(
                "Descente · 2-3 s", "Redescends lentement jusqu'à l'extension complète en contrôle."
            ),
        ),
        do=(
            "Garde la poitrine ouverte vers la barre en haut",
            "Prise ni trop serrée ni trop large pour ménager les poignets",
        ),
        avoid=(
            Mistake("Balancer les jambes", "Garde le corps gainé."),
            Mistake("Descente incomplète", "Étire bien les bras en bas."),
            Mistake("Épaules qui s'enroulent en avant en haut", "Garde la poitrine haute."),
        ),
        advice="Souvent le meilleur exercice polyarticulaire à la fois pour le grand dorsal et pour la masse globale des biceps.",
    ),
    "Rowing barre": Guide(
        focus="Buste fixe penché à ~30-45°, dos neutre : coudes serrés vers le nombril = dorsaux ; coudes à 45-60° vers la poitrine = haut du dos.",
        steps=(
            Step(
                "Départ",
                "Pieds largeur d'épaules, charnière de hanche (buste penché ~30-45°), dos neutre, bracing 360°, barre devant les genoux.",
            ),
            Step(
                "Tirage · 1 s",
                "Tire la barre vers le bas du ventre (dorsaux) ou le sternum (haut du dos) en serrant les omoplates.",
            ),
            Step(
                "Descente · 2-3 s",
                "Redescends lentement jusqu'aux bras tendus sans arrondir le bas du dos.",
            ),
        ),
        do=(
            "Sangles de tirage utiles pour ne pas être limité par les avant-bras",
            "Garde l'angle du buste constant",
        ),
        avoid=(
            Mistake("Arrondir le bas du dos", "Surcharge discale : baisse la charge."),
            Mistake("Donner de gros à-coups en te redressant", "Buste stable."),
            Mistake(
                "Tirer uniquement avec les bras",
                "Initie le mouvement par les coudes et les omoplates.",
            ),
        ),
        advice="Si tes lombaires fatiguent avant ton dos, passe à un rowing buste appuyé sur banc (chest-supported row) : même hypertrophie du dos, zéro fatigue lombaire.",
    ),
    "Rowing haltère": Guide(
        focus="Appui solide, dos neutre : tire le coude en arc vers la hanche (et non droit vers le plafond) pour cibler le grand dorsal.",
        steps=(
            Step(
                "Départ",
                "Main et genou sur banc (ou main sur banc + deux pieds au sol pour plus de stabilité), dos plat, haltère bras tendu en léger étirement.",
            ),
            Step(
                "Tirage · 1 s",
                "Tire le coude vers la hanche en léger arc de cercle, contraction 1 s.",
            ),
            Step(
                "Descente · 2-3 s",
                "Redescends lentement en laissant l'omoplate s'étirer légèrement sans vriller les lombaires.",
            ),
        ),
        do=(
            "Imagine que ta main est un simple crochet : tire avec le coude",
            "Nuque alignée avec le dos",
        ),
        avoid=(
            Mistake("Tourner excessivement le buste pour lancer la charge", "Baisse le poids."),
            Mistake(
                "Tirer l'haltère vers l'épaule", "Sur-sollicite les biceps/trapèzes supérieurs."
            ),
            Mistake("Lâcher la descente", "Tu perds l'étirement excentrique."),
        ),
        advice="L'appui à 3 points (une main sur le banc/rack, les deux pieds au sol) offre souvent une meilleure stabilité pelvienne que le genou sur le banc.",
    ),
    "Tirage vertical": Guide(
        focus="Étirement complet contrôlé en haut, abaisse les épaules puis tire les coudes vers le bas jusqu'au haut de la poitrine.",
        steps=(
            Step(
                "Départ",
                "Cuisses bien calées, prise légèrement plus large que les épaules, buste incliné très légèrement (~10-15° en arrière), bras tendus en étirement.",
            ),
            Step(
                "Tirage · 1 s",
                "Abaisse les épaules puis tire la barre vers les clavicules/haut de poitrine, coudes sous la barre.",
            ),
            Step("Retour · 2-3 s", "Remonte lentement jusqu'à l'étirement complet des dorsaux."),
        ),
        do=(
            "Laisse les omoplates monter légèrement en haut pour étirer le dorsal, puis abaisse-les avant de plier les bras",
            "Sangles utiles si les avant-bras lâchent en premier",
        ),
        avoid=(
            Mistake(
                "Tirer derrière la nuque",
                "Stress articulaire élevé sur l'épaule sans bénéfice supplémentaire.",
            ),
            Mistake(
                "Se coucher en arrière à 45°",
                "Transforme l'exercice en tirage horizontal avec élan.",
            ),
            Mistake("Tirer avec les bras uniquement", "Pense « coudes vers les hanches »."),
        ),
        advice="Une prise trop large réduit l'amplitude utile : une prise à 1,2-1,5x la largeur d'épaules donne le meilleur compromis amplitude / recrutement du dorsal.",
    ),
    "Tirage poitrine prise serrée": Guide(
        focus="Coudes serrés devant toi : excellent pour étirer et recruter le grand dorsal dans le plan sagittal.",
        steps=(
            Step(
                "Départ",
                "Assis, cuisses calées, poignée neutre étroite (triangle ou barre neutre largeur d'épaules), bras tendus en haut.",
            ),
            Step(
                "Tirage · 1 s",
                "Tire les coudes vers le bas et légèrement vers les hanches, poignée vers le sternum, poitrine sortie.",
            ),
            Step("Retour · 2-3 s", "Remonte en contrôle jusqu'à l'étirement complet bras tendus."),
        ),
        do=(
            "Garde le buste quasiment fixe (légère inclinaison ~10-15° max)",
            "Contraction nette 1 s en bas",
        ),
        avoid=(
            Mistake("Se balancer en arrière", "Réduis la charge."),
            Mistake("Arrêter le retour à mi-chemin", "Va bien chercher l'étirement en haut."),
            Mistake("Enrouler les épaules en bas", "Garde la poitrine fière."),
        ),
        advice="La prise neutre largeur d'épaules est souvent la plus ergonomique pour les épaules et offre une amplitude exceptionnelle pour le grand dorsal.",
    ),
    "Tirage horizontal": Guide(
        focus="Bas du dos fixe et neutre, laisse les omoplates s'ouvrir à l'avant puis serre-les fort au tirage.",
        steps=(
            Step(
                "Départ",
                "Pieds calés, genoux légèrement fléchis, bas du dos droit, bras tendus devant.",
            ),
            Step(
                "Tirage · 1 s",
                "Tire la poignée vers le ventre (coudes serrés = dorsaux) ou vers la poitrine (prise large, coudes ouverts = haut du dos), omoplates serrées.",
            ),
            Step(
                "Retour · 2-3 s",
                "Reviens lentement en laissant les omoplates s'écarter (protraction) sans arrondir les lombaires.",
            ),
        ),
        do=(
            "Dissocie le haut du dos (omoplates mobiles) du bas du dos (lombaires fixes)",
            "Poitrine haute au moment de la contraction",
        ),
        avoid=(
            Mistake("Balancer le buste d'avant en arrière", "L'élan remplace le dos."),
            Mistake(
                "Arrondir le bas du dos au retour",
                "Risque lombaire : seules les omoplates avancent.",
            ),
            Mistake("Hausser les épaules vers les oreilles", "Garde-les basses."),
        ),
        advice="Laisser les omoplates s'étirer (protraction) à chaque répétition puis les rétracter complètement augmente nettement l'hypertrophie des trapèzes moyens et rhomboïdes.",
    ),
    "Pull-over poulie": Guide(
        focus="Bras quasi tendus (léger angle fixe), pousse la barre en arc vers les cuisses en gardant les côtes basses.",
        steps=(
            Step(
                "Départ",
                "Face à la poulie haute (barre droite ou corde), un pas en arrière, buste penché ~30-45° dos neutre, bras tendus au-dessus de la tête en étirement.",
            ),
            Step(
                "Descente · 1-2 s",
                "Abaisse les bras en arc jusqu'aux cuisses en gardant l'angle des coudes fixe, contraction 1 s.",
            ),
            Step("Retour · 2-3 s", "Remonte lentement jusqu'à un bel étirement des dorsaux."),
        ),
        do=(
            "Garde les abdos gainés (ne cambre pas les lombaires en haut)",
            "La corde permet d'aller un peu plus loin derrière les cuisses",
        ),
        avoid=(
            Mistake("Plier et tendre les coudes", "Les triceps volent le travail."),
            Mistake("Se redresser ou cambrer le dos", "Buste fixe."),
            Mistake("Charge trop lourde", "Empêche de sentir les dorsaux."),
        ),
        advice="Excellent exercice d'isolation (ou de pré-fatigue / finition) pour le grand dorsal car les biceps n'interviennent pas.",
    ),
    "Lombaires au banc": Guide(
        focus="Coussin sous les plis de hanches : dos droit pour cibler fessiers/ischios, léger enroulement contrôlé pour les érecteurs ; arrête à l'alignement.",
        steps=(
            Step(
                "Départ",
                "Coussin réglé sous le haut des cuisses/hanches (bassin libre de pivoter), pieds calés, corps aligné.",
            ),
            Step(
                "Descente · 2-3 s",
                "Descends lentement en pliant aux hanches jusqu'à l'étirement des ischios.",
            ),
            Step(
                "Montée · 1 s",
                "Remonte en serrant les fessiers jusqu'à l'alignement du corps (pas plus haut).",
            ),
        ),
        do=(
            "Arrête-toi dès que le corps est droit (pas d'hyperextension)",
            "Tiens un disque contre la poitrine quand le poids du corps devient facile",
        ),
        avoid=(
            Mistake(
                "Cambrer excessivement en haut",
                "Comprime les facettes lombaires : arrête à la ligne droite.",
            ),
            Mistake("Donner des à-coups", "Mouvement toujours lent et contrôlé."),
            Mistake("Coussin trop haut sur le ventre", "Bloque le mouvement des hanches."),
        ),
        advice="Super outil de renforcement et de prévention du mal de dos. Pour cibler davantage les fessiers, ouvre légèrement les pointes de pieds et arrondis légèrement le haut du dos.",
    ),
    "Rowing inversé": Guide(
        focus="Corps aligné comme une planche inversée : tire la poitrine jusqu'à toucher la barre, omoplates serrées.",
        steps=(
            Step(
                "Départ",
                "Sous une barre fixe ou des anneaux/TRX, prise légèrement plus large que les épaules, corps gainé des talons aux épaules.",
            ),
            Step(
                "Tirage · 1 s",
                "Tire la poitrine jusqu'à la barre en serrant les omoplates, pause 1 s en haut.",
            ),
            Step("Descente · 2-3 s", "Redescends lentement jusqu'à l'extension complète des bras."),
        ),
        do=(
            "Ajuste la difficulté en changeant la hauteur de la barre (plus bas = plus dur)",
            "Abdos et fessiers serrés tout le long",
        ),
        avoid=(
            Mistake("Bassin qui s'affaisse", "Garde le corps rigide."),
            Mistake(
                "Avancer la tête vers la barre",
                "Garde la nuque neutre, c'est la poitrine qui monte.",
            ),
            Mistake("Demi-amplitude", "Touche la barre ou approche-la au maximum."),
        ),
        advice="Mouvement très sain pour les épaules et zéro contrainte lombaire. Excellent en progression vers les tractions ou en finition haute répétition.",
    ),
    "Extension lombaire inversée": Guide(
        focus="Mouvement fluide et contrôlé jusqu'à l'alignement du corps, sans balancer ni cambrer excessivement.",
        steps=(
            Step(
                "Départ",
                "Ventre sur le banc, hanches juste au bord du coussin, mains agrippées aux poignées, jambes pendantes.",
            ),
            Step(
                "Montée · 1-2 s",
                "Monte les jambes en contractant fessiers et ischios jusqu'à l'horizontale (alignement du corps).",
            ),
            Step("Descente · 2-3 s", "Redescends lentement en contrôlant le balancier."),
        ),
        do=(
            "Contracte fort les fessiers en haut",
            "Commence léger pour sentir la chaîne postérieure",
        ),
        avoid=(
            Mistake("Hyperextension lombaire en haut", "Arrête-toi à l'horizontale."),
            Mistake(
                "Utiliser trop d'élan",
                "Contrôle le retour pour éviter de te faire tirer le bas du dos.",
            ),
            Mistake("Charge excessive", "Dégrade le contrôle pelvien."),
        ),
        advice="Très apprécié en rééducation et préparation physique pour renforcer la chaîne postérieure tout en décompressant doucement le bas du dos.",
    ),
    "Rowing barre en T": Guide(
        focus="Dos neutre, poitrine haute : profite de la trajectoire en arc pour une forte contraction des omoplates.",
        steps=(
            Step(
                "Départ",
                "Pieds stables de chaque côté de la barre (ou poitrine sur coussin si machine chest-supported), buste penché ~30-45° dos neutre.",
            ),
            Step(
                "Tirage · 1 s",
                "Tire la poignée vers le bas du sternum/ventre en serrant les omoplates (prise serrée = dorsaux, prise large = haut du dos).",
            ),
            Step(
                "Descente · 2-3 s",
                "Redescends en contrôle jusqu'à l'étirement complet des épaules.",
            ),
        ),
        do=(
            "Utilise des disques de petit diamètre (10-15 kg) pour ne pas limiter l'amplitude contre la poitrine",
            "Sangles utiles sur les séries lourdes",
        ),
        avoid=(
            Mistake("Arrondir les lombaires", "Maintiens un bracing fort."),
            Mistake("Se redresser à chaque rep", "Garde l'inclinaison du buste stable."),
            Mistake("Tirer avec les bras uniquement", "Pense aux coudes vers l'arrière."),
        ),
        advice="La version avec appui thoracique (Chest-Supported T-Bar Row) est l'un des meilleurs exercices d'hypertrophie pour l'épaisseur du haut du dos.",
    ),
    "Développé militaire": Guide(
        focus="Fessiers et abdos verrouillés (bracing 360°), coudes légèrement devant la barre, pousse droit au-dessus du milieu du crâne.",
        steps=(
            Step(
                "Départ",
                "Debout, prise légèrement plus large que les épaules, barre sur le haut de la poitrine/clavicules, avant-bras verticaux, fessiers et abdos très serrés.",
            ),
            Step(
                "Poussée · 1 s",
                "Recule légèrement le menton pour laisser passer la barre verticalement, puis passe la tête « par la fenêtre » une fois la barre au-dessus du front.",
            ),
            Step("Descente · 2-3 s", "Redescends en contrôle jusqu'aux clavicules."),
        ),
        do=(
            "Serre les fessiers au maximum pour bloquer le bassin et empêcher la cambrure",
            "Poignets alignés avec les avant-bras",
        ),
        avoid=(
            Mistake(
                "Cambrer le bas du dos",
                "Risque lombaire : serre fessiers/abdos ou baisse la charge.",
            ),
            Mistake(
                "Barre qui part devant le visage",
                "Augmente le bras de levier : trajectoire la plus verticale possible.",
            ),
            Mistake(
                "S'aider des jambes (push press)",
                "Reste strict si ton but est l'hypertrophie des épaules.",
            ),
        ),
        advice="Excellent constructeur de force globale et de gainage. Pour l'hypertrophie pure des épaules sans fatigue lombaire, la version assise sur banc à 75-80° est souvent encore plus ciblée.",
    ),
    "Développé épaules haltères": Guide(
        focus="Banc incliné à 75-80° (pas 90° strict) et coudes avancés de ~30° (plan scapulaire) pour protéger l'épaule.",
        steps=(
            Step(
                "Départ",
                "Assis sur banc réglé à ~75-80°, dos calé, haltères à hauteur d'épaules, coudes légèrement devant le corps (~30°), avant-bras verticaux.",
            ),
            Step("Poussée · 1 s", "Pousse vers le haut en léger arc sans claquer les haltères."),
            Step(
                "Descente · 2-3 s",
                "Redescends lentement jusqu'à hauteur d'épaules/oreilles (selon ta mobilité sans douleur).",
            ),
        ),
        do=(
            "Plan scapulaire (coudes ~30° devant) = confort maximal pour la coiffe des rotateurs",
            "Pieds bien ancrés au sol, côtes basses",
        ),
        avoid=(
            Mistake(
                "Coudes strictement sur les côtés (en T)",
                "Augmente le risque de conflit sous-acromial.",
            ),
            Mistake("Cambrer le bas du dos", "Garde les fesses et le dos calés au dossier."),
            Mistake("Claquer les haltères en haut", "Fait perdre la tension et déséquilibre."),
        ),
        advice="Le léger recul du dossier (1 cran sous la verticale) et les coudes à 30° devant transforment cet exercice en mouvement ultra-sûr pour les épaules.",
    ),
    "Développé épaules machine": Guide(
        focus="Siège bien réglé, trajectoire guidée : profite de la stabilité pour travailler en amplitude complète contrôlée.",
        steps=(
            Step(
                "Départ",
                "Siège réglé pour que les poignées soient à hauteur d'épaules/menton, dos collé au dossier, coudes sous les poignets.",
            ),
            Step(
                "Poussée · 1 s", "Pousse vers le haut sans décoller le dos ni hausser les épaules."
            ),
            Step("Retour · 2-3 s", "Redescends lentement jusqu'au bas de l'amplitude confortable."),
        ),
        do=(
            "Préfère la prise neutre (paumes face à face) si disponible et si tes épaules sont sensibles",
            "Contrôle total en bas sans claquer les plaques",
        ),
        avoid=(
            Mistake(
                "Siège trop haut ou trop bas", "Modifie l'angle d'épaule et crée des tensions."
            ),
            Mistake("Dos qui se décolle", "Baisse la charge."),
            Mistake("Hyperextension brutale des coudes", "Arrête juste avant le claquage."),
        ),
        advice="Idéal pour l'hypertrophie grâce à la stabilité totale : tu peux te concentrer à 100 % sur la poussée des deltoïdes.",
    ),
    "Développé Arnold": Guide(
        focus="Rotation fluide et contrôlée : si tu sens un claquement ou pincement d'épaule, préfère le développé haltères classique.",
        steps=(
            Step(
                "Départ", "Assis sur banc à ~75-80°, haltères devant les épaules, paumes vers toi."
            ),
            Step(
                "Poussée · 2 s",
                "Pousse vers le haut en tournant progressivement les paumes vers l'avant (coudes dans le plan scapulaire).",
            ),
            Step("Descente · 2-3 s", "Redescends lentement en inversant la rotation."),
        ),
        do=(
            "Charge modérée : la rotation limite naturellement le poids utilisable",
            "Mouvement fluide, sans à-coup",
        ),
        avoid=(
            Mistake("Rotation brusque ou saccadée", "Irrite les tendons de l'épaule."),
            Mistake("Cambrer le bas du dos", "Garde le tronc gainé contre le dossier."),
            Mistake("Vouloir charger aussi lourd qu'un développé classique", "Inutile et risqué."),
        ),
        advice="Ne recrute pas magiquement plus le faisceau latéral que le développé classique (les résultats sont proches). Garde-le seulement si tu aimes la sensation et sans aucune gêne d'épaule.",
    ),
    "Élévations latérales": Guide(
        focus="Monte dans le plan de la scapula (~30° devant toi), pouce neutre ou légèrement vers le haut, en poussant les haltères loin sur les côtés.",
        steps=(
            Step(
                "Départ",
                "Debout (ou buste légèrement penché ~10°), haltères sur les côtés, coudes légèrement fléchis, épaules basses.",
            ),
            Step(
                "Montée · 1-2 s",
                "Lève les bras dans le plan scapulaire (~30° devant le plan du corps) jusqu'à l'horizontale, main neutre (NE tourne pas le pouce vers le bas).",
            ),
            Step("Descente · 2-3 s", "Redescends lentement en contrôlant jusqu'en bas."),
        ),
        do=(
            "Pense à « toucher les murs sur les côtés » plutôt qu'à monter les mains",
            "Variante à la poulie basse excellente (tension maximale en position étirée)",
        ),
        avoid=(
            Mistake(
                "Tourner le pouce vers le bas (« verser une carafe »)",
                "Rotation interne qui favorise le conflit sous-acromial : garde la main neutre ou pouce légèrement haut.",
            ),
            Mistake("Balancer le dos", "Réduis la charge (séries de 12-20 reps idéales)."),
            Mistake(
                "Hausser les épaules vers les oreilles",
                "Les trapèzes supérieurs prennent le relais.",
            ),
        ),
        advice="Correction majeure des kinés : oublie la consigne « coudes plus hauts que les mains / pouce en bas ». Plan scapulaire à 30° + rotation neutre/légèrement externe = zéro pincement et deltoïde moyen ciblé à 100 %.",
    ),
    "Élévations frontales": Guide(
        focus="Charge légère, buste immobile, prise neutre (pouces vers le haut) pour un maximum de confort articulaire.",
        steps=(
            Step(
                "Départ",
                "Debout, haltères devant les cuisses en prise neutre (marteau) ou pronation, ventre serré, coudes légèrement fléchis.",
            ),
            Step("Montée · 1-2 s", "Lève les bras devant toi jusqu'à hauteur d'épaules."),
            Step("Descente · 2-3 s", "Redescends lentement sans balancer."),
        ),
        do=(
            "Prise marteau (pouces vers le haut) plus douce pour l'épaule",
            "Souvent optionnel si tu fais déjà beaucoup de développés",
        ),
        avoid=(
            Mistake("Balancer le buste en arrière", "Charge trop lourde."),
            Mistake(
                "Monter trop haut au-dessus des épaules",
                "Peu d'intérêt supplémentaire et plus de tension.",
            ),
            Mistake(
                "Négliger l'arrière d'épaule",
                "Le deltoïde avant est déjà très sollicité sur les développés pecs/épaules.",
            ),
        ),
        advice="Note programmation : la plupart des pratiquants ont déjà des deltoïdes antérieurs très stimulés par le développé couché/incliné/militaire. Priorise plutôt les élévations latérales et l'oiseau/face pull.",
    ),
    "Oiseau": Guide(
        focus="Buste penché (ou allongé sur banc incliné), ouvre les bras à ~45° vers l'arrière en poussant loin sur les côtés.",
        steps=(
            Step(
                "Départ",
                "Buste penché dos neutre (ou poitrine calée sur banc incliné à 30° pour zéro fatigue lombaire), haltères sous les épaules, coudes légèrement fléchis.",
            ),
            Step(
                "Montée · 1-2 s",
                "Écarte les bras vers les côtés/arrière (~45° par rapport au buste) sans serrer excessivement les omoplates.",
            ),
            Step("Descente · 2-3 s", "Redescends lentement en contrôle."),
        ),
        do=(
            "Version poitrine sur banc incliné bien plus stable et confortable pour le dos",
            "Charge légère, séries longues (12-20 reps)",
        ),
        avoid=(
            Mistake("Balancer le buste", "Annule l'isolation du deltoïde postérieur."),
            Mistake(
                "Rapprocher trop fort les omoplates dès le début",
                "Les trapèzes/rhomboïdes volent le travail.",
            ),
            Mistake("Dos arrondi", "Maintiens le dos neutre."),
        ),
        advice="Pour isoler vraiment l'arrière d'épaule (et non les trapèzes), pense à « écarter les haltères loin sur les côtés » en gardant les épaules basses.",
    ),
    "Oiseau machine": Guide(
        focus="Poitrine collée au dossier, prise neutre : ouvre les bras en arc jusqu'à l'alignement des épaules.",
        steps=(
            Step(
                "Départ",
                "Assis face au dossier, siège réglé pour avoir les bras horizontaux, poitrine plaquée, prise neutre (paumes face à face).",
            ),
            Step(
                "Ouverture · 1-2 s",
                "Pousse les poignées en arc vers l'arrière jusqu'à la ligne des épaules, pause 1 s.",
            ),
            Step(
                "Retour · 2-3 s", "Reviens lentement jusqu'à l'étirement sans lâcher les plaques."
            ),
        ),
        do=(
            "Prise neutre (paumes face à face) souvent plus efficace et confortable que pronation",
            "Épaules basses, loin des oreilles",
        ),
        avoid=(
            Mistake("Décoller la poitrine du dossier", "Tu triches avec le dos."),
            Mistake(
                "Aller trop loin derrière la ligne des épaules",
                "Bascule le travail sur les trapèzes et stresse l'avant de l'épaule.",
            ),
            Mistake("Hausser les épaules", "Baisse la charge."),
        ),
        advice="L'un des meilleurs exercices d'isolation pour le deltoïde postérieur grâce à la tension continue sur toute l'amplitude.",
    ),
    "Face pull": Guide(
        focus="Tire vers le front en faisant une rotation externe (pouces vers l'arrière) : c'est l'exercice n°1 de santé d'épaule.",
        steps=(
            Step(
                "Départ",
                "Poulie à hauteur du visage/poitrine, corde prise par-dessous (pouces vers toi), un pas en arrière, buste gainé.",
            ),
            Step(
                "Tirage · 2 s",
                "Tire la corde vers le front/yeux en écartant les mains et en reculant les poignets derrière les coudes (position « double biceps »), pause 1 s.",
            ),
            Step("Retour · 2-3 s", "Reviens lentement bras tendus."),
        ),
        do=(
            "À la fin du tirage, les mains doivent être alignées ou derrière les coudes (rotation externe)",
            "Charge légère, technique irréprochable (15-20 reps)",
        ),
        avoid=(
            Mistake(
                "Tirer avec les coudes derrière les mains (rotation interne)",
                "Perd tout l'intérêt pour la coiffe des rotateurs.",
            ),
            Mistake("Se pencher en arrière avec le poids du corps", "Baisse la charge."),
            Mistake("Charge trop lourde", "Transforme l'exercice en rowing sale."),
        ),
        advice="Recommandé par la quasi-totalité des kinés du sport (Squat University, Athlean-X) : fais-en 2-3 séries en échauffement ou fin de séance haut du corps.",
    ),
    "Rotation externe élastique": Guide(
        focus="Coude collé au flanc (avec une petite serviette roulée sous le coude), rotation lente et sans douleur.",
        steps=(
            Step(
                "Départ",
                "Debout de profil, élastique à hauteur du coude, coude à 90° calé contre le buste (serviette roulée entre le coude et les côtes).",
            ),
            Step(
                "Rotation · 2 s",
                "Tourne l'avant-bras vers l'extérieur sans bouger le coude ni tourner le buste, pause 1 s.",
            ),
            Step("Retour · 3 s", "Reviens lentement en contrôlant la tension."),
        ),
        do=(
            "La serviette sous le coude optimise l'alignement et évite le pincement",
            "Douleur vive = stop et avis médical/kiné",
        ),
        avoid=(
            Mistake(
                "Coude qui se décolle des côtes", "Le deltoïde compense à la place de la coiffe."
            ),
            Mistake("Élastique trop dur", "Empêche la rotation propre."),
            Mistake("Tourner le tronc", "Garde les épaules fixes."),
        ),
        advice="Excellent en échauffement spécifique avant le développé couché ou militaire (2 séries de 12-15 reps légères).",
    ),
    "Rotation externe": Guide(
        focus="Allongé sur le côté, coude fixe à 90° sur les côtes : très efficace car la gravité charge bien la phase basse.",
        steps=(
            Step(
                "Départ",
                "Allongé sur le côté, serviette roulée entre le coude et le flanc, coude plié à 90°, haltère très léger (1-3 kg).",
            ),
            Step(
                "Montée · 2 s",
                "Tourne l'avant-bras vers le plafond sans décoller le coude ni basculer le dos.",
            ),
            Step("Descente · 3 s", "Redescends lentement devant le ventre."),
        ),
        do=(
            "Charge très légère : la coiffe est composée de petits muscles stabilisateurs",
            "Douleur articulaire = stop",
        ),
        avoid=(
            Mistake("Basculer le buste en arrière", "Fausse l'amplitude."),
            Mistake(
                "Charge trop lourde", "Recrute le deltoïde postérieur/dos au lieu de la coiffe."
            ),
            Mistake("Mouvement rapide", "Contrôle absolu requis."),
        ),
        advice="La version allongée sur le côté avec haltère est l'un des meilleurs choix, comme l'un des meilleurs recrutements de l'infra-épineux.",
    ),
    "Rotation interne poulie": Guide(
        focus="Coude fixe à 90° contre le buste, charge légère : équilibre le travail de la coiffe sans surcharger.",
        steps=(
            Step(
                "Départ",
                "Debout de profil à la poulie (hauteur du coude), coude plié à 90° contre le flanc (serviette roulée).",
            ),
            Step("Rotation · 2 s", "Ramène l'avant-bras vers le ventre en gardant le coude fixe."),
            Step("Retour · 3 s", "Reviens lentement en contrôlant."),
        ),
        do=(
            "Charge légère, mouvement lent et sans douleur",
            "Moins prioritaire que la rotation externe (les pecs/dorsaux sont déjà rotateurs internes)",
        ),
        avoid=(
            Mistake("Coude qui avance ou s'écarte", "Garde-le collé."),
            Mistake("Tourner le buste", "Travail nul pour la coiffe."),
            Mistake("Charge trop lourde", "Risque d'irritation tendineuse."),
        ),
        advice="Utile en rééducation ou pour équilibrer la coiffe, mais garde un ratio favorable aux rotations externes (2:1) pour la santé posturale.",
    ),
    "Écartement d'élastique": Guide(
        focus="Bras tendus devant, épaules basses : écarte l'élastique jusqu'à la poitrine en contrôlant le retour.",
        steps=(
            Step(
                "Départ",
                "Debout, élastique tenu devant à hauteur d'épaules (paumes vers le haut = plus doux pour l'épaule), épaules basses, ventre gainé.",
            ),
            Step(
                "Écartement · 2 s",
                "Écarte les bras jusqu'à toucher la poitrine avec l'élastique, serre les omoplates 1 s.",
            ),
            Step("Retour · 2-3 s", "Reviens lentement sans perdre la tension."),
        ),
        do=(
            "Prise supination (paumes vers le plafond) favorise la rotation externe et protège l'épaule",
            "Idéal en échauffement avant les développés",
        ),
        avoid=(
            Mistake("Cambrer le dos en tirant", "Garde les côtes basses."),
            Mistake("Hausser les épaules", "Garde-les loin des oreilles."),
            Mistake("Lâcher le retour", "Contrôle la phase excentrique."),
        ),
        advice="Exercice d'échauffement et d'hygiène posturale en or (band pull-aparts) : 2-3 séries de 15-20 reps avant toute séance haut du corps.",
    ),
    "Shrugs barre": Guide(
        focus="Monte les épaules droit vers les oreilles (et légèrement vers l'arrière), pause en haut, sans jamais rouler les épaules.",
        steps=(
            Step(
                "Départ",
                "Debout, barre devant les cuisses (prise légèrement plus large que les épaules), bras tendus, buste légèrement incliné ~10° en avant.",
            ),
            Step(
                "Montée · 1 s",
                "Hausse les épaules vers les oreilles/l'arrière, contraction nette 1 s en haut.",
            ),
            Step(
                "Descente · 2-3 s", "Redescends lentement jusqu'à l'étirement complet des trapèzes."
            ),
        ),
        do=(
            "Sangles de tirage utiles pour ne pas être limité par la poigne",
            "Nuque neutre (ne rentre pas la tête dans les épaules)",
        ),
        avoid=(
            Mistake(
                "Rouler les épaules en cercle",
                "N'apporte aucun bénéfice musculaire et irrite l'articulation acromio-claviculaire.",
            ),
            Mistake("Plier les coudes", "Les bras volent le travail."),
            Mistake("Charge énorme en micro-amplitude", "Privilégie une amplitude complète."),
        ),
        advice="Incliner très légèrement le buste (~10°) aligne mieux la ligne de traction avec les fibres des trapèzes supérieurs et moyens.",
    ),
    "Shrugs haltères": Guide(
        focus="Haltères sur les côtés (trajectoire libre et naturelle), hausse droit vers les oreilles avec pause en haut et étirement complet en bas.",
        steps=(
            Step(
                "Départ",
                "Debout, haltères le long du corps, bras tendus, buste droit ou très légèrement penché (~10°).",
            ),
            Step("Montée · 1 s", "Monte les épaules haut vers les oreilles, contraction 1 s."),
            Step("Descente · 2-3 s", "Redescends lentement jusqu'à l'étirement complet."),
        ),
        do=(
            "Plus confortable pour les épaules que la barre car les bras restent alignés sur les côtés",
            "Sangles utiles si besoin",
        ),
        avoid=(
            Mistake("Rouler les épaules", "Inutile et irritant."),
            Mistake("Plier les bras", "Garde les coudes tendus."),
            Mistake("Avancer le menton", "Garde la tête alignée."),
        ),
        advice="Souvent préféré à la barre car il évite le frottement contre les cuisses et respecte mieux l'axe naturel des épaules.",
    ),
    "Curl biceps": Guide(
        focus="Coudes fixes près du corps, supination complète (tourne le petit doigt vers l'épaule), descente contrôlée jusqu'en bas.",
        steps=(
            Step(
                "Départ",
                "Debout (ou assis sur banc incliné à 45-60° pour un super étirement), haltères le long du corps, épaules basses.",
            ),
            Step(
                "Montée · 1 s",
                "Fléchis les coudes en tournant les paumes vers le haut (supination), contraction 1 s.",
            ),
            Step(
                "Descente · 2-3 s", "Redescends lentement jusqu'à l'extension complète en contrôle."
            ),
        ),
        do=(
            "La supination active (tourner le poignet) maximise le recrutement du biceps",
            "Variante assis sur banc incliné = excellent étirement du chef long",
        ),
        avoid=(
            Mistake("Balancer le bas du dos", "L'élan remplace le biceps : baisse la charge."),
            Mistake(
                "Avancer fortement les coudes", "Transfère la tension sur le deltoïde antérieur."
            ),
            Mistake("Couper la descente", "Va jusqu'au bras tendu en contrôle."),
        ),
        advice="Combiner un curl bras le long du corps (ou derrière le corps sur banc incliné) et un curl pupitre couvre parfaitement les deux zones d'étirement du biceps.",
    ),
    "Curl barre": Guide(
        focus="Buste stable, coudes près des flancs, extension complète contrôlée en bas ; barre EZ recommandée pour les poignets.",
        steps=(
            Step(
                "Départ",
                "Debout, barre droite ou barre EZ largeur d'épaules, coudes collés aux côtes, ventre et fessiers serrés.",
            ),
            Step(
                "Montée · 1 s",
                "Plie les coudes pour monter la barre sans reculer le buste, contraction 1 s.",
            ),
            Step("Descente · 2-3 s", "Redescends lentement jusqu'aux bras tendus en contrôle."),
        ),
        do=(
            "Barre EZ (coudée) fortement recommandée si tu ressens une gêne aux poignets ou avant-bras",
            "Poignets neutres (pas cassés en arrière)",
        ),
        avoid=(
            Mistake("Balancer le dos", "Baisse la charge et garde les fessiers serrés."),
            Mistake("Coudes qui montent très haut", "Perd la tension sur le biceps en haut."),
            Mistake("Poignets cassés", "Risque de tendinite de l'avant-bras."),
        ),
        advice="La barre EZ offre une activation quasi identique à la barre droite avec beaucoup moins de stress sur les poignets et les coudes.",
    ),
    "Curl marteau": Guide(
        focus="Prise neutre (pouces vers le haut) du début à la fin : développe l'épaisseur du bras et renforce les avant-bras.",
        steps=(
            Step(
                "Départ",
                "Debout, haltères le long du corps, paumes face à face, coudes près du buste.",
            ),
            Step(
                "Montée · 1 s",
                "Monte les haltères en gardant les pouces vers le haut, contraction 1 s.",
            ),
            Step("Descente · 2-3 s", "Redescends lentement jusqu'à l'extension complète."),
        ),
        do=(
            "Garde les poignets bien droits dans l'axe de l'avant-bras",
            "Tu peux le faire en alterné ou simultané",
        ),
        avoid=(
            Mistake("Balancer le buste", "Garde le tronc gainé."),
            Mistake("Laisser les poignets tourner", "Garde la prise neutre stricte."),
            Mistake("Descente trop rapide", "Contrôle l'excentrique."),
        ),
        advice="Complément idéal des curls en supination : renforce le brachial et le brachio-radial, ce qui protège le coude et épaissit le bras.",
    ),
    "Curl pupitre": Guide(
        focus="Bras plaqués sur le pupitre : descends lentement jusqu'à une extension quasi complète SANS jamais tendre brutalement.",
        steps=(
            Step(
                "Départ",
                "Aisselles bien calées sur le haut du pupitre, bras posés à plat, prise barre EZ ou haltère unilatéral.",
            ),
            Step(
                "Montée · 1 s",
                "Fléchis les coudes en gardant les triceps collés au coussin, arrête juste avant la verticale (où la tension chute).",
            ),
            Step(
                "Descente · 3 s",
                "Redescends TRÈS lentement jusqu'à l'extension quasi complète (étirement profond sans verrouillage sec).",
            ),
        ),
        do=(
            "La zone basse est la plus stimulante ET la plus exigeante pour le tendon : contrôle absolu obligatoire",
            "Échauffe bien tes biceps avant de charger",
        ),
        avoid=(
            Mistake(
                "Tendre les bras brutalement en bas (rebond)",
                "Risque réel de blessure au tendon distal du biceps.",
            ),
            Mistake("Décoller les coudes ou les fesses", "Charge trop lourde."),
            Mistake("Monter jusqu'à la verticale complète", "Repos inutile en haut."),
        ),
        advice="L'un des meilleurs exercices d'hypertrophie du biceps grâce à la résistance maximale en position étirée, à condition de contrôler la descente à 100 %.",
    ),
    "Extension triceps à la poulie": Guide(
        focus="Coudes verrouillés sur les flancs, extension complète en bas et flexion complète en haut pour étirer le triceps.",
        steps=(
            Step(
                "Départ",
                "Face à la poulie haute (barre droite, V ou EZ), buste très légèrement penché, coudes collés au corps.",
            ),
            Step(
                "Poussée · 1 s", "Tends complètement les coudes vers le bas, contraction nette 1 s."
            ),
            Step(
                "Retour · 2-3 s",
                "Remonte en contrôle jusqu'à ce que les avant-bras touchent presque les biceps (au-delà de 90°), coudes fixes.",
            ),
        ),
        do=(
            "Barre en V ou EZ plus douce pour les poignets que la barre droite",
            "Laisse bien les coudes se fléchir complètement au retour (meilleure amplitude)",
        ),
        avoid=(
            Mistake("Coudes qui s'écartent ou avancent", "Garde-les fixes le long du corps."),
            Mistake("Te pencher sur la barre avec le poids du corps", "Charge trop lourde."),
            Mistake("T'arrêter à 90° au retour", "Tu perds une partie de l'étirement du triceps."),
        ),
        advice="Très efficace et très sûr pour les coudes. Pense à le combiner dans ta semaine avec un exercice bras au-dessus de la tête (pour le chef long du triceps).",
    ),
    "Extension triceps corde": Guide(
        focus="Coudes fixes, tends complètement les bras vers le bas en écartant légèrement les extrémités de la corde.",
        steps=(
            Step(
                "Départ",
                "Face à la poulie haute, corde en main, coudes collés aux côtes, buste gainé.",
            ),
            Step(
                "Poussée · 1 s",
                "Tends les coudes vers le bas et écarte la corde sur les côtés des cuisses, contraction 1 s.",
            ),
            Step(
                "Retour · 2-3 s",
                "Remonte lentement jusqu'à une flexion complète des coudes, épaules basses.",
            ),
        ),
        do=(
            "Si la corde est courte, utiliser deux cordes (ou une corde longue) permet une meilleure ligne de poussée",
            "Garde les poignets neutres",
        ),
        avoid=(
            Mistake("Écarter les coudes sur les côtés", "Perte d'isolation."),
            Mistake("Balancer le buste", "Baisse la charge."),
            Mistake(
                "Retour trop court", "Laisse bien l'avant-bras remonter au-dessus de l'horizontale."
            ),
        ),
        advice="Variante très douce pour les poignets et les coudes. Tu peux aussi faire des extensions au-dessus de la tête à la poulie avec la même corde pour cibler le chef long (le bras en l'air étire le plus le chef long).",
    ),
    "Barre au front": Guide(
        focus="Incline légèrement les bras vers l'arrière et descends la barre derrière le crâne (plutôt que sur le front) pour plus d'étirement et moins de stress au coude.",
        steps=(
            Step(
                "Départ",
                "Allongé sur banc, barre EZ tenue bras tendus mais légèrement inclinés vers l'arrière (~15-20° au-dessus de la tête).",
            ),
            Step(
                "Descente · 2-3 s",
                "Fléchis les coudes en contrôle pour descendre la barre juste derrière le sommet du crâne (étirement profond).",
            ),
            Step("Montée · 1 s", "Tends les bras en gardant l'angle d'épaule stable."),
        ),
        do=(
            "Barre EZ ou haltères vivement recommandés pour le confort des coudes/poignets",
            "Échauffe bien les coudes avant (ex : 1 série légère à la poulie)",
        ),
        avoid=(
            Mistake(
                "Descendre droit sur le front avec les bras verticaux",
                "Plus de stress sur le tendon du coude et moins d'étirement du chef long.",
            ),
            Mistake(
                "Charge trop lourde qui fait mal aux coudes",
                "Baisse le poids et ralentis l'excentrique.",
            ),
            Mistake(
                "Coudes qui s'ouvrent excessivement", "Garde-les dans un axe naturel confortable."
            ),
        ),
        advice="Correction clé : la version « derrière la tête » (bras inclinés en arrière) maintient la tension même en haut et étire massivement le chef long du triceps.",
    ),
    "Dips banc": Guide(
        focus="ATTENTION ÉPAULES : exercice à risque de conflit d'épaule (rotation interne forcée). Garde une amplitude modérée ou remplace-le par des dips barres parallèles / poulie.",
        steps=(
            Step(
                "Départ",
                "Mains sur le banc derrière toi, doigts vers l'avant ou légèrement vers l'extérieur (plus doux pour l'épaule), dos ras du banc.",
            ),
            Step(
                "Descente · 2-3 s",
                "Fléchis les coudes en contrôle sans jamais dépasser 90° ni laisser les épaules rouler vers l'avant.",
            ),
            Step("Poussée · 1 s", "Repousse en contractant les triceps."),
        ),
        do=(
            "Tourner légèrement les mains vers l'extérieur réduit la rotation interne forcée",
            "Si tu ressens la moindre gêne à l'avant de l'épaule : remplace cet exercice",
        ),
        avoid=(
            Mistake("Descendre sous 90°", "Tension extrême sur la capsule antérieure de l'épaule."),
            Mistake("S'éloigner du banc", "Augmente la contrainte sur l'épaule."),
            Mistake("Épaules qui montent aux oreilles", "Risque de pincement."),
        ),
        advice="Avis unanime des kinés : cet exercice présente un mauvais rapport bénéfice/risque pour l'épaule. Les dips sur barres parallèles ou les extensions poulie sont plus sûrs et plus efficaces.",
    ),
    "Développé serré": Guide(
        focus="Prise à largeur d'épaules (pas mains collées !), coudes près du corps, barre vers le bas de la poitrine.",
        steps=(
            Step(
                "Départ",
                "Allongé, omoplates serrées, prise à largeur d'épaules (mains alignées avec les épaules), pieds ancrés au sol.",
            ),
            Step(
                "Descente · 2-3 s",
                "Descends la barre en contrôle vers le bas du sternum, coudes près du buste (~20-30°).",
            ),
            Step("Poussée · 1 s", "Pousse vers le haut en contractant fort les triceps."),
        ),
        do=(
            "Utilise les sécurités ou un pareur sur les séries lourdes",
            "Poignets droits, barre dans l'axe de l'avant-bras",
        ),
        avoid=(
            Mistake(
                "Mains collées l'une contre l'autre",
                "Casse les poignets et stresse les coudes sans mieux recruter les triceps.",
            ),
            Mistake("Coudes écartés", "Transfère le travail sur les pectoraux."),
            Mistake("Rebond sur la poitrine", "Contrôle total en bas."),
        ),
        advice="Un des meilleurs mouvements polyarticulaires lourds pour les triceps. Une prise exactement à largeur d'épaules maximise le travail des triceps sans blesser les poignets.",
    ),
    "Curl biceps machine": Guide(
        focus="Aligne tes coudes avec l'axe de rotation de la machine, garde les bras plaqués et contrôle la descente.",
        steps=(
            Step(
                "Départ",
                "Siège réglé pour que les coudes soient exactement dans l'axe de la came, aisselles calées, bras presque tendus.",
            ),
            Step(
                "Montée · 1 s",
                "Fléchis les coudes sans décoller les triceps du coussin, contraction 1 s.",
            ),
            Step(
                "Descente · 3 s",
                "Redescends lentement jusqu'à l'extension quasi complète sans rebond.",
            ),
        ),
        do=(
            "Le réglage du siège est primordial pour protéger le coude",
            "Résistance constante idéale pour pousser proche de l'échec",
        ),
        avoid=(
            Mistake("Coudes mal alignés avec l'axe", "Crée un frottement articulaire au coude."),
            Mistake("Relâcher brutalement en bas", "Risque tendineux au biceps."),
            Mistake("Soulever les fesses pour tricher", "Baisse la charge."),
        ),
        advice="Sécurisant et redoutable pour l'hypertrophie en fin de séance bras (possibilité de faire des séries dégressives en sécurité).",
    ),
    "Extension triceps machine": Guide(
        focus="Coudes calés et alignés avec l'axe de la machine, épaules basses, amplitude complète contrôlée.",
        steps=(
            Step(
                "Départ",
                "Siège réglé pour que les coudes soient alignés avec l'axe, épaules basses et détendues.",
            ),
            Step(
                "Poussée · 1 s", "Tends complètement les bras en contractant fort les triceps 1 s."
            ),
            Step(
                "Retour · 2-3 s",
                "Reviens lentement jusqu'à la flexion maximale confortable des coudes.",
            ),
        ),
        do=(
            "Garde les coudes posés sur les coussins tout le long",
            "Ne laisse pas les plaques claquer",
        ),
        avoid=(
            Mistake("Épaules qui montent vers les oreilles", "Les trapèzes compensent."),
            Mistake("Décoller les coudes", "Perte d'isolation."),
            Mistake("Retour trop rapide", "Perte de l'effet excentrique."),
        ),
        advice="Très bon outil de surcharge progressive pour les triceps sans avoir à gérer la stabilité du buste.",
    ),
    "Gainage": Guide(
        focus="Ne te contente pas de tenir : serre fort fessiers et abdos (bascule légère du bassin) et tire les coudes vers les pieds.",
        steps=(
            Step(
                "Position",
                "Coudes sous les épaules, corps parfaitement aligné, fessiers serrés, légère rétroversion du bassin (pubis vers les côtes).",
            ),
            Step(
                "Tenir · 20-60 s",
                "Engage les abdos en imaginant tirer tes coudes vers tes orteils (sans bouger), respire court et contrôlé.",
            ),
            Step("Arrêter", "Stoppe dès que le bas du dos creuse."),
        ),
        do=(
            "30 s en tension maximale (RKC plank) valent mieux que 3 minutes passives",
            "Nuque alignée avec la colonne",
        ),
        avoid=(
            Mistake("Bassin qui s'affaisse", "Creuse et stresse les lombaires."),
            Mistake("Fesses en l'air", "Annule la tension sur les abdos."),
            Mistake("Bloquer la respiration longtemps", "Respire de façon contrôlée sous tension."),
        ),
        advice="Selon Stuart McGill, des séries courtes à haute tension (3-5 x 20-45 s) construisent bien mieux la stabilité lombaire que des planches interminables.",
    ),
    "Gainage latéral": Guide(
        focus="Corps aligné sur un seul plan de profil : excellent pilier de protection lombaire (Big 3 de McGill).",
        steps=(
            Step(
                "Position",
                "Sur un avant-bras (coude exactement sous l'épaule), pieds empilés ou décalés (un devant l'autre pour plus de stabilité).",
            ),
            Step(
                "Tenir · 20-45 s",
                "Pousse la hanche vers le plafond, aligne épaules-hanches-chevilles, serre fessiers et obliques.",
            ),
            Step("Changer", "Même temps de l'autre côté."),
        ),
        do=(
            "Si l'épaule fatigue avant les abdos, vérifie que le coude est bien sous l'épaule",
            "Version genoux pliés si trop difficile au début",
        ),
        avoid=(
            Mistake("Hanche qui s'affaisse vers le sol", "Perte d'efficacité."),
            Mistake("Buste qui tourne vers le sol", "Reste strictement de profil."),
            Mistake("Négliger le côté le plus faible", "Commence par lui."),
        ),
        advice="Fait partie du « Big 3 » de Stuart McGill pour la santé du dos : renforce la stabilité latérale du rachis sans aucune flexion discale.",
    ),
    "Crunch": Guide(
        focus="Enroule réellement la colonne thoracique (rapproche les côtes du pubis) en soufflant, nuque totalement détendue.",
        steps=(
            Step(
                "Départ",
                "Allongé sur le dos, genoux fléchis, mains croisées sur la poitrine ou bouts des doigts près des oreilles.",
            ),
            Step(
                "Montée · 1-2 s",
                "Souffle et enroule le haut du dos pour rapprocher tes côtes du bassin (mouvement court), contraction 1 s.",
            ),
            Step("Retour · 2-3 s", "Redescends lentement sans relâcher complètement la tension."),
        ),
        do=(
            "Fixe un point au plafond (garde l'espace d'une balle de tennis sous le menton)",
            "Pour l'hypertrophie, passe rapidement au crunch poulie ou lesté",
        ),
        avoid=(
            Mistake("Tirer sur la nuque avec les mains", "Douleurs cervicales."),
            Mistake(
                "Faire un sit-up complet (se redresser jusqu'aux genoux)",
                "Les fléchisseurs de hanche (psoas) prennent le relais.",
            ),
            Mistake("Enchaîner à toute vitesse", "L'élan remplace les abdos."),
        ),
        advice="Les abdos sont des muscles comme les autres : pour les développer (hypertrophie), il faut une surcharge progressive (crunch poulie, machine abdos, relevés de jambes).",
    ),
    "Crunch poulie": Guide(
        focus="Hanches totalement fixes : ce sont tes côtes qui s'enroulent vers ton pubis (arrondis le dos), jamais les bras qui tirent.",
        steps=(
            Step(
                "Départ",
                "À genoux face ou dos à la poulie haute, corde bloquée contre les tempes/épaules, hanches fixes au-dessus des genoux.",
            ),
            Step(
                "Descente · 1-2 s",
                "Souffle et enroule la colonne (nombril vers le bassin) en gardant les coudes immobiles, contraction 1 s en bas.",
            ),
            Step(
                "Retour · 2-3 s",
                "Remonte lentement jusqu'à l'étirement léger des abdos sans cambrer.",
            ),
        ),
        do=(
            "Les fesses ne doivent pas reculer vers les talons",
            "Excellent pour la surcharge progressive (8-15 reps contrôlées)",
        ),
        avoid=(
            Mistake(
                "Plier aux hanches avec le dos tout droit",
                "Seuls les fléchisseurs de hanche travaillent, pas le grand droit.",
            ),
            Mistake("Tirer avec les bras/dorsaux", "Verrouille les mains contre la tête."),
            Mistake("Remonter brutalement", "Contrôle l'étirement."),
        ),
        advice="L'un des meilleurs exercices au monde pour l'hypertrophie du grand droit (tablettes) car il permet de charger progressivement avec une flexion spinale complète.",
    ),
    "Relevés de jambes": Guide(
        focus="La clé est d'ENROULER le bassin vers la poitrine (pas juste de lever les jambes à 90°), sans aucun balancement.",
        steps=(
            Step(
                "Départ",
                "Suspendu à la barre (ou sangles d'abdos si la poigne lâche), épaules actives (légèrement abaissées), jambes tendues ou genoux pliés.",
            ),
            Step(
                "Montée · 1-2 s",
                "Monte les jambes et enroule franchement le bassin vers le haut (bas du dos qui s'arrondit).",
            ),
            Step(
                "Descente · 2-3 s",
                "Redescends lentement jusqu'en bas et marque un arrêt net pour tuer tout balancement.",
            ),
        ),
        do=(
            "Sans enroulement du bassin, ce sont surtout les fléchisseurs de hanche qui travaillent",
            "Commence genoux pliés si jambes tendues te fait balancer",
        ),
        avoid=(
            Mistake("Se balancer d'avant en arrière", "Annule le travail abdominal."),
            Mistake(
                "S'arrêter à 90° sans basculer le bassin", "Recrutement limité du grand droit."
            ),
            Mistake("Lâcher complètement les épaules", "Garde les épaules actives."),
        ),
        advice="Version suspendue très complète. Si ta prise lâche avant tes abdos, utilise des sangles de tirage ou la chaise romaine.",
    ),
    "Russian twist": Guide(
        focus="ATTENTION LOMBAIRES : garde le dos neutre (pas arrondi), tourne la cage thoracique avec une charge légère ou préfère le Pallof press / câble chop.",
        steps=(
            Step(
                "Départ",
                "Assis, pieds posés au sol (stabilité), buste incliné à ~30-45° avec le DOS LONG ET NEUTRE, charge légère contre la poitrine.",
            ),
            Step(
                "Rotation · 1-2 s",
                "Tourne les épaules et la cage thoracique d'un côté en gardant le bassin fixe.",
            ),
            Step("Retour · 1-2 s", "Reviens au centre puis tourne de l'autre côté en contrôle."),
        ),
        do=(
            "Pieds au sol = meilleure stabilité lombaire",
            "Si antécédent de douleur lombaire : remplace par un Pallof Press ou Woodchopper à la poulie",
        ),
        avoid=(
            Mistake(
                "Dos arrondi + rotation rapide sous charge",
                "Combinaison la plus risquée pour les disques lombaires (flexion + torsion).",
            ),
            Mistake(
                "Bouger seulement les mains d'un côté à l'autre", "Les obliques ne travaillent pas."
            ),
            Mistake("Charge trop lourde", "Augmente le stress discal inutilement."),
        ),
        advice="Mise en garde des spécialistes du dos (Stuart McGill) : la rotation lombaire en flexion assise est peu optimale pour les disques. Le câble chop debout ou le Pallof press sont plus sûrs et plus efficaces.",
    ),
    "Mountain climbers": Guide(
        focus="Position de pompe solide, bassin bas et fixe : privilégie le contrôle du tronc plutôt que la vitesse pure.",
        steps=(
            Step(
                "Départ",
                "Position de pompe, mains sous les épaules, corps gainé (abdos et fessiers serrés).",
            ),
            Step(
                "Alterner",
                "Ramène un genou vers la poitrine puis alterne à rythme régulier sans faire sauter le bassin.",
            ),
            Step("Fin", "Stoppe dès que les fesses montent ou que les lombaires creusent."),
        ),
        do=(
            "Version lente et contrôlée = meilleur travail des abdos ; version rapide = cardio/HIIT",
            "Repousse légèrement le sol avec les épaules",
        ),
        avoid=(
            Mistake("Fesses qui montent en pic", "Les abdos se relâchent."),
            Mistake("Bas du dos qui creuse", "Risque lombaire."),
            Mistake(
                "Épaules reculées derrière les mains", "Garde les épaules au-dessus des poignets."
            ),
        ),
        advice="Bon exercice de conditionnement métabolique et de gainage dynamique, mais peu efficace seul pour l'hypertrophie abdominale.",
    ),
    "Dead bug": Guide(
        focus="Bas du dos plaqué au sol en permanence (pression abdominale active) : étends bras et jambe opposés lentement en expirant.",
        steps=(
            Step(
                "Départ",
                "Allongé sur le dos, bras tendus vers le plafond, hanches et genoux à 90°, bas du dos pressé contre le sol.",
            ),
            Step(
                "Extension · 3 s",
                "Expire lentement en étendant le bras et la jambe opposés sans JAMAIS laisser le bas du dos se décoller.",
            ),
            Step("Retour · 2 s", "Reviens au centre en contrôle puis change de côté."),
        ),
        do=(
            "Si le dos décolle, descends la jambe moins bas (reste à 45° au lieu du ras du sol)",
            "Mouvement lent et respiratoire",
        ),
        avoid=(
            Mistake(
                "Laisser un creux se former sous les lombaires",
                "Tu perds tout l'intérêt de l'exercice.",
            ),
            Mistake("Aller vite", "Supprime le contrôle moteur profond."),
            Mistake("Bloquer la respiration", "L'expiration longue active le transverse."),
        ),
        advice="Exercice de référence en kinésithérapie du sport pour apprendre le contrôle lombo-pelvien (anti-extension) et prévenir les douleurs de dos sur le squat/deadlift.",
    ),
    "Roue abdominale": Guide(
        focus="Bassin en rétroversion (fessiers serrés, léger dos rond) : arrête l'avancée AVANT que le bas du dos ne se creuse.",
        steps=(
            Step(
                "Départ",
                "À genoux (tapis sous les genoux), mains sur la roue, fessiers serrés, bassin basculé vers l'avant (léger dos rond haut).",
            ),
            Step(
                "Aller · 3 s",
                "Roule devant toi en laissant les hanches avancer AVEC les bras, sans jamais cambrer.",
            ),
            Step(
                "Retour · 1-2 s",
                "Ramène la roue en contractant les abdos (comme un crunch) et les dorsaux.",
            ),
        ),
        do=(
            "Progresse face à un mur qui sert de butée d'amplitude pour sécuriser l'apprentissage",
            "Garde les bras tendus (ne plie pas les coudes)",
        ),
        avoid=(
            Mistake(
                "Laisser le bas du dos se creuser",
                "Risque majeur de pincement lombaire : réduis immédiatement l'amplitude.",
            ),
            Mistake("Laisser les fesses en arrière", "Seules les épaules bougent, pas les abdos."),
            Mistake("Aller trop loin trop tôt", "Construis l'amplitude sur plusieurs semaines."),
        ),
        advice="L'un des exercices d'abdos les plus exigeants et les plus efficaces en hypertrophie/force du tronc, à condition de maîtriser la rétroversion pelvienne.",
    ),
    "Machine abdos lestée": Guide(
        focus="Enroule la colonne (côtes vers bassin) avec les abdos, bras passifs, retour contrôlé en étirement.",
        steps=(
            Step(
                "Départ",
                "Siège réglé pour aligner l'axe de la machine avec le bas de ta cage thoracique, dos calé, poignées en main.",
            ),
            Step(
                "Enroulement · 1-2 s",
                "Souffle et enroule le buste vers l'avant (flexion du tronc), contraction 1 s.",
            ),
            Step(
                "Retour · 2-3 s",
                "Reviens lentement jusqu'à l'extension neutre sans lâcher les plaques.",
            ),
        ),
        do=(
            "Si la machine bloque les jambes, ne tire pas avec les cuisses : concentre-toi sur l'enroulement du ventre",
            "Idéal pour la surcharge progressive (10-15 reps)",
        ),
        avoid=(
            Mistake("Tirer avec les bras", "Les bras/dorsaux volent le travail."),
            Mistake("Retour brutal", "Perte de tension et à-coup sur le dos."),
            Mistake("Charge excessive", "Empêche l'enroulement réel de la colonne."),
        ),
        advice="Excellente alternative au crunch poulie pour surcharger les abdos en toute sécurité et suivre facilement ta progression.",
    ),
    "Crunch sur ballon": Guide(
        focus="Profite de la courbure du ballon pour étirer légèrement les abdos en bas, puis enroule le buste en contrôle.",
        steps=(
            Step(
                "Départ",
                "Bas du dos appuyé sur le ballon, pieds écartés bien ancrés au sol, mains sur la poitrine ou près des tempes.",
            ),
            Step(
                "Montée · 1-2 s",
                "Enroule les épaules vers le bassin en soufflant, contraction 1 s en haut.",
            ),
            Step(
                "Retour · 2-3 s",
                "Redescends lentement en épousant la forme du ballon (léger étirement sans hyperextension douloureuse).",
            ),
        ),
        do=(
            "Le ballon augmente l'amplitude en étirement par rapport au sol",
            "Pieds plus écartés = meilleure stabilité",
        ),
        avoid=(
            Mistake("Tirer sur la nuque", "Regarde en diagonale vers le plafond."),
            Mistake(
                "Faire rouler le ballon d'avant en arrière", "Le ballon doit rester quasi fixe."
            ),
            Mistake("Aller trop vite", "Perte de contrôle."),
        ),
        advice="Supérieur au crunch au sol grâce à l'amplitude supplémentaire en étirement. Peut être lesté avec un disque sur la poitrine.",
    ),
    "Relevés de genoux chaise romaine": Guide(
        focus="Épaules basses, dos collé au dossier : monte les genoux PLUS HAUT que les hanches en enroulant le bas du dos.",
        steps=(
            Step(
                "Départ",
                "Avant-bras sur les coussins, épaules repoussées vers le bas (loin des oreilles), dos plaqué au dossier.",
            ),
            Step(
                "Montée · 1-2 s",
                "Monte les genoux vers la poitrine en décollant légèrement le bas du bassin du dossier (enroulement), contraction 1 s.",
            ),
            Step("Descente · 2-3 s", "Redescends lentement jusqu'en bas sans balancer."),
        ),
        do=(
            "L'enroulement du bassin en haut est indispensable pour cibler les abdos",
            "Quand c'est facile : passe jambes tendues ou tiens un haltère léger entre les pieds",
        ),
        avoid=(
            Mistake("S'arrêter à 90° sans enrouler le bassin", "Travaille surtout le psoas."),
            Mistake("Laisser les épaules s'enfoncer vers les oreilles", "Repousse les accoudoirs."),
            Mistake("Se balancer", "Marque une micro-pause en bas."),
        ),
        advice="Plus facile à stabiliser que les relevés suspendus à la barre : idéal pour vraiment sentir la brûlure sur les abdos sans être limité par la poigne.",
    ),
    "Kettlebell swing": Guide(
        focus="Mouvement balistique de hanches (pas un squat, pas un mouvement de bras) : attends le dernier moment pour reculer les hanches.",
        steps=(
            Step(
                "Départ",
                "Pieds un peu plus larges que les épaules, kettlebell ~30 cm devant toi, dos plat, épaules basses (« casser la poignée »).",
            ),
            Step(
                "Descente",
                "Tire la kettlebell haut entre les cuisses (proche de l'aine) en reculant vivement les hanches.",
            ),
            Step(
                "Poussée · explosive",
                "Projette les hanches en avant en serrant fort fessiers et abdos (planche debout) : la kettlebell flotte à hauteur de poitrine, bras détendus.",
            ),
        ),
        do=(
            "En haut, tu dois être en « planche debout » (abdos + fessiers serrés, pas cambré)",
            "Attends que tes avant-bras touchent presque ton bassin avant de plier les hanches à la descente",
        ),
        avoid=(
            Mistake(
                "Faire un squat (plier trop les genoux)",
                "Perd la puissance de la chaîne postérieure.",
            ),
            Mistake(
                "Soulever avec les bras/épaules",
                "Les bras ne sont que des cordes qui tiennent la charge.",
            ),
            Mistake(
                "Se cambrer en arrière en haut", "Comprime les lombaires : serre fort les abdos."
            ),
            Mistake("Arrondir le dos au démarrage ou à la repose", "Dos neutre du début à la fin."),
        ),
        advice="Outil exceptionnel pour la puissance de hanche, l'endurance des ischios/fessiers et le cardio sans impact (top en prépa physique ski/course).",
    ),
    "Marche du fermier": Guide(
        focus="Ramasse les charges comme un soulevé de terre, marche droit à pas rapides et contrôlés, épaules abaissées et gainage fort.",
        steps=(
            Step(
                "Départ",
                "Charges lourdes (haltères, kettlebells ou poignées farmer), dos plat pour soulever, épaules basses et légèrement en arrière, bracing 360°.",
            ),
            Step("Marche", "Marche à petits pas rapides et fluides sur 20-40 m sans te dandinier."),
            Step("Fin", "Repose les charges en pliant les jambes, dos plat."),
        ),
        do=(
            "La version unilatérale (1 seule charge = Suitcase Carry) est redoutable pour les obliques et la stabilité du dos",
            "Regard droit devant",
        ),
        avoid=(
            Mistake(
                "Se pencher sur le côté ou se dandiner",
                "Charge trop lourde ou gainage insuffisant.",
            ),
            Mistake("Épaules enroulées vers l'avant", "Garde la poitrine ouverte."),
            Mistake("Lâcher les charges en arrondissant le dos", "Repose-les proprement."),
        ),
        advice="Un des exercices les plus fonctionnels qui existent : renforce la poigne, les trapèzes et la stabilité du tronc sous charge avec un risque de blessure très faible.",
    ),
}
