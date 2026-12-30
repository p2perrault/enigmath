"""
Ce que raconte le professeur dans la vidéo des âges des enfants, phrase par
phrase, dans les deux langues. Il joue monsieur A, le père ; son ami, monsieur B,
lui répond : la scène dit à qui est chaque réplique (`self.speak(..., by=...)`).

`{nom}` marque un instant où il se passe quelque chose à l'image : la scène s'y
cale avec `self.cue("nom")`. `{nom+0.8}` ajoute en plus 0,8 s de silence juste
avant. Les deux langues ont les mêmes phrases et les mêmes repères.
"""
TEXTS = dict(
    fr=dict(
        bonjour="Bonjour, {enigme}voici une nouvelle énigme.",
        rencontre="Dans la rue, {ami}je tombe par hasard sur mon vieil ami, monsieur B. {salut}On se salue, et il me demande :",
        enfants="{b1}Tu as des enfants ? {a1+0.2}Oui, j'en ai trois ! {b2+0.35}Quels âges ont-ils ?",
        produit="{aime}Comme j'aime les énigmes, je lui réponds : {produit}le produit de leurs âges donne trente-six. "
                "{b3+0.2}D'accord, mais tu dois me donner un peu plus d'indications.",
        panneau="{montre}Tu vois le nombre sur le panneau, là-bas ? {somme}Eh bien, c'est la somme de leurs âges. "
                "{pense}Il réfléchit, puis me répond : {b4}très bien, mais je ne peux toujours pas trouver.",
        aine="{ajoute}J'ajoute alors : {aine+0.3}l'aîné est un garçon. {trouve+0.25}Et là, il s'écrie : {dit+0.1}j'ai trouvé !",
        q1="Première question. {q1}Quels âges ont mes trois enfants ?",
        q2="Deuxième question. {autre}Existe-t-il un autre produit N, {n36}différent de trente-six, {meme}qui mène à la même énigme ? "
           "{liste}Si oui, listez tous ces nombres jusqu'à cent.",
        ntc="{ntc}Un tel N est appelé nombre triplement curieux, {triplets}et les deux triplets {a}a, {b}b, {c}c et {d}d, {e}e, {f}f, "
            "{vaut}dont le produit vaut N, {nom}sont ses triplets mystérieux.",
        q3="Troisième question. {q3}Montrez que ces deux triplets mystérieux {commun}n'ont aucun élément en commun.",
        q4="Quatrième question. {q4}Montrez qu'un nombre triplement curieux {puissance}n'est jamais une puissance d'un nombre premier.",
        q5="Cinquième question. {q5}Montrez qu'il s'écrit toujours {quatre}comme le produit d'au moins quatre nombres premiers, "
           "{distincts}pas forcément distincts.",
        q6="Sixième question. {q6}Soit p un nombre premier {deux}tel que deux p moins un soit aussi premier. "
           "{n}Montrez que N, égal à p au carré, fois deux p moins un au carré, {curieux}est triplement curieux.",
        fin="À vous de jouer !",
    ),
    en=dict(
        bonjour="Hello, {enigme}here is a new puzzle.",
        rencontre="In the street, {ami}I run into my old friend, Mister B. {salut}We greet each other, and he asks me:",
        enfants="{b1}Do you have children? {a1+0.2}Yes, I have three! {b2+0.35}How old are they?",
        produit="{aime}As I love puzzles, I answer him: {produit}the product of their ages is thirty-six. "
                "{b3+0.2}OK, but you need to give me a bit more information.",
        panneau="{montre}You see the number on that sign, over there? {somme}Well, that is the sum of their ages. "
                "{pense}He thinks for a moment, then answers: {b4}very good, but I still cannot figure it out.",
        aine="{ajoute}So I add: {aine+0.3}the eldest is a boy. {trouve+0.25}And then, he cries out: {dit+0.1}I've got it!",
        q1="First question. {q1}How old are my three children?",
        q2="Second question. {autre}Is there another product N, {n36}different from thirty-six, {meme}that leads to the same puzzle? "
           "{liste}If so, list all such numbers up to one hundred.",
        ntc="{ntc}Such an N is called a curious triple number, {triplets}and the two triples {a}a, {b}b, {c}c and {d}d, {e}e, {f}f, "
            "{vaut}whose product is N, {nom}are its mysterious triples.",
        q3="Third question. {q3}Show that these two mysterious triples {commun}have no element in common.",
        q4="Fourth question. {q4}Show that a curious triple number {puissance}is never a power of a prime number.",
        q5="Fifth question. {q5}Show that it can always be written {quatre}as a product of at least four prime numbers, "
           "{distincts}not necessarily distinct.",
        q6="Sixth question. {q6}Let p be a prime number {deux}such that two p minus one is also prime. "
           "{n}Show that N, equal to p squared, times two p minus one squared, {curieux}is a curious triple number.",
        fin="Your turn!",
    ),
)

# Ce que la voix doit lire autrement que ce qui est écrit (les lettres seules surtout)
SPELLING = dict(
    fr={
        "monsieur B.": "monsieur Bé.",
        "un autre produit N,": "un autre produit enne,",
        "jusqu'à cent.": "jusqu'à 100.",                              # sinon, elle dit « cente »
        "Un tel N est": "Un tel enne est",
        "a, b, c et d, e, f,": "a, bé, cé, et dé, euh, effe,",        # « eu » se dirait « u », comme dans « j'ai eu »
        "vaut N,": "vaut enne,",
        "Soit p un": "Soit pé un",
        "deux p moins un": "deux pé moins un",
        "que N, égal à p au carré": "que enne, égal à pé au carré",
    },
    en={
        "a, b, c and d, e, f,": "A, B, C, and D, E, F,",
        "Let p be": "Let P be",
        "two p minus one": "two P minus one",
        "equal to p squared": "equal to P squared",
    },
)
