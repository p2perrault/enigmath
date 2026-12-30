"""
Les entretiens (énigme 2). Le relevé de notes d'un étudiant, c'est le carré qu'il tient à la main : une feuille à deux
faces, sa note d'un côté, de l'autre la fourchette où elle est tirée.

    releve(note=0.5)                  la feuille, en rectangles : une note...
    releve(low=0.3, high=0.7)         ... ou une fourchette, sur un axe de 0 à 1
    etoile()                          l'étoile du meilleur
    Cursor("i")                       le curseur d'un jeu vidéo, qui désigne un étudiant
    Focus()                           un viseur, autour d'une feuille
    Spread(poids)                     la répartition des notes de l'université, et une fourchette [a_i, b_i] dessus
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np

from ..atelier import Art, crisp, sign
from ..pixelfont import pixel_write, text_quads
from ..puppet import Act, Puppet
from ..sprites import Tiles
from ..theme import FINE, INK, tones

__all__ = ["releve", "etoile", "Cursor", "Focus", "Spread", "SHEET"]

PAPER, SHADE, LIT, LIT_SHADE = "#FFFFFF", "#D4DEEA", "#FFE97A", "#F2C638"
SHEET = (50, 34)                        # la feuille, contour compris, en cases


def _sheet(w: int, h: int, paper: str = PAPER, shade: str = SHADE) -> list[tuple]:
    """Une feuille cernée de noir, à l'ombre en bas et à droite, centrée sur l'origine."""
    x, y = w // 2, h // 2
    quads = [(-x, -y + 3, x, y - 3, INK), (-x + 3, -y, x - 3, y, INK)]
    if w > 12:
        quads += [(-x + 3, -y + 3, x - 3, y - 3, paper), (-x + 3, -y + 3, x - 3, -y + 6, shade), (x - 6, -y + 3, x - 3, y - 3, shade)]
    return quads


@lru_cache(maxsize=None)
def _grade(tenths: int) -> tuple:
    signs, *_ = text_quads(f"{tenths / 10:.1f}")
    return tuple((x0 - 1, y0 - 8, x1 - 1, y1 - 8, c) for one in signs for x0, y0, x1, y1, c in one)


@lru_cache(maxsize=None)
def _bound(name: str) -> tuple:
    """a_i ou b_i, en petits signes : son écriture, ligne à zéro, bord gauche à zéro ; et sa largeur."""
    signs, wide, *_ = text_quads(name, fine=True)
    quads = [q for one in signs for q in one]
    left = min(q[0] for q in quads)
    return tuple((x0 - left, y0, x1 - left, y1, c) for x0, y0, x1, y1, c in quads), wide


def _band(x0: int, y0: int, x1: int, y1: int, color="yellow") -> list[tuple]:
    """Une bande pleine, cernée de noir : la fourchette."""
    t = tones(color)
    return [(x0 - 3, y0 - 3, x1 + 3, y1 + 3, INK), (x0, y0, x1, y1, t[2]), (x0, y1 - 3, x1, y1, t[0]), (x0, y0, x1, y0 + 3, t[3])]


def releve(note: float | None = None, low: float = 0.0, high: float = 1.0, mark: float | None = None,
           turn: float = 0.0, lit: bool = False, puff: int = 0) -> list[tuple]:
    """
    Le relevé de notes, centré sur l'origine : la note (de 0 à 1), ou, sans note, la fourchette [low, high] sur un axe de
    0 à 1. `mark` : la note que l'on tire, un trait rouge qui se promène dedans ; `turn` : de 0 (à plat) à 1 (sur la
    tranche), quand on la retourne ; `lit` : surlignée ; `puff` : gonflée de quelques cases.
    """
    w, h = SHEET[0] + 2 * puff, SHEET[1] + 2 * puff
    w = max(2 * round(w * (1 - turn) / 2), 6)
    quads = _sheet(w, h, *((LIT, LIT_SHADE) if lit else ()))
    if turn > 0.08:
        return quads
    if note is not None:
        return quads + list(_grade(int(np.clip(round(10 * note), 0, 10))))
    left, wide = -17, 32                                  # l'axe : trente-deux cases, de 0 à 1
    quads += [(left - 2, 0, left + wide + 2, 3, INK), (left - 2, -4, left + 1, 7, INK), (left + wide - 1, -4, left + wide + 2, 7, INK)]
    a, b = left + int(round(low * wide)), left + int(round(high * wide))
    quads += _band(a, -3, max(b, a + 3), 6)
    if mark is not None:
        x = int(np.clip(left + round(mark * wide), a + 1, max(b - 2, a + 1)))
        quads.append((x - 1, -6, x + 2, 9, "#E01818"))
    return quads


def etoile() -> Art:
    """L'étoile du meilleur."""
    a = Art(9, 9)
    a.rows(0, 0, "....X....\n....X....\n...XXX...\nXXXXXXXXX\n.XXXXXXX.\n..XXXXX..\n..XXXXX..\n.XXX.XXX.\n.XX...XX.", {"X": "#FFD82A"})
    return a.tint(a.in_rect(0, 0, 4, 9) & a.on, "#FFF49A").tint(a.in_rect(6, 4, 9, 9) & a.on, "#F0A81A")


class Cursor(Puppet):
    """Le curseur d'un jeu vidéo : une flèche jaune, avec un nom au-dessus, qui sautille au-dessus de ce qu'elle désigne."""
    channels = dict(shown=0.0, bob=0.0)

    def __init__(self, name: str = "", **pose):
        self.name = name
        super().__init__(**pose)

    def build(self):
        a = Art(9, 8)
        a.poly([(3, 0), (6, 0), (6, 3.5), (9, 3.5), (4.5, 8), (0, 3.5), (3, 3.5)], "yellow")
        self.attach(a.stamp(), to=self.joint("tip"))
        if self.name:
            self.attach(sign(self.name, "yellow").moved(0, 38), to=self.joint("name"))
        self.set_z_index(30)

    def idle(self, t):
        return dict(bob=3 * FINE * (np.sin(6.4 * t) > 0))

    def articulate(self, pose):
        s = crisp(pose.shown)
        for part in ("tip", "name"):
            if part in self.joints:
                self.bend(part, 0, (0, pose.bob), (s, s))

    def hop(self, points, run_time: float = 1.2) -> Act:
        """Saute d'un point à l'autre, le dernier compris (où il s'arrête)."""
        points = np.asarray(points, dtype=float)
        times = np.linspace(0, 1, len(points) + 1)[1:]
        return self.act(run_time, x=[(t, p[0]) for t, p in zip(times, points)], y=[(t, p[1]) for t, p in zip(times, points)])


class Focus(Puppet):
    """Un viseur : quatre coins jaunes autour d'une feuille, qui se resserrent."""
    channels = dict(shown=0.0, loose=0.0)

    def build(self):
        self.corners = self.attach(Tiles(room=16))
        self.set_z_index(30)

    def idle(self, t):
        return dict(loose=2.0 * (np.sin(7 * t) > 0))

    def articulate(self, pose):
        w, h = (v // 2 + 6 + round(pose.loose) + round(26 * (1 - min(pose.shown, 1))) for v in SHEET)
        quads = []
        if pose.shown > 0.05:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for thick, paint in ((3, INK), (0, "#FFD82A")):
                        for x0, y0, x1, y1 in ((w - 12, h, w + 3, h + 3), (w, h - 9, w + 3, h + 3)):
                            a, b = sorted((sx * (x0 - thick), sx * (x1 + thick)))
                            c, d = sorted((sy * (y0 - thick), sy * (y1 + thick)))
                            quads.append((a, c, b, d, paint))
            quads.sort(key=lambda q: q[4] != INK)                         # les contours d'abord
        self.corners.lay(quads)


class Spread(Puppet):
    """
    La répartition des notes dans l'université : une barre par tranche, de 0 à 1. Dessus, une fourchette [a_i, b_i] :
    ceux d'entre qui l'étudiant du passage i est tiré restent en couleur.

        chart.act(0.8, grown=1)                          les barres poussent
        chart.act(0.4, window=1, lo=0.3, hi=0.7)         la fourchette
        chart.name_bounds(bubble)                        a_i et b_i, sous ses bouts (la bulle leur fait de la place)
    """
    channels = dict(grown=0.0, window=0.0, lo=0.5, hi=0.5, tags=0.0)
    STEP, TALL, NAMES = 11, 36, 15               # la largeur d'une barre, la hauteur de la plus grande, la place de a_i et b_i

    def __init__(self, weights, **pose):
        self.weights = np.asarray(weights, dtype=float) / max(weights)
        super().__init__(**pose)

    def build(self):
        n = len(self.weights)
        self.long = n * self.STEP
        self.bars = self.attach(Tiles(room=8 * n + 12))
        for digit, x in (("0", -self.long // 2 - 9), ("1", self.long // 2 + 11)):
            self.attach(pixel_write(digit, fine=True).moved(x, -4))
        for name in ("a_i", "b_i"):
            self.attach(Tiles(_bound(name)[0]), to=self.joint(name))
        self.wide, self.top, self.lines = self.long + 34, self.TALL + 6, 2

    @property
    def low(self) -> int:
        return -5 - int(round(self.NAMES * np.clip(self.value("tags"), 0, 1)))

    def spot(self, value: float) -> int:
        """L'abscisse d'une note, en cases."""
        return int(round(-self.long / 2 + value * self.long))

    def articulate(self, pose):
        left, quads = -(self.long // 2), []
        opened = pose.window > 0.5
        a, b = self.spot(pose.lo), self.spot(pose.hi)
        for k, weight in enumerate(self.weights):
            x0, x1 = left + k * self.STEP, left + (k + 1) * self.STEP
            h = 3 * int(round(np.clip(pose.grown * (1 + 0.12 * k) - 0.12 * k, 0, 1) * max(weight * self.TALL, 3) / 3))
            if not h:
                continue
            pale = ("#B9C6D6", "#DCE4EE", "#EDF2F8")
            t = tones("teal")
            quads += [(x0, 0, x1 + 3, h + 3, pale[0] if opened else INK), (x0 + 3, 0, x1, h, pale[1] if opened else t[2]),
                      (x0 + 3, h - 3, x1, h, pale[2] if opened else t[0])]
            low, high = max(a, x0), min(b, x1 + 3)
            if opened and high > low:                     # la part de la barre qui est dans la fourchette
                y = tones("yellow")
                quads.append((low, 0, high, h + 3, INK))
                low, high = max(a, x0 + 3), min(b, x1)
                if high > low:
                    quads += [(low, 0, high, h, y[2]), (low, h - 3, high, h, y[0])]
        quads.append((left - 3, -3, left + self.long + 6, 0, INK))
        if opened:                                        # les crochets
            for x, way in ((a, 1), (b, -1)):
                x0, x1 = sorted((x, x + 8 * way))
                bar = sorted((x, x + 3 * way))
                quads += [(bar[0], -6, bar[1], self.TALL + 6, INK), (x0, -6, x1, -3, INK), (x0, self.TALL + 3, x1, self.TALL + 6, INK)]
        self.bars.lay(quads)
        shown = pose.tags > 0.9
        for name, x in (("a_i", min(a - 9, (a + b) // 2 - _bound("a_i")[1] - 1)), ("b_i", max(b - 4, (a + b) // 2 + 2))):
            self.bend(name, 0, (x * FINE, -17 * FINE), (shown, shown))

    def name_bounds(self, bubble, run_time: float = 0.4) -> list[Act]:
        """a_i et b_i sous les bouts de la fourchette ; la bulle grandit juste assez."""
        return [self.act(run_time, tags=1), bubble.act(run_time, tall=bubble.value("tall") + self.NAMES * FINE)]
