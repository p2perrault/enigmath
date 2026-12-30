"""
La pizza : combien Alice peut-elle être sûre de manger ?

    python video.py                      la vidéo, ses deux bandes son et sa miniature, dans videos/
    python video.py miniature            la miniature seulement
    manimgl video.py Video               une répétition, dans une fenêtre

Tout se passe dans une pizzeria : la pizza de l'illustration, coupée comme elle, en grand sur sa table, Alice (A, en bleu) d'un
côté et Bob (B, en rouge) de l'autre. Le professeur leur apporte la pizza, puis raconte l'énigme, derrière la table. Une part
qu'on prend s'envole jusqu'à la bouche de celui qui la mange ; une flèche, à sa couleur, montre celle qu'il choisit.

Rien n'est écrit à l'image dans une langue : des lettres, des nombres et des symboles. Tout se mesure en cases (`FINE`).
"""
from pathlib import Path

from enigmanim import *
from enigmanim.objets.meubles import on_floor
from enigmanim.objets.pizza import CUTS, MIDDLE, Arrow, Pizza, cross, small_pizza, tablee

HERE = Path(__file__).resolve().parent

GROUND = Character.GROUND
SIDE = 177                        # Alice et Bob, de part et d'autre de la table, en cases depuis le milieu
VIEW = dict(x=0, y=GROUND + 113 * FINE, height=270 * FINE)
TABLE = dict(x=0, y=GROUND + 138 * FINE, height=320 * FINE)           # la vidéo : la même image, un peu plus haute, avec le professeur
BEHIND = 178                      # sa place derrière la table : à cette hauteur, on le voit à partir du nœud papillon
LOAD = 43                         # la pizza qu'il porte : son milieu, au-dessus du cou ; son bord cache le bout des bras levés
HANDS = GROUND + (BEHIND + 53 + LOAD) * FINE                          # ... et sa hauteur, une fois derrière la table
ABOVE = 322                       # une nouvelle pizza part d'ici, juste au-dessus de l'image
ODD = (12, 50, 80, 140, 168, 230, 260, 310, 335)                      # neuf parts
BOBS = (20, 64, 100, 152, 214, 265, 322)                              # sept parts


def at(x, y) -> dict:
    """Un endroit de la salle, en cases depuis le pied de la table."""
    return dict(x=x * FINE, y=GROUND + y * FINE)


def amount(formula: str):
    """Ce qu'il y a dans une bulle : une petite pizza, puis « ≥ 1/2 » par exemple."""
    return row(small_pizza(), write(formula))


class Pizzeria(Stage):
    """La salle, la table et sa pizza ; Alice à gauche, Bob à droite."""

    def gather(self, *behind, cuts: int = len(CUTS)):
        self.level = Level("pizza")                                   # en premier : il donne leur couleur aux ombres
        self.table = Prop(on_floor(tablee(), foot=117), **at(0, 0))
        self.pizza = Pizza(cuts=cuts, **at(0, MIDDLE))
        self.alice = Character("A", "blue", **at(-SIDE, 0), turn=12, look_x=0.7, look_y=0.35)
        self.bob = Character("B", "red", **at(SIDE, 0), turn=-12, look_x=-0.7, look_y=0.35)
        self.add(self.level, *behind, self.table, self.pizza, self.alice, self.bob)


class Image(Pizzeria):
    """La miniature, comme l'illustration : la pizza en grand au milieu, coupée en parts inégales ; A et B la regardent."""

    def construct(self):
        self.gather()
        self.cut(VIEW["x"], height=VIEW["height"], y=VIEW["y"])
        self.freeze()
        self.wait(0.5)


class Video(Pizzeria):
    voice = Voice(HERE / "voix" / "fr")
    music = HERE / "musique.mp3"

    def construct(self):
        self.prof = Teacher(**at(265, 122), left_arm=180, right_arm=180, look_x=-1, look_y=-1, turn=-21)
        self.gather(self.prof, cuts=0)
        self.arrows = Arrow("blue", "red"), Arrow("blue", "red")
        self.add(*self.arrows)
        self.welcome()
        self.guests()
        self.slicing()
        self.first_choice()
        self.politeness()
        self.two_choices()
        self.goal()
        self.at_least_half()
        self.after_bob()
        self.no_better()
        self.bob_cuts()
        self.whatever_the_cut()
        self.farewell(self.prof, self.alice.look(), self.bob.look(), at=self.prof.face())

    # ------------------------------------------------ ce qu'ils savent faire ici

    def way(self, who) -> int:
        """De quel côté est la table : à droite d'Alice (1), à gauche de Bob (-1)."""
        return 1 if who is self.alice else -1

    def gaze(self, who, run_time=0.3) -> Act:
        """Alice ou Bob regarde la pizza, comme sur la miniature."""
        return who.act(run_time, look_x=0.7 * self.way(who), look_y=0.35, turn=12 * self.way(who))

    def bow(self, who, run_time=1.3) -> Act:
        """Un salut poli : il s'incline vers l'autre, les yeux fermés."""
        hold = lambda value: [(0.25, value), (0.68, value), (1, BACK)]
        return who.act(run_time, nod=hold(-0.36), tilt=hold(-18 * self.way(who)), lean=hold(-8 * self.way(who)),
                       blink=[(0.2, 1), (0.72, 1), (0.85, 0)])

    def show(self, side: str, angle=90, run_time=0.4) -> AnimationGroup:
        """Le professeur montre Alice (« left ») ou Bob (« right ») du bras, et la regarde ; l'autre bras retombe."""
        prof, other = self.prof, "right" if side == "left" else "left"
        return AnimationGroup(prof.raise_arm(side, angle, run_time), prof.act(run_time, **{f"{other}_arm": 0}), prof.look(LEFT if side == "left" else RIGHT))

    def stand(self, direction=ORIGIN, run_time=0.4) -> AnimationGroup:
        """Il laisse retomber ses bras et regarde devant lui, ou dans cette direction (DOWN : la pizza)."""
        return AnimationGroup(self.prof.act(run_time, left_arm=0, right_arm=0), self.prof.look(direction))

    def tip(self, k: int) -> np.ndarray:
        """Où une flèche se pose sur la part k : au fond, plus près du milieu, pour ne pas passer devant le professeur."""
        return self.pizza.spot(k, 0.38 if self.pizza.slicing.ways[k][1] > 0.55 else 0.62)

    def aim(self, who, k: int, arrow: int = 0, run_time=0.25) -> Act:
        """Une flèche apparaît sur la part k, à la couleur de celui dont c'est le tour."""
        x, y, _ = self.tip(k)
        self.arrows[arrow].put("x", x).put("y", y).put("who", 0 if who is self.alice else 1).settle()
        return self.arrows[arrow].act(run_time, shown=[(1, 1, overshoot)])

    def point(self, k: int, run_time=0.25) -> Act:
        """La flèche va montrer la part k."""
        x, y, _ = self.tip(k)
        return self.arrows[0].act(run_time, x=x, y=y)

    def step_out(self, *parts, far=9, run_time=0.25) -> Act:
        """Ces parts s'avancent, les autres reprennent leur place."""
        return self.pizza.act(run_time, **{f"p{k}": far if k in parts else 0 for k in range(self.pizza.n)})

    def take(self, who, k: int, *also: Animation, run_time=0.75, mood="neutral"):
        """
        Il prend la part k : elle s'envole jusqu'à sa bouche, qui l'avale ; il la mâche pendant que l'histoire continue, puis
        son visage prend l'humeur `mood`.
        """
        part = put_on_layer(self.pizza.piece(k), 8)
        x0, y0 = part.value("x"), part.value("y")
        x1, y1, _ = who.anchor("head", (0, 9 * FINE))
        part.put("shown", 0).settle()
        self.add(part)
        gone = lambda a: smooth(min(a / 0.88, 1))
        flight = part.act(
            run_time, shown=[(0.01, 1, linear), (0.5, 1, linear), (0.88, 0.34, linear), (0.92, 0, linear)],
            x=lambda a: x0 + (x1 - x0) * gone(a),
            y=lambda a: y0 + (y1 - y0) * gone(a) + 3.6 * gone(a) * (1 - gone(a)),
        )
        flight.remover = True
        whole = run_time + 0.75
        t = lambda time: time * run_time / whole                      # les instants du vol, dans l'action de celui qui mange
        glad, then = MOODS["happy"], MOODS[mood]
        self.meanwhile(who.act(
            whole, gape=[(t(0.35), 0), (t(0.6), 1), (t(0.9), 1), (t(1.02), 0), (0.66, 0.4), (0.74, 0), (0.82, 0.4), (0.9, 0)],
            smile=[(t(0.4), 1), (0.93, 1), (1, then["smile"])], pinch=[(t(0.4), 0)],
            **{lid: [(t(0.9), BACK), (t(1.05), glad[lid]), (0.93, glad[lid]), (1, then[lid])] for lid in ("upper", "lower")},
        ))
        self.play(flight, self.pizza.act(0.02, **{f"g{k}": 1}), *(arrow.act(0.12, shown=0) for arrow in self.arrows), *also)

    def serve(self, caught: bool = False) -> AnimationGroup:
        """
        Le professeur pose sur la table la pizza qu'il a dans les mains : elle descend devant lui, et on la voit d'en haut.
        `caught` : elle y tombe d'abord, d'au-dessus de l'image.
        """
        fall = lambda t: t * t
        lead = 0.28 if caught else 0.0
        t = lambda seconds: (lead + seconds) / (lead + 0.95)
        arms = [(0.12, 180), (t(0.2), 180)] if caught else [(t(0.2), 180)]
        return AnimationGroup(
            self.pizza.act(
                lead + 0.95, tilt=[(t(0.2), 0), (t(0.67), 1, fall)], hop=[(t(0.67), 0), (t(0.78), 0.14, ease_out), (t(0.9), 0, fall)],
                y=[*([(t(0), HANDS, fall)] if caught else []), (t(0.1), HANDS - 6 * FINE), (t(0.2), HANDS + 4 * FINE, ease_out),
                   (t(0.67), GROUND + MIDDLE * FINE, fall)],
            ),
            self.prof.act(
                lead + 0.95, left_arm=[*arms, (t(0.58), 40), (1, 0)], right_arm=[*arms, (t(0.58), 40), (1, 0)], turn=0, look_x=0,
                look_y=[(t(0), 1 if caught else BACK), (t(0.67), -1), (t(0.8), -1), (1, 0)], squash=[(t(0), 0), (t(0.1), 0.08), (t(0.2), -0.05), (t(0.4), 0)],
            ),
        )

    def new_round(self, *before: Animation, angles=CUTS, cuts: int | None = None):
        """Une question commence : on range les bulles et ce qui reste, et le professeur apporte une nouvelle pizza."""
        alice, bob = self.alice, self.bob
        old, self.pizza = self.pizza, Pizza(angles, cuts=len(angles) if cuts is None else cuts, tilt=0, **at(0, ABOVE))
        self.add(self.pizza)
        leaving = old.act(0.25, shown=0)
        leaving.remover = True
        self.play(leaving, self.serve(caught=True), *before, *(who.hush() for who in (alice, bob) if who.speech),
                  *(self.gaze(who) for who in (alice, bob)), *(who.feel("neutral") for who in (alice, bob)))

    # --------------------------------------------------- 1. Il apporte la pizza

    def welcome(self):
        """Il entre, la pizza dans les mains au-dessus de la tête, passe derrière la table, la pose, et dit bonjour."""
        prof, pizza, alice, bob = self.prof, self.pizza, self.alice, self.bob
        spot = lambda x, y: (x * FINE, GROUND + y * FINE)
        self.cut(TABLE["x"], height=TABLE["height"], y=TABLE["y"])
        self.add(self.table, alice, bob)                              # la table cache aussi la pizza qui passe derrière elle
        pizza.put("tilt", 0).follow(prof, "head", (0, LOAD * FINE), lag=0)
        self.play(
            self.open_iris(center=spot(150, 165)),
            prof.walk_along(spot(112, 122), spot(0, BEHIND), run_time=2.1, arms=False, facing=(0, -1)),
            alice.look(RIGHT + 0.8 * UP, 0.4), bob.look(0.5 * RIGHT + UP, 0.4), Later(bob.look(0.8 * LEFT + UP, 0.4), 1.0),
        )
        self.add(pizza.unfollow())                                    # elle repasse devant la table
        self.play(self.serve(), Later(self.gaze(alice), 0.3), Later(self.gaze(bob), 0.3),
                  Later(alice.feel("happy"), 0.65), Later(bob.feel("happy"), 0.65))
        self.speak("bonjour", by=prof, land=("enigme", 1.1))
        self.play(prof.wave(run_time=1.1))
        self.cue("enigme")
        self.play(prof.gesture(angle=90), prof.look(DOWN))

    # ------------------------------------------------ 2. Alice, Bob, la politesse

    def guests(self):
        prof, alice, bob = self.prof, self.alice, self.bob
        self.speak("partage", by=prof)
        self.play(
            self.at("alice", self.show("left"), alice.look(), alice.wave("left", run_time=1.2)),
            self.at("bob", self.show("right"), bob.look(), bob.wave("right", run_time=1.2)),
            self.at("pizza", self.stand(DOWN)),
        )
        self.play(self.gaze(alice), self.gaze(bob), alice.feel("neutral"), bob.feel("neutral"))
        self.cue("protocole")
        self.play(self.bow(alice), self.bow(bob), prof.look())

    # ------------------------------------------------------- 3. Bob la découpe

    def slicing(self):
        prof, alice, bob = self.prof, self.alice, self.bob
        self.speak("decoupe", by=prof)
        self.cue("coupe")
        self.play(self.show("right"), bob.feel("focused"), bob.raise_arm("left", 105), self.gaze(alice))
        last = max(self.cues["tailles"] - self.time - 0.1, 1.5)
        self.play(
            self.pizza.act(last, cuts=[(1, self.pizza.n, lambda t: t ** 1.35)]),
            self.at("n", bob.say("n", side=UP)),
            Later(self.stand(DOWN), 0.6 * last),
        )
        self.cue("tailles")                                           # une grande, une toute petite
        self.play(self.step_out(3), bob.act(0.4, left_arm=0), bob.feel("neutral"), prof.gesture(angle=90))
        self.play(self.step_out(3, 1))
        self.cue("end")

    # --------------------------------------------------- 4. La première part

    def first_choice(self):
        """Alice peut prendre n'importe laquelle : la flèche se promène."""
        alice, bob = self.alice, self.bob
        self.speak("alice", by=self.prof)
        self.play(self.step_out(), bob.hush(), self.show("left", run_time=0.3))
        self.play(self.aim(alice, 3))
        for k in (0, 9, 5, 6):
            self.play(self.point(k, 0.2))
            self.wait(0.16)
        self.take(alice, 6, self.stand(DOWN))

    # ------------------------------------------------------- 5. La politesse

    def politeness(self):
        """Bob voudrait la grosse part du fond ; mais il doit en prendre une à côté du trou."""
        prof, bob = self.prof, self.bob
        self.speak("tour", by=prof)
        self.cue("tour")
        self.play(self.show("right"), self.aim(bob, 4))
        for k in (0, 3):
            self.wait(0.35)
            self.play(self.point(k))
        self.play(bob.feel("happy", shut=True), self.stand())
        self.cue("politesse")
        x, y, _ = self.pizza.spot(3, 0.6)
        no = Sign(cross(), x=x, y=y)
        self.play(no.pop(), self.arrows[0].act(0.12, shown=0), bob.feel("worried"), prof.shake_head(run_time=0.9))
        self.cue("voisine")
        self.play(no.vanish(), self.step_out(*self.pizza.choices()), prof.look(DOWN), bob.feel("neutral"))
        self.remove(no)
        self.offer(bob, 5)
        self.cue(self.cues["end"] - 0.6)
        self.settle_on(bob, 5)

    def offer(self, who, taken: int, *also: Animation):
        """C'est son tour : les deux parts permises, celle qu'il prendra et l'autre, ont chacune sa flèche."""
        other, = (k for k in self.pizza.choices() if k != taken)
        self.play(self.aim(who, other, 1), self.aim(who, taken), *also)

    def settle_on(self, who, taken: int, run_time=0.75):
        """Il laisse l'une, et prend l'autre."""
        self.play(self.arrows[1].act(0.12, shown=0), self.step_out(taken, run_time=0.15))
        self.take(who, taken, Later(self.step_out(), 0.1), run_time=run_time)

    # ------------------------------------------------------- 6. Deux choix

    def turn(self, who, taken: int, dwell=0.2):
        """Un coup : les deux parts permises s'avancent, avec une flèche chacune, et il en prend une."""
        self.play(self.step_out(*self.pizza.choices()))
        self.offer(who, taken)
        self.wait(dwell)
        self.settle_on(who, taken)

    def two_choices(self):
        prof, alice, bob = self.prof, self.alice, self.bob
        self.speak("deux", by=prof)
        self.turn(alice, 4)
        self.turn(bob, 3)
        self.cue("choix")
        self.play(self.step_out(*self.pizza.choices()))
        self.offer(alice, 7, prof.gesture(angle=90))
        self.cue(self.cues["end"] - 0.2)
        self.settle_on(alice, 7)

    # ------------------------------------------------------- 7. Le but d'Alice

    def goal(self):
        alice = self.alice
        self.speak("but", by=self.prof)
        self.cue("but")
        self.play(self.show("left"))
        self.cue("max")
        self.play(alice.think(amount(r"\max"), side=UP + 0.6 * LEFT), alice.look(), alice.feel("happy", shut=True))
        self.cue("end")
        self.play(self.stand())

    # ------------------------------------------------------- 8. Première question

    def at_least_half(self):
        alice, bob = self.alice, self.bob
        self.speak("q1", by=self.prof, pause=0.7)
        self.new_round(alice.forget())
        self.cue("q1")
        self.play(self.show("left"))
        self.cue("moitie")
        self.play(alice.say(amount(r"\ge \frac{1}{2}"), side=UP + 0.6 * LEFT), alice.feel("happy", shut=True))
        self.cue("pair")
        self.play(bob.say(write("n = 2k"), side=UP + 0.6 * RIGHT), self.show("right"))
        self.cue("end")
        self.play(self.stand())

    # ------------------------------------------------------- 9. Deuxième question

    def after_bob(self):
        """Alice prend toujours la part que Bob vient de révéler."""
        alice = self.alice
        self.speak("q2", by=self.prof, pause=0.7)
        self.new_round(angles=ODD)
        self.cue("q2")
        self.play(self.aim(alice, 4), self.prof.look(DOWN + 0.5 * LEFT))
        self.wait(0.1)
        self.take(alice, 4)
        self.cue("suivre")
        self.follow_up(5, 6)
        self.follow_up(3, 2, mood="happy")
        self.cue("tiers")
        self.play(alice.say(amount(r"\ge \frac{1}{3}"), side=UP + 0.6 * LEFT), alice.look(), self.show("left"))
        self.cue("end")
        self.play(self.stand())

    def follow_up(self, taken: int, revealed: int, mood="neutral"):
        """Bob prend une part ; celle qu'il découvre s'avance, et Alice la prend aussitôt."""
        self.play(self.aim(self.bob, taken))
        self.take(self.bob, taken, Later(self.step_out(revealed), 0.3), run_time=0.7)
        self.play(self.aim(self.alice, revealed))
        self.take(self.alice, revealed, run_time=0.7, mood=mood)

    # ------------------------------------------------------ 10. Troisième question

    def no_better(self):
        alice = self.alice
        self.speak("q3", by=self.prof, pause=0.7)
        self.cue("q3")
        self.play(alice.speech[-1].turn_into(write(r"\max = \frac{1}{3}")), self.show("left"))
        self.cue("suivre")
        self.play(self.stand(DOWN, 0.3), self.gaze(alice), alice.feel("neutral"))
        self.follow_up(1, 0)

    # ------------------------------------------------------ 11. Quatrième question

    def bob_cuts(self):
        bob, alice = self.bob, self.alice
        self.speak("q4", by=self.prof, pause=0.7)
        self.new_round(angles=BOBS, cuts=0)
        self.cue("q4")
        self.play(self.show("right"), bob.feel("focused"), bob.raise_arm("left", 105))
        self.play(self.pizza.act(self.cues["cinq"] - self.time - 0.2, cuts=[(1, self.pizza.n, lambda t: t ** 1.3)]))
        self.cue("cinq")
        self.play(bob.say(amount(r"\ge \frac{5}{9}"), side=UP + 0.6 * RIGHT), bob.act(0.4, left_arm=0), bob.look(), bob.feel("happy", shut=True),
                  Later(alice.look(RIGHT + 0.3 * UP), 0.3), Later(alice.feel("worried"), 0.3))
        self.cue("end")
        self.play(self.stand())

    # ------------------------------------------------------ 12. Cinquième question

    def whatever_the_cut(self):
        alice = self.alice
        self.speak("q5", by=self.prof, pause=0.7)
        self.cue("q5")
        self.play(self.show("left"), self.gaze(alice), alice.feel("neutral"))
        self.cue("quatre")
        self.play(alice.say(amount(r"\ge \frac{4}{9}"), side=UP + 0.6 * LEFT), alice.look(), alice.feel("happy", shut=True))
        self.cue("end")
        self.play(self.stand())


class VideoEN(Video):
    """La même image, avec la voix anglaise ; les bouches suivent la voix française, à laquelle l'anglaise est accordée."""
    voice = Voice(HERE / "voix" / "en", lips=HERE / "voix" / "fr")


if __name__ == "__main__":
    make_video(Video, VideoEN, Image)
