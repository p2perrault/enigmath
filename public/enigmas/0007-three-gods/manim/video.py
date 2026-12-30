"""
Les trois dieux : Vérité, Mensonge et Aléatoire, qui répondent « da » ou « ja ».

    python video.py                      la vidéo, ses deux bandes son et sa miniature, dans videos/
    python video.py miniature            la miniature seulement
    manimgl video.py Video               une répétition, dans une fenêtre

Au-dessus des nuages, comme sur l'illustration : trois dieux gris, A au laurier, B à la couronne, C au bâton, chacun sur son
nuage. Le professeur, au bord de la prairie, raconte l'énigme et leur pose ses questions. Au début, rien ne distingue les
dieux : on montre celui qui dit la vérité (une auréole), celui qui ment (son nez s'allonge), celui qui tire à pile ou face ;
puis ils se mélangent dans un gros nuage, et en ressortent avec une lettre et un attribut. Qui est qui ?

Rien n'est écrit à l'image dans une langue : des lettres, des signes, et les deux mots des dieux. Tout se mesure en cases (`FINE`).
"""
from pathlib import Path

import numpy as np

from enigmanim import *
from enigmanim.objets.dieux import Coin, God, Muddle, loop, puff

HERE = Path(__file__).resolve().parent

GROUND = Character.GROUND
NAMES = (("A", "laurels"), ("B", "crown"), ("C", "staff"))
# La miniature : où sont le professeur, au bord de la prairie, et les pieds des dieux, comme sur l'illustration
VIEW = dict(x=0, y=GROUND + 63 * FINE, height=270 * FINE)
PROF, SPOTS = (-188, -30), ((-65, 22), (50, 0), (165, 34))
# La vidéo : la même image, un peu plus large ; C s'écarte, pour que la bulle de B ne touche pas le bâton
WIDE = dict(x=0, y=GROUND + 74 * FINE, height=300 * FINE)
CLOSE = dict(x=-150 * FINE, y=GROUND + 45 * FINE, height=200 * FINE)          # son début : le professeur, de plus près
EDGE, PLACES = (-212, -30), ((-80, 22), (42, 0), (182, 34))
SKY = [("nuage1", -168, 172), ("nuage3", 2, 186), ("nuage2", 236, 152), ("nuage2", -262, 120)]
MIX = (42, 34)                    # là où ils se mélangent
CORNER = UP + 0.45 * RIGHT        # la bulle du professeur : au-dessus de lui, vers la droite


def at(x, y) -> dict:
    """Un endroit du ciel, en cases."""
    return dict(x=x * FINE, y=GROUND + y * FINE)


def word(text: str):
    """Un mot des dieux, en lettres droites."""
    return write(r"\mathrm{" + text + "}")


def marks(n: int, *more: str):
    """n questions : de grands points d'interrogation ; et d'autres signes, à leur suite."""
    return row(*(write(text, 120) for text in ("?",) * n + more), gap=9)


def lines(**values: str) -> Group:
    """Des égalités, l'une sous l'autre, leurs signes « = » alignés : lines(da="?", ja="?")."""
    names, signs = [word(name) for name in values], [write(value) for value in values.values()]
    first, last = max(name.wide for name in names), max(sign.wide for sign in signs)
    page = Group()
    page.wide, page.lines = first + 28 + last, 2
    left = -(page.wide // 2)
    for k, (name, sign) in enumerate(zip(names, signs)):              # une ligne toutes les 27 cases
        page.add(name.moved(left + name.wide // 2, -27 * k), write("=").moved(left + first + 14, -27 * k),
                 sign.moved(left + first + 28 + last // 2, -27 * k))
    page.top, page.low = max(part.top for part in page), min(part.low for part in page)
    return page


WHO = dict(A="?", B="?", C="?")


class Olympus(Stage):
    """Le ciel, les trois dieux sur leurs nuages, et le professeur qui les interroge."""

    def gather(self, prof=PROF, spots=SPOTS, **level):
        self.level = Level("dieux", falaise=(prof[0] + 46, prof[1]), **level)           # en premier : il donne leur couleur aux ombres
        self.gods = [God(*name, **at(*spot), turn=-8, look_x=-0.7, look_y=-0.45) for name, spot in zip(NAMES, spots)]
        self.prof = Teacher(**at(*prof), turn=14, look_x=0.8, look_y=0.5, right_arm=150)
        a, b, c = self.gods
        self.add(self.level, self.prof, c, a, b)                      # B est devant


class Image(Olympus):
    """La miniature, comme l'illustration : A dit « ja », C dit « da ». Le professeur lève la main pour poser une question."""

    def construct(self):
        self.gather()
        a, b, c = self.gods
        self.play(self.prof.say(write("?", 120)), a.say(word("ja")), c.say(word("da")))
        self.cut(VIEW["x"], height=VIEW["height"], y=VIEW["y"])
        self.freeze()
        self.wait(0.5)


class Video(Olympus):
    voice = Voice(HERE / "voix" / "fr")
    music = HERE / "musique.mp3"

    def construct(self):
        self.gather(EDGE, PLACES, nuages=SKY, wind=0.5, calm=45)
        self.prof.put("right_arm", 0).put("look_x", 0).put("look_y", 0).put("turn", 0)
        for god in self.gods:                                         # au-dessus de l'image, sans rien qui les distingue
            god.put("y", god.value("y") + 300 * FINE).put("gear", 0).put("badge", 0).put("left_arm", 0)
        self.welcome()
        self.three_gods()
        self.who_is_who()
        self.three_questions()
        self.their_words()
        self.they_know()
        self.first_question()
        self.second_question()
        self.third_question()
        self.good_bye()

    # ------------------------------------------------ ce qu'ils savent faire ici

    def show(self, god=None, run_time=0.4) -> AnimationGroup:
        """Le professeur montre un dieu du bras, et le regarde ; sans dieu : il laisse retomber son bras et se tourne vers nous."""
        prof = self.prof
        if god is None:
            return AnimationGroup(prof.act(run_time, left_arm=0, right_arm=0), prof.look())
        return AnimationGroup(prof.raise_arm("right", 120, run_time), prof.look_at(god))

    def attend(self, run_time=0.35, *gods) -> AnimationGroup:
        """Les dieux regardent le professeur, comme sur la miniature."""
        return AnimationGroup(*(god.act(run_time, look_x=-0.7, look_y=-0.45, turn=-8) for god in gods or self.gods))

    def quiet(self) -> list[Animation]:
        """Toutes les bulles se ferment."""
        return [who.hush() for who in (self.prof, *self.gods) if who.speech] + [god.forget() for god in self.gods if god.thought]

    def clear(self, *also: Animation):
        """La phrase est finie : les bulles se ferment, le professeur se tourne vers nous, et les dieux vers lui."""
        self.cue(self.cues["end"] + 0.12)
        self.play(*self.quiet(), self.show(), self.attend(), *also)

    def smile(self, god, run_time=0.3) -> Act:
        """Il sourit, les yeux ouverts : on voit qui il regarde."""
        return god.act(run_time, **{**MOODS["neutral"], "smile": 1})

    def fly(self, god, x, y, run_time=0.6, ease=smooth) -> Act:
        """Un dieu va quelque part, sur son nuage."""
        return god.act(run_time, x=[(1, x * FINE, ease)], y=[(1, GROUND + y * FINE, ease)])

    def ask(self, god, left: int, run_time=0.6, sign=None):
        """Une question du professeur s'envole de sa bulle, et tombe sur la tête d'un dieu ; il lui en reste `left`."""
        bubble = self.prof.speech[-1]
        x0, y0, _ = (bubble.content if sign is not None else bubble.content.submobjects[-1]).get_center()
        question = Sign("?" if sign is None else sign, zoom=2, x=x0, y=y0, shown=1)
        self.add(question)
        x1, y1, _ = god.anchor("head", (0, (god.TALL - god.NECK + god.hat + 10) * FINE))
        high = max(y0, y1) + 2.2 - (y0 + y1) / 2                      # elle passe au-dessus des autres
        flight = question.act(run_time, x=lambda a: x0 + (x1 - x0) * a, y=lambda a: y0 + (y1 - y0) * a + high * 4 * a * (1 - a),
                              shown=[(0.86, 1), (1, 0, linear)])
        flight.remover = True
        rest = bubble.turn_into(marks(left), 0.3) if left else self.prof.hush()
        if left:
            bubble.put("swap", 0.6)                                   # celle qui part n'est plus dans la bulle
        self.play(flight, rest,
                  Later(god.act(0.4, nod=[(0.4, -0.12), (1, 0)], look_x=0, look_y=0, turn=0), 0.85 * run_time))

    # ------------------------------------------------ 1. Bonjour, au bord du ciel

    def welcome(self):
        prof = self.prof
        self.cut(CLOSE["x"], height=CLOSE["height"], y=CLOSE["y"])
        self.play(self.open_iris(center=prof.face()))
        self.speak("bonjour", by=prof, land=("enigme", 1.2))
        self.play(prof.wave(run_time=1.1))
        self.cue("enigme")
        self.play(prof.gesture(angle=75))

    # ------------------------------------------------ 2. Trois dieux descendent

    def three_gods(self):
        """Ils se posent ; tant qu'ils n'ont pas bougé, on peut dire qui est qui."""
        prof, (truth, lie, chance) = self.prof, self.gods
        self.speak("dieux", by=prof, pause=0.4)
        self.play(
            self.shot(WIDE["x"], height=WIDE["height"], y=WIDE["y"], run_time=1.3), prof.look(RIGHT + 0.8 * UP), prof.raise_arm("right", 120),
            *(Later(self.come_down(god, *place), 0.25 + 0.2 * k) for k, (god, place) in enumerate(zip(self.gods, PLACES))),
        )
        self.cue("verite")
        self.play(self.show(truth), truth.act(0.35, halo=[(1, 1, overshoot)]), truth.raise_arm("right", 150), truth.feel("happy", shut=True))
        self.wait(0.8)
        self.play(self.show())
        self.cue("mensonge")
        self.play(self.show(lie), truth.act(0.4, right_arm=0), lie.feel("suspicious"), lie.act(1.1, nose=[(0.3, 0.35), (0.45, 0.35), (1, 1, overshoot)]))
        self.wait(0.7)
        self.play(self.show())
        self.cue("aleatoire")
        self.play(self.show(chance), self.toss(chance))

    def come_down(self, god, x, y, run_time=1.35) -> Act:
        """Un dieu descend du ciel sur son nuage, en se balançant."""
        return god.act(run_time, x=lambda a: (x + 16 * np.sin(2 * np.pi * a) * (1 - a)) * FINE,
                       y=[(0.8, GROUND + (y - 4) * FINE, ease_out), (1, GROUND + y * FINE)])

    def toss(self, god) -> AnimationGroup:
        """Il lance une pièce, qui retombe dans sa main : une croix, cette fois."""
        self.coin = Coin(shown=0).follow(god, "root", (-53 * FINE, 66 * FINE), lag=0)
        self.add(self.coin)

        def height(a):                                                # elle part avec la main, retombe, et la main plie un peu
            if a < 0.88:
                return 3.75 * 4 * (a / 0.88) * (1 - a / 0.88)
            return -5 * FINE * np.sin(np.pi * (a - 0.88) / 0.12)

        return AnimationGroup(
            god.act(0.35, left_arm=[(1, 75, overshoot)], look_x=-1, look_y=0.2, turn=-14),
            Later(self.coin.act(0.2, shown=[(1, 1, overshoot)]), 0.2),
            Later(self.coin.act(1.45, hop=height, flip=[(0.88, 7, linear)]), 0.65),
            Later(god.act(1.45, left_arm=[(0.08, 105, ease_out), (0.3, 75), (0.88, 75), (0.94, 60), (1, 75)], look_y=[(0.2, 1), (0.6, 1), (0.9, 0.1)]), 0.65),
        )

    # ------------------------------------------------ 3. Le but : qui est qui ?

    def who_is_who(self):
        """Ils se mélangent dans un gros nuage, et en ressortent tous pareils ; il faut bien les nommer : A, B, C."""
        prof, gods, (truth, lie, chance) = self.prof, self.gods, self.gods
        self.speak("but", by=prof, pause=0.45)
        self.muddle = Muddle(**at(MIX[0], MIX[1] + 24))
        self.add(self.muddle)
        self.play(
            truth.act(0.2, halo=0), lie.act(0.25, nose=0), self.coin.act(0.15, shown=0), chance.act(0.2, left_arm=0), *(god.feel("neutral") for god in gods),
            *(Later(self.fly(god, *MIX, run_time=0.5, ease=lambda t: t * t), 0.2) for god in gods), Later(self.muddle.appear(0.35), 0.35),
            prof.look(RIGHT + 0.3 * UP), prof.act(0.4, right_arm=0),
        )
        self.remove(self.coin)
        left = self.cues["pareils"] - self.time
        self.meanwhile(self.muddle.act(left, slide=lambda a: 3 * FINE * np.round(np.sin(2 * np.pi * 5 * a))))
        for k, (x, y) in enumerate(((-52, 118), (136, 118), (42, 150))):
            mark = Sign("?", zoom=2, **at(x, y))
            self.meanwhile(self.jump_out(mark, 0.1 + 0.28 * k))
        self.cue("pareils")
        for god in gods:
            god.put("look_x", 0).put("look_y", 0).put("turn", 0)
        self.play(*(self.fly(god, *place, run_time=0.6, ease=overshoot) for god, place in zip(gods, PLACES)), self.muddle.vanish(0.3), prof.look(RIGHT + 0.5 * UP))
        self.remove(self.muddle)
        self.play(*(god.shrug(run_time=1.3) for god in gods), self.show())      # tous le même geste
        self.cue(self.cues["end"] + 0.1)
        self.play(*(Later(god.act(0.35, gear=[(1, 1, overshoot)], badge=1), 0.16 * k) for k, god in enumerate(gods)),
                  Later(chance.act(0.2, left_arm=60), 0.15), prof.look(RIGHT + 0.5 * UP))

    def jump_out(self, mark: Sign, delay: float) -> Later:
        """Un « ? » saute hors du nuage."""
        self.add(mark)
        y = mark.value("y")
        leap = mark.act(0.8, shown=[(0.25, 1, overshoot), (0.75, 1), (1, 0)], y=lambda a: y + 1.1 * np.sin(np.pi * min(a, 0.9) * 0.8))
        return Later(leap, delay)

    # ------------------------------------------------ 4. Trois questions

    def three_questions(self):
        """Deux questions au même dieu, qui répond oui, puis non ; le professeur en tient compte pour la dernière."""
        prof, (a, b, _) = self.prof, self.gods
        self.speak("questions", by=prof, pause=1.0)
        self.play(prof.say(marks(3), side=CORNER), prof.raise_arm("right", 150), prof.look(), self.attend())
        self.cue("meme")
        self.play(prof.look_at(b), run_time=0.3)
        self.ask(b, 2)
        self.ask(b, 1)
        self.cue("ouinon")
        self.play(b.look(LEFT + 0.5 * DOWN), self.show())
        self.cue("oui")
        self.play(b.say(write(r"\checkmark"), run_time=0.4))
        self.wait(0.1)
        self.play(b.say(write(r"\crossmark"), keep=True, run_time=0.4))
        self.cue("suite")
        self.play(prof.look_at(b), prof.nod_yes(run_time=0.9))
        self.play(prof.look_at(a), prof.raise_arm("right", 150))
        self.ask(a, 0)
        self.play(a.say(write(r"\checkmark"), run_time=0.4))

    # ------------------------------------------------ 5. Da, ja

    def their_words(self):
        """L'image de la miniature : A dit « ja », C dit « da », et le professeur lève la main."""
        prof, (a, b, c) = self.prof, self.gods
        self.clear()
        self.speak("langue", by=prof, pause=0.6)
        self.play(*(god.nod_yes(run_time=0.9) for god in self.gods), prof.gesture(angle=60))
        self.cue(self.cues["francais"] + 1.9)
        self.play(a.look(RIGHT), b.look(RIGHT), c.look(LEFT), prof.look(RIGHT + 0.6 * UP))
        self.cue("daja")
        self.play(c.say(word("da")), self.attend(0.35, c))
        self.play(a.say(word("ja")), self.attend(0.35, a, b))
        self.cue("sens")
        self.play(prof.say(write("?", 120)), prof.raise_arm("right", 150), prof.look(RIGHT + 0.6 * UP))
        self.wait(0.7)
        self.play(prof.speech[-1].turn_into(lines(da="?", ja="?")))

    # ------------------------------------------------ 6. Ils savent tout

    def they_know(self):
        """Ils se connaissent ; et tous pensent à la réponse avant que la pièce ne soit retombée."""
        prof, gods, (a, b, c) = self.prof, self.gods, self.gods
        self.clear()
        self.speak("savent", by=prof, pause=0.6)
        self.play(a.look(RIGHT), b.look(LEFT), c.look(LEFT), *(self.smile(god) for god in gods))
        self.cue(self.cues["savent"] + 1.3)
        self.play(b.look(RIGHT))
        self.cue("anticipe")
        self.coin = Coin(**at(-20, 262))
        self.add(self.coin)
        fall = self.coin.act(1.9, y=[(1, GROUND + 186 * FINE, ease_out)], flip=[(1, 10, ease_out)])
        self.play(
            fall, *(god.look_at(np.array([-20 * FINE, GROUND + 210 * FINE, 0])) for god in gods), prof.look(RIGHT + UP),
            *(Later(god.think(write(r"\checkmark").moved(0, -5)), 0.55) for god in gods),
        )
        self.play(self.coin.act(0.4, y=[(0.5, by(5 * FINE), ease_out), (1, by(0))]), *(god.nod_yes(1, 0.5) for god in gods))

    # ------------------------------------------------ 7. Les trois questions de l'énigme

    def first_question(self):
        prof, gods = self.prof, self.gods
        self.clear(self.coin.act(0.25, shown=0), *(god.feel("neutral") for god in gods))
        self.remove(self.coin)
        self.speak("q1", by=prof, pause=0.8)
        self.cue("q1")
        self.play(prof.say(marks(3), side=CORNER), prof.raise_arm("right", 150), prof.look(RIGHT + 0.6 * UP))
        self.cue("qui")
        self.play(prof.speech[-1].turn_into(lines(**WHO)),
                  *(Later(god.act(0.5, y=[(0.45, by(9 * FINE), ease_out), (1, BACK)]), 0.35 + 0.45 * k) for k, god in enumerate(gods)))        # chacun son tour

    def second_question(self):
        """Deux questions : ce n'est pas assez, même quand on sait ce que veut dire « da »."""
        prof, (a, _, c) = self.prof, self.gods
        self.speak("q2", by=prof, pause=0.8)
        self.play(self.show())
        self.cue("q2")
        self.play(prof.speech[-1].turn_into(marks(2)))
        self.play(prof.speech[-1].turn_into(marks(2, r"\crossmark")), prof.shake_head(run_time=0.9))
        self.cue("connu")
        self.play(prof.speech[-1].turn_into(lines(da=r"\checkmark", ja=r"\crossmark")), prof.raise_arm("right", 120),
                  c.say(word("da")), Later(a.say(word("ja")), 0.35))

    def third_question(self):
        """Une question qui parle d'elle-même : le dieu ne sait plus quoi répondre, et sa tête fume."""
        prof, b = self.prof, self.gods[1]
        self.clear()
        self.speak("q3", by=prof, pause=0.8)
        self.cue("autoref")
        self.play(prof.say(loop(), side=CORNER), prof.raise_arm("right", 150), prof.look(RIGHT + 0.6 * UP))
        self.cue(self.cues["bloque"] - 0.6)
        self.ask(b, 0, sign=loop("#FFFFFF"))
        self.stuck(b, self.cues["droit"] - self.time - 0.2)
        self.cue("droit")
        self.play(self.show(), prof.act(0.3, **{**MOODS["suspicious"], "smile": 1, "pinch": 0}), b.hush(), b.act(0.4, look_x=0, look_y=0, turn=0), b.feel("worried"))
        self.cue("deux")
        self.play(prof.say(marks(2), side=CORNER), prof.raise_arm("right", 150), prof.look(RIGHT + 0.6 * UP), prof.feel("neutral"), b.feel("neutral"), self.attend())
        self.wait(1.0)
        self.play(prof.speech[-1].turn_into(lines(**WHO)))

    def stuck(self, god, seconds: float):
        """Il veut dire « da », puis « ja », puis « da »... de plus en plus vite ; ses yeux tournent et sa tête fume."""
        turns = max(round(1.6 * seconds), 2)
        self.meanwhile(god.act(seconds, look_x=lambda a: np.cos(2 * np.pi * turns * a), look_y=lambda a: np.sin(2 * np.pi * turns * a),
                               turn=lambda a: 9 * np.sin(2 * np.pi * 2 * turns * a) * a, hop=lambda a: 10 * abs(np.sin(np.pi * 3 * turns * a)) * a ** 2))
        same = (49 * FINE, 37 * FINE)                                 # la bulle ne change pas de taille d'un mot à l'autre
        self.play(god.feel("surprised"), god.say(word("da"), box=same, run_time=0.3))
        end, k, pace = self.time + seconds - 0.4, 1, 0.42
        while self.time < end:
            if pace < 0.3:
                self.smoke(god, k)
            self.play(god.speech[-1].turn_into(word(("da", "ja")[k % 2]), 0.06, box=same))
            self.wait(max(pace - 0.06, 0.04))
            k, pace = k + 1, max(0.86 * pace, 0.13)

    def smoke(self, god, k: int):
        """Une bouffée de fumée sort d'une oreille."""
        side = 1 if k % 2 else -1
        x, y, _ = god.anchor("head", (side * 40 * FINE, 20 * FINE))
        cloud = Sprite(puff(), anchor=(0.5, 0.5), x=x, y=y, shown=0)
        self.add(cloud)
        self.meanwhile(cloud.act(0.7, shown=[(0.25, 1), (0.7, 1), (1, 0)], x=by(side * 22 * FINE), y=by(34 * FINE)))

    def good_bye(self):
        self.farewell(self.prof, self.prof.act(0.35, right_arm=0), *self.quiet(), *(god.feel("happy", shut=True) for god in self.gods),
                      *(god.look() for god in self.gods), at=self.prof.face())


class VideoEN(Video):
    """La même image, avec la voix anglaise ; les bouches suivent la voix française, à laquelle l'anglaise est accordée."""
    voice = Voice(HERE / "voix" / "en", lips=HERE / "voix" / "fr")


if __name__ == "__main__":
    make_video(Video, VideoEN, Image)
