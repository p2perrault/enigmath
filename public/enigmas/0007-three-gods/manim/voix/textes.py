"""
Ce que raconte le professeur dans la vidéo des trois dieux, phrase par phrase,
dans les deux langues. On le voit parler du début à la fin, au bord de la prairie.

`{nom}` marque un instant où il se passe quelque chose à l'image : la scène s'y
cale avec `self.cue("nom")`. `{nom+0.8}` ajoute en plus 0,8 s de silence juste
avant. Les deux langues ont les mêmes phrases et les mêmes repères.
"""
TEXTS = dict(
    fr=dict(
        bonjour="Bonjour, {enigme}voici une nouvelle énigme.",
        dieux="Vous êtes en présence de trois dieux. {verite}Le dieu Vérité dit toujours la vérité. "
              "{mensonge}Le dieu Mensonge dit toujours le contraire de la vérité. "
              "{aleatoire}Et le dieu Aléatoire tire à pile ou face ce qu'il va répondre.",
        but="{but}Le but : déterminer qui est qui, {pareils}sachant que les trois dieux ont la même apparence.",
        questions="{total}Vous pouvez leur poser trois questions au total, {meme}et interroger plusieurs fois le même dieu. "
                  "{ouinon}Ils doivent pouvoir y répondre {oui}par oui ou par non, "
                  "{suite}et une question peut s'appuyer sur les réponses précédentes.",
        langue="{francais}Les dieux comprennent le français, mais répondent dans leur propre langue, {daja}par da ou par ja, "
               "{sens}et vous ne savez pas lequel des deux veut dire oui.",
        savent="{savent}Enfin, chaque dieu connaît l'identité des autres, {anticipe}et peut prévoir les réponses du dieu Aléatoire.",
        q1="Première question. {q1}Quelles trois questions permettent {qui}d'identifier à coup sûr chacun des trois dieux ?",
        q2="Deuxième question. {q2}Montrez que c'est impossible en seulement deux questions, "
           "{connu}même en sachant ce que veulent dire da et ja.",
        q3="Troisième question. {autoref}Le dieu Vérité et le dieu Mensonge {bloque}sont incapables de répondre "
           "à certaines questions autoréférentielles. {droit}En admettant que l'on ait le droit d'exploiter cette incapacité, "
           "{deux}identifiez les trois dieux à coup sûr, en seulement deux questions.",
        fin="À vous de jouer !",
    ),
    en=dict(
        bonjour="Hello, {enigme}here is a new puzzle.",
        dieux="You are in the presence of three gods. {verite}The god Truth always tells the truth. "
              "{mensonge}The god Lie always says the opposite of the truth. "
              "{aleatoire}And the god Random flips a coin to decide what to answer.",
        but="{but}The goal: work out who is who, {pareils}knowing that the three gods look exactly the same.",
        questions="{total}You may ask them three questions in total, {meme}and question the same god several times. "
                  "{ouinon}They must be able to answer them {oui}by yes or no, "
                  "{suite}and a question may build on the previous answers.",
        langue="{francais}The gods understand your language, but they answer in a language of their own, {daja}with da or ja, "
               "{sens}and you do not know which of the two means yes.",
        savent="{savent}Finally, each god knows the identity of the others, {anticipe}and can foresee the answers of the god Random.",
        q1="First question. {q1}Which three questions make it possible {qui}to identify for certain each of the three gods?",
        q2="Second question. {q2}Show that it is impossible with only two questions, "
           "{connu}even when you know what da and ja mean.",
        q3="Third question. {autoref}The god Truth and the god Lie {bloque}are unable to answer "
           "certain self-referential questions. {droit}Assuming that you are allowed to exploit this inability, "
           "{deux}identify the three gods for certain, with only two questions.",
        fin="Your turn!",
    ),
)

# Ce que la voix doit lire autrement que ce qui est écrit
SPELLING = dict(
    fr={"par da ou par ja": "par da, ou par ja", "veulent dire da et ja": "veulent dire da, et ja"},
    en={"with da or ja": "with dah, or yah", "what da and ja mean": "what dah and yah mean"},
)
