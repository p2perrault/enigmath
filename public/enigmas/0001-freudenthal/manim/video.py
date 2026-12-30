"""
L'énigme de Freudenthal : retrouver deux nombres d'après une conversation.

    python video.py                      la vidéo, ses deux bandes son et sa miniature, dans videos/
    python video.py miniature            la miniature seulement
    manimgl video.py Video               une répétition, dans une fenêtre

Le professeur choisit les deux nombres, puis confie leur somme à Sofiane et leur produit à Priscillia. Le style est relevé case
par case sur une image modèle : la miniature en reprend le cadrage, et la vidéo arrive à cette même image à la fin du dialogue
(`dialogue`).

Le récit est dans voix/, une phrase par fichier, et l'image se cale toute seule sur la voix : aucun instant n'est
écrit ici. Tout se mesure en cases (`FINE`).
"""
from pathlib import Path

from enigmanim import *
from enigmanim.pixelfont import LINE

HERE = Path(__file__).resolve().parent

P_X, S_X = -53 * FINE, 57 * FINE       # leur place sur l'image modèle


class Image(Stage):
    """La miniature : l'image modèle, au même cadrage."""

    def construct(self):
        p = Character("P", "blue", x=P_X, turn=10, look_x=1)          # Priscillia
        s = Character("S", "red", x=S_X, turn=-7.5, look_x=-1)        # Sofiane
        self.add(Level("freudenthal"), p, s)
        self.cut(SHOT["x"], height=SHOT["height"], y=SHOT["y"])
        self.play(p.think(r"x \times y", side=LEFT), s.think("x + y", side=RIGHT))
        for speaker, words, slide in ((p, "?", 2), (s, "!", 0), (p, "!!", 1), (s, "!!", 0)):
            self.play(speaker.say(words, keep=True, slide=slide))
        for c in (p, s):
            c._next_blink = 1e9                 # les yeux grands ouverts sur la miniature
        self.freeze()
        self.wait(0.5)


# Tout est en cases, comptées depuis le milieu de l'image modèle
APART = 100 * FINE                     # P et S, de part et d'autre du professeur
ALL = dict(x=0.0, y=59 * FINE, height=257 * FINE)            # tous les trois, avec leurs pensées : rien ne dépasse
THOUGHT = dict(x=0.0, y=88 * FINE, height=198 * FINE)        # plus près : les règles auxquelles pense le professeur


class Video(Stage):
    """
    Le professeur choisit deux nombres, confie leur somme à Sofiane et leur produit à Priscillia, puis s'éclipse :
    à la fin de leur dialogue, l'image est la miniature. Il revient poser les deux questions.
    """
    voice = Voice(HERE / "voix" / "fr")
    music = HERE / "musique.mp3"               # la même pour les deux langues

    def construct(self):
        self.prof = Teacher(x=0)
        self.priscillia = Character("P", "blue", x=-APART, turn=10, look_x=1, badge=0)
        self.sofiane = Character("S", "red", x=APART, turn=-7.5, look_x=-1, badge=0)
        # Les nuages glissent, les petits plus vite ; à la fin du dialogue, ils sont à leur place de l'image modèle
        room = Level("freudenthal", wind={"": 0.5, "nuage2": 2.2, "nuage3": 2.2}, calm=43)
        self.add(room, self.prof, self.priscillia, self.sofiane)
        self.welcome()
        self.two_numbers()
        self.secrets()
        self.meeting()
        self.dialogue()
        self.first_question()
        self.back_in_time()
        self.second_question()

    def frame_to(self, view: dict, run_time: float = 1.0) -> Animation:
        """Un cadrage : SHOT, celui de l'image modèle, ou ALL, celui du professeur et de ses deux élèves."""
        return self.shot(view["x"], height=view["height"], y=view["y"], run_time=run_time)

    # ---------------------------------------------------------- 1. Bienvenue

    def welcome(self):
        prof, p, s = self.prof, self.priscillia, self.sofiane
        self.cut(SHOT["x"], height=SHOT["height"], y=SHOT["y"])
        self.play(self.open_iris(center=(0, 1.9)))
        self.speak("bonjour", by=prof, land=("enigme", 1.2))
        self.play(prof.wave(run_time=1.1))
        self.cue("enigme")
        self.play(prof.gesture())

        # Il présente ses deux élèves : chacun salue à son nom, et sa lettre apparaît
        self.speak("eleves", by=prof, land=("p", 0.8))
        self.play(
            self.at("p", prof.raise_arm("left", 75), prof.look(LEFT), p.show_badge(), p.wave("left")),
            self.at("s", prof.act(0.35, left_arm=0), prof.raise_arm("right", 75), prof.look(RIGHT),
                    s.show_badge(), s.wave("right")),
        )

    # --------------------------------------------------- 2. Les deux nombres

    def two_numbers(self):
        prof, p, s = self.prof, self.priscillia, self.sofiane
        rules = self.write_rules()

        self.speak("choix", by=prof)
        self.play(prof.act(0.4, right_arm=0), prof.ponder("left"), prof.look(UP + 0.3 * RIGHT),
                  p.look(RIGHT + 0.5 * UP), s.look(LEFT + 0.5 * UP), p.feel("neutral"), s.feel("neutral"),
                  self.frame_to(ALL, 1.0))
        self.cue("nombres")
        self.play(prof.think(r"(x, y) \in \mathbb{N}^2"), prof.rest(), prof.look(UP))

        self.cue(self.cues["regle_1"] - 0.4)
        self.play(prof.thought.turn_into(rules))
        self.bookmark("regles")      # c'est ici qu'on reviendra pour la deuxième question
        self.play(prof.thought.highlight(self.rule_1))
        self.cue("regle_2")
        self.play(prof.thought.highlight(self.rule_2))

    def write_rules(self) -> Group:
        """
        Les règles du jeu, sur trois lignes, mesurées en cases. Le nombre 100 est un compteur, pour pouvoir
        le changer.
        """
        domain = pixel_write(r"(x, y) \in \mathbb{N}^2")
        different = pixel_write(r"x > y \ge 2")
        bounded = pixel_write(r"x + y \le")
        self.limit = Counter(100)
        wide = bounded.wide + 7 + 3 * 12 + 2 * 3            # la ligne la plus longue : x + y ≤ 100
        left, line = -(wide // 2), LINE - 2
        for text, baseline in ((domain, line), (different, 0), (bounded, -line)):
            text.shift([(left + text.wide // 2) * FINE, baseline * FINE, 0])
        self.limit.put("x", (left + bounded.wide + 7) * FINE).put("y", -line * FINE).settle()
        rules = Group(domain, different, bounded, self.limit)
        rules.wide, rules.top, rules.low, rules.lines = wide, line + 18, -line - 3, 3
        self.rule_1, self.rule_2 = different, Group(bounded, self.limit)
        return rules

    # ------------------------------------------------------ 3. Les confidences

    def secrets(self):
        """La somme pour Sofiane, le produit pour Priscillia. Lui garde les deux nombres en tête."""
        self.confide("somme", self.sofiane, "x + y", self.prof.thought.turn_into("(x, y)"))
        self.confide("produit", self.priscillia, r"x \times y")

    def confide(self, line: str, who: Character, secret: str, *also: Animation):
        """Le professeur s'approche de l'un des élèves et lui confie un secret, tout bas : l'élève le garde en tête."""
        prof, side = self.prof, float(np.sign(who.value("x")))
        near, far = ("right_arm", "left_arm") if side > 0 else ("left_arm", "right_arm")
        self.speak(line, by=prof, land=(line, 1.5))
        self.play(prof.walk_to(12 * side * FINE, run_time=0.8), who.look_at(prof), *also)
        self.play(prof.act(0.4, lean=-5 * side, turn=12 * side, look_x=side, look_y=0, **{near: 60, far: 0}))
        self.cue(line)
        self.play(who.think(secret, side=side * RIGHT), who.look(side * RIGHT + 0.5 * UP))
        self.cue("end")
        self.play(who.nod_yes(), prof.rest())

    # -------------------------------------------------------- 4. La rencontre

    def meeting(self):
        """Le professeur s'éclipse ; ils se retrouvent, à leur place de l'image modèle."""
        prof, p, s = self.prof, self.priscillia, self.sofiane
        self.speak("rencontre", by=prof)
        self.play(
            prof.forget(), prof.walk_to(-270 * FINE, run_time=2.1),
            p.walk_to(P_X, run_time=1.6), s.walk_to(S_X, run_time=1.6),
            self.frame_to(SHOT, 2.0),
        )
        self.play(self.at("ecoutez", p.wave("right", run_time=1.2), s.wave("left", run_time=1.2)))

    # --------------------------------------------------------- 5. Le dialogue

    def dialogue(self):
        """Quatre répliques, quatre bulles qui s'empilent : à la fin, c'est l'image modèle."""
        p, s = self.priscillia, self.sofiane

        # « Je ne connais pas ces deux nombres. »
        self.speak("p_ignore", by=p, since="dit")
        self.cue("dit")
        self.play(p.say("?", keep=True, slide=2), p.shrug(run_time=1.4))

        # « Je savais que tu dirais ça ! »
        self.speak("s_savait", by=s, since="dit", pause=0.5)
        self.cue("dit")
        self.play(s.say("!", keep=True))
        self.play(s.nod_yes())

        # « Ah, alors j'ai trouvé ! » puis « Ah, alors moi aussi ! »
        self.speak("p_trouve", by=p, since="ah", pause=0.6)
        self.find_out(p, friend=s, slide=1)
        self.speak("s_trouve", by=s, since="ah", pause=0.6)
        self.find_out(s, friend=p)

    def find_out(self, who: Character, friend: Character, slide=0):
        """Il réfléchit, il trouve, et il le dit."""
        side = np.sign(who.value("x"))
        self.play(who.ponder("left" if side > 0 else "right"), who.look(side * RIGHT + 0.5 * UP, run_time=0.8))
        self.play(
            who.thought.pulse(),
            # Un petit saut, sans que la pile de bulles sorte de l'image ; sa bouche ne suit que sa voix
            self.at("ah", who.eureka(height=0.1, shut=True)),
            self.at("dit", who.say("!!", keep=True, gesture=False, slide=slide), who.act(0.12, smile=1)),
            self.at("end", who.feel("happy", shut=True), who.look_at(friend)),
        )

    # ------------------------------------- 6. Quels sont ces deux nombres ?

    def first_question(self):
        prof, p, s = self.prof, self.priscillia, self.sofiane
        self.play(LaggedStart(p.jump(0.1), s.jump(0.1), lag_ratio=0.5), p.feel("neutral"), s.feel("neutral"))
        self.speak("question_1", by=prof, land=("question", 2.0))
        self.wait(0.15)                              # l'image modèle reste un instant à l'écran
        # Ils s'écartent, et le professeur revient entre eux deux
        self.play(
            p.hush(), s.hush(), prof.walk_to(0, run_time=1.7), self.frame_to(ALL, 1.2),
            p.walk_to(-APART, run_time=0.8, turn_head=False), s.walk_to(APART, run_time=0.8, turn_head=False),
        )
        self.cue("question")
        self.play(prof.say(column("x = ?", "y = ?")), prof.look(), p.look_at(prof), s.look_at(prof))
        self.cue("end")
        self.wait(1.0)

    # ---------------------------------------------------- 7. Retour en arrière

    def back_in_time(self):
        """« Revenons en arrière » : le film se rembobine jusqu'aux règles, et l'on s'approche du 100."""
        prof = self.prof
        self.speak("retour", by=prof)
        self.cue("retour")
        self.play(self.rewind(cent="regles"))
        self.play(self.frame_to(THOUGHT, 0.9), self.at("cent", prof.thought.highlight(self.limit)))

    # --------------------------------------------- 8. Et avec plus que 100 ?

    def second_question(self):
        prof = self.prof
        self.speak("question_2", by=prof)
        self.cue("remplace")

        def faster_and_faster(a):
            return 100 + 899 * (np.exp(6 * a) - 1) / (np.exp(6) - 1)

        self.play(
            self.limit.act(self.cues["end"] - self.time - 0.5, value=faster_and_faster),
            self.at("question", self.frame_to(ALL, 2.5)),
        )
        self.play(self.limit.wonder())
        self.farewell(prof)


class VideoEN(Video):
    """
    La même vidéo, image pour image, avec la bande son anglaise : les deux récits ont les mêmes durées et les mêmes
    repères (enigmanim/outils/accorde.py), et les bouches suivent le français dans les deux.
    """
    voice = Voice(HERE / "voix" / "en", lips=HERE / "voix" / "fr")


if __name__ == "__main__":
    make_video(Video, VideoEN, Image)
