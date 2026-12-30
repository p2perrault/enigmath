"""
L'atelier des sprites : dessiner en gros pixels, forme par forme.

    a = Art(24, 20)                          une feuille de 24 pixels sur 20 (y vers le bas)
    a.oval(12, 10, 9, 8, "red")              une boule, éclairée d'en haut à gauche
    a.rect(4, 14, 20, 18, "wood")
    a.stamp()                                le sprite, à accrocher à une marionnette

Un pixel du dessin fait trois cases de la grille. Le contour noir se fait tout seul autour de ce qui est peint, et chaque
forme est éclairée d'en haut à gauche, avec les cinq teintes de sa couleur (theme.TONES).

Les marionnettes toutes faites : Sprite (une ou plusieurs images), Prop (un dessin déjà fait), Sign (un écrit cerné de noir)
et Dots (un trajet qui se trace).
"""
from __future__ import annotations

import numpy as np
from scipy.ndimage import binary_dilation, find_objects, label

from manimlib.mobject.mobject import Group, Mobject

from .pixelfont import text_quads
from .puppet import Act, Puppet, anticipate, by, overshoot
from .sprites import Sheet, Tiles, outline
from .theme import FINE, INK, PIXEL, rgb, tones

__all__ = ["Art", "Sprite", "Prop", "Sign", "Dots", "stamp", "crisp", "stack", "row", "sign"]


def crisp(value: float) -> float:
    """Une taille arrondie au tiers : chaque pixel du dessin garde un nombre entier de cases."""
    return round(3 * value) / 3


def moved(mask: np.ndarray, dx: int, dy: int) -> np.ndarray:
    """Le masque décalé, rempli de faux."""
    out = np.zeros_like(mask)
    h, w = mask.shape
    out[max(0, dy):h - max(0, -dy), max(0, dx):w - max(0, -dx)] = \
        mask[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
    return out


class Art:
    """
    Une feuille de pixels. Les coordonnées sont en pixels du dessin, y vers le bas ; un pixel (i, j) couvre le
    carré de i à i + 1 et de j à j + 1. Toutes les méthodes rendent la feuille : elles s'enchaînent.

    paint    une couleur (cinq teintes), ou None pour effacer
    rim      l'épaisseur des bords éclairés et ombrés, en pixels ; 0 : un aplat
    edge     True : un trait noir sépare la forme de ce qui est dessous
    """

    def __init__(self, width: int, height: int):
        self.w, self.h = int(width), int(height)
        self.rgb = np.zeros((self.h, self.w, 3), dtype=np.uint8)
        self.on = np.zeros((self.h, self.w), dtype=bool)
        self.signs: list[tuple] = []                      # des traits à la case près : des rectangles, y vers le bas
        ys, xs = np.mgrid[0:self.h, 0:self.w]
        self._x, self._y = xs + 0.5, ys + 0.5

    # --- les formes, en masques

    def in_rect(self, x0, y0, x1, y1) -> np.ndarray:
        return (self._x > x0) & (self._x < x1) & (self._y > y0) & (self._y < y1)

    def in_round(self, x0, y0, x1, y1, r) -> np.ndarray:
        """Un rectangle aux coins arrondis."""
        r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
        dx = np.maximum(np.maximum(x0 + r - self._x, self._x - x1 + r), 0)
        dy = np.maximum(np.maximum(y0 + r - self._y, self._y - y1 + r), 0)
        return self.in_rect(x0, y0, x1, y1) & (np.hypot(dx, dy) <= r + 0.12)

    def in_oval(self, cx, cy, rx, ry=None) -> np.ndarray:
        ry = rx if ry is None else ry
        return ((self._x - cx) / rx) ** 2 + ((self._y - cy) / ry) ** 2 <= 1.0

    def in_poly(self, points) -> np.ndarray:
        pts = np.asarray(points, dtype=float)[:, :2]
        inside = np.zeros_like(self.on)
        for (x0, y0), (x1, y1) in zip(pts, np.roll(pts, -1, axis=0)):
            if y0 == y1:
                continue
            cross = ((y0 > self._y) != (y1 > self._y)) & (self._x < (x1 - x0) * (self._y - y0) / (y1 - y0) + x0)
            inside ^= cross
        return inside

    def in_line(self, points, width: float = 1.0) -> np.ndarray:
        """Les pixels à moins d'une demi-épaisseur d'une ligne brisée."""
        pts = np.asarray(points, dtype=float)[:, :2]
        near = np.full(self.on.shape, np.inf)
        for a, b in zip(pts, pts[1:]):
            d = b - a
            t = np.clip(((self._x - a[0]) * d[0] + (self._y - a[1]) * d[1]) / max(d @ d, 1e-9), 0, 1)
            near = np.minimum(near, np.hypot(self._x - a[0] - t * d[0], self._y - a[1] - t * d[1]))
        return near <= width / 2 + 1e-6

    # --- peindre

    def fill(self, mask, paint, rim: int = 1, edge: bool = False) -> "Art":
        """Peint un masque, avec ses bords éclairés et ombrés."""
        if paint is None:
            self.on &= ~mask
            return self
        if edge:
            around = np.zeros_like(mask)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                around |= moved(mask, dx, dy)
            around &= ~mask & self.on
            self.rgb[around] = rgb(INK)
        shades = [rgb(c) for c in tones(paint)]
        self.rgb[mask] = shades[2]
        if rim:
            up, down = mask & ~moved(mask, 0, rim), mask & ~moved(mask, 0, -rim)
            left, right = mask & ~moved(mask, rim, 0), mask & ~moved(mask, -rim, 0)
            for part, shade in ((left, 1), (right, 3), (down, 4), (up, 0)):
                self.rgb[part] = shades[shade]
        self.on |= mask
        return self

    def rect(self, x0, y0, x1, y1, paint, rim=1, edge=False):
        return self.fill(self.in_rect(x0, y0, x1, y1), paint, rim, edge)

    def round(self, x0, y0, x1, y1, r, paint, rim=1, edge=False):
        return self.fill(self.in_round(x0, y0, x1, y1, r), paint, rim, edge)

    def oval(self, cx, cy, rx, ry=None, paint="red", rim=1, edge=False):
        return self.fill(self.in_oval(cx, cy, rx, ry), paint, rim, edge)

    def poly(self, points, paint, rim=1, edge=False):
        return self.fill(self.in_poly(points), paint, rim, edge)

    def line(self, points, paint=INK, width=1.0, rim=0, edge=False):
        return self.fill(self.in_line(points, width), paint, rim, edge)

    def dots(self, points, paint=INK):
        """Des pixels isolés, un par point (colonne, rang)."""
        color = rgb(tones(paint)[2]) if not (isinstance(paint, str) and paint.startswith("#")) else rgb(paint)
        for x, y in points:
            if 0 <= int(y) < self.h and 0 <= int(x) < self.w:
                self.rgb[int(y), int(x)] = color
                self.on[int(y), int(x)] = True
        return self

    def tint(self, mask, color) -> "Art":
        """Change la couleur de pixels déjà peints, sans toucher à la forme."""
        self.rgb[mask & self.on] = rgb(color)
        return self

    def speckle(self, mask, color, share: float = 0.12, seed: int = 1, size=(1, 1)) -> "Art":
        """Des taches de `size` pixels, au hasard, sur une part du masque : de la matière."""
        rng = np.random.default_rng(seed)
        w, h = size
        cells = rng.random((self.h // h + 1, self.w // w + 1)) < share
        big = np.repeat(np.repeat(cells, h, 0), w, 1)[:self.h, :self.w]
        self.rgb[big & mask & self.on] = rgb(color)
        return self

    def rows(self, x: int, y: int, picture: str, colors: dict) -> "Art":
        """Un petit dessin donné rang par rang : un caractère par pixel, « . » pour rien."""
        for j, row in enumerate(picture.strip("\n").splitlines()):
            for i, c in enumerate(row):
                if c not in ". ":
                    self.dots([(x + i, y + j)], colors[c])
        return self

    def paste(self, other: "Art", x: int, y: int, edge: bool = False) -> "Art":
        """Pose un autre dessin par-dessus, son coin en haut à gauche en (x, y)."""
        mask, paint = np.zeros_like(self.on), np.zeros_like(self.rgb)
        x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + other.w, self.w), min(y + other.h, self.h)
        if x1 > x0 and y1 > y0:
            mask[y0:y1, x0:x1] = other.on[y0 - y:y1 - y, x0 - x:x1 - x]
            paint[y0:y1, x0:x1] = other.rgb[y0 - y:y1 - y, x0 - x:x1 - x]
        if edge:
            around = np.zeros_like(mask)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                around |= moved(mask, dx, dy)
            self.rgb[around & ~mask & self.on] = rgb(INK)
        self.rgb[mask] = paint[mask]
        self.on |= mask
        self.signs += [(a + 3 * x, b + 3 * y, c + 3 * x, d + 3 * y, color) for a, b, c, d, color in other.signs]
        return self

    def solder(self, most: int = 3) -> "Art":
        """Bouche à l'encre les miettes de décor (`most` pixels au plus) qui resteraient coincées entre deux contours."""
        free = np.pad(~binary_dilation(np.pad(self.on, 1)), 1, constant_values=True)       # ce que le contour laissera voir
        parts, count = label(free)
        for k in range(1, count + 1):
            crumb = parts == k
            if crumb.sum() <= most:
                crumb = binary_dilation(crumb)[2:-2, 2:-2] & ~self.on
                self.rgb[crumb], self.on[crumb] = rgb(INK), True
        return self

    def grown(self, left: int, top: int, right: int, low: int) -> "Art":
        """La même feuille, avec de la place en plus autour."""
        twin = Art(self.w + left + right, self.h + top + low)
        return twin.paste(self, left, top)

    # --- rendre l'image

    def image(self, contour: bool = True) -> np.ndarray:
        """L'image finie, à la case près, avec une marge d'un pixel tout autour pour le contour."""
        on = np.repeat(np.repeat(np.pad(self.on, 1), PIXEL, 0), PIXEL, 1)
        page = np.zeros((*on.shape, 4), dtype=np.uint8)
        page[on, :3] = np.repeat(np.repeat(np.pad(self.rgb, ((1, 1), (1, 1), (0, 0))), PIXEL, 0), PIXEL, 1)[on]
        page[on, 3] = 255
        if contour:
            page[outline(on, PIXEL)] = (*rgb(INK), 255)
        for x0, y0, x1, y1, paint in self.signs:
            x0, y0, x1, y1 = (max(int(v) + PIXEL, 0) for v in (x0, y0, x1, y1))
            page[y0:y1, x0:x1] = (*rgb(paint), 255)
        return page

    def stamp(self, anchor=(0.5, 0.0), contour: bool = True) -> Tiles:
        """
        Le sprite, prêt à poser. `anchor` : le point du dessin qui tombe à l'origine, en parts de sa largeur et
        de sa hauteur : (0.5, 0) le milieu de son pied, (0.5, 0.5) son centre.
        """
        return stamp(self.image(contour), anchor)


def _corner(shape, anchor, margin: int) -> tuple[int, int]:
    """La case où tombe le coin en bas à gauche d'une image, pour que son point d'accroche soit en (0, 0)."""
    h, w = shape[:2]
    x = -margin - int(np.floor(anchor[0] * (w - 2 * margin) + 0.5))
    y = -margin - int(np.floor(anchor[1] * (h - 2 * margin) + 0.5))
    return x, y


def stamp(image: np.ndarray, anchor=(0.5, 0.0), margin: int = PIXEL) -> Tiles:
    """Une image (hauteur, largeur, 4) en sprite. `margin` : les cases du contour, hors du dessin."""
    sheet = Sheet({"image": image}, width=image.shape[1] + 1)
    x, y = _corner(image.shape, anchor, margin)
    h, w = image.shape[:2]
    mob = Tiles([(x, y, x + w, y + h, sheet["image"])], atlas=sheet)
    mob.wide, mob.top, mob.low = w - 2 * margin, y + h - margin, y + margin
    return mob


# ------------------------------------------------------------------ assembler, pour une bulle ou un cadre

def stack(*parts, gap: int = 8, left: bool = False) -> Group:
    """Des écrits ou des dessins l'un sous l'autre, centrés (ou calés à gauche) : ce que contient une bulle ou un cadre."""
    wide, y = max(part.wide for part in parts), 0
    for part in parts:
        top, low = part.top, part.low
        _shift(part, (part.wide - wide) // 2 if left else 0, y - top)
        y -= top - low + gap
    group = Group(*parts)
    group.wide, group.lines = wide, 2
    group.top, group.low = max(part.top for part in parts), min(part.low for part in parts)
    return group


def row(*parts, gap: int = 8) -> Group:
    """Des écrits ou des dessins côte à côte, à la même hauteur : une petite pizza, puis « ≥ 1/2 »."""
    wide = sum(part.wide for part in parts) + gap * (len(parts) - 1)
    x = -(wide // 2)
    for part in parts:
        _shift(part, x + part.wide // 2, -((part.top + part.low) // 2))
        x += part.wide + gap
    group = Group(*parts)
    group.wide, group.lines = wide, 2
    group.top, group.low = max(part.top for part in parts), min(part.low for part in parts)
    return group


def _shift(part, dx: int, dy: int):
    """Décale un morceau d'un nombre entier de cases : un dessin, ou plusieurs déjà assemblés."""
    if isinstance(part, Tiles):
        part.moved(dx, dy)
        return
    for child in part.submobjects:
        _shift(child, dx, dy)
    part.top, part.low = part.top + dy, part.low + dy


def sign(content: str, color=None, zoom: int = 1) -> Tiles:
    """
    Un écrit cerné de noir, lisible sur n'importe quel fond : un nombre au-dessus d'un tas, un « ? »...
    Blanc (une coche reste verte), ou tout entier de la couleur donnée.
    """
    paint = tones(color)[2] if color else "#FFFFFF"
    signs, wide, top, low, _ = text_quads(content, paint)
    m, left = PIXEL, -(wide // 2)
    page = np.zeros((zoom * (top - low) + 2 * m, zoom * wide + 2 * m, 4), np.uint8)
    for x0, y0, x1, y1, own in (quad for quads in signs for quad in quads):
        page[m + zoom * (top - y1):m + zoom * (top - y0), m + zoom * (x0 - left):m + zoom * (x1 - left)] = (*rgb(paint if color else own), 255)
    page[outline(page[..., 3] > 0, m)] = (*rgb(INK), 255)
    page[_specks(page[..., 3] == 0, 2 * m)] = (*rgb(INK), 255)                      # entre deux signes serrés
    return stamp(page, (0.5, 0.5))


def _specks(empty: np.ndarray, size: int) -> np.ndarray:
    """Les petits trous d'un dessin : du vide enfermé, de moins de `size` cases de large et de haut."""
    holes, count = label(empty)
    small = np.zeros_like(empty)
    for i, (rows, cols) in enumerate(find_objects(holes, count), 1):
        inside = rows.start > 0 and cols.start > 0 and rows.stop < empty.shape[0] and cols.stop < empty.shape[1]
        if inside and rows.stop - rows.start < size and cols.stop - cols.start < size:
            small[rows, cols] |= holes[rows, cols] == i
    return small


# ------------------------------------------------------------- les marionnettes toutes faites

class Sprite(Puppet):
    """
    Un objet en sprite : une image, ou plusieurs entre lesquelles il change.

        caisse = Sprite(Art(...).rect(...))                    x, y : là où tombe son pied
        flamme = Sprite([a, b], every=0.2)                     deux images qui alternent
        porte = Sprite([fermee, ouverte]) ; porte.act(0.3, frame=1)

    frames   un Art, ou plusieurs
    anchor   le point d'accroche, en parts de la largeur et de la hauteur
    """
    channels = dict(
        shown=1.0,       # 0 : caché, 1 : en place ; il grandit par tiers, pour garder des pixels nets
        frame=0.0,       # l'image montrée
        hop=0.0,         # hauteur d'un saut
        slide=0.0,       # décalage de côté (une secousse)
    )

    def __init__(self, frames, anchor=(0.5, 0.0), every: float = 0.0, **pose):
        self.images = [art.image() for art in (frames if isinstance(frames, (list, tuple)) else [frames])]
        self.at, self.every = anchor, every
        super().__init__(**pose)

    def build(self):
        self.sheet = Sheet({str(i): image for i, image in enumerate(self.images)}, width=256)
        self.corners = [_corner(image.shape, self.at, PIXEL) for image in self.images]
        self.body = self.attach(Tiles(atlas=self.sheet), to=self.joint("body"))
        self._shown = None

    def articulate(self, pose):
        s, n = crisp(pose.shown), len(self.images)
        self.bend("body", 0, (pose.slide, pose.hop), (s, s))
        i = int(np.floor(pose.frame + 1e-6))
        i = (i + int(self.clock / self.every)) % n if self.every else int(np.clip(i, 0, n - 1))
        if i != self._shown:
            self._shown = i
            x, y = self.corners[i]
            h, w = self.images[i].shape[:2]
            self.body.lay([(x, y, x + w, y + h, self.sheet[str(i)])])

    def recall(self, note):
        super().recall(note)
        self._shown = None

    # --- ce qu'il sait faire

    def appear(self, run_time: float = 0.4) -> Act:
        self.put("shown", 0).settle()
        return self.act(run_time, shown=[(1, 1, overshoot)])

    def vanish(self, run_time: float = 0.3) -> Act:
        return self.act(run_time, shown=[(1, 0, anticipate)])

    def hop_to(self, point, run_time: float = 0.6, height: float = 0.5) -> Act:
        """Saute jusqu'à un point, en cloche."""
        return self.act(run_time, x=float(point[0]), y=float(point[1]), hop=lambda a: 4 * height * a * (1 - a))

    def shake(self, run_time: float = 0.4, width: float = 0.10) -> Act:
        return self.act(run_time, slide=lambda a: width * np.sin(6 * np.pi * a) * (1 - a))

    def bounce(self, run_time: float = 0.5, height: float = 0.3) -> Act:
        return self.act(run_time, hop=lambda a: 4 * height * a * (1 - a))


class Prop(Puppet):
    """N'importe quel dessin déjà fait (`Art.stamp()`, `stack(...)`, un écrit), en marionnette : il apparaît, saute, bouge."""
    channels = dict(shown=1.0, hop=0.0, slide=0.0)

    def __init__(self, drawing: Mobject, **pose):
        self.drawing = drawing
        super().__init__(**pose)

    def build(self):
        self.attach(self.drawing, to=self.joint("body"))

    def articulate(self, pose):
        s = crisp(pose.shown)
        self.bend("body", 0, (pose.slide, pose.hop), (s, s))

    appear, vanish, hop_to, shake, bounce = Sprite.appear, Sprite.vanish, Sprite.hop_to, Sprite.shake, Sprite.bounce


class Sign(Puppet):
    """Un écrit (ou un dessin déjà fait) cerné de noir, qui apparaît d'un coup : `Sign("27", x=2, y=1).pop()`."""
    channels = dict(shown=0.0)

    def __init__(self, content, color=None, zoom: int = 1, **pose):
        self.sign = sign(content, color, zoom) if isinstance(content, str) else content
        super().__init__(**pose)

    def build(self):
        self.attach(self.sign, to=self.joint("sign"))
        self.set_z_index(20)

    def articulate(self, pose):
        s = crisp(pose.shown)
        self.bend("sign", 0, (0, 0), (s, s))

    def pop(self, run_time: float = 0.35) -> Act:
        return self.act(run_time, shown=[(1, 1.0, overshoot)])

    def vanish(self, run_time: float = 0.25) -> Act:
        return self.act(run_time, shown=0.0)

    def bounce(self, run_time: float = 0.45, height: float = 0.3) -> Act:
        """Un petit saut : « c'est de moi qu'on parle »."""
        return self.act(run_time, y=[(0.45, by(height)), (1, by(0))])


class Dots(Puppet):
    """
    Une ligne de gros pixels le long d'un chemin (un trajet), cernée de noir, qui se trace peu à peu.

        trajet = Dots([(0, 0), (3, 1)], "red", dash=(2, 2), drawn=0)
        self.play(trajet.act(1.0, drawn=1))

    points   le chemin, en unités de la scène ; dash : (plein, vide) en pixels, pour des tirets
    """
    channels = dict(drawn=1.0, shown=1.0)

    def __init__(self, points, paint="white", dash=None, **pose):
        self.path, self.paint, self.dash = np.asarray(points, dtype=float)[:, :2], paint, dash
        super().__init__(**pose)

    def _cells(self) -> list[tuple[int, int]]:
        """Les pixels traversés, dans l'ordre."""
        p = self.path / (PIXEL * FINE)
        length = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
        t = np.arange(0, length[-1] + 0.2, 0.34)
        xs, ys = np.interp(t, length, p[:, 0]), np.interp(t, length, p[:, 1])
        cells = []
        for c in zip(np.floor(xs).astype(int), np.floor(ys).astype(int)):
            if not cells or c != cells[-1]:
                # pas d'angle droit superflu : une diagonale passe d'un coin à l'autre
                if len(cells) > 1 and abs(c[0] - cells[-2][0]) == 1 and abs(c[1] - cells[-2][1]) == 1:
                    cells.pop()
                cells.append(c)
        return cells

    def build(self):
        self.cells = self._cells()
        self.back = self.attach(Tiles(room=len(self.cells)))
        self.front = self.attach(Tiles(room=len(self.cells)))
        self._drawn = None

    def recall(self, note):
        super().recall(note)
        self._drawn = None

    def articulate(self, pose):
        n = int(round(pose.drawn * len(self.cells))) if pose.shown > 0.5 else 0
        if n == self._drawn:
            return
        self._drawn = n
        cells = [c for i, c in enumerate(self.cells[:n]) if self.dash is None or i % sum(self.dash) < self.dash[0]]
        squares = [(PIXEL * x, PIXEL * y, PIXEL * (x + 1), PIXEL * (y + 1)) for x, y in cells]
        self.front.lay([(*square, tones(self.paint)[2]) for square in squares])
        self.back.lay([(a - PIXEL, b - PIXEL, c + PIXEL, d + PIXEL, INK) for a, b, c, d in squares])
