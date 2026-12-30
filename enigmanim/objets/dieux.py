"""
Les trois dieux de l'énigme 7, comme sur l'illustration : gris, l'un au laurier, l'un à la couronne, l'un au bâton, chacun
sur son nuage.

    a = God("A", "laurels")     b = God("B", "crown")     c = God("C", "staff")
    self.play(a.act(0.3, halo=1))          il dit la vérité ; nose=1 : il ment, son nez s'allonge ; gear=0 : plus rien ne le distingue
    Coin()                                 la pièce du dieu Aléatoire : `coin.act(1.2, flip=6)`, puis une coche ou une croix
    Muddle()                               le gros nuage où ils se mélangent
    loop()                                 une question qui parle d'elle-même
"""
from __future__ import annotations

import numpy as np

from ..atelier import Art, Sprite, crisp, moved, stamp
from ..character import Character
from ..pixelfont import glyph_quads
from ..puppet import Puppet
from ..sprites import Sheet, Tiles
from ..theme import FINE, INK

__all__ = ["God", "Coin", "Muddle", "loop", "puff"]

MARBLE = ("#E4E4E8", "#C4C4CA", "#A3A3AB", "#7A7A84", "#585862")       # le gris de l'illustration, en cinq teintes
GRIP = (-51, 33)                    # là où le dieu au bâton le tient, en cases : le bout de son bras gauche

# Le laurier : les feuilles de l'aile gauche, de haut en bas, en pixels depuis le milieu de la tête. Pour chacune : le pied de
# son bord du dessus, le point qui le gonfle, sa pointe, le point qui gonfle son bord du dessous, et le pied de ce bord
LEAVES = (
    ((-2.1, 7.5), (-2.1, 12.0), (-4.2, 15.0), (-7.2, 12.6), (-7.0, 6.0)),
    ((-4.5, 6.5), (-5.3, 10.8), (-9.0, 13.0), (-10.8, 10.0), (-8.5, 4.0)),
    ((-6.5, 5.0), (-7.9, 8.2), (-12.0, 9.6), (-12.8, 6.4), (-9.5, 1.5)),
    ((-7.9, 3.0), (-9.3, 4.8), (-13.0, 5.2), (-12.8, 1.8), (-9.5, -1.0)),
    ((-8.5, 0.0), (-9.7, 1.0), (-12.2, 0.8), (-11.4, -1.6), (-7.0, -3.4)),
)
CROWN = """
ly....ly....lg
yg....yg....go
.y....yg....g.
.yy...yg...gg.
.yyy.yygg.ggo.
.yyyyyygggggo.
.yyyyyygggggo.
.yyyyyygggggo.
.ggggggoooooo.
.oooooooobbbb.
"""


def laurels() -> Tiles:
    """La couronne de laurier : deux ailes de cinq feuilles, qui dépassent de derrière la tête. L'origine : le milieu de la tête."""
    a = Art(28, 22)
    x, y = a.w / 2, 17
    for foot, over, tip, under, end in LEAVES:                        # chacune passe devant celle du dessus
        leaf = np.concatenate([_curve(foot, over, tip), _curve(tip, under, end)])
        for side in (1, -1):
            mask = a.in_poly(np.column_stack([x + side * leaf[:, 0], y - leaf[:, 1]]))
            a.fill(mask, "#33B445", rim=0, edge=True)
            a.tint(mask & ~moved(mask, -1, -1), "#0F7F36").tint(mask & ~moved(mask, 1, 1), "#8FE860")
    page = a.image()                                                  # on écarte les ailes de deux cases : leurs pixels tombent
    wings = np.split(page, 2, axis=1)                                 # alors juste au bord de la tête, qui n'en coupe aucun
    return stamp(np.concatenate([wings[0], np.zeros_like(page[:, :4]), wings[1]], axis=1), (0.5, 1 - y / a.h))


def _curve(a, b, c, steps: int = 14) -> np.ndarray:
    """Un arc de a à c, tiré vers b."""
    t, (a, b, c) = np.linspace(0, 1, steps)[:, None], (np.array(v, dtype=float) for v in (a, b, c))
    return (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t ** 2 * c


def crown() -> Tiles:
    """La couronne d'or : trois pointes, chacune avec sa boule. L'origine : le milieu de son bord du bas."""
    rows = CROWN.strip("\n").splitlines()
    return Art(len(rows[0]), len(rows)).rows(0, 0, CROWN, dict(l="#FFF6A0", y="#FFE24A", g="#FFC81E", o="#F09A08", b="#C46C04")).stamp()


def staff() -> Tiles:
    """Le bâton : un long manche noir, une boule, et derrière elle un anneau rouge. L'origine : là où le dieu le tient."""
    a = Art(33, 56)
    x, y, hold = 11, 11, 40                                           # le milieu de la boule ; le rang où il le tient
    ring = a.in_oval(x, y, 9.9) & ~a.in_oval(x, y, 7.9)
    a.fill(ring, "#FF5A44", rim=0).tint(ring & (a._y < y - 3), "#FF8A70").tint(ring & (a._y > y + 3), "#D8301E")
    middle = x + (np.floor(a._y) - y) // 4                            # le manche penche d'un pixel tous les quatre rangs
    pole = (np.abs(a._x - middle) < 1) & (a._y > y)
    a.fill(pole, "#3A4152", rim=0, edge=True).tint(pole & (a._x < middle), "#737E98")
    a.oval(x, y, 3.9, 3.9, "iron", edge=True).dots([(9, 9), (10, 9), (9, 10)], "#B4BDD0")
    return a.stamp(((x + (hold - y) // 4) / a.w, 1 - (hold + 0.5) / a.h))


HALO = """
....lllllllll....
..yyyyyyyyyyyyy..
.yyy.........ggg.
.yyy.........ggg.
.ggg.........ooo.
..ggggggggggggg..
....ooooooooo....
"""


def halo() -> Tiles:
    """L'auréole : un anneau d'or, vu un peu d'en haut. L'origine : son milieu."""
    return Art(17, 7).rows(0, 0, HALO, dict(l="#FFF6A0", y="#FFE24A", g="#FFC81E", o="#F09A08")).stamp((0.5, 0.5))


class God(Character):
    """
    Un dieu sur son nuage : il flotte un peu, et le nuage cache le bas de son corps. Ils sont tous gris ; ce qui les distingue,
    une lettre et un attribut (« laurels », « crown » ou « staff »), apparaît avec `gear` et `badge`.
    """
    channels = dict(
        gear=1.0,          # son attribut : 0, rien ; 1, en place
        hop=0.0,           # ... et de combien il saute au-dessus de sa place
        halo=0.0,          # l'auréole de celui qui dit la vérité
        nose=0.0,          # le nez de celui qui ment : 0, rien ; 1, tout long
        drift=0.0,         # il flotte : de combien de cases il est plus haut
        **Character.channels,
    )
    CLOUD = 25             # le milieu de son nuage, sous ses pieds
    NOSE = 45              # la longueur du nez, depuis le milieu du visage

    def __init__(self, letter: str = "", attribute: str = "", **pose):
        self.attribute = attribute
        super().__init__(letter, MARBLE, **{**(dict(left_arm=60) if attribute == "staff" else {}), **pose})

    def dress(self):
        drawing, on, (x, y), self.hat = {                             # où se pose l'attribut, et ce qu'il ajoute pour ses bulles
            "laurels": (laurels, "head", (0, 75), 18),                # (sa bulle descend un peu entre les deux ailes)
            "crown": (crown, "head", (0, 90), 24),
            "staff": (staff, "body", GRIP, 0),
        }[self.attribute]
        self.joint("gear", at=(x * FINE, y * FINE), parent=on)
        self.attach(drawing().moved(x, y), to="gear", below=self.parts["left"])       # derrière la tête, le corps et les bras
        self.joint("halo", at=(0, 119 * FINE), parent="head")
        self.attach(halo().moved(0, 119), to="halo")
        self.nose = self.attach(Tiles(room=12), to="head")
        self.attach(cloud().moved(0, -self.CLOUD))

    def articulate(self, pose):
        super().articulate(pose)
        self.bend("root", 0, (0, FINE * round(pose.drift)))
        s = crisp(pose.gear)
        self.bend("gear", 0, (0, FINE * round(pose.hop)), (s, s))
        s = crisp(pose.halo)
        self.bend("halo", 0, (0, FINE * round(-1.2 * np.cos(2 * np.pi * self.clock / 2.6)) if self.alive else 0), (s, s))
        self.nose.lay(_nose(int(np.clip(round(0.4 * pose.turn), -5, 5)), round(pose.nose * self.NOSE), self.skin))

    def idle(self, t):
        """Il flotte deux fois moins vite qu'il ne respire : les deux mouvements ne changent jamais de case en même temps."""
        return dict(super().idle(t), drift=2.2 * np.sin(2 * np.pi * t / 5.2))


def _nose(x: int, long: int, skin) -> list[tuple]:
    """Le nez, de `long` cases vers la gauche, entre les yeux et le menton ; `x` : le milieu du visage."""
    if long < 6:
        return []
    x, low = x + 5, 63
    return [(x - long - 3, low, x, low + 6, INK), (x - long, low - 3, x, low + 9, INK), (x - long, low, x + 1, low + 6, skin[2]),
            (x - long, low + 4, x - 3, low + 6, skin[0]), (x - long, low, x - 9, low + 2, skin[3])]


def cloud() -> Tiles:
    """Le nuage d'un dieu : l'ovale tout bosselé de l'illustration, à l'ombre par-dessous. L'origine : son milieu."""
    a = Art(44, 24)
    x, y = a.w / 2, a.h / 2
    body = a.in_oval(x, y, 16, 8)
    for dx, dy, r in ((3.5, 7.9, 4.0), (9.5, 7.2, 3.6), (14.5, 5.5, 3.5), (18.4, 2.5, 3.5)):      # ses bosses, du milieu vers le bout
        for side, up in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            body |= a.in_oval(x + side * dx, y + up * dy, r)
    a.fill(body, "#FFFFFF", rim=0)
    for rise, shade in ((5, "#E0F5FE"), (3, "#BEE8FB")):              # le dessous de chaque bosse, à l'ombre
        a.tint(body & ~moved(body, 0, -rise) & (a._y > y), shade)
    return a.stamp((0.5, 0.5)).moved(1, 0)                            # une case à droite, comme le corps : ses côtés tombent dans un creux


class Muddle(Sprite):
    """Le gros nuage où les dieux se mélangent : il bouillonne. x, y : son milieu ; `shown` le fait grandir."""

    def __init__(self, **pose):
        super().__init__([_billow(0.0), _billow(0.5)], anchor=(0.5, 0.5), every=0.13, **{"shown": 0, **pose})
        self.set_z_index(6)


def _billow(turn: float, width: int = 76, tall: int = 62, bumps: int = 15) -> Art:
    """Ce gros nuage ; `turn` : de combien ses bosses ont tourné, en parts de bosse."""
    a = Art(width, tall)
    x, y, r = a.w / 2, a.h / 2, 7.6
    t = np.linspace(0, 2 * np.pi, 1441)
    path = np.column_stack([x + (x - r) * np.sin(t), y - (y - r) * np.cos(t)])
    length = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(path, axis=0).T))])
    body = a.in_oval(x, y, x - r + 2, y - r + 2)
    for k in range(bumps):
        body |= a.in_oval(*[np.interp((k + turn) / bumps * length[-1], length, path[:, i]) for i in (0, 1)], r)
    a.fill(body, "#FFFFFF", rim=0)
    for rise, shade in ((9, "#E0F5FE"), (5, "#BEE8FB")):
        a.tint(body & ~moved(body, 0, -rise) & (a._y > y), shade)
    for k in range(9):                                                # des volutes, dedans : elles tournent aussi
        angle = 2 * np.pi * (k + turn) / 9
        for far, size in ((0.62, 7.0), (0.24, 6.0)) if k % 3 == 0 else ((0.62, 7.0),):
            ball = a.in_oval(x + far * (x - r) * np.sin(angle), y - far * (y - r) * np.cos(angle), size)
            a.tint(ball & ~moved(ball, -1, -2), "#CDEDFC")
    return a


def puff() -> Art:
    """Une bouffée de fumée."""
    a = Art(10, 8)
    body = a.in_oval(5, 4, 3, 3.9) | a.in_oval(2.5, 4.5, 2.6) | a.in_oval(7.5, 4.5, 2.6)
    return a.fill(body, "#F4F8FC", rim=0).tint(body & ~moved(body, 0, -2) & (a._y > 4), "#C4D2E2")


def loop(paint=INK) -> Tiles:
    """
    Une flèche qui revient sur elle-même, autour d'un point d'interrogation : une question qui parle d'elle-même. Noire, pour
    une bulle ; d'une autre couleur, elle est cernée de noir.
    """
    a = Art(17, 20)
    x, y = 8.5, 11.5
    ring = a.in_oval(x, y, 8.5) & ~a.in_oval(x, y, 6.5) & ~((a._x > x) & (a._y < y))
    a.fill(ring, paint, rim=0).poly([(x - 0.5, 1), (x - 0.5, 7), (x + 4.5, 4)], paint, rim=0)
    mark = [(x0, -y1, x1, -y0) for x0, y0, x1, y1, _ in glyph_quads("?", 20, -46)]
    if paint != INK:
        a.signs += [(x0 - 3, y0 - 3, x1 + 3, y1 + 3, INK) for x0, y0, x1, y1 in mark]
    a.signs += [(*box, paint) for box in mark]
    return a.stamp((0.5, 0.5), contour=paint != INK)


class Coin(Puppet):
    """
    La pièce du dieu Aléatoire : une coche d'un côté, une croix de l'autre. `flip` : combien de demi-tours elle a faits ; elle
    montre la coche aux nombres pairs. `hop` : de combien elle est au-dessus de sa place. x, y : son milieu.
    """
    channels = dict(shown=1.0, flip=0.0, hop=0.0)
    TALL = (13, 11, 7, 3)                                             # sa hauteur, de face à la tranche

    def build(self):
        images = {f"{face}{tall}": _coin(face, tall) for face in "vx" for tall in self.TALL}
        self.sheet = Sheet(images, width=256)
        self.body = self.attach(Tiles(atlas=self.sheet), to=self.joint("coin"))
        self.set_z_index(12)
        self._seen = None

    def recall(self, note):
        super().recall(note)
        self._seen = None

    def articulate(self, pose):
        s = crisp(pose.shown)
        self.bend("coin", 0, (0, pose.hop), (s, s))
        half = np.cos(np.pi * pose.flip)
        name = ("v" if half >= 0 else "x") + str(min(self.TALL, key=lambda tall: abs(tall - 13 * abs(half))))
        if name != self._seen:
            self._seen = name
            w, h = self.sheet[name].size
            self.body.lay([(-(w // 2), -(h // 2), w - w // 2, h - h // 2, self.sheet[name])])


def _coin(face: str, tall: int) -> np.ndarray:
    """La pièce vue de face (13 pixels de haut), ou de plus en plus par la tranche."""
    a = Art(13, 13)
    y = 6.5
    a.oval(6.5, y, 6.5, tall / 2, "gold")
    if tall > 3:
        k = tall / 13
        a.fill(a.in_oval(6.5, y, 5.2, 5.2 * k), "#FFD23A", rim=0)
        lines = [[(3.6, 6.8), (5.6, 8.8), (9.6, 4.4)]] if face == "v" else [[(4.2, 4.2), (8.8, 8.8)], [(8.8, 4.2), (4.2, 8.8)]]
        for line in lines:
            a.line([(px, y + (py - 6.5) * k) for px, py in line], "#0B7A2C" if face == "v" else "#C8141E", width=1.9)
    return a.image()
