"""
La balance : retrouver la bille intruse en quelques pesées.

    python video.py                      la vidéo, ses deux bandes son et sa miniature, dans videos/
    python video.py miniature            la miniature seulement
    manimgl video.py Video               une répétition, dans une fenêtre

Tout se passe dans la pièce de la balance, comme sur la miniature : le professeur y accueille, montre les billes et la balance,
et se demande laquelle est l'intruse. Chaque chose affichée est près de ce qu'elle compte : le nombre de billes sur l'étiquette du
tas, le verdict et le nombre de pesées au-dessus de la balance.

Le récit est dans voix/, une phrase par fichier, et l'image se cale toute seule sur la voix : aucun instant n'est écrit
ici. Rien n'est écrit à l'image dans une langue : des nombres, des lettres et des symboles. Tout se mesure en cases (`FINE`).
"""
from pathlib import Path

from enigmanim import *
from enigmanim.objets.balance import Balance, Ball, Card, at_most, heap, symbol, tabletop

HERE = Path(__file__).resolve().parent

GROUND = Character.GROUND

# Les places, en cases : x depuis le milieu de la scène, y au-dessus du sol
TABLE_AT = (0, -59)               # la table, en perspective : son bord de devant est sous l'image
SCALE_AT = (-2, 36)               # la balance, au milieu de la table
HEAP_AT = (76, -4)                # le tas de billes, devant elle
CARD_AT = (4, -26)                # son étiquette, à sa gauche
SIGN_AT = (-2, 202)               # le verdict de la balance, au-dessus d'elle, entre ses deux plateaux
RULE_AT = (-2, 214)               # le nombre de pesées, un peu plus haut
PROF_AT = (183, 32)               # le professeur, debout à droite de la table
FRAME = dict(x=0, y=GROUND + 99 * FINE, height=262 * FINE)          # la miniature
VIEW = dict(x=0, y=GROUND + 108 * FINE, height=276 * FINE)          # la vidéo : un rien plus large, pour ce qui s'affiche en haut
SKY = GROUND + 262 * FINE         # au-dessus de l'image : les billes en tombent, et y remontent
SHADE = "#74421C"                 # l'ombre sur le bois

# Le tas : une bille est à la colonne c (en demi-billes, 0 au milieu) du rang r. Les deux versants du tas de 26 ou 27 billes
# sont faits de cinq billes chacun, et ce qui reste quand on les enlève est la pyramide de quinze de l'illustration
WEST = [(-2, 4), (-3, 3), (-4, 2), (-5, 1), (-6, 0)]           # le versant gauche, du haut vers le bas
EAST = [(2, 4), (3, 3), (4, 2), (5, 1), (6, 0)]
TOP = (-1, 5)                     # la bille du sommet
SEATS = (5, 1, 0, 2, 6)           # les cinq places d'un plateau (voir Balance.seat), de gauche à droite
PALM = (-1 * FINE, -5 * FINE)     # où se pose une bille dans la main


def spots(n: int, base: int) -> list[tuple[int, int]]:
    """Les places (colonne, rang) d'un tas de n billes, rang par rang."""
    return [(round(x / (9 * FINE)), round(y / (16 * FINE))) for x, y in heap(n, base)]


def cell(x: float, y: float) -> np.ndarray:
    """Un point de la scène, en cases : x depuis le milieu, y au-dessus du sol."""
    return np.array([x * FINE, GROUND + y * FINE])


def in_heap(place: tuple[int, int]) -> np.ndarray:
    """Où est une place du tas, dans la scène."""
    c, r = place
    return cell(HEAP_AT[0] + 9 * c, HEAP_AT[1] + 16 * r)


class Weigher(Teacher):
    """Le professeur, qui peut tenir une bille dans la main gauche (l'articulation « palm »)."""

    def __init__(self, **pose):
        super().__init__(**pose)
        self.joint("palm", parent="body")
        self.settle()

    def articulate(self, pose):
        super().articulate(pose)
        if "palm" in self.joints:                    # au bout du bras, quel que soit son angle
            a = np.radians(15 * round(pose.left_arm / 15))
            self.bend("palm", 0, ((-26 - 28 * np.sin(a)) * FINE, (46 - 28 * np.cos(a)) * FINE))

    def heft(self, run_time=1.6) -> Act:
        """Soupèse la bille qu'il tient : plus lourde ? plus légère ?"""
        return self.act(run_time, left_arm=[(0.2, 105), (0.5, 150), (0.75, 120), (1, 135)],
                        look_y=[(0.2, -0.5), (0.5, 0.6), (0.75, -0.2), (1, 0)], tilt=[(0.2, 4), (0.5, -5), (1, 0)])


class Room(Stage):
    """Une pièce claire, une table de bois vue un peu d'en haut, la balance orange, les billes, et le professeur."""

    def gather(self):
        at = lambda x, y: dict(x=x * FINE, y=GROUND + y * FINE)
        self.level = Level("balance", wind=0.5)                                  # en premier : il donne leur couleur aux ombres
        self.table = Prop(tabletop().stamp(), **at(*TABLE_AT))
        self.scale = Balance(**at(*SCALE_AT))
        self.prof = Weigher(**at(*PROF_AT), turn=-10, look_x=-0.8)
        self.balls = [Ball(table=GROUND + HEAP_AT[1] * FINE, shade=SHADE, y=SKY) for _ in range(27)]
        x, y = SCALE_AT
        self.shade = Prop(Tiles([(x - 48, y - 6, x + 57, y, SHADE)]), **at(0, 0))        # l'ombre de la balance
        self.card = Card("27", shade=SHADE, **at(*CARD_AT))
        self.pile: dict[tuple, Ball] = {}                             # les billes du tas, place par place
        self.pans = {"left": {}, "right": {}}                         # celles des plateaux, siège par siège
        self.held: Ball | None = None                                 # celle qu'il tient
        self.sign: Sign | None = None
        self.add(self.level, self.table, self.shade, self.scale, self.card, self.prof, *self.balls)


class Image(Room):
    """
    La miniature, comme l'illustration : la balance orange sur une table de bois en perspective, cinq billes
    en rang sur chaque plateau, le plateau gauche plus bas et l'aiguille penchée comme le fléau, et devant, à droite, un tas
    de quinze billes. Le professeur en tient une, et se demande si c'est l'intruse.
    """

    def construct(self):
        self.gather()
        self.scale.put("tilt", self.scale.TILT).settle()             # > 0 : la gauche descend
        for k, ball in enumerate(self.balls[:10]):
            side = "left" if k < 5 else "right"
            ball.follow(self.scale, side, at=self.scale.seat(side, SEATS[k % 5]), lag=0)
        for ball, place in zip(self.balls[10:25], spots(15, 5)):     # 5, 4, 3, 2, 1
            x, y = in_heap(place)
            ball.put("x", x).put("y", y).settle()
        self.prof.put("left_arm", 135).settle()
        self.balls[25].follow(self.prof, "palm", at=PALM, lag=0)
        self.play(self.prof.think(write("?", 120), side=UP))
        self.cut(FRAME["x"], height=FRAME["height"], y=FRAME["y"])
        self.freeze()
        self.wait(0.5)


class Video(Room):
    voice = Voice(HERE / "voix" / "fr")
    music = HERE / "musique.mp3"               # la même pour les deux langues

    def construct(self):
        self.gather()
        self.welcome()
        self.the_balls()
        self.the_scale()
        self.first_question()
        self.second_question()
        self.third_question()
        self.your_turn()

    # ---------------------------------------------------------------- les billes

    def fresh(self) -> list[Ball]:
        """Les billes qui ne sont nulle part : elles attendent au-dessus de l'image."""
        used = {id(b) for b in (*self.pile.values(), *self.pans["left"].values(), *self.pans["right"].values(), self.held)}
        return [ball for ball in self.balls if id(ball) not in used]

    def pour(self, places, lag: float = 0.05, run_time: float = 0.55) -> Animation:
        """Des billes tombent du ciel, chacune à sa place du tas, de bas en haut."""
        moves = []
        for ball, place in zip(self.fresh(), sorted(places, key=lambda p: (p[1], abs(p[0]), p[0]))):
            x, y = in_heap(place)
            self.pile[place] = ball
            moves.append(ball.drop(x, y, height=SKY - y, run_time=run_time))
        return LaggedStart(*moves, lag_ratio=lag / run_time)

    def send_up(self, places, lag: float = 0.05) -> Animation:
        """Des billes du tas remontent au ciel, celles du haut d'abord."""
        order = sorted(places, key=lambda p: (-p[1], -abs(p[0]), p[0]))
        return LaggedStart(*(self.pile.pop(place).rise(SKY) for place in order), lag_ratio=lag / 0.45)

    def to_pan(self, ball: Ball, side: str, seat: int, tilt: float = 0.0, run_time: float = 0.6) -> Act:
        """Une bille vole jusqu'à un siège d'un plateau ; `tilt` : l'inclinaison du fléau quand elle arrivera."""
        ball.unfollow()
        self.pans[side][seat] = ball
        return ball.fly(*self.scale.place(side, seat, tilt), run_time=run_time)

    def to_heap(self, ball: Ball, place: tuple[int, int], run_time: float = 0.6) -> Act:
        ball.unfollow()
        self.pile[place] = ball
        return ball.fly(*in_heap(place), run_time=run_time)

    def load(self, lag: float = 0.09, run_time: float = 0.6) -> Animation:
        """Les deux versants du tas s'envolent, un vers chaque plateau : cinq billes de chaque côté, et la pyramide reste."""
        moves = []
        for k in range(5):
            moves.append(self.to_pan(self.pile.pop(WEST[k]), "left", SEATS[k], run_time=run_time))
            moves.append(self.to_pan(self.pile.pop(EAST[k]), "right", SEATS[4 - k], run_time=run_time))
        return LaggedStart(*moves, lag_ratio=lag / run_time)

    def unload(self, lag: float = 0.07, run_time: float = 0.6) -> Animation:
        """Les billes des plateaux reviennent sur les versants du tas, celles du bas d'abord."""
        moves = []
        for k in reversed(range(5)):
            moves.append(self.to_heap(self.pans["left"].pop(SEATS[k]), WEST[k], run_time))
            moves.append(self.to_heap(self.pans["right"].pop(SEATS[4 - k]), EAST[k], run_time))
        return LaggedStart(*moves, lag_ratio=lag / run_time)

    def swap(self, *seats: int, run_time: float = 0.5) -> Animation:
        """Des billes changent de plateau, pendant que le fléau revient à plat."""
        moves = []
        for seat in seats:
            a, b = self.pans["left"].pop(seat), self.pans["right"].pop(seat)
            moves += [self.to_pan(a, "right", seat, run_time=run_time), self.to_pan(b, "left", seat, run_time=run_time)]
        return AnimationGroup(self.scale.act(0.7 * run_time, tilt=0), *moves)

    def shuffle(self, run_time: float = 0.8) -> Animation:
        """Toutes les billes du tas changent de place : on ne sait plus où est l'intruse."""
        places = sorted(self.pile)
        rng = np.random.default_rng(11)
        order = [places[i] for i in rng.permutation(len(places))]
        balls = [self.pile[place] for place in places]
        moves = []
        for ball, place in zip(balls, order):
            x, y = in_heap(place)
            moves.append(ball.hop(x, y, height=0.7 + 0.25 * rng.random(), run_time=run_time))
        self.pile = dict(zip(order, balls))
        return AnimationGroup(*moves)

    def grab(self, place: tuple[int, int], run_time: float = 0.6) -> Animation:
        """Une bille du tas vole jusque dans sa main."""
        self.held = ball = self.pile.pop(place)
        x, y = cell(PROF_AT[0] - 47, PROF_AT[1] + 61)                 # la main, bras levé
        return AnimationGroup(self.prof.raise_arm("left", 135, run_time=0.35), Later(ball.fly(x, y, clear=0.5, run_time=run_time - 0.1), 0.1))

    def let_go(self, place: tuple[int, int], run_time: float = 0.5) -> Animation:
        """Il renvoie sa bille sur le tas."""
        ball, self.held = self.held, None
        return AnimationGroup(self.to_heap(ball, place, run_time), self.prof.act(run_time, left_arm=0))

    def play(self, *animations, **kwargs):
        super().play(*animations, **kwargs)
        # Une bille arrivée sur un plateau ou dans sa main y reste, même quand il bouge
        for side, balls in self.pans.items():
            for seat, ball in balls.items():
                if ball._leash is None:
                    ball.follow(self.scale, side, at=self.scale.seat(side, seat), lag=0)
        if self.held is not None and self.held._leash is None:
            self.held.follow(self.prof, "palm", at=PALM, lag=0)

    # ------------------------------------------------- ce que dit la balance

    def show(self, content: str | None, run_time: float = 0.25) -> Animation:
        """
        Au-dessus de la balance, à la place de ce qui y était : un verdict (« < », « > », « = »), un compte (« 2 », « ... »)
        ou une limite (« <= 3 ») ; None : plus rien.
        """
        old, self.sign = self.sign, None
        leave = [old.vanish(0.1)] if old is not None else []
        if content is None:
            return AnimationGroup(*leave) if leave else Wait(0.01)
        x, y = SIGN_AT if content in ("<", ">", "=") else RULE_AT
        if content.startswith("<= "):
            drawing = at_most(content[3:])
        else:
            drawing = symbol(content) if content in ("<", ">", "=", "...") else content
        self.sign = Sign(drawing, zoom=2, x=x * FINE, y=GROUND + y * FINE)
        self.add(self.sign)
        return AnimationGroup(*leave, self.sign.pop(run_time))

    def count(self, *steps: str, last: str, step: float = 0.3) -> Animation:
        """La balance hoche une fois par pesée, et le compte s'affiche : « 1 », « 2 », « 3 », puis « ≤ 3 »."""
        n = len(steps)
        nods = [(0.0, 0.0)]
        for k in range(n):
            nods += [((k + 0.4) / (n + 0.5), 6 if k % 2 == 0 else -6), ((k + 0.9) / (n + 0.5), 0)]
        shows = [Later(self.show(text), k * step) for k, text in enumerate((*steps, last))]
        return AnimationGroup(self.scale.act((n + 0.5) * step, tilt=[*nods[1:], (1, 0)]), *shows)

    # ---------------------------------------------------------------- 1. Bonjour

    def welcome(self):
        prof = self.prof
        self.cut(VIEW["x"], height=VIEW["height"], y=VIEW["y"])
        prof.put("turn", 0).put("look_x", 0)
        self.play(self.open_iris(center=prof.face()))
        self.speak("bonjour", by=prof, land=("enigme", 1.2))
        self.play(prof.wave(run_time=1.1))
        self.cue("enigme")
        self.play(prof.look(LEFT, turn=-10), prof.raise_arm("left", 75), run_time=0.45)      # « voici » : la balance

    # ------------------------------------------------- 2. Des billes, et l'intruse

    def the_balls(self):
        prof = self.prof
        self.speak("billes", by=prof, pause=0.5)
        self.play(prof.act(0.35, left_arm=0))
        self.cue("billes")
        self.play(self.pour(spots(26, 7)), prof.look(LEFT + UP, turn=-10))
        self.play(prof.look(LEFT + 0.4 * DOWN, turn=-10))
        self.cue("poids")                                             # le même petit saut pour toutes
        order = sorted(self.pile, key=lambda p: (p[0], p[1]))
        self.play(LaggedStart(*(self.pile[p].act(0.42, y=[(0.5, by(0.24)), (1, by(0))], squash=[(0.85, 0), (0.93, 0.12), (1, 0)])
                                for p in order), lag_ratio=0.085))
        self.cue("sauf")
        self.play(self.grab(TOP), prof.look(LEFT, turn=-10))
        self.cue("intruse")
        self.play(prof.think(write("?", 120), side=UP), prof.feel("focused"))
        self.play(prof.heft(1.9))

    # ------------------------------------------------------- 3. La balance

    def the_scale(self):
        prof, scale = self.prof, self.scale
        self.speak("balance", by=prof)
        self.play(self.let_go(TOP), prof.forget(), prof.feel("neutral"), prof.look())
        self.cue("but")                                               # le tas se mélange : on ne sait plus où elle est
        self.play(self.shuffle(), prof.look(LEFT + 0.4 * DOWN, turn=-10))
        self.play(self.grab(TOP, 0.55), prof.look(LEFT, turn=-10), Later(prof.think(write("?", 120), side=UP, run_time=0.3), 0.3))
        self.cue("balance")
        self.play(scale.waver(1.5, amplitude=0.4), prof.look_at(scale))
        self._wait_until(self.cues["plateaux"] - 0.15)
        self.play(self.load())
        self.play(scale.act(1.7, tilt=[(0.18, 6), (0.42, -5), (0.64, 3), (0.82, -2), (1, 0)]))
        self.cue("meme")
        self.play(self.show("="))
        self._wait_until(self.cues["penche"] - 0.3)                   # une bille en remplace une autre : l'intruse ?
        away, odd = self.pans["left"].pop(0), self.pile.pop((0, 4))
        self.play(self.show(None), self.to_heap(away, (0, 4)), self.to_pan(odd, "left", 0))
        self.odd = odd
        self.play(scale.swing(scale.TILT, run_time=0.9), Later(self.show(">"), 0.3))

    # ------------------------------------------------ 4. Première question

    def first_question(self):
        prof, scale = self.prof, self.scale
        self.speak("question_1", by=prof, pause=0.8)
        self.play(prof.look())
        self.mark = Sign("?", "red")
        self.mark.follow(self.odd, at=(0, 34 * FINE), lag=0)
        self.add(self.mark)
        self.cue("legere")                                            # le côté de l'intruse se lève
        self.play(scale.swing(-scale.TILT, run_time=1.0), self.show("<"), self.mark.pop(), prof.look_at(scale))
        self._wait_until(self.cues["vingt_sept"] - 0.5)
        self.play(self.show(None), self.mark.vanish(0.15), scale.act(0.5, tilt=0), Later(self.unload(), 0.05))
        self.play(self.let_go(TOP), self.pour([(1, 5)]), self.card.pop(), prof.look(LEFT + 0.4 * DOWN, turn=-10))
        self.cue("trois")                                             # trois pesées, pas une de plus
        self.play(self.count("1", "2", "3", last="<= 3"), prof.look_at(scale))
        self.wait(0.3)
        self.play(prof.ponder("left"))

    # ------------------------------------------------- 5. Deuxième question

    def second_question(self):
        prof, scale = self.prof, self.scale
        self.speak("question_2", by=prof, pause=0.9)
        self.play(self.show(None), prof.rest(), prof.look())
        self.cue("inconnu")
        odd, other = self.pile.pop(TOP), self.pile.pop((1, 5))
        self.mark.follow(odd, at=(0, 34 * FINE), lag=0)
        self.play(self.mark.pop())
        self.play(self.to_pan(odd, "left", 0, run_time=0.7), Later(self.to_pan(other, "right", 0, run_time=0.7), 0.15),
                  prof.shrug(), prof.look_at(scale))                  # « on ne sait pas »
        self.play(scale.act(max(self.cues["lourde"] - self.time - 0.1, 0.3), tilt=[(0.2, 4), (0.45, -4), (0.7, 2), (1, 0)]))
        self.cue("lourde")
        self.play(scale.swing(scale.TILT, run_time=0.7), self.show(">"))
        self.cue("legere")
        self.play(scale.swing(-scale.TILT, run_time=0.75), self.show("<"))
        del self.pans["left"][0], self.pans["right"][0]
        self.play(self.show(None), self.mark.vanish(0.15), scale.act(0.4, tilt=0),
                  self.to_heap(odd, TOP, 0.45), self.to_heap(other, (1, 5), 0.45))
        self.cue("treize")
        keep = set(spots(13, 5))
        self.play(self.send_up([p for p in self.pile if p not in keep], lag=0.045),
                  Later(self.card.turn_to("13"), 0.75), prof.look(LEFT + 0.4 * DOWN, turn=-10))
        self.cue("trois")
        self.wait(0.45)                                               # « toujours »
        self.play(self.count("1", "2", "3", last="<= 3"), prof.look_at(scale))
        self.play(prof.ponder("left"))

    # ------------------------------------------------ 6. Troisième question

    def third_question(self):
        prof, scale, card = self.prof, self.scale, self.card
        self.speak("question_3", by=prof, pause=0.9)
        self.play(self.show(None), prof.rest(), prof.look())
        self.cue("general")                                           # des nombres au hasard (aucun n'est une réponse), puis une lettre
        self.play(card.roll(("50", "8", "32", "19", "75", "6", "90", "24"), "N", run_time=1.2), prof.look(LEFT + 0.4 * DOWN, turn=-10),
                  prof.gesture())
        self.cue("p")
        self.play(self.count("1", "2", "...", last="<= P"), prof.look_at(scale))
        self.cue("n")                                                 # « en fonction de P »
        self.play(prof.look(LEFT + UP, turn=-10), prof.feel("focused"))
        self._wait_until(self.cues["max"] - 0.75)
        self.play(self.sign.bounce(height=0.18))
        self.cue("max")                                               # le tas grandit
        self.play(self.pour([p for p in spots(25, 7) if p not in self.pile], lag=0.09), prof.look(LEFT + 0.4 * DOWN, turn=-10),
                  prof.feel("neutral"), Later(card.bounce(0.5), 0.9))
        self.cue("strategie")                                         # des pesées, l'une après l'autre
        self.play(self.show("1"), self.load(lag=0.05, run_time=0.5), prof.look_at(scale))
        self.play(scale.swing(8, run_time=0.45))
        self.play(self.show("2"), self.swap(1, 2))
        self.play(scale.swing(-8, run_time=0.45))
        self.play(self.show("..."), self.swap(5, 6, run_time=0.45))
        self.play(scale.swing(8, run_time=0.35))
        self.cue("au_plus")
        self.play(self.show("<= P"), self.swap(0, 1), prof.look())
        self.cue("deux_sens")
        self.mark.follow(self.pans["left"][0], at=(0, 34 * FINE), lag=0)
        self.play(self.mark.pop(), prof.look_at(scale))
        self.cue("lourde")
        self.play(scale.swing(8, run_time=0.8))
        self.cue("legere")
        self.play(scale.swing(-8, run_time=0.8), Later(card.turn_to("N = ?"), 0.3))

    # --------------------------------------------------- 7. À vous de jouer

    def your_turn(self):
        self.farewell(self.prof, at=self.prof.face())


class VideoEN(Video):
    """La même image, avec la voix anglaise ; les bouches suivent la voix française, à laquelle l'anglaise est accordée."""
    voice = Voice(HERE / "voix" / "en", lips=HERE / "voix" / "fr")


if __name__ == "__main__":
    make_video(Video, VideoEN, Image)
