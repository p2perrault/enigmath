"""
Le village en quadrillage, vu de dessus, comme sur l'illustration de l'énigme 4 : des carrés d'herbe et leurs touffes,
les rues grises, les maisons aux carrefours, et la Grande Allée en diagonale, du même gris.

    village = Village(cols=7, rows=5, houses=[(1, 2), (4, 0)], people=["red", "blue"])
    village.act(1.6, grid=1)                les rues se tracent dans l'herbe
    village.act(1.6, road=1)                la route se trace
    village.act(3.0, angle=44, offset=1)    elle tourne, elle se décale
    village.act(0.3, g0=1)                  la première fenêtre s'allume : quelqu'un habite là
    Village(..., px=1, window=(-84, -45, 84, 49))      le même en trois fois plus petit, et recadré : un plan, dans une bulle
    Villager("red").walk(points)            un habitant qui marche dans les rues
    Mayor("teal"), MayorTeacher()           un maire, et le professeur en maire : l'écharpe tricolore

La carte est dessinée en pixels (trois cases), les contours noirs à la case près : chaque reste d'herbe est un îlot cerné
comme n'importe quel autre dessin. Quand la route bouge, seules les cases qui changent sont redessinées.
"""
from __future__ import annotations

import numpy as np
from scipy.ndimage import label

from ..atelier import Art, Sprite, crisp, moved, stamp
from ..character import Character, Teacher
from ..puppet import Act, Puppet, linear
from ..sprites import Tiles, outline, runs
from ..theme import FINE, INK, STREET, rgb, tones

__all__ = ["house", "lodger", "clock", "Village", "Villager", "Mayor", "MayorTeacher", "SLANT"]

GRASS = ("#9CE642", "#78D536", "#58C332", "#35A233", "#268C34")
SLANT = float(np.degrees(np.arctan(0.5)))       # une pente d'un pour deux : toutes les marches de la route sont égales
TUFT = ("..#..", "#.#.#", ".###.", "..#..")


def _low(x: int) -> int:
    """Une arête de maison monte d'un pixel tous les deux, des deux côtés du coin."""
    return (abs(x) - 1) // 2 if x else 0


def house(wall: int = 8, left: int = 8, half: int = 6) -> Art:
    """
    Une maison : le mur à la grande fenêtre, le pignon à la porte grise, le toit brun. `wall` : la
    hauteur des murs ; `left` : la largeur du mur de gauche ; `half` : la moitié du pignon. Aucune marche irrégulière.
    """
    roof, wood = ("#DB9C5C", "#C07D42", "#AA6A33", "#8F5527"), ("#FFEBBE", "#F0D49A", "#DDB878")
    side, gable, door = ("#A0713D", "#8A5D30"), "#6A431F", ("#8A93A6", "#5F6778")
    steps = [1 + k % 2 for k in range(half)]                      # le toit monte de trois pour deux
    rise = [0, *np.cumsum(steps)]
    right, top = 2 * half, wall + rise[-1]
    a = Art(left + right + 1, top + _low(left) + 1)

    def put(x, y, color):                                         # x depuis le coin du bas, y vers le haut
        a.dots([(left + x, a.h - 1 - y)], color)

    def slope(x, y):                                              # 0 au bord du toit, 1 au faîte
        return (y - wall + x / 2) / (rise[-1] + half / 2)

    for x in range(-left + 1, right):
        eave = _low(x) + wall
        for y in range(_low(x) + 1, a.h):
            if x and y < eave:                                    # les deux murs
                if x > 0:
                    put(x, y, side[y == _low(x) + 1])
                else:
                    put(x, y, wood[0 if x == -left + 1 else 2 if y == _low(x) + 1 or x == -1 else 1])
            elif x < half and y > (eave if x <= 0 else wall + rise[x]):                          # le toit
                edge, limit = (top + _low(x - half) - 1, 0) if x > half - left else (wall + _low(left) + rise[x + left - 1], 1)
                if y <= edge:
                    row = np.floor(4 * slope(x, y)) != np.floor(4 * slope(x, y - 1))             # quatre rangs de tuiles
                    put(x, y, roof[limit if y == edge else 3 if row else 2])
            elif x > 0 and eave < y <= (wall + rise[x - 1] if x <= half else top - 1 - (x - half + 1) // 2):
                put(x, y, gable)
    for x in range(-left + 1, right):                             # les traits de l'intérieur
        put(x, _low(x) + wall, INK)
    for y in range(1, wall):
        put(0, y, INK)
    for x in range(1, half + 1):
        for y in range(wall + rise[x - 1] + 1, wall + rise[x] + (x < half)):
            put(x, y, INK)
    for x in range(-left + 2, -1):                                # la fenêtre et son reflet
        for y in range(_low(x) + 2, _low(x) + wall - 1):
            put(x, y, "#7CC4F0" if (x + left, _low(x) + wall - y) in ((2, 2), (3, 2), (2, 3)) else "#18203A")
    for x in range(half - 2, half + 3):                           # la porte
        for y in range(_low(x) + 1, _low(x) + wall - 1):
            put(x, y, INK if abs(x - half) == 2 or y == _low(x) + wall - 2 else door[x >= half])
    return a


def lodger(color: str, wall: int = 8, left: int = 8) -> Art:
    """La fenêtre d'une maison, allumée, et le visage de son habitant : seulement les pixels de la vitre (voir `house`)."""
    a = house(wall, left)
    a = Art(a.w, a.h)
    paint = {"L": "#FFE98A", "C": tones(color)[2], "W": "#FFFFFF", "K": INK}
    for v, line in enumerate(("CCCCC", "CCCCC", "CKCKC", "CWCWC", "LCCCL")):                      # de bas en haut
        for u, dot in enumerate(line):
            x = u - left + 2
            a.dots([(left + x, a.h - 1 - (_low(x) + 2 + v))], paint[dot])
    return a


def _tufts(w: int, h: int, spots) -> np.ndarray:
    """Les touffes d'herbe : leurs pixels, pour des touffes dont le coin en bas à gauche est en (colonne, rang)."""
    mask = np.zeros((h, w), bool)
    for c, r in spots:
        for k, line in enumerate(TUFT):
            for i, dot in enumerate(line):
                if dot == "#" and 0 <= c + i < w and 0 <= r - 3 + k < h:
                    mask[r - 3 + k, c + i] = True
    return mask


class Village(Puppet):
    """
    La carte d'un village vu de dessus : `cols` rues sur `rows`, des maisons sur certains carrefours (i, j), comptés
    depuis le bas à gauche. Son origine est son milieu.

    people   la couleur de l'habitant de chaque maison
    px       la taille d'un pixel du dessin, en cases : 3, ou 1 pour un plan (les contours y font une case)
    window   (x0, y0, x1, y1) : la partie de la carte que l'on montre, en pixels depuis son milieu

    Canaux : `grid` (0 : un pré, 1 : toutes les rues) ; `road` (0 : pas encore tracée, 1 : d'un bord à l'autre), `angle`
    (degrés) et `offset` (décalage perpendiculaire, en rues) de la Grande Allée ; h0, h1... : les maisons, à faire
    apparaître ; g0, g1... : leur fenêtre s'allume ; `shown` : 0, on ne voit rien.
    """
    PITCH, WIDE, ROAD = 30, 5, 8.04        # d'une rue à la suivante, une rue, la Grande Allée : en pixels
    DASH = (4 * 5 ** 0.5, 4.5, 2.7, 2.7)   # les tirets : tous les..., longs de..., larges de..., décalés de... (deux carrés en escalier)
    LEAST = 20                             # une miette d'herbe plus petite disparaît
    MAX = 8
    PAINTS = {1: STREET[2], 2: STREET[1], 3: STREET[3], 4: STREET[4], 5: "#FFFFFF",
              6: GRASS[2], 7: GRASS[3], 8: GRASS[0], 9: GRASS[3], 10: GRASS[4], 11: INK}
    channels = dict(angle=SLANT, offset=0.0, road=0.0, grid=1.0, shown=1.0,
                    **{f"h{k}": 0.0 for k in range(MAX)}, **{f"g{k}": 0.0 for k in range(MAX)})

    def __init__(self, cols: int = 7, rows: int = 5, houses=(), people=(), seed: int = 4, px: int = 3, window=None, **pose):
        self.cols, self.rows, self.houses, self.people = cols, rows, list(houses), list(people)
        self.seed, self.px, self.window = seed, px, window
        super().__init__(**pose)

    # --- où tombent les choses

    def spot(self, i: int, j: int) -> tuple[int, int]:
        """Le pixel (colonne, rang) du milieu du carrefour (i, j)."""
        n = self.PITCH
        return n * i + n // 2, self.h - 1 - (n * j + n // 2)

    def local(self, i: float, j: float) -> np.ndarray:
        """Le carrefour (i, j), depuis le milieu de la carte."""
        n = self.PITCH
        c, r = n * i + n // 2, self.h - 1 - (n * j + n // 2)
        return self.px * FINE * np.array([c + 0.5 - self.w // 2, self.h // 2 - r - 0.5])

    def point(self, i: float, j: float) -> np.ndarray:
        """Le même carrefour, dans la scène."""
        return self.to_scene([self.local(i, j)])[0]

    def to_scene(self, points) -> np.ndarray:
        s = self.value("size")
        here = np.array([self.value("x"), self.value("y")])
        return np.array([[*(here + s * np.asarray(p, dtype=float)[:2]), 0.0] for p in points])

    def axis(self) -> tuple[np.ndarray, np.ndarray]:
        """La direction de la route, et celle qui la traverse."""
        a = np.radians(self.value("angle"))
        return np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])

    def crossing(self, i: float) -> np.ndarray:
        """Le point où la rue verticale i croise l'axe de la Grande Allée, dans la scène."""
        along, across = self.axis()
        center = self.value("offset") * self.px * self.PITCH * FINE * across
        x = self.local(i, 0)[0]
        return self.to_scene([[x, center[1] + (x - center[0]) * along[1] / along[0]]])[0]

    # --- le dessin

    def build(self):
        n, self.w, self.h = self.PITCH, self.cols * self.PITCH, self.rows * self.PITCH
        x0, y0, x1, y1 = self.window or (-(self.w // 2), self.h // 2 - self.h, self.w - self.w // 2, self.h // 2)
        self.part = slice(self.h // 2 - y1, self.h // 2 - y0), slice(self.w // 2 + x0, self.w // 2 + x1)
        self.corner = x0, y1                                          # en haut à gauche de ce que l'on montre
        self._col, self._row = np.meshgrid(np.arange(self.w), np.arange(self.h))
        self._x, self._y = self._col + 0.5 - self.w // 2, self.h // 2 - self._row - 0.5
        self.grass = self._lawn(1.0)
        # les rues, un peu tachées ; les touffes, à la même place dans chaque carré
        a = Art(self.w, self.h).rect(0, 0, self.w, self.h, "#010101", rim=0)
        a.speckle(a.on, "#020202", 0.07, seed=self.seed, size=(2, 1)).speckle(a.on, "#030303", 0.05, seed=self.seed + 5, size=(1, 1))
        self.stone = a.rgb[..., 0].copy()
        first = n // 2 + self.WIDE // 2 + 2 + (n - self.WIDE - 2 - 21) // 2
        self.tufts = _tufts(self.w, self.h, [(first + n * i + 8 * u, self.h - 1 - (first + n * j + 8 * v))
                                             for i in range(-1, self.cols) for j in range(-1, self.rows) for u in range(3) for v in range(3)])
        self.plain = self._paint()
        colors = np.zeros((12, 4), np.uint8)
        for k, code in self.PAINTS.items():
            colors[k] = (*rgb(code), 255)
        ground, px = self.joint("ground"), self.px
        self.attach(stamp(colors[self.plain], (0, 0), margin=0).moved(px * x0, px * y0), to=ground)
        self.overlay = self.attach(Tiles(room=7000), to=ground)
        art = house()
        small = lambda one, contour: stamp(one.image(contour)[1::3, 1::3] if px == 1 else one.image(contour), (0, 0), margin=px)
        for k, (i, j) in sorted(enumerate(self.houses), key=lambda one: -one[1][1]):       # celles du fond d'abord
            c, r = self.spot(i, j)
            at = px * (c - art.w // 2 - self.w // 2), px * (self.h // 2 - r - art.h // 2 - 1)
            self.attach(small(art, True).moved(*at), to=self.joint(f"h{k}", at=self.local(i, j)))
            if k < len(self.people):
                self.attach(small(lodger(self.people[k]), False).moved(*at), to=self.joint(f"g{k}", at=self.local(i, j), parent=f"h{k}"))
        self._state = None

    def _lawn(self, grid: float) -> np.ndarray:
        """L'herbe, quand la part `grid` des rues est tracée : elles partent l'une après l'autre, d'un bord à l'autre."""
        n, half = self.PITCH, self.WIDE // 2 + 1
        up, count = self.h - 1 - self._row, self.cols + self.rows
        free = np.ones((self.h, self.w), bool)
        for k in range(count):
            gone = float(np.clip((grid * 1.6 - 0.6 * k / (count - 1)) / 1.0, 0, 1))
            if gone <= 0:
                continue
            along, across, long = (up, self._col - (n * k + n // 2), self.h) if k < self.cols else \
                                  (self._col, up - (n * (k - self.cols) + n // 2), self.w)
            free &= (np.abs(across) > half) | (along > gone * long)
        return free

    def _shade(self, up) -> np.ndarray:
        """L'ombre des maisons debout : le pied du pignon, glissé vers la droite et le bas."""
        mask = np.zeros((self.h, self.w), bool)
        for k in up:
            c, r = self.spot(*self.houses[k])
            for s in range(1, 5):
                for x in range(13):
                    row = r + 10 - _low(x) + (s + 1) // 2
                    mask[min(row, self.h - 1), min(c - 2 + x + s, self.w - 1)] = True
                    mask[min(row - 1, self.h - 1), min(c - 2 + x + s, self.w - 1)] = True
        return mask

    def _paint(self, angle: float = 0.0, offset: float = 0.0, drawn: float = 0.0, grid: float = 1.0, up=()) -> np.ndarray:
        """Les teintes de la carte (PAINTS), case par case : l'herbe est ce que les rues et la route ont laissé."""
        page, grass = self.stone.copy(), self.grass if grid >= 1 else self._lawn(grid)
        if drawn > 0:
            a = np.radians(angle)
            along = self._x * np.cos(a) + self._y * np.sin(a)
            across = np.abs(self._y * np.cos(a) - self._x * np.sin(a) - offset * self.PITCH)
            reach = np.hypot(self.w, self.h) / 2
            end = (2 * drawn - 1) * reach
            page[(across <= self.ROAD / 2) & (along <= end)] = 1
            every, long, tall, shift = self.DASH
            page[(across <= tall / 2) & (along <= end) & ((along + shift) % every < long)] = 5
            grass = grass & ((across > self.ROAD / 2 + 0.88) | (along > end + 0.88))
            parts, count = label(grass)
            size = np.bincount(parts.ravel(), minlength=count + 1)
            grass &= size[parts] >= self.LEAST
        shade = self._shade(up)
        page[shade] = 4
        page[grass] = 6
        page[grass & self.tufts] = 7
        page[grass & ~moved(grass, 0, 1)] = 8                    # le bord éclairé de chaque îlot, puis l'autre
        page[grass & ~moved(grass, 0, -1)] = 9
        page[grass & shade] = 10
        page, green = page[self.part], grass[self.part]
        if self.px == 1:                                          # en petit : ce que l'on verrait au milieu de chaque pixel
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                page = np.where(moved(green, dx, dy) & ~green, 11, page)
            return page.astype(np.uint8)
        big, green = (np.repeat(np.repeat(v, 3, 0), 3, 1) for v in (page, green))
        big[outline(green, 3)] = 11
        return big

    def articulate(self, pose):
        up, shown = [], pose.shown > 0.5
        self.bend("ground", 0, (0, 0), (1, 1) if shown else (0, 0))
        for k in range(len(self.houses)):
            s = crisp(getattr(pose, f"h{k}")) if shown else 0
            self.bend(f"h{k}", 0, (0, 0), (s, s))
            if k < len(self.people):
                lit = 1 if getattr(pose, f"g{k}") > 0.5 else 0
                self.bend(f"g{k}", 0, (0, 0), (lit, lit))
            up += [k] if s > 0.5 else []
        key = (round(pose.angle, 2), round(pose.offset, 3), round(pose.road, 3), round(pose.grid, 3), tuple(up))
        if key != self._state and shown:
            self._state = key
            page = self._paint(*key)
            page[page == self.plain] = 0
            self.overlay.lay(runs(page, self.PAINTS, px=1, corner=(self.px * self.corner[0], self.px * self.corner[1])))

    def recall(self, note):
        super().recall(note)
        self._state = None

    # --- ce qu'il sait faire

    def state(self) -> dict[str, float]:
        """Où en est la carte : à donner à un autre plan du même village (`plan.take(village.state())`)."""
        return {name: self.value(name) for name in self.channels if name != "shown"}

    def take(self, state: dict[str, float]) -> "Village":
        for name, value in state.items():
            self.put(name, value)
        return self.settle() or self


# ------------------------------------------------------------------ un habitant, dans les rues

HEAD = ("..#####..", ".#######.", "#########", "#########", "#########", "#########", ".#######.", "..#####..")


def villager(color: str, look: tuple[int, int] = (0, 0), step: int = 0) -> Art:
    """
    Un personnage de la série, en tout petit : tête ronde, grands yeux, et les mêmes contours que les maisons.
    `look` : -1, 0 ou 1, vers la droite et vers le bas ; `step` : 0 debout, 1 ou 2 un pied levé.
    """
    paint = tones(color)
    a = Art(13, 14)
    a.rect(3, 8, 10, 13, paint)                                       # le torse, les pieds, puis les bras
    for x, up in ((3, step == 1), (8, step == 2)):
        if not up:
            a.rect(x, 13, x + 2, 14, paint[3], rim=0)
    for x in (0, 11):
        a.rect(x, 9, x + 2, 12, paint)
        a.dots([(x + 2 if x == 0 else x - 1, y) for y in range(9, 12)], INK)
    head = np.zeros_like(a.on)                                        # la tête, par-dessus
    for r, line in enumerate(HEAD):
        for c, dot in enumerate(line):
            head[r, c + 2] = dot == "#"
    a.fill(head, paint, edge=True)
    dx, dy = look
    for x in (3, 7):                                                  # les yeux : trois pixels de large, comme ceux des grands
        a.rect(x, 2, x + 3, 5, "#FFFFFF", rim=0)
        a.dots([(x + 1 + dx, 3 + dy), (x + 1 + dx, 4 if dy >= 0 else 3)] if dy else [(x + 1 + dx, 3), (x + 1 + dx, 4)], INK)
    return a


class Villager(Sprite):
    """Un habitant sorti de chez lui. Son point d'attache est sous ses pieds."""
    LOOKS = ((0, 0), (-1, 0), (1, 0), (0, 1), (0, -1))                # de face, à gauche, à droite, vers le bas, vers le haut

    def __init__(self, color: str, **pose):
        super().__init__([villager(color, look, step) for look in self.LOOKS for step in range(3)], **{"shown": 0.0, **pose})

    def look(self, direction=(0, 0)) -> Act:
        dx, dy = np.sign(np.round(np.asarray(direction, dtype=float)[:2], 3)).astype(int)
        return self.act(0.05, frame=3 * self.LOOKS.index((dx, 0) if dx else (0, -dy)))

    def walk(self, points, run_time: float = 2.0, stride: float = 6.5 * 3 * FINE) -> Act:
        """Suit ces points de la scène, au même pas, une foulée tous les `stride` ; il regarde où il va."""
        path = np.array([[self.value("x"), self.value("y")], *(np.asarray(p, dtype=float)[:2] for p in points)])
        legs = np.hypot(*np.diff(path, axis=0).T)
        marks = np.concatenate([[0], np.cumsum(legs)])
        looks = [3 * self.LOOKS.index((int(np.sign(round(dx, 3))), 0) if abs(dx) > abs(dy) else (0, -int(np.sign(dy))))
                 for dx, dy in np.diff(path, axis=0)]

        def leg(a):
            return min(int(np.searchsorted(marks, a * marks[-1], side="right")) - 1, len(legs) - 1)

        def frame(a):
            if a >= 1:
                return looks[-1]
            return looks[leg(a)] + (0, 1, 0, 2)[int(4 * ((a * marks[-1] / (2 * stride)) % 1))]

        def hop(a):                                                   # il se soulève d'un pixel à chaque pas
            return 0.0 if a >= 1 else 3 * FINE * (int(4 * ((a * marks[-1] / (2 * stride)) % 1)) % 2)

        inner = marks[1:] / marks[-1]
        return self.act(run_time, x=[(t, x, linear) for t, x in zip(inner, path[1:, 0])], y=[(t, y, linear) for t, y in zip(inner, path[1:, 1])],
                        frame=frame, hop=hop)


def clock(k: int = 0) -> Art:
    """Un chronomètre ; `k` : sur huit, où en est son aiguille."""
    a = Art(11, 14)
    a.rect(4, 0, 7, 2, "steel").rect(5, 2, 6, 3, INK, rim=0)
    a.oval(5.5, 8.5, 5.5, 5.5, ("#FFFFFF", "#FFFFFF", "#F6FAFF", "#C3CFDE", "#9FB0C4"))
    a.dots([(5, 4), (5, 12), (1, 8), (9, 8)], "#8FA0B4")
    dx, dy = ((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1))[k % 8]
    return a.dots([(5 + s * dx, 8 + s * dy) for s in range(1, 4 if 0 in (dx, dy) else 3)], "#E8232B").dots([(5, 8)], INK)


# ------------------------------------------------------------------ les maires

def _sash() -> np.ndarray:
    """
    L'écharpe tricolore, pixel par pixel sur le torse (14 sur 18) : 1 bleu, 2 blanc, 3 rouge, 4 la frange dorée. De l'épaule
    droite au côté gauche, le bleu près du col ; vue de face, elle descend donc de la gauche vers la droite.
    """
    x, y = np.meshgrid(np.arange(14), np.arange(18))
    d = y - x                                                         # d'un bord à l'autre de la bande
    page = np.select([(d >= -1) & (d <= 0), (d >= 1) & (d <= 2), (d >= 3) & (d <= 4)], [1, 2, 3], 0)
    page[y > 15] = 0
    return page.astype(np.uint8)


class Mayor(Character):
    """Un maire : l'écharpe tricolore se déroule de l'épaule à la hanche (canal `sash`, de 0 à 1)."""
    channels = {**Character.channels, "sash": 1.0}
    BLUE_WHITE_RED = {1: "#1E50C8", 2: "#FFFFFF", 3: "#EC2436"}

    def __init__(self, letter="", color="teal", **kwargs):
        super().__init__(letter, color, **kwargs)

    def dress(self):
        self.band = self.attach(Tiles(room=80), to="body", below=self.head)
        self._band = None
        super().dress()

    def articulate(self, pose):
        super().articulate(pose)
        long = int(round(14 * np.clip(pose.sash, 0, 1)))
        if long != self._band:
            self._band = long
            page = _sash()
            page[:, long:] = 0
            self.band.lay(runs(page, self.BLUE_WHITE_RED, corner=(-21, 54)))

    def recall(self, note):
        super().recall(note)
        self._band = None

    def put_on(self, run_time: float = 0.4) -> Act:
        """Met son écharpe."""
        return self.act(run_time, sash=1)


class MayorTeacher(Mayor, Teacher):
    """Le professeur, dans le rôle du maire. L'écharpe passe sous son nœud papillon."""

    def __init__(self, letter="", color="purple", **kwargs):
        super().__init__(letter, color, **kwargs)
