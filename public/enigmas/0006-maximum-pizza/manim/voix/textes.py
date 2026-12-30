"""
Ce que raconte le professeur dans la vidéo de la pizza, phrase par phrase,
dans les deux langues. On le voit parler du début à la fin, derrière la table.

`{nom}` marque un instant où il se passe quelque chose à l'image : la scène s'y
cale avec `self.cue("nom")`. `{nom+0.8}` ajoute en plus 0,8 s de silence juste
avant. Les deux langues ont les mêmes phrases et les mêmes repères.
"""
TEXTS = dict(
    fr=dict(
        bonjour="Bonjour, {enigme}voici une nouvelle énigme.",
        partage="{alice}Alice et {bob}Bob se partagent {pizza}une pizza, {protocole}selon le protocole de politesse de la pizza.",
        decoupe="{coupe}D'abord, Bob découpe la pizza {n}en un nombre n de parts, {tailles}de tailles quelconques, pas forcément égales.",
        alice="{alice}Alice commence, {choix}en prenant la part de son choix.",
        tour="{tour}Ensuite, chacun son tour, ils prennent une part. {politesse}Mais par politesse, "
             "{voisine}elle doit être voisine d'une part déjà retirée.",
        deux="{deux}Ainsi, à chaque coup, sauf le premier et le dernier, {choix}un joueur a exactement deux choix.",
        but="{but}Le but d'Alice : {max}manger le plus de pizza possible.",
        q1="Première question. {q1}Montrez qu'Alice peut manger {moitie}au moins la moitié de la pizza, "
           "{pair}avec un nombre pair de parts.",
        q2="Deuxième question. {q2}Après sa première part, {suivre}Alice prend toujours celle que Bob vient de révéler. "
           "{tiers}Montrez qu'elle peut ainsi manger au moins un tiers de la pizza.",
        q3="Troisième question. {q3}Montrez que c'est le mieux qu'elle puisse faire, {suivre}en suivant toujours Bob de cette façon.",
        q4="Quatrième question. {q4}Montrez que Bob peut choisir une découpe {cinq}qui lui assure de manger "
           "au moins cinq neuvièmes de la pizza.",
        q5="Cinquième question. {q5}Montrez qu'Alice peut toujours manger {quatre}au moins quatre neuvièmes de la pizza.",
        fin="À vous de jouer !",
    ),
    en=dict(
        bonjour="Hello, {enigme}here is a new puzzle.",
        partage="{alice}Alice and {bob}Bob share {pizza}a pizza, {protocole}following the pizza politeness protocol.",
        decoupe="{coupe}First, Bob cuts the pizza {n}into some number n of pieces, {tailles}of any sizes, not necessarily equal.",
        alice="{alice}Alice goes first, {choix}and takes any piece she likes.",
        tour="{tour}Then, one after the other, they take a piece. {politesse}But out of politeness, "
             "{voisine}it must be next to a piece already taken.",
        deux="{deux}So, at every move, except the first and the last, {choix}a player has exactly two choices.",
        but="{but}Alice's goal: {max}to eat as much pizza as possible.",
        q1="First question. {q1}Show that Alice can eat {moitie}at least half of the pizza, "
           "{pair}when the number of pieces is even.",
        q2="Second question. {q2}After her first piece, {suivre}Alice always takes the one that Bob has just revealed. "
           "{tiers}Show that this way, she can eat at least a third of the pizza.",
        q3="Third question. {q3}Show that this is the best she can do, {suivre}if she always follows Bob in this way.",
        q4="Fourth question. {q4}Show that Bob can choose a way of cutting {cinq}that guarantees him "
           "at least five ninths of the pizza.",
        q5="Fifth question. {q5}Show that Alice can always manage to eat {quatre}at least four ninths of the pizza.",
        fin="Your turn!",
    ),
)

# Ce que la voix doit lire autrement que ce qui est écrit (les lettres seules surtout)
SPELLING = dict(
    fr={"nombre n de parts": "nombre « enne », de parts"},       # sinon, on entend « une »
    en={"number n of pieces": "number N, of pieces"},
)
