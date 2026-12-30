"""
Ce que raconte le professeur, phrase par phrase, dans les deux langues.

`{nom}` marque un instant où il se passe quelque chose à l'image : la scène s'y
cale avec `self.cue("nom")`. `{nom+0.8}` ajoute en plus 0,8 s de silence juste
avant. Les deux langues ont les mêmes phrases et les mêmes repères.
"""
TEXTS = dict(
    fr=dict(
        bonjour="Bonjour, {enigme}voici une nouvelle énigme.",
        eleves="Je vous présente {p}Priscillia, et {s}Sofiane.",
        choix="Je choisis en secret {nombres}deux nombres entiers. Ils sont {regle_1}différents, "
              "supérieurs ou égaux à deux, et leur {regle_2}somme est inférieure ou égale à cent.",
        somme="À Sofiane, je confie {somme}la somme de ces deux nombres.",
        produit="Priscillia, elle, reçoit {produit}leur produit.",
        rencontre="Priscillia et Sofiane se retrouvent. {ecoutez}Écoutez bien leur conversation.",
        p_ignore="Priscillia commence : {dit}je ne connais pas ces deux nombres.",
        s_savait="Sofiane répond : {dit}je savais que tu dirais ça !",
        p_trouve="Priscillia réfléchit, puis s'écrie : {ah}ah, {dit}alors j'ai trouvé !",
        s_trouve="Et Sofiane, à son tour : {ah}ah, {dit}alors moi aussi !",
        question_1="Première question : {question}quels sont ces deux nombres ?",
        retour="Deuxième question. {retour}Revenons en arrière : {cent+0.25}la limite était de cent.",
        question_2="{remplace}Remplaçons cent par un nombre plus grand. "
                   "{question}Quel est le plus grand entier pour lequel il est toujours possible de "
                   "trouver les deux nombres, après avoir assisté à cette conversation ?",
        fin="À vous de jouer !",
    ),
    en=dict(
        bonjour="Hello, {enigme}here is a new puzzle.",
        eleves="Let me introduce {p}Priscillia, and {s}Sofiane.",
        choix="I secretly choose {nombres}two whole numbers. They are {regle_1}different, "
              "both greater than or equal to two, and their {regle_2}sum is less than or equal to one hundred.",
        somme="To Sofiane, I reveal {somme}the sum of the two numbers.",
        produit="And to Priscillia, I reveal {produit}their product.",
        rencontre="Priscillia and Sofiane then meet. {ecoutez}Listen carefully to their conversation.",
        p_ignore="Priscillia begins: {dit}I don't know these two numbers.",
        s_savait="Sofiane replies: {dit}I knew you would say that!",
        p_trouve="Priscillia thinks it over, then exclaims: {ah}ah, {dit}then I've found them!",
        s_trouve="And Sofiane, in turn: {ah}ah, {dit}then so have I!",
        question_1="First question: {question}what are these two numbers?",
        retour="Second question. {retour}Let's go back in time: {cent+0.25}the limit was one hundred.",
        question_2="{remplace}Let's replace one hundred with a larger number. "
                   "{question}What is the largest whole number for which it is still possible to "
                   "find the two numbers, after hearing this conversation?",
        fin="Your turn!",
    ),
)

# Ce que la voix de synthèse lirait mal, écrit comme elle le prononce bien
SPELLING = dict(
    fr={"Freudenthal": "Froïdenntal", "cent.": "100."},       # sinon, elle dit « cente »
    en={"Freudenthal": "Froydentahl"},
)
