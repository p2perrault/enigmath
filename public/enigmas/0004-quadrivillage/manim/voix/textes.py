"""
Ce que raconte le professeur dans la vidéo de Quadrivillage, phrase par phrase,
dans les deux langues.

`{nom}` marque un instant où il se passe quelque chose à l'image : la scène s'y
cale avec `self.cue("nom")`. `{nom+0.8}` ajoute en plus 0,8 s de silence juste
avant. Les deux langues ont les mêmes phrases et les mêmes repères.
"""
TEXTS = dict(
    fr=dict(
        bonjour="Bonjour, {enigme}voici une nouvelle énigme.",
        village="Le village de Quadrivillage {rues}est organisé selon un quadrillage de rues. "
                "{maisons}À certaines intersections se trouve une maison, {n}pour un total de n maisons, "
                "{habitant}et chaque maison abrite exactement un habitant.",
        allee="En tant que {echarpe}maire, {maire}je souhaite construire une Grande Allée : {route}une route qui traverse "
              "le village {droite}en ligne droite, de façon oblique. {but}Je veux la placer de manière à réduire "
              "au maximum {trajet}le temps de trajet des habitants pour s'y rendre.",
        question_1="Première question. {rues}On suppose que les habitants se déplacent uniquement {long}le long des rues. "
                   "{temps}Pour une Grande Allée donnée, {trajet}quel est le temps de trajet d'un habitant jusqu'à elle ?",
        question_2="Deuxième question. {algo}Proposez un algorithme {position}qui trouve la position optimale de la Grande "
                   "Allée, {somme}celle qui rend minimale la somme des temps de trajet {tous}de tous les habitants, "
                   "{temps}en un temps quasi quadratique en n.",
        question_3="Troisième question. {voisins}Plusieurs villages voisins, eux aussi en quadrillage, {veulent}veulent "
                   "construire leur Grande Allée, avec le même objectif. {paralleles}Mais selon la tradition locale, "
                   "{toutes}toutes ces Grandes Allées doivent être parallèles. {maires}Les maires se réunissent donc pour "
                   "fixer ensemble {meilleure}la meilleure position de chacune. {d}Avec d villages de n habitants chacun, "
                   "{algo}décrivez un algorithme {grand_o}en grand O de d n carré, log de d n, qui résout ce problème.",
        fin="À vous de jouer !",
    ),
    en=dict(
        bonjour="Hello, {enigme}here is a new puzzle.",
        village="The village of Quadrivillage {rues}is laid out on a grid of streets. "
                "{maisons}At some intersections there is a house, {n}for a total of n houses, "
                "{habitant}and each house shelters exactly one inhabitant.",
        allee="As {echarpe}mayor, {maire}I want to build a Grand Avenue: {route}a road crossing the village {droite}in a "
              "straight line, at a slant. {but}I want to place it so that the inhabitants' travel time to "
              "reach it is as short as possible.",
        question_1="First question. {rues}Assume the inhabitants move only {long}along the streets. "
                   "{temps}For a given Grand Avenue, {trajet}what is an inhabitant's travel time to reach it?",
        question_2="Second question. {algo}Find an algorithm {position}that gives the best position of the Grand Avenue, "
                   "{somme}the one that minimizes the sum of all the inhabitants' travel times, "
                   "{temps}in quasi-quadratic time in n.",
        question_3="Third question. {voisins}Several neighboring villages, also laid out on grids, {veulent}want to build "
                   "their own Grand Avenue, with the same goal. {paralleles}But by local tradition, {toutes}all these "
                   "Grand Avenues must be parallel. {maires}So the mayors meet to set {meilleure}the best position of each "
                   "one together. {d}With d villages of n inhabitants each, {algo}describe an algorithm {grand_o}in big O "
                   "of d n squared, log of d n, that solves this problem.",
        fin="Your turn!",
    ),
)

# Les phrases où l'on ne voit pas le professeur parler : hors champ d'un bout à l'autre (None), ou visible seulement entre
# deux repères (« » : le début, ou la fin). Voir accorde.py.
OFF = dict(village=("", "rues"), allee=("", "droite", 0.7), question_1=None, question_2=None, question_3=("voisins", "", 0.45))

# Ce que la voix doit lire autrement que ce qui est écrit (les lettres seules surtout)
SPELLING = dict(
    fr={
        "total de n maisons": "total de enne maisons",
        "quadratique en n.": "quadratique en enne.",
        "Avec d villages de n habitants": "Avec dé villages de enne habitants",
        "grand O de d n carré, log de d n,": "grand O de dé enne carré, log de dé enne,",
    },
    en={
        "With d villages": "With dee villages",
        "quasi-quadratic time in n.": "quasi-quadratic time in en.",
        "big O of d n squared, log of d n,": "big O of dee en squared, log of dee en,",
    },
)
