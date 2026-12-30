"""
Quadrivillage : placer une route droite dans un village en quadrillage.

    python video.py                      la vidéo, ses deux bandes son et sa miniature, dans videos/
    python video.py miniature            la miniature seulement
    manimgl video.py Video               une répétition, dans une fenêtre

Le professeur joue le maire. Il est debout dans la prairie de l'énigme 1, et la carte de son village est dans sa bulle de
pensée ; la caméra y plonge, et l'on se retrouve sur la carte, comme sur la miniature et sur l'illustration de l'énigme : le
village vu de dessus, ses maisons aux carrefours, la Grande Allée en diagonale.

Le récit est dans voix/, une phrase par fichier, et l'image se cale toute seule sur la voix : aucun instant n'est
écrit ici. Rien n'est écrit à l'image dans une langue : une carte, des lettres et des formules. Tout se mesure en cases (`FINE`).
"""
from pathlib import Path

from enigmanim import *
from enigmanim.objets.balance import Card
from enigmanim.objets.village import SLANT, Mayor, MayorTeacher, Village, Villager, clock
from enigmanim.theme import CREAM

HERE = Path(__file__).resolve().parent

GROUND = Character.GROUND

# Le village de l'illustration, en 16:9 : cinq rues sur trois dans l'image (la carte déborde : les rues sortent par les bords),
# la plupart des maisons au-dessus de la route. Chacune a son habitant, d'une couleur à lui
COLS, ROWS = 7, 5
HOUSES = [(1, 2), (2, 3), (2, 2), (4, 3), (3, 1), (5, 1)]
PEOPLE = ["red", "orange", "teal", "pink", "yellow", "blue"]
ORDER = (2, 5, 1, 4, 0, 3)        # dans quel ordre les maisons apparaissent, et les fenêtres s'allument


def beside(m: int = 0) -> float:
    """
    Le décalage de la route (canal `offset`) pour que ses bords et ses tirets soient réguliers, à la pente SLANT ; à 0, elle
    passe juste sous le carrefour du milieu, comme sur l'illustration ; de 1 en 1, elle monte de deux pixels et demi.
    """
    return (2.5 * m - 8.5) * 0.8 ** 0.5 / Village.PITCH


# La carte est loin à droite de la prairie. VIEW : le cadrage de la miniature, une case y fait quatre pixels juste
BIG = 1300 * FINE
VIEW = (BIG, 6 * FINE, 270 * FINE)
CLOSE = (BIG - 24 * FINE, 54 * FINE, 216 * FINE)          # la première question : plus près de l'habitant qui marche, sans couper de maison
CORNER = (BIG + 168 * FINE, -44 * FINE)                   # là où il n'y a pas de maison, sous la route : ce que l'on compte

# D'autres places où la route ne touche aucune maison : (pente, décalage)
PLACES = (76, -1.467), (110, -0.49), (52, -1.40), (120, -0.45)

# La prairie : bonjour ; le professeur et sa bulle ; les trois maires et les leurs
HELLO = dict(x=0, y=GROUND + 70 * FINE, height=216 * FINE)
HOME = dict(x=0, y=GROUND + 113 * FINE, height=270 * FINE)
WIDE = dict(x=0, y=GROUND + 128 * FINE, height=300 * FINE)
WINDOW = (-84, -45, 84, 49)       # ce que montre la bulle du professeur, en pixels depuis le milieu de la carte : un peu plus que VIEW
SIDE = (-47, -45, 47, 49)         # les bulles des deux autres
EDGE = 7                          # le bord d'une bulle, autour de son plan
NEIGHBOR = 157                    # où se tiennent les deux autres maires


class Town(Stage):
    """La carte du village, telle que la montre la miniature."""

    def town(self, x: float = BIG, **options) -> Village:
        return Village(cols=COLS, rows=ROWS, houses=HOUSES, people=PEOPLE, angle=SLANT, offset=beside(), x=x, **options)


class Image(Town):
    """
    La miniature : l'illustration de l'énigme, en 16:9 : le village vu de dessus qui remplit l'image, ses maisons aux
    carrefours et la Grande Allée en diagonale.
    """

    def construct(self):
        village = self.town(road=1, **{f"h{k}": 1 for k in range(len(HOUSES))})
        self.add(village)
        self.cut(VIEW[0], height=VIEW[2], y=VIEW[1])
        self.freeze()
        self.wait(0.5)


class Video(Town):
    voice = Voice(HERE / "voix" / "fr")
    music = HERE / "musique.mp3"               # la même pour les deux langues

    def construct(self):
        self.gather()
        self.welcome()
        self.the_village()
        self.the_avenue()
        self.first_question()
        self.second_question()
        self.third_question()
        self.your_turn()

    # ------------------------------------------------------------ la troupe

    def gather(self):
        self.level = Level("quadrivillage", wind=0.5)
        self.prof = MayorTeacher(sash=0)
        self.village = self.town(grid=0)
        self.dream, self.plan = self.bubble(0, WINDOW, self.town)
        self.plan.put("grid", 0)
        self.add(self.level, self.prof, self.village)

    def bubble(self, x: float, window, village) -> tuple[Bubble, Village]:
        """
        Une grande bulle de pensée au-dessus de l'abscisse `x` (en cases), et le plan qu'elle contient. Elle ne suit pas la
        tête : la caméra doit pouvoir s'y poser.
        """
        x0, y0, x1, y1 = window
        wide, tall = x1 - x0, y1 - y0
        paper = Tiles([(0, 0, 1, 1, CREAM)])
        paper.wide, paper.top, paper.low = wide, tall // 2, tall // 2 - tall
        top = 99                                                      # le sommet du crâne ; la boîte est 26 cases plus haut
        dream = Bubble(paper, thought=True, box=((wide + 2 * EDGE) * FINE, (tall + 2 * EDGE) * FINE), x=x * FINE, y=GROUND + top * FINE)
        plan = village(px=1, window=window, shown=0, x=x * FINE, y=GROUND + (top + 26 + EDGE - y0) * FINE)
        dream.set_z_index(10), plan.set_z_index(12)
        return dream, plan

    def open(self, dream: Bubble, plan: Village, run_time: float = 0.4) -> Animation:
        """La bulle s'ouvre ; son plan y est dès qu'elle a sa taille."""
        self.add(dream, plan)
        return AnimationGroup(dream.open(run_time), Later(plan.act(0.02, shown=1), 0.32 * run_time))

    def dive(self, run_time: float = 1.0, out: bool = False, wide: dict = HOME) -> Animation:
        """La caméra plonge dans la bulle du professeur jusqu'à la carte ; ou en ressort (`out`), jusqu'au cadrage `wide`."""
        plan = self.plan
        near = (plan.value("x"), plan.value("y") + VIEW[1] / 3, VIEW[2] / 3)
        if out:
            plan.take(self.village.state())
        else:
            self.village.take(plan.state())
        return Dive(self.frame, near=near, deep=VIEW, fills=92 * FINE, wide=(wide["x"], wide["y"], wide["height"]), out=out, run_time=run_time)

    def near(self, k: int, dx: float = 0, dy: float = 0) -> np.ndarray:
        """Un point de la carte, compté en cases depuis la maison k."""
        return self.village.point(*HOUSES[k])[:2] + np.array([dx, dy]) * FINE

    def search(self, first, second, run_time: float) -> Act:
        """La route essaie deux autres places, un instant chacune, puis revient."""
        (a, x), (b, y) = first, second
        return self.village.act(run_time, angle=[(0.27, a), (0.37, a), (0.63, b), (0.73, b), (1, SLANT)],
                                offset=[(0.27, x), (0.37, x), (0.63, y), (0.73, y), (1, beside())])

    # ------------------------------------------------------------ 1. Bonjour

    def welcome(self):
        prof = self.prof
        self.cut(HELLO["x"], height=HELLO["height"], y=HELLO["y"])
        self.play(self.open_iris(center=(0, 1.9)))
        self.speak("bonjour", by=prof, land=("enigme", 1.2))
        self.play(prof.wave(run_time=1.1))
        self.cue("enigme")
        self.play(prof.gesture(1.0), prof.look())

    # ------------------------------------------- 2. Le village et ses maisons

    def the_village(self):
        prof, village = self.prof, self.village
        self.play(self.open(self.dream, self.plan, 0.45), self.shot(HOME["x"], height=HOME["height"], y=HOME["y"], run_time=0.6),
                  prof.look(UP), prof.raise_arm("right", 135))
        self.speak("village", by=prof, pause=0)
        self._wait_until(self.cues["rues"] - 1.0)
        self.play(self.dive(1.0))
        self.cue("rues")                                              # les rues se tracent dans l'herbe
        self.play(village.act(2.6, grid=[(0.001, 0.13), (1, 1, linear)]))
        # Les maisons, une par une ; on les compte
        n = len(HOUSES)
        self.card = card = Card(*(str(k + 1) for k in range(n)), shade="#268C34", x=CORNER[0] + 26 * FINE, y=CORNER[1])
        self.add(card)
        self.cue("maisons")
        step = 0.42
        self.play(LaggedStart(*(village.act(0.4, **{f"h{k}": [(1, 1, overshoot)]}) for k in ORDER), lag_ratio=step / 0.4),
                  Later(card.pop(0.3), 0.1), card.act(n * step, face=lambda a: min(int(n * a), n - 1)))
        self.cue("n")
        self.play(card.turn_to("n", 0.35))
        self.play(card.bounce(0.4))
        self.cue("habitant")                                          # quelqu'un derrière chaque fenêtre
        self.play(LaggedStart(*(village.act(0.1, **{f"g{k}": 1}) for k in ORDER), lag_ratio=3.6))
        self._wait_until(self.cues["end"] - 0.2)
        self.play(card.vanish(0.2))
        self.remove(card)

    # ------------------------------------------------- 3. La Grande Allée

    def the_avenue(self):
        prof, village, plan = self.prof, self.village, self.plan
        prof.put("right_arm", 0)
        self.speak("allee", by=prof, pause=0.05, land=("echarpe", 1.25))
        self.play(self.dive(1.0, out=True), prof.look())
        self.cue("echarpe")                                           # « En tant que maire »
        self.play(prof.put_on(0.35), prof.feel("happy"), prof.act(0.5, lift=[(0.5, 0.22), (1, 0)]))
        self.cue("maire")
        self.play(prof.gesture(1.2), prof.feel("neutral"))
        self.play(prof.look(UP), prof.raise_arm("right", 150))
        self.cue("route")                                             # la route traverse la carte, dans sa bulle
        self.play(plan.act(2.1, road=[(0.001, 0.12), (0.97, 0.9, linear), (1, 1)]))
        self.play(self.dive(1.0))
        self.play(village.act(1.1, angle=[(0.45, 35), (1, SLANT)]))                  # de façon oblique
        self.cue("but")                                               # où la mettre ? elle cherche sa place
        self.play(self.search(*PLACES[:2], run_time=3.1))
        self.cue("trajet")                                            # un chronomètre par maison
        self.clocks = [Sprite([clock(k) for k in range(8)], every=0.09, shown=0, **dict(zip("xy", self.near(k, 34, -4)))) for k in range(len(HOUSES))]
        for one in self.clocks:
            one.set_z_index(15)
        self.add(*self.clocks)
        self.play(LaggedStart(*(self.clocks[k].appear(0.3) for k in ORDER), lag_ratio=0.35))
        self.cue("end")

    # ------------------------------------------------ 4. Première question

    def first_question(self):
        village = self.village
        self.play(*(one.vanish(0.2) for one in self.clocks))
        self.remove(*self.clocks)
        self.speak("question_1", pause=0.6)
        self.play(self.shot(CLOSE[0], height=CLOSE[2], y=CLOSE[1], run_time=1.0))
        # Quelqu'un sort de chez lui et suit les rues jusqu'à la route
        door, street = self.near(1, 12, -27), self.near(1, 45, -3)
        turn = village.point(3, 3)[:2] + np.array([0, -3]) * FINE
        there = village.crossing(3)[:2] + np.array([0, -9]) * FINE
        self.walker = walker = Villager(PEOPLE[1], x=door[0], y=door[1])
        self.trail = trail = Dots([self.near(1, 45), village.point(3, 3)[:2], there], "orange", dash=(2, 2), drawn=0)      # au milieu des rues
        self.add(trail, walker)
        self.cue("rues")
        self.play(village.act(0.1, g1=0), walker.appear(0.3), walker.look(RIGHT))
        self.play(walker.walk([street], 0.35))
        self.play(walker.walk([turn, there], 3.6), trail.act(3.6, drawn=[(0.06, 0), (1, 0.95, linear)]))
        self.play(walker.look(LEFT))
        self.wait(0.5)
        self.play(walker.look(RIGHT))
        self.wait(0.5)
        self.play(walker.look())
        self.cue("trajet")                                            # combien de temps ?
        self.wonder = wonder = Bubble(r"t =\;?", thought=True, side=UP).follow(walker, "body", (0, 42 * FINE), lag=0)
        wonder.set_z_index(18)
        self.add(wonder)
        self.play(wonder.open(0.4), walker.bounce(0.4, 0.2), trail.act(0.15, drawn=0.5))      # rien ne passe derrière les petits ronds
        for side in (LEFT, RIGHT, ORIGIN):                            # il cherche
            self.wait(0.45)
            self.play(walker.look(side))
        self.cue("end")

    # ------------------------------------------------- 5. Deuxième question

    def second_question(self):
        village = self.village
        self.speak("question_2", pause=0.6)
        self.play(self.wonder.close(), self.trail.act(0.2, shown=0), self.walker.vanish(0.25))
        self.play(self.shot(VIEW[0], height=VIEW[2], y=VIEW[1], run_time=0.9), village.act(0.1, g1=1))
        self.remove(self.trail, self.walker)
        self.cue("position")                                          # la route essaie d'autres places
        self.play(self.search(*PLACES[2:], run_time=3.2))
        self.cue("somme")                                             # un temps par maison, et leur somme
        self.times = [Sign(f"t_{k + 1}", **dict(zip("xy", self.near(k, 0, 8)))) for k in range(len(HOUSES))]
        self.add(*self.times)
        self.play(LaggedStart(*(one.pop(0.3) for one in self.times), lag_ratio=0.45))
        self.slate = Slate(r"\min \sum_i t_i", x=CORNER[0], y=CORNER[1] - Slate.TAIL)
        self.add(self.slate)
        self.play(self.slate.open(0.4))
        self.cue("tous")
        self.play(LaggedStart(*(one.bounce(0.4, 0.2) for one in self.times), lag_ratio=0.3))
        self.cue("temps")
        self.play(self.slate.turn_into(r"\tilde{O}(n^2)"))
        self.cue("end")

    # ------------------------------------------------ 6. Troisième question

    def third_question(self):
        prof = self.prof
        others = []
        for side, color, seed, houses, people, (angle, offset) in (
                (-1, "pink", 7, [(1, 3), (2, 3), (3, 1)], ["blue", "yellow", "red"], (62, -0.45)),
                (1, "teal", 12, [(1, 3), (2, 1), (3, 1)], ["orange", "pink", "blue"], (-44, 1.05))):
            who = Mayor(color=color, x=side * 330 * FINE)
            make = lambda **o: Village(cols=5, rows=5, houses=houses, people=people, seed=seed, angle=angle, offset=offset, grid=0, **o)
            others.append((who, *self.bubble(side * NEIGHBOR, SIDE, make)))
        left, right = others
        mayors = [who for who, _, _ in others]
        prof.put("right_arm", 0).put("look_y", 0)
        self.speak("question_3", by=prof, since="voisins", pause=0.6)
        self.play(self.slate.close(), *(one.vanish(0.2) for one in self.times))
        self.remove(*self.times)
        self._wait_until(self.cues["voisins"] - 0.6)
        self.play(self.dive(1.0, out=True, wide=WIDE))
        self.add(*mayors)
        # Deux autres maires arrivent, chacun avec son village en tête
        self.play(left[0].walk_to(-NEIGHBOR * FINE, run_time=1.5), right[0].walk_to(NEIGHBOR * FINE, run_time=1.5), prof.look(LEFT))
        self.play(*(self.open(dream, plan, 0.4) for _, dream, plan in others), *(who.look(UP) for who in mayors), prof.look(RIGHT))
        self.play(*(plan.act(0.9, grid=[(0.001, 0.13), (1, 1, linear)]) for _, _, plan in others))
        self.cue("veulent")
        self.play(*(plan.act(0.4, **{f"h{k}": [(1, 1, overshoot)] for k in range(3)}, **{f"g{k}": 1 for k in range(3)}) for _, _, plan in others))
        self.play(LaggedStart(*(plan.act(1.5, road=[(0.001, 0.1), (0.97, 0.9, linear), (1, 1)]) for _, _, plan in others), lag_ratio=0.25), prof.gesture(1.2))
        self.play(left[2].act(1.9, angle=[(0.4, 74), (1, 62)], offset=[(0.4, -0.5), (1, -0.45)]),               # chacun cherche la meilleure place
                  right[2].act(1.9, angle=[(0.4, -54), (1, -44)], offset=[(0.4, 1.1), (1, 1.05)]))
        self.cue("paralleles")
        self.play(prof.look(), prof.shake_head(run_time=0.9))
        self.cue("toutes")
        self.play(*(plan.act(1.8, angle=SLANT, offset=beside(m)) for (_, _, plan), m in zip(others, (1, 6))),
                  prof.look(UP), prof.raise_arm("right", 150))
        self.cue("maires")                                            # ils en parlent entre eux
        self.play(prof.rest(0.4), prof.look(LEFT, turn=-10), left[0].look(RIGHT), right[0].look(LEFT))
        self.play(left[0].nod_yes(), prof.look(RIGHT, turn=10), right[0].gesture(1.0))
        self.cue("meilleure")                                         # chacun décale la sienne, sans la tourner
        plans = [left[2], self.plan, right[2]]
        self.play(LaggedStart(*(p.act(1.7, offset=[(0.4, beside(a)), (1, beside(b))]) for p, a, b in zip(plans, (5, 1, 9), (3, 0, 4))), lag_ratio=0.12),
                  *(who.look(UP) for who in (*mayors, prof)))
        self.cue("d")                                                 # d villages
        wide = 2 * (NEIGHBOR + 54)
        brace = Prop(flat_brace(wide), shown=0, y=GROUND + 236 * FINE)
        label = Sign("d", y=GROUND + 258 * FINE)
        self.add(brace, label)
        self.play(brace.appear(0.35), label.pop(0.35), prof.look())
        self._wait_until(self.cues["d"] + 1.25)                       # de n habitants chacun
        counts = [Sign("n", x=p.value("x") + (p.window[0] + 4) * FINE, y=GROUND + 128 * FINE) for p in plans]
        self.add(*counts)
        self.play(LaggedStart(*(one.pop(0.35) for one in counts), lag_ratio=0.3))
        self.cue("grand_o")
        self.play(brace.vanish(0.2), *(one.vanish(0.2) for one in (label, *counts)), prof.gesture(1.2))
        self.formula = Sign(r"O(d\,n^2 \log(d\,n))", y=GROUND + 255 * FINE)
        self.add(self.formula)
        self.play(self.formula.pop(0.4))
        self.mayors = mayors

    # --------------------------------------------------- 7. À vous de jouer

    def your_turn(self):
        self.farewell(self.prof, *(who.look() for who in self.mayors))


class VideoEN(Video):
    """La même image, avec la voix anglaise ; les bouches suivent la voix française, à laquelle l'anglaise est accordée."""
    voice = Voice(HERE / "voix" / "en", lips=HERE / "voix" / "fr")


if __name__ == "__main__":
    make_video(Video, VideoEN, Image)
