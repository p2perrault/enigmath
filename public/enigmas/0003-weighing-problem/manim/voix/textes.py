"""
Ce que raconte le professeur dans la vidéo de la balance, phrase par phrase,
dans les deux langues. On le voit parler du début à la fin.

`{nom}` marque un instant où il se passe quelque chose à l'image : la scène s'y
cale avec `self.cue("nom")`. `{nom+0.8}` ajoute en plus 0,8 s de silence juste
avant. Les deux langues ont les mêmes phrases et les mêmes repères.
"""
TEXTS = dict(
    fr=dict(
        bonjour="Bonjour, {enigme}voici une nouvelle énigme.",
        billes="On vous donne {billes}des billes qui se ressemblent toutes. "
               "{poids}Elles ont toutes le même poids, {sauf}sauf une : "
               "{intruse}l'intruse, dont le poids est un peu différent.",
        balance="Le but : {but}trouver l'intruse. {balance+0.2}Pour cela, on dispose d'une balance {plateaux}à deux plateaux. "
                "{egal}Elle indique seulement si les deux côtés ont {meme}le même poids, "
                "{penche}ou bien lequel est le plus lourd.",
        question_1="Première question. {legere}On sait que l'intruse est plus légère. "
                   "{vingt_sept}Trouvez-la parmi vingt-sept billes, {trois}en trois pesées au plus.",
        question_2="Deuxième question. {inconnu}Cette fois, on ne sait pas si l'intruse est {lourde}plus lourde "
                   "{legere}ou plus légère. {treize}Trouvez-la parmi treize billes, {trois}toujours en trois pesées au plus.",
        question_3="Troisième question : {general}la généralisation. {p}On a droit à P pesées. "
                   "{n}Quel est, en fonction de P, {max}le plus grand nombre N de billes "
                   "{strategie}pour lequel une stratégie permet de trouver l'intruse {au_plus}en au plus P pesées, "
                   "{deux_sens}quand elle peut être {lourde}plus lourde {legere}ou plus légère ?",
        fin="À vous de jouer !",
    ),
    en=dict(
        bonjour="Hello, {enigme}here is a new puzzle.",
        billes="You are given {billes}some balls that all look the same. "
               "{poids}They all have the same weight, {sauf}except one: "
               "{intruse}the intruder, whose weight is slightly different.",
        balance="The goal is {but}to find the intruder. {balance+0.2}To help you, you are given {plateaux}a balance with two pans. "
                "{egal}It only tells you whether both sides {meme}weigh the same, "
                "{penche}or which side is heavier.",
        question_1="First question. {legere}You know that the intruder is lighter. "
                   "{vingt_sept}Find it among twenty-seven balls, {trois}in at most three weighings.",
        question_2="Second question. {inconnu}This time, you don't know whether the intruder is {lourde}heavier "
                   "{legere}or lighter. {treize}Find it among thirteen balls, {trois}still in at most three weighings.",
        question_3="Third question: {general}the general case. {p}You are allowed P weighings. "
                   "{n}As a function of P, {max}what is the largest number N of balls "
                   "{strategie}for which some strategy finds the intruder {au_plus}in at most P weighings, "
                   "{deux_sens}when it may be {lourde}heavier {legere}or lighter?",
        fin="Your turn!",
    ),
)

# Ce que la voix doit lire autrement que ce qui est écrit (les lettres seules surtout)
SPELLING = dict(
    fr={
        "droit à P pesées": "droit à pé pesées",
        "en fonction de P,": "en fonction de pé,",
        "nombre N de billes": "nombre enne de billes",
        "au plus P pesées": "au plus pé pesées",
    },
    en={},
)
