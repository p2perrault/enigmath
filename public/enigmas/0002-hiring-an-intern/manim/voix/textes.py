"""
Ce que raconte le professeur dans la vidéo du stagiaire, phrase par phrase,
dans les deux langues.

`{nom}` marque un instant où il se passe quelque chose à l'image : la scène s'y
cale avec `self.cue("nom")`. `{nom+0.8}` ajoute en plus 0,8 s de silence juste
avant. Les deux langues ont les mêmes phrases et les mêmes repères.
"""
TEXTS = dict(
    fr=dict(
        bonjour="Bonjour, {enigme}voici une nouvelle énigme.",
        entreprise="Une entreprise {stage}veut recruter un stagiaire. {entretiens}Elle reçoit en entretien "
                   "des étudiants d'une université, {un}l'un après l'autre.",
        releve="Chaque étudiant {releve}présente son relevé de notes, {moyenne}avec sa moyenne annuelle : "
               "{note}une note entre zéro et un.",
        decision="Après chaque entretien, l'entreprise doit décider {vite}tout de suite : "
                 "{oui}soit engager cet étudiant, {stop}et tout s'arrête ; "
                 "{non+0.2}soit le refuser définitivement, {suivant}et faire entrer le suivant.",
        note_seule="Un peu négligente, {note}l'entreprise ne regarde que la note.",
        tours="Il y a {n}n entretiens, {deux}avec n au moins égal à deux, {connu}et l'entreprise connaît n.",
        tirage="À chaque entretien, {tirage}l'étudiant est tiré au hasard parmi tous ceux de l'université, "
               "{remise+0.3}avec remise : {revient}le même étudiant peut revenir plusieurs fois.",
        question_1="Première question. {strategie}Existe-t-il une stratégie qui garantisse à l'entreprise "
                   "{meilleur}de recruter l'étudiant qui a la meilleure note parmi les n, "
                   "{proba}avec une probabilité d'au moins un sur e ?",
        archives="Deuxième question. {archives}L'entreprise a consulté ses archives : "
                 "{loi}elle connaît maintenant la répartition des notes dans l'université.",
        protocole="De plus, l'université suit un protocole spécial, {raison}pour ne pas faire passer trop "
                  "tôt un {excellent}excellent candidat, au détriment {moyens}des profils intermédiaires. "
                  "{tire+0.3}L'étudiant en position i est tiré uniformément parmi ceux "
                  "{intervalle}dont la note est comprise entre a indice i et b indice i inclus. "
                  "{suites+0.2}Les a indice i décroissent, les b indice i croissent, "
                  "{connues}et l'entreprise les connaît.",
        moitie="Montrez que l'entreprise peut faire en sorte {moitie}que l'espérance de la note de son "
               "stagiaire vaille au moins la moitié {max}de l'espérance de la meilleure note parmi les n.",
        mieux="{mieux}Peut-on faire mieux ?",
        ordre="Troisième question. {ordre}Avant le début des entretiens, l'entreprise peut maintenant les "
              "{ranger}ranger dans l'ordre qu'elle veut. {optimal}Elle applique ensuite la meilleure stratégie "
              "possible. {question}Quel ordre doit-elle choisir, {pour}pour que l'espérance de la note de son "
              "stagiaire soit la plus grande ?",
        fin="À vous de jouer !",
    ),
    en=dict(
        bonjour="Hello, {enigme}here is a new puzzle.",
        entreprise="A company {stage}wants to hire an intern. {entretiens}It interviews students from a "
                   "university, {un}one at a time.",
        releve="Each student {releve}brings their transcript, {moyenne}with their yearly average: "
               "{note}a score between zero and one.",
        decision="After each interview, the company must decide {vite}right away: "
                 "{oui}either hire this student, {stop}and stop there, "
                 "{non+0.2}or turn them down for good, {suivant}and call in the next one.",
        note_seule="Rather careless, {note}the company only looks at the score.",
        tours="There are {n}n interviews, {deux}with n at least two, {connu}and the company knows n.",
        tirage="For each interview, {tirage}the student is drawn at random from the whole university, "
               "{remise+0.3}with replacement: {revient}the same student may come back several times.",
        question_1="First question. {strategie}Is there a strategy that guarantees the company "
                   "{meilleur}will hire the student with the best score among the n, "
                   "{proba}with probability at least one over e?",
        archives="Second question. {archives}The company has gone through its records: "
                 "{loi}it now knows how scores are distributed across the university.",
        protocole="Moreover, the university follows a special protocol, {raison}so as not to pick an "
                  "excellent candidate too early, at the expense of intermediate profiles. "
                  "{tire+0.3}The student in position i is drawn uniformly among those "
                  "{intervalle}whose score lies between a sub i and b sub i. "
                  "{suites+0.2}The a sub i decrease, the b sub i increase, "
                  "{connues}and the company knows them.",
        moitie="Show that the company can make sure {moitie}that the expected score of its new intern is "
               "at least half {max}the expected score of the best student among the n.",
        mieux="{mieux}Can we do better?",
        ordre="Third question. {ordre}Now, before the interviews begin, the company may {ranger}put them in any "
              "order it likes. {optimal}It then plays the best possible strategy. {question}Which order "
              "should it choose, {pour}so that the expected score of its new intern is as high as possible?",
        fin="Your turn!",
    ),
)

# Ce que la voix de synthèse lirait mal, écrit comme elle le prononce bien
SPELLING = dict(
    fr={
        "n entretiens": "enne entretiens", "avec n au": "avec enne au", "connaît n.": "connaît enne.",
        "parmi les n": "parmi les enne",
        "un sur e ?": "un sur euh ?",                                                # sinon, le e ne s'entend pas
        "uniformément parmi ceux": "uniformément, parmi ceux",                       # sinon, « parmi » est doublé
        "a indice i et b indice i inclus": "a, indice i, et b, indice i, inclus",   # sinon, le dernier i se perd
        "Les a indice i décroissent, les b indice i croissent": "Les a, indice i, décroissent ; les b, indice i, croissent",
    },
    en={"among the n": "among the N"},                                               # sinon, on entend « m »
)
