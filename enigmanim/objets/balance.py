"""
La balance à deux plateaux, ses billes et leur table (énigme 3).

    ball = Ball()                             une bille, posée par son point le plus bas
    ball.fly(x, y)                            elle vole jusque-là, en cloche ; drop, rise : elle tombe du ciel, y remonte
    heap(27, 7)                               les places de 27 billes en tas, sur une base de 7
    scale = Balance() ; scale.swing(10)       la gauche descend
    ball.follow(scale, "left", at=scale.seat("left", 0), lag=0)       elle reste sur le plateau quand il bouge
    tabletop()                                le dessus d'une table, en perspective
    Card("27").turn_to("13")                  l'étiquette du tas : un carton blanc, qui se retourne
"""
from __future__ import annotations

import numpy as np

from manimlib.mobject.mobject import Group

from ..atelier import Art, crisp, sign
from ..pixelfont import text_quads
from ..puppet import Act, Puppet, around, by, ease_out, overshoot
from ..sprites import Sheet, Tiles
from ..theme import FINE, INK, tones

__all__ = ["Ball", "heap", "Balance", "Card", "symbol", "at_most", "tabletop"]

STEP, ROW = 18, 16                        # d'une bille à la suivante, d'une rangée à celle du dessus, en cases


def ball_art(paint="tomato") -> Art:
    return Art(5, 5).oval(2.5, 2.5, 2.6, 2.6, paint).dots([(1, 1)], "#FFD8C4")


class Ball(Puppet):
    """
    Une bille. Son origine est son point le plus bas : on la pose sur un plateau en donnant sa hauteur.

        ball.hop(2.0, -0.6)                       saute jusque-là, en cloche
    """
    channels = dict(squash=0.0, shown=1.0)

    def __init__(self, paint="tomato", table: float | None = None, shade: str = "#74421C", **pose):
        """`table` : la hauteur de la table ; posée dessus, elle y fait une ombre (de couleur `shade`)."""
        self.paint, self.table, self.shade = paint, table, shade
        super().__init__(**pose)

    def build(self):
        self.under = self.attach(Tiles(room=1))
        self.attach(ball_art(self.paint).stamp().moved(0, 3), to=self.joint("body"))

    def articulate(self, pose):
        s = crisp(pose.shown)
        self.bend("body", 0, (0, 0), (s * (1 + pose.squash), s * (1 - pose.squash)))
        lying = self.table is not None and s == 1 and abs(self.value("y") - self.table) < 0.4 * FINE
        if lying != getattr(self, "_lying", None):
            self._lying = lying
            self.under.lay([(-6, -6, 15, 0, self.shade)] if lying else [])

    def fly(self, x: float, y: float, clear: float = 0.9, run_time: float = 0.6) -> Act:
        """
        Vole jusqu'en (x, y) comme une balle qu'on lance : la courbe passe `clear` au-dessus de la plus haute des deux places.
        Pour un long vol ; `hop` est fait pour un petit saut.
        """
        y0 = self.value("y")
        rise = (np.sqrt(abs(y - y0) + clear) + np.sqrt(clear)) ** 2
        return self.act(run_time, x=[(1, x, lambda t: t)], y=lambda a: y0 + (y - y0) * a + rise * a * (1 - a),
                        squash=[(0.88, 0.0), (0.94, 0.16), (1, 0.0)])

    def rise(self, top: float, run_time: float = 0.45) -> Act:
        """Remonte au ciel : elle se tasse, puis file jusqu'à la hauteur `top`, hors de l'image. L'inverse de `drop`."""
        y0 = self.value("y")
        return self.act(run_time, y=lambda a: y0 + (top - y0) * max(a - 0.2, 0) ** 2 / 0.64, squash=[(0.2, 0.2), (0.35, -0.12), (1, 0)])

    def hop(self, x: float, y: float, height: float = 0.7, run_time: float = 0.6) -> Act:
        """Saute jusqu'en (x, y), en cloche, et s'écrase un peu en arrivant."""
        y0 = self.value("y")
        top = max(height, 0.25 + max(0.0, y - y0))
        return self.act(run_time, x=[(1, x, lambda t: t)], y=lambda a: y0 + (y - y0) * a + 4 * top * a * (1 - a),
                        squash=[(0.86, 0.0), (0.93, 0.16), (1, 0.0)])

    def drop(self, x: float, y: float, height: float = 2.5, run_time: float = 0.5) -> Act:
        """Tombe d'en haut jusqu'en (x, y), avec un petit rebond."""
        self.put("x", x).put("y", y + height)

        def fall(a):
            if a < 0.72:
                return y + height * (1 - (a / 0.72) ** 2)
            b = (a - 0.72) / 0.28
            return y + 0.14 * 4 * b * (1 - b)
        return self.act(run_time, y=fall, squash=[(0.70, 0.0), (0.76, 0.18), (0.86, 0.0)])


def heap(n: int, base: int) -> list[np.ndarray]:
    """
    Les places de n billes en tas, la rangée du bas comptant `base` billes et chaque rangée une de moins que celle
    du dessous : le point bas de chaque bille, compté depuis le milieu du bas du tas.
    """
    places, level = [], 0
    while len(places) < n:
        count = base - level
        if count <= 0:
            raise ValueError(f"{n} billes ne tiennent pas en tas sur une base de {base}")
        xs = (np.arange(count) - (count - 1) / 2) * STEP
        left = n - len(places)
        if left < count:                                 # rangée du haut incomplète : au plus près du milieu
            xs = sorted(xs, key=lambda x: (abs(x), x))[:left]
        places += [np.array([x * FINE, level * ROW * FINE]) for x in sorted(xs)]
        level += 1
    return places


def needle_quads(cx: float, cy: float, angle: float, base: float, length: float, line: float, drop: float) -> list[tuple]:
    """
    L'aiguille de l'illustration : un triangle isocèle, orange, cerné de noir, dont la base est au milieu du cadran et qui
    tourne tout entier. Elle est dessinée à la case près (comme les écrits), rang par rang : ses bords restent droits.

    cx, cy   le milieu du cadran, en cases, y vers le bas ; angle : de combien elle penche vers la gauche, en degrés
    base, length, line   sa largeur, sa longueur et son trait, en cases ; drop : son pied, sous le milieu du cadran.
                         Ces proportions donnent des marches égales, droite comme penchée : à changer avec soin
    """
    if angle < 0:                                        # vers la droite : la même, dans un miroir
        return [(2 * cx - x1, y0, 2 * cx - x0, y1, c) for x0, y0, x1, y1, c in needle_quads(cx, cy, -angle, base, length, line, drop)]
    t = np.radians(angle)
    up, side = np.array([-np.sin(t), -np.cos(t)]), np.array([np.cos(t), -np.sin(t)])
    foot = np.array([cx, cy]) - drop * up
    outer = np.array([foot + length * up, foot - base / 2 * side, foot + base / 2 * side])
    r = base * length / (base + 2 * np.hypot(length, base / 2))       # le rayon du cercle inscrit : le trait garde partout la même épaisseur
    heart = foot + r * up
    inner = heart + (outer - heart) * (r - line) / r

    def rows(points, paint):
        quads = []
        for y in range(int(np.floor(points[:, 1].min())), int(np.ceil(points[:, 1].max()))):
            xs = []
            for a, b in zip(points, np.roll(points, -1, axis=0)):
                if (a[1] > y + 0.5) != (b[1] > y + 0.5):
                    xs.append(a[0] + (y + 0.5 - a[1]) * (b[0] - a[0]) / (b[1] - a[1]))
            if len(xs) == 2:
                x0, x1 = (int(np.floor(x + 0.5)) for x in sorted(xs))
                quads.append((x0, y, max(x1, x0 + 1), y + 1, paint))
        for i in range(len(quads) - 2, -1, -1):          # la pointe : chaque rang touche celui du dessous
            (x0, y, x1, y1, _), (a, _, b, _, _) = quads[i], quads[i + 1]
            shift = max(a - x0, 0) if x0 < a else min(b - x1, 0)
            quads[i] = (x0 + shift, y, x1 + shift, y1, paint) if x1 - x0 == 1 else quads[i]
        return quads
    return rows(outer, INK) + rows(inner, "#FF8C0A")


class Balance(Puppet):
    """
    La balance orange de l'illustration, dans ses proportions : un corps large à bosse ronde, un grand cadran blanc, un
    long fléau qui passe derrière lui, des plateaux en auge. Son origine est au milieu du bas du socle. Le fléau penche,
    les plateaux restent à plat au bout de leurs tiges, l'aiguille du cadran suit.
    """
    TILT = 10.0                           # inclinaison quand un côté l'emporte, en degrés
    ARM, PIVOT, POST = 26, 28, 8          # demi-fléau, hauteur du pivot, longueur des tiges, en pixels
    BODY, SHOULDER = 16, 20               # le corps : demi-largeur, hauteur des épaules
    DIAL, FACE = 9.1, 13                  # le cadran : son rayon, la hauteur de son milieu
    NEEDLE = (17.6, 27.5, 2.6, 3)         # l'aiguille : voir needle_quads
    W, H = 92, 49                         # la feuille du dessin
    TURN = 2                              # le fléau tourne de deux degrés en deux degrés
    channels = dict(tilt=0.0)

    def _ends(self, angle: float) -> dict[str, tuple[int, int]]:
        """Où est le bout du fléau de chaque côté, depuis le milieu du bas du socle, en pixels (y vers le haut)."""
        a = np.radians(angle)
        x, y = self.ARM * np.cos(a), self.ARM * np.sin(a)
        return {"left": (-int(round(x)), self.PIVOT - int(round(y))), "right": (int(round(x)), self.PIVOT + int(round(y)))}

    def drawing(self, angle: float) -> Art:
        """La balance à cette inclinaison (> 0 : la gauche descend)."""
        a, cx, foot = Art(self.W, self.H), self.W / 2, self.H
        ends = self._ends(angle)
        (x0, y0), (x1, y1) = ends["left"], ends["right"]
        for x, y in ((x0, y0), (x1, y1)):                # les tiges, puis les plateaux : un fond plat, deux bords évasés
            a.rect(cx + x - 1, foot - y - self.POST, cx + x + 1, foot - y, "orange", rim=0, edge=True)
            top = foot - y - self.POST
            tray = a.in_rect(cx + x - 16, top - 2, cx + x + 16, top)
            for k in range(1, 4):
                for side in (-1, 1):
                    left = cx + x + side * (15.5 + k) - 0.5
                    tray |= a.in_rect(left, top - 2 - k, left + 1, top - k + (k < 3))
            a.fill(tray, "steel", edge=True)
        a.line([(cx + x0, foot - y0 + 0.5), (cx + x1, foot - y1 + 0.5)], ("#FFC45C", "#FFA62A", "#FFA62A", "#E46C00", "#B84E00"),
               width=2.6, rim=1, edge=True)
        for x, y in ((x0, y0), (x1, y1)):
            a.oval(cx + x, foot - y + 0.5, 2.3, 2.3, INK, rim=0)
        u = np.clip(np.abs(a._x - cx) / (0.656 * self.BODY), 0, 1)     # le corps : ses épaules, et sa bosse en cloche
        bell = a._y > foot - self.SHOULDER - (self.PIVOT + 2.5 - self.SHOULDER) * (0.5 + 0.5 * np.cos(np.pi * u ** 0.9))
        body = a.in_round(cx - self.BODY, foot - self.SHOULDER, cx + self.BODY, foot, 0.16 * self.BODY) | (bell & (u < 1) & (a._y < foot - 4))
        a.fill(body, "orange", edge=True)
        face = foot - self.FACE
        a.oval(cx, face, self.DIAL, self.DIAL, "white", edge=True)
        a.signs += needle_quads(3 * cx, 3 * face, 0.946 * angle, *self.NEEDLE)      # penchée à fond : une pente de 1 pour 6, bien régulière
        return a.rect(cx - 1, foot - self.PIVOT - 1, cx + 1, foot - self.PIVOT + 1, "#FFFFFF", rim=0).solder()

    def build(self):
        self.sheet = Sheet({f"{t}": self.drawing(t).image() for t in range(-14, 15, self.TURN)}, width=1420)
        self.body = self.attach(Tiles(atlas=self.sheet))
        for side, (x, y) in self._ends(0).items():
            self.joint(side, at=(3 * x * FINE, (3 * (y + self.POST + 2) + 3) * FINE))      # le dessus du plateau

    def articulate(self, pose):
        t = int(np.clip(self.TURN * round(pose.tilt / self.TURN), -14, 14))
        w, h = 3 * (self.W + 2), 3 * (self.H + 2)
        self.body.lay([(-w // 2, -3, w - w // 2, h - 3, self.sheet[f"{t}"])])
        flat = self._ends(0)
        for side, (x, y) in self._ends(t).items():
            self.bend(side, 0, (3 * (x - flat[side][0]) * FINE, 3 * (y - flat[side][1]) * FINE))

    # --- ce qu'on en fait

    def seat(self, side: str, k: int = 0) -> tuple[float, float]:
        """La place de la k-ième bille sur un plateau, vue depuis le milieu du plateau."""
        x, level = ((0, 0), (-1, 0), (1, 0), (-0.5, 1), (0.5, 1), (-2, 0), (2, 0))[k]
        return x * STEP * FINE, level * ROW * FINE

    def place(self, side: str, k: int = 0, tilt: float = 0.0) -> np.ndarray:
        """Où sera cette place, dans la scène, quand le fléau penchera de `tilt` degrés."""
        x, y = self._ends(self.TURN * round(tilt / self.TURN))[side]
        dx, dy = self.seat(side, k)
        return np.array([self.value("x") + 3 * x * FINE + dx, self.value("y") + (3 * (y + self.POST + 2) + 3) * FINE + dy])

    def swing(self, tilt: float, run_time: float = 1.1) -> Act:
        """Le fléau va jusqu'à `tilt` degrés (> 0 : la gauche descend), dépasse un peu, se pose."""
        gap = tilt - self.value("tilt")
        return self.act(run_time, tilt=around(lambda a: gap * (1 - (1 - a) ** 3 * np.cos(3 * np.pi * a))))

    def waver(self, run_time: float = 2.0, amplitude: float = 0.8) -> Act:
        """Hésite d'un côté puis de l'autre, puis revient à plat : on ne sait pas."""
        tilt = amplitude * self.TILT
        return self.act(run_time, tilt=[(0.25, tilt), (0.5, -tilt), (0.75, 0.6 * tilt), (1, 0)])


def symbol(name: str) -> Tiles:
    """Ce que dit la balance, en gros pixels blancs cernés de noir : « < », « > », « = », « <= » ou « ... »."""
    if name == "=":
        a = Art(11, 9).rect(0, 0, 11, 3, "#FFFFFF", rim=0).rect(0, 6, 11, 9, "#FFFFFF", rim=0)
    elif name == "...":
        a = Art(15, 3)
        for x in (0, 6, 12):
            a.rect(x, 0, x + 3, 3, "#FFFFFF", rim=0)
    else:                                                # un chevron régulier : deux pixels de côté pour un de haut
        n = 4 if name == "<=" else 5
        a = Art(2 * n, 2 * n + 1 + (4 if name == "<=" else 0))
        for i in range(n):
            x = 2 * i if name == ">" else 2 * (n - 1 - i)
            a.rect(x, i, x + 2, i + 3, "#FFFFFF", rim=0).rect(x, 2 * n - 2 - i, x + 2, 2 * n + 1 - i, "#FFFFFF", rim=0)
        if name == "<=":
            a.rect(0, 2 * n + 2, 2 * n, 2 * n + 5, "#FFFFFF", rim=0)
    return a.stamp((0.5, 0.5))


def at_most(count: str) -> Group:
    """« ≤ 3 », « ≤ P » : le nombre de pesées permises."""
    left, right = symbol("<="), sign(count, zoom=2)
    a, b, gap = left.wide, right.wide, 14
    return Group(left.moved(-(b + gap) // 2, 0), right.moved((a + gap) // 2, 0))


class Card(Puppet):
    """
    L'étiquette du tas : un carton blanc (comme les notes de l'énigme 2), avec un nombre, une lettre ou une formule. Son
    origine est au pied de son bord droit : il s'élargit vers la gauche.
    """
    channels = dict(shown=0.0, face=0.0, turn=0.0)
    ZOOM, TALL = 2, 60

    def __init__(self, *faces: str, shade: str = "#74421C", **pose):
        self.faces, self.shade = list(faces), shade
        super().__init__(**pose)

    def build(self):
        self.sheet = self.attach(Tiles(room=80), to=self.joint("sheet"))

    def articulate(self, pose):
        s = crisp(pose.shown)
        self.bend("sheet", 0, (0, 0), (s, s))
        content = self.faces[int(np.clip(round(pose.face), 0, len(self.faces) - 1))]
        signs, wide, top, low, _ = text_quads(content)
        z, tall = self.ZOOM, self.TALL
        full = 2 * ((z * wide) // 2) + 22
        w = max(2 * round(full * (1 - pose.turn) / 2), 6)
        mid, x = -full // 2, w // 2
        quads = [(mid - x + 6, -3, mid + x + 6, 3, self.shade), (mid - x, 3, mid + x, tall - 3, INK), (mid - x + 3, 0, mid + x - 3, tall, INK)]
        if w > 12:
            quads += [(mid - x + 3, 3, mid + x - 3, tall - 3, "#FFFFFF"), (mid - x + 3, 3, mid + x - 3, 6, "#D4DEEA"),
                      (mid + x - 6, 3, mid + x - 3, tall - 3, "#D4DEEA")]
        if pose.turn < 0.08:
            up = tall // 2 - z * (top + low) // 2
            quads += [(mid + z * x0 - 1, z * y0 + up, mid + z * x1 - 1, z * y1 + up, c) for one in signs for x0, y0, x1, y1, c in one]
        self.sheet.lay(quads)

    def pop(self, run_time: float = 0.35) -> Act:
        return self.act(run_time, shown=[(1, 1.0, overshoot)])

    def vanish(self, run_time: float = 0.25) -> Act:
        return self.act(run_time, shown=0.0)

    def bounce(self, run_time: float = 0.5, height: float = 0.35) -> Act:
        """Un petit saut : « c'est moi »."""
        return self.act(run_time, y=[(0.45, by(height), ease_out), (1, by(0))])

    def turn_to(self, content: str, run_time: float = 0.4) -> Act:
        """Se retourne sur un autre écrit."""
        self.faces.append(content)
        k = len(self.faces) - 1
        return self.act(run_time, turn=[(0.5, 1.0), (1, 0.0)], face=[(0.5, self.value("face")), (0.501, k), (1, k)])

    def roll(self, contents, last: str, run_time: float = 1.2) -> Act:
        """Les écrits défilent, de moins en moins vite, jusqu'à `last`."""
        first = len(self.faces)
        self.faces += [*contents, last]
        n = len(contents) + 1
        since = (np.arange(n) / n) ** 1.5
        return self.act(run_time, face=lambda a: first + int(np.searchsorted(since, a, side="right")) - 1)


def tabletop(back: int = 36, front: int = 65, deep: int = 48, boards: int = 6, paint="leather") -> Art:
    """
    Le dessus d'une table en perspective, comme sur l'illustration : un trapèze qui s'élargit en venant vers nous.
    back, front : ses demi-largeurs au fond et devant ; deep : sa hauteur à l'écran, en pixels.
    """
    a = Art(2 * front, deep)
    half = back + (front - back) * a._y / deep
    top, across = np.abs(a._x - front) < half, (a._x - front) / half          # -1 et 1 : ses deux bords
    light, clear, color, dark, _ = tones(paint)
    a.fill(top, color, rim=0)
    board = np.floor((across + 1) / 2 * boards)
    rng = np.random.default_rng(5)
    for k in range(boards):                                                     # le fil du bois : de longues veines, le long des planches
        for _ in range(5):
            at, y0, tall = (k + rng.uniform(0.15, 0.85)) / boards * 2 - 1, rng.uniform(0, 0.8) * deep, rng.uniform(0.12, 0.3) * deep
            vein = top & (np.abs((across - at) * half) < 0.5) & (a._y > y0) & (a._y < y0 + tall)
            a.tint(vein, "#A3662F" if rng.random() < 0.6 else "#874F21")
    a.tint(top & (board != np.roll(board, 1, axis=1)) & np.roll(top, 1, axis=1), dark)         # les joints
    edge = top & ~(np.roll(top, 1, axis=1) & np.roll(top, -1, axis=1))
    return a.tint(top & (a._y < 1), clear).tint(edge & (a._x < front), clear).tint(edge & (a._x > front), dark)
