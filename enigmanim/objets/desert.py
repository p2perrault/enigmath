"""
Le désert de l'énigme 9, d'après l'illustration remise à plat : la route est horizontale, le camion y roule de profil.

    Highway()                les dunes, le sable et la route, qui défilent quand on roule (`gone`, en cases)
    Tanker()                 le camion-citerne ; x, y : le sol, sous son milieu. Sa citerne montre ce qu'elle contient. Son conducteur
                             a les pieds à la case SEAT de là, sur la couche DRIVER : entre le fond de la cabine et la carrosserie
    Trips(...)               ses allers-retours, fléchés sur la route
    barrel(), Barrel()       un bidon d'essence ; mystery() : un bidon dont on ne sait rien
    town(...), TownSign("A") les maisons d'une ville, et son panneau
    Milestone(300)           une borne au bord de la route : 300 km
    Span(-186, 186)          une cote, d'une ville à l'autre
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np

from ..atelier import Art, Sprite
from ..engine import put_on_layer
from ..pixelfont import letter, text_quads, write
from ..puppet import Act, Puppet, overshoot
from ..sprites import Sheet, Tiles
from ..theme import CREAM, FINE, INK, STREET

__all__ = ["DRIVER", "SEAT", "Highway", "Tanker", "Trips", "Barrel", "Milestone", "Span", "TownSign", "barrel", "home", "mystery", "town"]

SAND = ("#FFE3A2", "#F9CE80", "#F0BC68", "#DFA252")                   # le sable : la crête, le clair, les rides, l'ombre
FAR_SAND = ("#F8BE86", "#EFA06A")                                     # ... et les dunes du fond, plus rouges
BLUE = ("#9BE2FF", "#4CBAF0", "#2896D8", "#1674B4", "#0E5A90")
TANK = ("#FFFFFF", "#DCE6F0", "#AEBDD0", "#7E90AA", "#5F708C")
FUEL = ("#FFE98A", "#FFC21E", "#F2A00C")                              # l'essence : sa surface, sa couleur, le fond


# ------------------------------------------------------------------ le sol, qui défile

PERIOD = 960                                      # le sol se répète toutes les PERIOD cases
FAR, ROAD, DASH = 54, (27, -60), -27              # le haut du sable clair ; les bords de la route, ses tirets : en cases au-dessus des roues


def _ground() -> tuple[np.ndarray, np.ndarray]:
    """Les dunes du fond, puis le sable et la route : deux images d'une période, dont les bouts se rejoignent. Rang 0 : 339 cases plus haut."""
    a, b = Art(334, 163), Art(334, 163)
    x, y = np.floor(a._x) - a.w // 2, 113 - np.floor(a._y)            # y : le rang au-dessus des roues, 1 pour le premier
    n = PERIOD // 3

    def ridge(*waves):
        wave = lambda x: sum(h * np.sin((x - s) / w) for h, w, s in waves)
        own = np.clip(1 - (np.abs(x) - n / 4) / (n / 2), 0.5, 1)      # loin du milieu, chaque côté se fond dans l'autre
        return own * wave(x) + (1 - own) * wave(x - n * np.sign(x))
    back = np.round(FAR / 3 + 9 + ridge((4.5, 19, 6), (2.5, 8.3, 3)))
    near = np.round(FAR / 3 + ridge((2.2, 23, -20), (1.2, 9.7, 5)))
    a.fill(y <= back, FAR_SAND[1], rim=0).tint(y == back, FAR_SAND[0])
    b.fill(y <= near, SAND[1], rim=0).tint(y == near, SAND[0])
    sand = y <= near - 1
    b.speckle(sand, SAND[2], 0.05, seed=4, size=(5, 1)).speckle(sand, SAND[0], 0.03, seed=8, size=(4, 1))
    first, last = ROAD[0] / 3, ROAD[1] / 3
    lane = (y <= first) & (y > last)
    b.tint(lane, STREET[2]).speckle(lane, STREET[3], 0.04, seed=11, size=(3, 1)).speckle(lane, STREET[1], 0.03, seed=6, size=(2, 1))
    b.tint((y == first) | (y == last + 1), INK).tint(y == first - 1, STREET[3]).tint(y == last, SAND[3])
    b.tint(((y == DASH / 3) | (y == DASH / 3 - 1)) & (np.mod(x, 16) < 8), "#FFFFFF")
    crop = lambda art: art.image(contour=False)[3:-3, 3:-3][:, 3 * (a.w // 2) - PERIOD // 2:][:, :PERIOD]
    return crop(a), crop(b)


class Highway(Puppet):
    """Les dunes, le sable et la route. On roule de `gone` cases vers la droite : tout glisse vers la gauche, le fond moins vite."""
    channels = dict(
        gone=0.0,        # le chemin fait, en cases
        away=0.0,        # 0 : les deux villes sont là, tout près l'une de l'autre ; 1 : B est à sa vraie distance, loin
    )
    PACES = (0.25, 1.0)

    def build(self):
        self.layers = []
        for image, pace in zip(_ground(), self.PACES):
            sheet = Sheet({"sol": image}, width=PERIOD + 1)
            self.layers.append((self.attach(Tiles(room=2, atlas=sheet)), sheet["sol"], pace))

    def articulate(self, pose):
        for tiles, spot, pace in self.layers:
            left = -PERIOD // 2 - int(np.floor(pace * round(pose.gone))) % PERIOD
            tiles.lay([(left + k * PERIOD, 339 - spot.size[1], left + (k + 1) * PERIOD, 339, spot) for k in (0, 1)])


# ------------------------------------------------------------------ le camion

WIDE, TALL = 92, 47                               # le camion de profil, en pixels
SEAT = (69, 27)                                   # où sont les pieds du conducteur, en cases depuis le sol sous le milieu du camion
BACK, DRIVER, FRONT = 1, 2, 3                     # les couches : le fond de la cabine, le conducteur, la carrosserie
SILL = 27                                         # le rang du bas de la vitre
WHEELS = (13, 30, 76)                             # le milieu de ses roues
GAUGE = (12, 27)                                  # les rangs de la bande claire de la citerne : c'est là qu'on voit l'essence
MARKS = (((6, 2), (6, 3), (6, 9), (6, 10)), ((9, 3), (8, 4), (3, 9), (4, 8)),              # sur le moyeu qui tourne : un huitième de tour
         ((9, 6), (10, 6), (2, 6), (3, 6)), ((9, 9), (8, 8), (3, 3), (4, 4)))              # d'une image à la suivante


def _wheel() -> Art:
    a = Art(13, 13).oval(6.5, 6.5, 6.6, 6.6, "#2A2E3A", rim=0)
    a.oval(6.5, 6.5, 4.4, 4.4, "#98A4B8", rim=0).oval(6.5, 6.5, 2.6, 2.6, "#3A4050", rim=0)
    return a


def _slope(y, x0: int, y0: int):
    """Le bord du pare-brise : un pixel vers l'avant tous les deux rangs. La colonne où il passe, au rang y."""
    return x0 + np.maximum(np.floor((y - y0) / 2), 0)


def _glass(x, y):
    """La vitre de la cabine."""
    return (x >= 59) & (x <= np.minimum(_slope(y, 78, 4), 88)) & (y >= 3) & (y < SILL)


def _band(a: Art) -> np.ndarray:
    return a.in_round(3, GAUGE[0], 52, GAUGE[1], 7.5)


def _tanker() -> Art:
    """La citerne aux reflets de l'illustration, le châssis, la cabine percée de sa vitre, et les roues."""
    a = Art(WIDE, TALL)
    x, y = np.floor(a._x), np.floor(a._y)
    a.rect(51, 22, 58, 34, "#22252E", rim=0)
    a.rect(2, 33, 60, 39, ("#5C6476", "#4C5364", "#3A404E", "#2E323E", "#22252E"))
    a.round(0, 6, 55, 34, 11, TANK[3], rim=0, edge=True)
    a.round(1, 9, 54, 31, 9.5, TANK[2], rim=0).fill(_band(a), TANK[1], rim=0)
    a.tint(a.in_rect(9, 12, 46, 13), TANK[0])
    front = np.minimum(_slope(y, 82, 1), 91)
    cab = (x >= 57) & (x <= front) & (y >= 1) & (y < 39)
    a.fill(cab, "red", rim=0, edge=True)
    a.tint(cab & (y == 1), "#FE6A40").tint(cab & (x == 57), "#FD462C").tint(cab & (y == 38), "#B40107").tint(cab & (x == 91), "#DD050B")
    a.fill(_glass(x, y), None)
    a.tint(cab & (y == SILL + 1) & (x > 58) & (x < 89), "#FE6A40")                             # le bas de la vitre, éclairé
    a.tint(cab & (x == 84) & (y > SILL + 1) & (y < 38), "#B40107")                             # la portière, sa poignée
    a.rect(61, 31, 65, 32, INK, rim=0)
    a.rect(88, 29, 92, 33, ("#FFFFFF", "#FFF49A", "#FFE24A", "#F5AC0C", "#F5AC0C"), edge=True)  # le phare
    a.tint(cab & a.in_oval(76.5, 40.5, 8.3, 8.3), INK)                                        # le passage de roue
    for middle in WHEELS:
        a.paste(_wheel(), middle - 6, 34, edge=True)
    return a


def _cabin() -> Art:
    """Ce qu'on voit par la vitre, derrière le conducteur : le jour, et le tableau de bord."""
    a = Art(WIDE, TALL)
    x, y = np.floor(a._x), np.floor(a._y)
    return a.fill(_glass(x, y), "#8FD2F2", rim=0).tint(y >= SILL - 2, INK)


def _facing() -> tuple[Art, Art]:
    """Le camion vu de face, au milieu d'un demi-tour : la carrosserie, percée du pare-brise, et ce qu'on voit derrière."""
    a, b = Art(34, TALL), Art(34, TALL)
    for x in (3, 25):
        a.rect(x, 36, x + 6, 47, "#2A2E3A", rim=0)
    a.poly([(4, 1), (30, 1), (30, 3), (33, 24), (33, 40), (1, 40), (1, 24), (4, 3)], "red", edge=True)
    glass = a.in_poly([(7, 4), (27, 4), (29, 26), (5, 26)])
    a.fill(glass, None)
    b.fill(glass, "#8FD2F2", rim=0).tint(b._y >= SILL - 2, INK)
    a.rect(11, 30, 23, 35, INK, rim=0)
    for y in (31, 33):
        a.tint(a.in_rect(12, y, 22, y + 1), "#98A4B8")
    for x in (3, 26):
        a.rect(x, 30, x + 5, 34, ("#FFFFFF", "#FFF49A", "#FFE24A", "#F5AC0C", "#F5AC0C"), edge=True)
    a.rect(1, 38, 33, 41, ("#7C8496", "#5C6476", "#424858", "#2E323E", "#1E212A"), edge=True)
    return a, b


def _leaving() -> Art:
    """Le même, vu de dos : le bout rond de la citerne, les feux, les roues."""
    a = Art(34, TALL)
    a.rect(4, 1, 30, 36, "red")
    for x in (3, 25):
        a.rect(x, 36, x + 6, 47, "#2A2E3A", rim=0)
    a.rect(2, 34, 32, 40, ("#5C6476", "#4C5364", "#3A404E", "#2E323E", "#22252E"), edge=True)
    a.round(2, 6, 32, 35, 13, TANK[3], rim=0, edge=True).round(4, 8, 30, 33, 11.5, TANK[2], rim=0).round(8, 12, 26, 29, 8, TANK[1], rim=0)
    for x in (4, 26):
        a.rect(x, 36, x + 4, 39, "tomato", rim=0)
    return a


@lru_cache(maxsize=None)
def _number(text: str) -> tuple[tuple, ...]:
    """Un écrit en grand, centré sur l'origine : ses rectangles."""
    signs, _, top, low, _ = text_quads(text)
    middle = top + low
    return tuple((2 * x0, 2 * y0 - middle, 2 * x1, 2 * y1 - middle, paint) for quads in signs for x0, y0, x1, y1, paint in quads)


class Tanker(Puppet):
    """Le camion-citerne, de profil. Sur sa citerne, un nombre de litres ; dans la bande claire, le niveau de l'essence."""
    channels = dict(
        face=1.0,        # 1 : il va vers la droite, -1 : vers la gauche
        view=0.0,        # 0 : de profil ; au milieu d'un demi-tour, 1 : de face, 2 : de dos
        litres=1000.0,   # le nombre écrit sur la citerne, de dix en dix ; négatif : rien
        fuel=0.0,        # le niveau de l'essence : 0, on ne voit rien ; 1, la citerne est pleine
        rolled=0.0,      # le chemin fait par ses roues, en cases
        smoke=0.0,       # 1 : son pot d'échappement fume
    )

    def build(self):
        self.joint("body")
        facing, inside = _facing()
        drawings = dict(profil=_tanker().image(), cabine=_cabin().image(contour=False), face=facing.image(), pare_brise=inside.image(contour=False),
                        dos=_leaving().image())
        self.sheet = Sheet(drawings, width=900)
        a = Art(WIDE, TALL)
        self.rows = [(int(np.flatnonzero(line)[0]), int(np.flatnonzero(line)[-1]) + 1) for line in _band(a)[GAUGE[0]:GAUGE[1]]]
        self.shade = self.attach(Tiles(room=2))                                                # son ombre sur la route
        self.fumes = self.attach(Tiles(room=60))
        self.back = put_on_layer(self.attach(Tiles(atlas=self.sheet), to="body"), BACK)
        self.body = put_on_layer(self.attach(Tiles(atlas=self.sheet), to="body"), FRONT)
        self.hubs = put_on_layer(self.attach(Tiles(room=12), to="body"), FRONT)
        self.liquid = put_on_layer(self.attach(Tiles(room=40), to="body"), FRONT)
        self.number = put_on_layer(self.attach(Tiles(room=200), to="body"), FRONT)

    def articulate(self, pose):
        side, view = 1 if pose.face >= 0 else -1, int(round(pose.view))
        self.bend("body", 0, (0, FINE * (int(np.floor(pose.rolled / 26)) % 2)))                # il tressaute d'une case

        def laid(name):
            spot = self.sheet[name]
            w, h = spot.size
            return [(-(w // 2), -3, w - w // 2, h - 3, spot if side > 0 else spot.flipped())]
        self.body.lay(laid(("profil", "face", "dos")[view]))
        self.back.lay(laid("cabine") if view == 0 else laid("pare_brise") if view == 1 else [])
        half = 3 * WIDE // 2 if view == 0 else 51
        trim = lambda left, right: (left, right) if side > 0 else (-right, -left)
        (a, b), (c, d) = trim(-half + 6, half - 3), trim(-half + 15, half - 12)
        self.shade.lay([(a, -3, b, 12, "#565C6A"), (c, -6, d, -3, "#6C7382")])
        flip = lambda x0, y0, x1, y1, paint: (x0, y0, x1, y1, paint) if side > 0 else (-x1, y0, -x0, y1, paint)

        puffs = []
        for k in range(4 if pose.smoke > 0.5 and view == 0 else 0):                            # des bouffées, qui montent en restant derrière
            age = (1.5 * self.clock + k / 4) % 1
            n = 3 + int(4.4 * age)                                                             # leur taille, en pixels
            x, y = -half - 3 * int(16 * age + n), 3 * int(3 + 8 * age)
            if age < 0.88:
                paint = ("#8E94A4", "#AEB3C0", "#CDD1D9")[int(3 * age / 0.88)]
                puffs += [flip(x + 3, y, x + 3 * n - 3, y + 3 * n, paint), flip(x, y + 3, x + 3 * n, y + 3 * n - 3, paint)]
        self.fumes.lay(puffs)

        hubs = []
        if view == 0 and pose.rolled:                                                          # les marques des moyeux tournent
            marks = MARKS[int(np.floor(pose.rolled / 15)) % 4]
            for middle in WHEELS:
                left = 3 * (middle - 6) - half if side > 0 else half - 3 * (middle + 7)
                hubs += [(left + 3 * i, 3 * (12 - j), left + 3 * i + 3, 3 * (13 - j), "#5D687C") for i, j in marks]
        self.hubs.lay(hubs)

        liquid = []
        top = 3 * (TALL - GAUGE[1]) + int(round(3 * (GAUGE[1] - GAUGE[0]) * np.clip(pose.fuel, 0, 1)))
        for k, (x0, x1) in enumerate(self.rows):
            y0 = 3 * (TALL - GAUGE[0] - k - 1)
            y1 = min(y0 + 3, top)
            if view == 0 and y1 > y0:
                paint = FUEL[2] if k == len(self.rows) - 1 else FUEL[1]
                liquid.append(flip(3 * x0 - half, y0, 3 * x1 - half, y1, paint))
                if top - 3 < y1:                                                              # la surface, trois cases plus claires
                    liquid.append(flip(3 * x0 - half, max(y0, top - 3), 3 * x1 - half, y1, FUEL[0]))
        self.liquid.lay(liquid)

        quads = []
        if view == 0 and pose.litres >= 0:
            x = -56 if side > 0 else 55
            quads = [(x + x0, 82 + y0, x + x1, 82 + y1, paint) for x0, y0, x1, y1, paint in _number(rf"{10 * round(pose.litres / 10)}\,\mathrm{{L}}")]
        self.number.lay(quads)


# ------------------------------------------------------------------ les bidons

def _dips(w: int) -> np.ndarray:
    """De combien descend la courbe d'un bidon, colonne par colonne."""
    if w == 12:
        return np.array([0, 1, 1, 2, 2, 2, 2, 2, 2, 1, 1, 0])
    u = (np.arange(w) + 0.5) / (w / 2) - 1
    return np.round((w / 6 + 0.4) * np.sqrt(1 - u ** 2) - 0.45).clip(0).astype(int)


def barrel(w: int = 12, paint: tuple[str, ...] = BLUE, lid: tuple[str, str, str] = ("#6CCBF6", "#B8ECFF", "#4DB6EC")) -> Art:
    """Un bidon d'essence, celui de l'illustration : le couvercle, et deux nervures. Toutes ses courbes sont la même."""
    dips = _dips(w)
    deep, ring = int(dips.max()), w // 3                                                      # la hauteur d'une nervure à la suivante
    a = Art(w, 2 * deep + 1 + 3 * ring)
    x, y = np.floor(a._x).astype(int), np.floor(a._y).astype(int)
    dip = dips[x]
    a.fill((y >= deep - dip) & (y <= deep + 3 * ring + dip), paint, rim=0)
    shades = np.array((1, 0, 0, 1, 2, 2, 2, 2, 3, 3, 4, 4))[np.arange(w) * 12 // w]
    for column, shade in enumerate(shades):
        a.tint(x == column, paint[shade])
    a.tint(y <= deep + dip, lid[0]).tint(y == deep - dip, lid[1]).tint(a.in_oval(w / 2, deep + 0.5, w / 2 - 1.4, deep - 0.9), lid[2])
    for row in range(deep + 1, deep + 3 * ring, ring):
        a.tint(y == row + dip, INK)
    return a


def mystery() -> Art:
    """Un bidon dont on ne sait rien : tout sombre, avec un « ? »."""
    a = barrel(12, ("#4A5684", "#3C4772", "#2C3558", "#222A48", "#1B2140"), ("#3C4772", "#5F6CA0", "#323C64"))
    a.tint(a.in_rect(1, 6, 11, 15), "#2C3558")
    return a.rows(3, 6, """
.wwww.
ww..ww
....ww
..www.
..ww..
......
..ww..
""", dict(w="#FFFFFF"))


class Barrel(Sprite):
    """Un bidon ; `size` : 0, 1 ou 2, de plus en plus gros."""

    def __init__(self, mystery_one: bool = False, **pose):
        super().__init__([mystery()] if mystery_one else [barrel(12), barrel(18), barrel(24)], **pose)

    def leave(self, truck: "Tanker", run_time: float = 0.42) -> Act:
        """Il sort de la citerne et saute à sa place."""
        start = {}
        return self._fly(run_time, lambda: start.setdefault("", self._hatch(truck)), lambda a: 1 - a)

    def board(self, truck: "Tanker", run_time: float = 0.42) -> Act:
        """Il quitte sa place et saute dans la citerne."""
        return self._fly(run_time, lambda: self._hatch(truck), lambda a: a)

    def _hatch(self, truck: "Tanker") -> np.ndarray:
        """L'endroit de la citerne, là où elle est maintenant, le plus près de lui."""
        x, side = truck.value("x"), truck.value("face")
        ends = sorted((x - side * 108 * FINE, x))
        return np.array([np.clip(self.home[0], *ends), truck.value("y") + 45 * FINE])

    def _fly(self, run_time: float, hatch, share) -> Act:
        """Entre sa place (`share` : 0) et la citerne (1), en cloche. Dans la citerne, on ne le voit pas."""
        self.home = home = np.array([self.value("x"), self.value("y")])
        done = lambda a: a > 0.999                                                            # arrivé : à sa place, ou caché

        def at(axis):
            return lambda a: float(home[axis]) if done(a) else float(home[axis] + share(a) * (hatch()[axis] - home[axis]))
        return self.act(run_time, x=at(0), y=at(1), hop=lambda a: 4 * 34 * FINE * a * (1 - a),
                        shown=lambda a: round(1 - share(a)) if done(a) else float(np.clip(2.6 * (1 - share(a)) + 0.3, 0, 1)))


# ------------------------------------------------------------------ les allers-retours

class Trips(Puppet):
    """
    Les trajets du camion, en traits fléchés sur la route : il part, fait demi-tour en `turn`, revient en `start`, et repart
    jusqu'en `back`. `lanes` : ses trois voies, en pixels sous ses roues, de la plus proche de nous à la plus lointaine.
    Canaux : a, b, c, la part de chaque trajet qui est tracée ; le dernier peut s'allonger au-delà de 1, avec sa pointe.
    """
    channels = dict(a=1.0, b=1.0, c=1.0)

    def __init__(self, start: int, turn: int, back: int, lanes=(14, 5, -4), every: int = 14, **pose):
        self.start, self.turn, self.back, self.lanes, self.every = start, turn, back, lanes, every
        super().__init__(**pose)

    def build(self):
        self.lines = self.attach(Tiles(room=140))

    def articulate(self, pose):
        quads = []
        dot = lambda x, y, w=1, h=1: quads.append((3 * x, -3 * (y + h), 3 * (x + w), -3 * y, INK))
        a, b, c = self.lanes

        def head(tip, y, way):                                                                 # la pointe : un, trois, cinq, sept pixels
            for k in range(4):
                dot(tip - way * k, y - k, 1, 2 * k + 1)

        def bend(x, way, y0, y1):                                                              # un demi-tour
            for dx, first, last in ((1, y0, y0), (1, y1, y1), (2, y0 + 1, y0 + 1), (2, y1 - 1, y1 - 1), (3, y0 + 2, y1 - 2)):
                dot(x + way * dx, first, 1, last - first + 1)

        def leg(x0, x1, y, way, share, running=False):                                         # running : une pointe à son bout
            if share <= 0:
                return
            end = x0 + int(round((x1 - x0) * (share if running else min(share, 1))))
            dot(min(x0, end), y, abs(end - x0) + 1)
            for tip in range(x0 + way * self.every, end - way * 8 if running else x1, way * self.every):
                if way * (end - tip) >= 0:
                    head(tip, y, way)
            if running and share >= 1:
                head(end, y, way)
        leg(self.start, self.turn, a, 1, pose.a)
        leg(self.turn, self.start, b, -1, pose.b)
        leg(self.start, self.back, c, 1, pose.c, running=True)
        if pose.b > 0:
            bend(self.turn, 1, b, a)
        if pose.c > 0:
            bend(self.start, -1, c, b)
        self.lines.lay(quads)


# ------------------------------------------------------------------ les villes, les bornes, la cote

class TownSign(Puppet):
    """Le panneau d'une ville, planté au bord de la route : sa lettre."""
    channels = dict(hop=0.0)

    def __init__(self, letter: str, **pose):
        self.letter = letter
        super().__init__(**pose)

    def build(self):
        a = Art(18, 28)
        a.rect(7, 10, 11, 28, "iron").round(0, 0, 18, 16, 2, "wood", edge=True)
        self.joint("sign")
        self.attach(Tiles([(-18, -1, 18, 3, "#B4803E"), (-12, -3, 12, -1, "#C8924A")]))
        self.attach(a.stamp(), to="sign")
        self.attach(Tiles([(-21, 42, 21, 78, CREAM)]), to="sign")
        name = letter(self.letter, INK)
        left, low, right, top = (f(q[k] for q in name) for f, k in ((min, 0), (min, 1), (max, 2), (max, 3)))
        self.attach(Tiles(name).moved(-((left + right) // 2), 60 - (low + top) // 2), to="sign")

    def articulate(self, pose):
        self.bend("sign", 0, (0, pose.hop))

    def bounce(self, run_time: float = 0.5, height: float = 0.5) -> Act:
        """Un petit bond : « c'est de cette ville qu'on parle »."""
        return self.act(run_time, hop=lambda a: 4 * height * a * (1 - a))


class Milestone(Puppet):
    """Une borne au bord de la route : blanche, le chapeau rouge, et son nombre de kilomètres."""

    def __init__(self, km: int, **pose):
        self.km = km
        super().__init__(**pose)

    def build(self):
        a = Art(18, 25)
        a.round(0, 0, 18, 40, 7, "white")
        a.tint(a._y < 6, "#E8402C").tint((a._y > 1) & (a._y < 2) & (np.abs(a._x - 9) < 5), "#FF8A5C").tint((a._y > 5) & (a._y < 6), "#B81E16")
        self.attach(Tiles([(-33, -1, 33, 3, "#B4803E"), (-27, -3, 27, -1, "#C8924A")]))
        self.attach(a.stamp())
        for text, low in ((str(self.km), 31), (r"\mathrm{km}", 6)):
            words = write(text)
            self.attach(words.moved(0, low - words.low))


class Span(Puppet):
    """Une cote : une double flèche, blanche cernée de noir, de `left` à `right` (en cases). Elle s'ouvre depuis le milieu."""
    channels = dict(open=1.0)

    def __init__(self, left: int, right: int, **pose):
        self.half = (right - left) // 2
        super().__init__(**pose)

    def build(self):
        self.lines = self.attach(Tiles(room=40))

    def articulate(self, pose):
        n = int(round(self.half * pose.open / 3))
        if n < 6:
            self.lines.lay([])
            return
        shapes = [(-n, 0, n, 1)]
        for way in (-1, 1):
            for k in range(1, 5):
                x = way * n - way * k
                shapes.append((min(x, x + way), -k, max(x, x + way), k + 1))
        cells = [(3 * x0, 3 * y0 - 1, 3 * x1, 3 * y1 - 1) for x0, y0, x1, y1 in shapes]
        self.lines.lay([(x0 - 3, y0 - 3, x1 + 3, y1 + 3, INK) for x0, y0, x1, y1 in cells] + [(*c, "#FFFFFF") for c in cells])


def home(front: int = 9, side: int = 10, wall: int = 7) -> Art:
    """
    Une maison de l'illustration, bien droite : le pignon et sa fenêtre, le long mur et sa porte, le toit de tuiles. `front` et
    `side` : la largeur de ses deux murs ; `wall` : leur hauteur. Le toit monte d'un pixel par pixel.
    """
    rise = (front + 1) // 2
    a = Art(front + side + 2, wall + rise + 1)
    x, y = np.floor(a._x).astype(int), a.h - 1 - np.floor(a._y).astype(int)                    # y : vers le haut, 0 au sol
    half = front // 2
    top = wall + rise - np.abs(x - 1 - half)                                                  # le bord du pignon
    gable = (x >= 1) & (x <= front) & (y < top)
    long = (x > front) & (x <= front + side) & (y < wall)
    ridge = wall + rise
    roof = (y <= ridge) & (y >= wall) & (x - 1 - half >= ridge - y) & (x - 1 - half - side <= ridge - y)
    eaves = (x >= 0) & (x <= front + 1) & ((y == top) | (y == top + 1)) & (y <= ridge)
    a.fill(gable, "#FFF0CC", rim=0).fill(long, "#C99658", rim=0)
    a.fill(roof, "#AA6A33", rim=0).tint(roof & (y == ridge), "#DB9C5C").tint(roof & (y == wall), "#8F5527")
    a.fill(eaves, "#8F5527", rim=0)
    a.tint(long & (y == wall - 1), "#9A6C38").tint(long & (x == front + side), "#B4834A").tint(gable & (x == 1), "#FFFFFF")
    a.tint(roof & ((x + 2 * y) % 6 == 0) & (y > wall) & (y < ridge), "#8F5527")                # quelques tuiles
    window = (x >= half) & (x <= half + 2) & (y >= 2) & (y <= 4)
    a.tint(window, "#18203A").tint((x == half) & (y == 4), "#7CC4F0")
    door = front + 2
    a.tint((x >= door) & (x <= door + 3) & (y < wall - 1), INK).tint((x == door + 1) & (y < wall - 2), "#8A93A6").tint((x == door + 2) & (y < wall - 2), "#5F6778")
    return a


def town(*places) -> Art:
    """Des maisons, posées aux endroits donnés : (x, y) de leur coin en haut à gauche, en pixels ; celles du fond d'abord."""
    one = home(7, 8, 6)
    a = Art(max(x for x, _ in places) + one.w, max(y for _, y in places) + one.h)
    for x, y in sorted(places, key=lambda p: p[1]):
        a.paste(one, x, y, edge=True)
    return a
