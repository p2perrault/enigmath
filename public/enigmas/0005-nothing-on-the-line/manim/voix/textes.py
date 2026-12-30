"""
Ce que raconte le professeur dans la vidéo « Rien sur la ligne », phrase par
phrase, dans les deux langues. Il est derrière une table de casino. Les
formules se lisent à l'image : il ne les épelle pas.

`{nom}` marque un instant où il se passe quelque chose à l'image : la scène s'y
cale avec `self.cue("nom")`. `{nom+0.8}` ajoute en plus 0,8 s de silence juste
avant. Les deux langues ont les mêmes phrases et les mêmes repères.
"""
TEXTS = dict(
    fr=dict(
        bonjour="Bonjour, {enigme}voici une nouvelle énigme.",
        ligne="Sur une ligne infinie de cases, {jeton}je pose un seul jeton, sur la case zéro. {but}Le but : vider la ligne, "
              "{actions}avec des actions autorisées.",
        action="Une action, {suites}c'est un échange entre deux suites d'entiers : {fenetre}sur des cases consécutives, "
               "{retire}on retire les jetons de la première, {ajoute}puis on ajoute ceux de la seconde.",
        regle="{assez}Il faut avoir assez de jetons à retirer, {sens}et l'échange peut aussi se faire dans l'autre sens.",
        q1="Première question. {q1}Résolvez le jeu {a}avec ces deux actions autorisées.",
        q2="Deuxième question. {q2}Montrez que, pour que le jeu soit résoluble, {zeros}il faut qu'une des actions "
           "autorisées ait un côté constitué uniquement de zéros.",
        q3="Troisième question. {q3}Avec ces deux actions, {resoluble}le jeu est-il résoluble ?",
        q4="Quatrième question. {q4}Et avec ces deux-là ?",
        q5="Cinquième question. {polynome}À chaque action, on associe un polynôme, {coef}dont les coefficients sont les "
           "différences entre ses deux côtés. {montrez}Montrez que le jeu est résoluble si et seulement si "
           "{cote}une action au moins a un côté constitué uniquement de zéros, {ideal}et si l'idéal engendré par tous ces "
           "polynômes contient une puissance de X.",
        q6="Sixième question. {q6}On suppose que les coefficients constants de ces polynômes sont premiers entre eux dans "
           "leur ensemble. {forte}Trouvez alors une condition nécessaire et suffisante plus forte que la précédente.",
        q7="Septième question. {pq}Il n'y a plus que deux actions, de polynômes P et Q. {positif}L'un des deux est à "
           "coefficients positifs, et un côté de son action est nul. {premiers}P de zéro et Q de zéro sont premiers entre "
           "eux, {dominant}et le coefficient dominant de P ou de Q vaut plus ou moins un. {resultant}Montrez que le jeu est "
           "résoluble si et seulement si le résultant de P et Q vaut plus ou moins un.",
        q8="Huitième question. {croissants}P et Q sont deux polynômes à coefficients croissants, {signes}positifs pour P, "
           "négatifs pour Q. {dominants}Le coefficient dominant de P est strictement plus grand que un ; celui de Q vaut "
           "moins un. {jeu}Montrez que le jeu associé aux polynômes P de X et un plus X Q de X n'est pas résoluble.",
        q9="Neuvième question. {a}La suite a est formée d'un seul un, suivi de q zéros ; {b}la suite b, de p zéros. "
           "{actions}Avec ces deux actions, {divise}montrez que le jeu est résoluble si et seulement si p divise q.",
        q10="Dixième question. {grille}On passe à une grille infinie. {origine}Au départ, un seul jeton est posé en zéro, "
            "zéro. {tableaux}Une action échange maintenant deux tableaux carrés de nombres. {condition}Trouvez une condition "
            "nécessaire et suffisante pour que le jeu soit résoluble, en fonction des actions autorisées.",
        q11="Onzième question. {q11}Avec ces deux actions, pas forcément de même taille, {resoluble}le jeu est-il résoluble ?",
        fin="À vous de jouer !",
    ),
    en=dict(
        bonjour="Hello, {enigme}here is a new puzzle.",
        ligne="On an infinite line of cells, {jeton}I place a single token, on cell zero. {but}The goal: clear the line, "
              "{actions}using allowed actions.",
        action="An action is simply {suites}a swap between two sequences of integers: {fenetre}on consecutive cells, "
               "{retire}remove the tokens of the first, {ajoute}then add those of the second.",
        regle="{assez}There must be enough tokens to remove, {sens}and the swap can also be done the other way round.",
        q1="First question. {q1}Solve the game {a}with these two allowed actions.",
        q2="Second question. {q2}Show that, for the game to be solvable, {zeros}one of the allowed actions "
           "must have a side made only of zeros.",
        q3="Third question. {q3}With these two actions, {resoluble}is the game solvable?",
        q4="Fourth question. {q4}And with these two?",
        q5="Fifth question. {polynome}To each action, we associate a polynomial, {coef}whose coefficients are the "
           "differences between its two sides. {montrez}Show that the game is solvable if and only if "
           "{cote}at least one action has a side made only of zeros, {ideal}and the ideal generated by all these "
           "polynomials contains a power of X.",
        q6="Sixth question. {q6}Assume that the constant coefficients of these polynomials are coprime as a whole. "
           "{forte}Then find a necessary and sufficient condition, stronger than the previous one.",
        q7="Seventh question. {pq}There are now only two actions, with polynomials P and Q. {positif}One of the two has "
           "nonnegative coefficients, and one side of its action is zero. {premiers}P of zero and Q of zero are coprime, "
           "{dominant}and the leading coefficient of P or of Q is plus or minus one. {resultant}Show that the game is "
           "solvable if and only if the resultant of P and Q is plus or minus one.",
        q8="Eighth question. {croissants}P and Q are two polynomials with increasing coefficients, {signes}positive for P, "
           "negative for Q. {dominants}The leading coefficient of P is strictly greater than one; that of Q is minus one. "
           "{jeu}Show that the game associated with the polynomials P of X and one plus X Q of X is not solvable.",
        q9="Ninth question. {a}The sequence a is made of a single one, followed by q zeros; {b}the sequence b, of p zeros. "
           "{actions}With these two actions, {divise}show that the game is solvable if and only if p divides q.",
        q10="Tenth question. {grille}We move to an infinite grid. {origine}At the start, a single token sits at zero, zero. "
            "{tableaux}An action now swaps two square arrays of numbers. {condition}Find a necessary and sufficient "
            "condition for the game to be solvable, in terms of the allowed actions.",
        q11="Eleventh question. {q11}With these two actions, not necessarily of the same size, {resoluble}is the game solvable?",
        fin="Your turn!",
    ),
)

# Les phrases où l'on ne voit pas le professeur parler : hors champ d'un bout à l'autre (None), ou visible seulement entre
# deux repères (« » : le début, ou la fin). Derrière la table, on le voit de plus loin : sa bouche compte moins. Voir accorde.py.
OFF = dict(q10=("", "grille", 0.45), q11=None,
           **{name: ("", "", 0.45) for name in ("ligne", "action", "regle", "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9")})

# Ce que la voix doit lire autrement que ce qui est écrit (les lettres seules surtout)
SPELLING = dict(
    fr={
        "une puissance de X.": "une puissance de iks.",
        "de polynômes P et Q.": "de polynômes pé et ku.",
        "P de zéro et Q de zéro": "pé de zéro et ku de zéro",
        "de P ou de Q vaut": "de pé ou de ku vaut",
        "le résultant de P et Q": "le résultant de pé et ku",
        "P et Q sont deux": "pé et ku sont deux",
        "positifs pour P, ": "positifs pour pé, ",
        "négatifs pour Q.": "négatifs pour ku.",
        "dominant de P est": "dominant de pé est",
        "celui de Q vaut": "celui de ku vaut",
        "P de X et un plus X Q de X": "pé de iks, et un plus iks ku de iks,",
        "suivi de q zéros": "suivi de ku zéros",
        "la suite b, de p zéros": "la suite bé, de pé zéros",
        "si p divise q.": "si pé divise ku.",
    },
    en={
        "The sequence a is": "The sequence ay is",
        "followed by q zeros": "followed by queue zeros",
        "the sequence b, of p zeros": "the sequence bee, of pee zeros",
        "if p divides q.": "if pee divides queue.",
    },
)
