"""
La pizza de l'énigme 6, et sa table.

    table = Prop(on_floor(tablee()))     la table et sa nappe à carreaux ; la pizza se pose à la hauteur MIDDLE
    pizza = Pizza(y=...)                 entière, vue d'en haut, un peu de biais ; x, y : son milieu
    pizza.act(2.0, cuts=10)              se coupe, du milieu vers le bord, un trait après l'autre
    pizza.act(0.3, p3=9)                 la part 3 s'avance de neuf cases ; g3=1 : elle n'est plus là
    part = pizza.piece(3)                la part 3, détachée, au même endroit : elle peut s'envoler
    pizza.choices()                      les parts qu'on a le droit de prendre : les voisines du trou
    Arrow("blue", "red")                 la flèche qui montre une part, à la couleur de celui qui joue
    cross(), small_pizza()               une croix (« pas celle-là ») ; une petite pizza, pour une bulle

Le dessus de la pizza est dans sprites/pizza.png : la croûte et les garnitures de l'illustration, à leur place. Une part est
un seul dessin : ses tranches, la croûte vue par le côté, son dessus et les deux traits qui la bordent. Un trait est centré sur
sa coupe et appartient aux deux parts qu'il sépare : posées de l'arrière vers l'avant, elles redonnent la pizza, à la case près.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
from scipy.ndimage import binary_opening

from ..atelier import Art, Prop, crisp, moved
from ..puppet import Puppet
from ..sprites import Sheet, Tiles, load, outline, runs
from ..theme import FINE, INK, PIXEL, rgb

__all__ = ["CUTS", "MIDDLE", "Pizza", "Arrow", "cross", "small_pizza", "tablee"]

CUTS = (0, 36, 45, 54, 126, 162, 216, 288, 306, 315)      # les coupes de l'illustration, en degrés
CRUST = ("#BC701C", "#8E4E10")                             # la croûte vue par le côté, sous son bord : deux pixels
CRUMB = ("#F8DFAA", "#DDAA64")                             # la mie, là où la part voisine n'est plus
CLOTH = ("#FFFFFF", "#93D6A4", "#259E55")                  # la nappe : le blanc, un fil sur deux, les deux
DUSK = (0.66, 0.64, 0.72)                                  # l'ombre de la pizza sur la nappe

NEAR, FAR = 41, 37                                         # la table : la moitié de sa largeur, devant et derrière, en pixels
FRONT, BACK = 13, 70                                       # ... et à quelle hauteur au-dessus du sol sont ces deux bords
SKIRT = 8                                                  # ce qui pend de la nappe
MIDDLE = PIXEL * (FRONT + BACK) // 2                       # le milieu de la pizza, en cases au-dessus du pied de la table

WIDE, TALL = 90, 75                                        # la moitié de la pizza, en largeur et en profondeur, en cases
THICK = PIXEL * len(CRUST)
RAISED = THICK // 2                                        # le milieu de son dessus est un peu plus haut que celui du dessin entier
UP, DOWN, SIDE = 81, 93, 99                                # la feuille où l'on dessine les parts, autour du milieu du dessus
MOST = 12                                                  # le plus grand nombre de parts
THIN = 9                                                   # la hauteur de la pizza qu'il porte au-dessus de lui, en pixels : on la voit de côté
FLATS = tuple(range(THIN, 2 * TALL // PIXEL, 3))           # entre les deux, quand il la pose


# ------------------------------------------------------------------ le dessin, à la case près

@lru_cache
def _grid() -> tuple[np.ndarray, np.ndarray]:
    """Les coordonnées de chaque case de la feuille, depuis le milieu du dessus de la pizza, y vers le haut."""
    y, x = np.mgrid[0:UP + DOWN, 0:2 * SIDE]
    return x + 0.5 - SIDE, UP - y - 0.5


@lru_cache
def _whole() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """La pizza sans coupe, sur la feuille : son dessus, la forme de ce dessus, et le reste (la croûte de côté, le contour)."""
    top = np.zeros((UP + DOWN, 2 * SIDE, 4), np.uint8)
    top[UP - TALL:UP + TALL, SIDE - WIDE:SIDE + WIDE] = load("pizza")
    lid, side = top[..., 3] > 0, np.zeros_like(top)
    for k in reversed(range(len(CRUST))):
        side[moved(lid, 0, PIXEL * (k + 1))] = (*rgb(CRUST[k]), 255)
    side[outline(lid | (side[..., 3] > 0), PIXEL)] = (*rgb(INK), 255)
    side[lid] = 0
    return top, lid, side


class _Slit:
    """Une coupe, du milieu au bord : son trait, et la tranche qu'on verrait dessous si la part de devant n'était plus là."""

    def __init__(self, angle: float):
        a = np.radians(angle)
        (x, y), (_, lid, _) = _grid(), _whole()
        self.end = np.array([WIDE * np.cos(a), TALL * np.sin(a)])
        self.long = float(np.hypot(*self.end))
        self.along = (x * self.end[0] + y * self.end[1]) / self.long
        across = np.abs(y * self.end[0] - x * self.end[1]) / self.long
        self.cut = lid & (self.along > -0.5) & (self.along < self.long + PIXEL) & (across <= PIXEL / 2)
        self.near = (self.along > -PIXEL) & (self.along < self.long - 1) & (across <= PIXEL + 0.5)
        self.line = self.cut.copy()
        if self.end[1] < -4:                              # devant, le trait descend le long de la croûte
            column = int(round(WIDE + PIXEL + self.end[0] - PIXEL / 2)) - WIDE - PIXEL + SIDE
            row = UP - TALL + int(TALL - self.end[1])
            self.line[row - PIXEL:row + THICK, column:column + PIXEL] = True

    def ink(self) -> np.ndarray:
        """Le trait tout seul."""
        return np.where(self.cut[..., None], np.array((*rgb(INK), 255), np.uint8), np.uint8(0))

    def gap(self, step) -> float:
        """L'écart, en cases, que laisse le long de cette coupe une part décalée de `step`."""
        return abs(step[0] * self.end[1] - step[1] * self.end[0]) / self.long

    def face(self) -> tuple[np.ndarray, np.ndarray]:
        """La tranche de la pizza, sous ce trait, et sa forme : la mie, et la croûte au bout."""
        page, body = np.zeros((*self.cut.shape, 4), np.uint8), np.zeros_like(self.cut)
        crust = self.along > self.long - 5 * PIXEL
        for k in reversed(range(len(CRUMB))):
            band = np.any([moved(self.cut, 0, t) for t in range(1 + PIXEL * k, 1 + PIXEL * (k + 1))], axis=0)
            page[band], page[band & crust] = (*rgb(CRUMB[k]), 255), (*rgb(CRUST[k]), 255)
            body |= band
        return page, body & ~self.line


def _turned(x, y, angle: float) -> np.ndarray:
    """À combien de degrés d'une direction est chaque point, de -180 à 180."""
    return (np.degrees(np.arctan2(y / TALL, x / WIDE)) - angle + 180) % 360 - 180


class _Slicing:
    """Une façon de couper la pizza : ses coupes, dans l'ordre des angles, et le dessin de chaque part."""

    def __init__(self, cuts: tuple):
        self.cuts, self.n = cuts, len(cuts)
        self.slits = [_Slit(angle) for angle in cuts]
        middles = [self.middle(k) for k in range(self.n)]
        self.ways = [np.array([np.cos(a), TALL / WIDE * np.sin(a)]) for a in np.radians(middles)]    # par où chaque part s'écarte
        self.order = sorted(range(self.n), key=lambda k: -self.ways[k][1])                           # de l'arrière vers l'avant
        self.pieces = [self.piece(k) for k in range(self.n)]

    def middle(self, k: int) -> float:
        """L'angle du milieu de la part k, en degrés."""
        return self.cuts[k] + self.width(k) / 2

    def width(self, k: int) -> float:
        """L'angle de la part k, en degrés : 360 pour une pizza entière."""
        return (self.cuts[(k + 1) % self.n] - self.cuts[k]) % 360 or 360.0

    def owner(self, x, y) -> np.ndarray:
        """À quelle part est chaque point, d'après sa direction depuis le milieu."""
        angle = np.degrees(np.arctan2(y / TALL, x / WIDE)) % 360
        return (np.searchsorted(self.cuts, angle, side="right") - 1) % self.n

    def drawing(self, count: int) -> np.ndarray:
        """La pizza entière, avec ses `count` premières coupes."""
        top, lid, side = _whole()
        page = np.where(lid[..., None], top, side)
        for slit in self.slits[:count]:
            page[slit.line] = (*rgb(INK), 255)
        return page

    def piece(self, k: int) -> np.ndarray:
        """La part k toute seule."""
        (x, y), (top, lid, side) = _grid(), _whole()
        first, last = self.slits[k], self.slits[(k + 1) % self.n]
        lines, page, square = first.line | last.line, np.zeros_like(top), np.ones((PIXEL, PIXEL))
        # Son dessus ; au bord, pas de miette plus fine qu'un pixel
        flesh = lid & (self.owner(x, y) == k) & ~lines
        flesh &= binary_opening(flesh, square) | ((x / WIDE) ** 2 + (y / TALL) ** 2 < 0.7)
        # La croûte de côté : un morceau du bord de devant est à la part juste au-dessus de lui
        rim = np.where(y > 0, y, -TALL * np.sqrt(np.clip(1 - (x / WIDE) ** 2, 1e-6, 1)))
        wall = (side[..., 3] > 0) & (side[..., :3] != rgb(INK)).any(-1) & (self.owner(x, rim) == k) & ~lines
        wall &= binary_opening(wall, square)
        page[flesh], page[wall] = top[flesh], side[wall]
        edge = outline(flesh | wall, PIXEL) & ~first.near & ~last.near
        # Ses tranches : on voit celles qui sont tournées vers nous, sous le trait de droite ou celui de gauche
        for slit, way in ((first, 1), (last, -1)):
            if way * slit.end[0] > 0.3 * slit.long:                   # une coupe presque debout ne montre que son trait
                face, body = slit.face()
                body &= ~flesh & ~wall & ~lines
                page[body] = face[body]
                edge |= outline(body, PIXEL)
        page[lines | edge & (page[..., 3] == 0)] = (*rgb(INK), 255)
        page[~binary_opening(page[..., 3] > 0, np.ones((2, 2)))] = 0
        return page

    @property
    def seams(self) -> dict[int, np.ndarray]:
        """Au bout de certaines coupes, les quelques cases de contour qui manquent quand les deux parts se touchent."""
        whole, seen = self.drawing(self.n), np.any([piece[..., 3] > 0 for piece in self.pieces], axis=0)
        gaps = (whole[..., 3] > 0) & ~seen
        near = np.argmin([np.where(slit.along > 0, np.abs(_turned(*_grid(), angle)), np.inf) for slit, angle in zip(self.slits, self.cuts)], axis=0)
        return {j: np.where((gaps & (near == j))[..., None], whole, 0) for j in range(self.n) if (gaps & (near == j)).any()}


@lru_cache
def _slicing(cuts: tuple) -> _Slicing:
    return _Slicing(cuts)


def _flat(tall: int, cuts=()) -> np.ndarray:
    """La pizza vue de côté, plus ou moins : son dessus n'a plus que `tall` pixels de haut. `cuts` : ses coupes, s'il y en a."""
    top = load("pizza")[1::PIXEL, 1::PIXEL]
    small = Art(top.shape[1], tall + len(CRUST))
    top = top[((np.arange(tall) + 0.5) / tall * len(top)).astype(int)]
    lid = np.zeros_like(small.on)
    lid[:tall] = top[..., 3] > 0
    for k in reversed(range(len(CRUST))):
        small.fill(moved(lid, 0, k + 1), CRUST[k], rim=0)
    small.rgb[lid], small.on[lid] = top[top[..., 3] > 0][:, :3], True
    x, y = small.w / 2, tall / 2
    for a in np.radians(cuts):
        small.fill(small.in_line([(x, y), (x + x * np.cos(a), y - y * np.sin(a))]) & lid, INK, rim=0)
    return small.image()


def _cropped(page: np.ndarray) -> tuple[np.ndarray, int, int]:
    """Le dessin sans le vide autour, et la case de son coin en bas à gauche, depuis le milieu de la pizza."""
    rows, columns = np.flatnonzero(page[..., 3].any(1)), np.flatnonzero(page[..., 3].any(0))
    r0, r1, c0, c1 = rows[0], rows[-1] + 1, columns[0], columns[-1] + 1
    return page[r0:r1, c0:c1], int(c0) - SIDE, UP - int(r1) + RAISED


# ------------------------------------------------------------------ la table

def _cloth(x: np.ndarray, y: np.ndarray, start: float = FRONT, tall: int = 3) -> np.ndarray:
    """
    Les carreaux de la nappe, de 0 à 2 (voir CLOTH) ; x depuis le milieu, y au-dessus du sol, en pixels. Ils font quatre pixels
    de côté : vus de biais sur la table, ils n'en ont plus que trois de haut.
    """
    return (np.floor(x / 4 + 0.5) % 2 == 0).astype(int) + (np.floor((y - start) / tall) % 2 == 0)


def _table_top(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Le dessus de la table, un peu plus étroit au fond, et ses carreaux ; pas de liseré : au bord, un carreau a deux pixels au moins."""
    half = NEAR + (FAR - NEAR) * (y - FRONT) / (BACK - FRONT)
    inner = np.where(np.abs(x) > half - 1, x - np.sign(x), x)
    return (y > FRONT) & (y < BACK) & (np.abs(x) < half), _cloth(inner, y)


def tablee() -> Art:
    """La table, vue d'en haut, un peu de biais : sa nappe à carreaux, qui pend devant, et ses deux pieds de devant."""
    a = Art(2 * NEAR + 2, BACK)
    x, y, hem = a._x - a.w / 2, a.h - a._y, FRONT - SKIRT
    a.fill((y < hem) & (np.abs(x) < NEAR - 1) & (np.abs(x) > NEAR - 6), "wood")
    wave = hem + np.floor((x + NEAR) / 4) % 2                         # le bas de la nappe ondule
    skirt = (y < FRONT) & (y > wave) & (np.abs(x) < NEAR)
    for part, squares, light in ((*_table_top(x, y), 1.0), (skirt, _cloth(x, y, hem, 4), 0.84)):
        a.fill(part, CLOTH[0], rim=0)
        for k, color in enumerate(CLOTH):
            a.rgb[part & (squares == k)] = (rgb(color) * light).astype(np.uint8)
    return a.tint((y < FRONT) & (y > FRONT - 1) & (np.abs(x) < NEAR), INK)


# ------------------------------------------------------------------ les marionnettes

class Pizza(Puppet):
    """
    La pizza, sur sa table. `angles` : ses coupes, en degrés, de la plus petite à la plus grande (0 : à droite) ; ses parts sont
    numérotées à partir de la première, dans le sens inverse des aiguilles d'une montre.
    """
    channels = dict(
        cuts=0.0,        # le nombre de coupes faites ; 2,5 : la troisième est à mi-chemin du bord
        tilt=1.0,        # 0 : vue de côté, au-dessus de celui qui la porte ; 1 : posée sur la table, vue d'en haut
        shown=1.0,       # 0 : pas là ; elle grandit par tiers
        hop=0.0,         # hauteur d'un petit saut
        **{f"p{k}": 0.0 for k in range(MOST)},       # de combien de cases chaque part s'avance
        **{f"g{k}": 0.0 for k in range(MOST)},       # 1 : cette part n'est plus là
    )

    def __init__(self, angles=CUTS, **pose):
        self.slicing = _slicing(tuple(angles))
        self.n = self.slicing.n
        super().__init__(**pose)

    def build(self):
        s = self.slicing
        self.spots, images = {}, {}
        self.seams = [f"s{j}" for j in s.seams]                       # la coupe j est entre les parts j - 1 et j
        for name, page in (*((f"w{k}", s.drawing(k)) for k in range(self.n + 1)), *((f"p{k}", s.pieces[k]) for k in range(self.n)),
                           *((f"s{j}", page) for j, page in s.seams.items()), *((f"l{j}", slit.ink()) for j, slit in enumerate(s.slits))):
            images[name], *self.spots[name] = _cropped(page)
        for tall in FLATS:
            for name, cuts in ((f"f{tall}", ()), (f"c{tall}", s.cuts if tall > 24 else ())):       # trop de côté, on ne voit pas les coupes
                image = images[name] = _flat(tall, cuts)
                self.spots[name] = [-image.shape[1] // 2, -image.shape[0] // 2]
        self.sheet = Sheet(images)
        self._shade = self._shadows()
        self.shadow = self.attach(Tiles(room=420), to=self.joint("cloth"))
        self.body = self.attach(Tiles(atlas=self.sheet, room=3 * self.n), to=self.joint("body"))
        self.slash = self.attach(Tiles(room=260), to="body")
        self._drawn = None

    def recall(self, note):
        super().recall(note)
        self._drawn = None

    # --- son ombre sur la nappe

    def _shadows(self) -> list[np.ndarray]:
        """
        L'ombre de chaque part sur la nappe, en pixels de la table : la lumière vient d'en haut à gauche. Toutes ensemble, elles
        font celle de la pizza entière ; et cette ombre garde les carreaux de la nappe.
        """
        a = Art(2 * NEAR + 2, BACK)
        x, y = a._x - a.w / 2, a.h - a._y
        top, squares = _table_top(x, y)
        self._squares = np.where(top, 1 + squares, 0)
        y = y - MIDDLE / PIXEL
        self._reach = np.hypot((x - 1.5) / 31, (y + 2.5) / 27.2)      # depuis le milieu de l'ombre ; 1 : son bord
        owners = [self.slicing.owner(x - 1.5 * t, y + 2.5 * t) for t in (0, 0.5, 1)]
        return [(self._reach < 1) & np.any([owner == k for owner in owners], axis=0) for k in range(self.n)]

    def _dusk(self, present, shifts, size: float = 1.0) -> list[tuple]:
        """Les rectangles de l'ombre : celle des parts présentes, décalées comme elles ; ou celle, plus petite, d'une pizza qui descend."""
        mask = self._reach < size if size < 1 else np.zeros(self._reach.shape, dtype=bool)
        for k in present:
            dx, dy = shifts[k]
            mask |= moved(self._shade[k], int(round(dx / PIXEL)), -int(round(dy / PIXEL)))
        paints = {1 + k: "#%02X%02X%02X" % tuple((rgb(color) * np.array(DUSK)).astype(int)) for k, color in enumerate(CLOTH)}
        return runs(np.where(mask, self._squares, 0), paints, corner=(-PIXEL * (NEAR + 1), PIXEL * BACK - MIDDLE))

    # --- sa pose

    def articulate(self, pose):
        s = crisp(pose.shown)
        self.bend("body", 0, (0, pose.hop), (s, s))
        cells = lambda value: int(np.round(value))
        out = tuple(cells(getattr(pose, f"p{k}")) for k in range(self.n))
        here = tuple(getattr(pose, f"g{k}") < 0.5 for k in range(self.n))
        cuts, tilt = float(np.clip(pose.cuts, 0, self.n)), float(np.clip(pose.tilt, 0, 1))
        state = out, here, round(cuts, 3), round(tilt, 3), s > 0.99
        if state == self._drawn:
            return
        self._drawn = state
        place = self._placed
        shifts = [self._step(k, out[k]) for k in range(self.n)]
        done, shadow, slash = int(np.floor(cuts + 1e-6)), [], []
        if tilt < 0.99:                                               # en l'air
            tall = THIN + tilt * (2 * TALL // PIXEL - THIN)
            quads = [place(f"{'c' if done == self.n else 'f'}{min(FLATS, key=lambda flat: abs(flat - tall))}")]
            if tilt > 0.35:
                shadow = self._dusk((), (), size=tilt)
        else:
            if all(here) and not any(out):
                quads = [place(f"w{done}")]
                if done < self.n and cuts - done > 0.02:
                    slash = self._slash(done, cuts - done)
            else:
                quads = [place(f"p{k}", *shifts[k]) for k in self.slicing.order if here[k]]
                still = [here[k] and not out[k] for k in range(self.n)]
                quads += [place(seam) for seam in self.seams if still[int(seam[1:])] and still[int(seam[1:]) - 1]]
                quads += self._thick(here, shifts)
            if s > 0.99:
                shadow = self._dusk([k for k in range(self.n) if here[k]], shifts)
        self.shadow.lay(shadow)
        self.body.lay(quads)
        self.slash.lay(slash)

    def _placed(self, name: str, dx: int = 0, dy: int = 0) -> tuple:
        """Un dessin de la planche, à sa place dans la pizza, ou décalé."""
        (x, y), (w, h) = self.spots[name], self.sheet[name].size
        return x + dx, y + dy, x + dx + w, y + dy + h, self.sheet[name]

    def _step(self, k: int, far: float) -> tuple[int, int]:
        """Le décalage d'une part qui s'est avancée de `far` cases, vers l'extérieur."""
        dx, dy = far * self.slicing.ways[k]
        return int(np.round(dx)), int(np.round(dy))

    def _thick(self, here, shifts) -> list[tuple]:
        """Entre deux parts qui viennent à peine de s'écarter, un seul trait épais plutôt qu'un liseré de mie en pointillés."""
        quads = []
        for j, slit in enumerate(self.slicing.slits):
            (ax, ay), (bx, by) = shifts[j - 1], shifts[j]
            if here[j] and here[j - 1] and 1 < slit.gap((bx - ax, by - ay)) < 4.6:
                quads.append(self._placed(f"l{j}", int(np.round((ax + bx) / 2)), int(np.round((ay + by) / 2))))
        return quads

    def _slash(self, k: int, done: float) -> list[tuple]:
        """Une coupe en train de se faire : le trait avance, et son bout brille."""
        slit = self.slicing.slits[k]
        far = done * (slit.long + 2 * PIXEL)
        labels = np.where(slit.line & (slit.along < far), np.where(slit.along > far - 7 * PIXEL, 2, 1), 0)
        return runs(labels, {1: INK, 2: "#FFFFFF"}, px=1, corner=(-SIDE, UP + RAISED))

    # --- ses parts

    def spot(self, k: int, far: float = 0.62) -> np.ndarray:
        """Un point de la part k, dans la scène : sur son axe, à cette part du rayon."""
        dx, dy = far * WIDE * self.slicing.ways[k]
        out = self._step(k, self.value(f"p{k}"))
        return np.array([self.value("x") + (dx + out[0]) * FINE, self.value("y") + (dy + out[1] + RAISED) * FINE, 0])

    def piece(self, k: int) -> Prop:
        """La part k, toute seule, exactement où elle est dans la pizza ; son point d'attache est en son milieu."""
        image, x, y = _cropped(self.slicing.pieces[k])
        far = 0.62 * WIDE * self.slicing.ways[k]
        cx, cy = int(np.round(far[0])), int(np.round(far[1])) + RAISED
        h, w = image.shape[:2]
        sheet = Sheet({"part": image}, width=w + 1)
        out = self._step(k, self.value(f"p{k}"))
        drawing = Tiles([(x - cx, y - cy, x - cx + w, y - cy + h, sheet["part"])], atlas=sheet)
        return Prop(drawing, x=self.value("x") + (cx + out[0]) * FINE, y=self.value("y") + (cy + out[1]) * FINE)

    def choices(self) -> list[int]:
        """Les parts qu'on a le droit de prendre : toutes au premier coup, puis les voisines du trou."""
        gone = {k for k in range(self.n) if self.value(f"g{k}") > 0.5}
        return [k for k in range(self.n) if k not in gone and (not gone or {(k - 1) % self.n, (k + 1) % self.n} & gone)]


class Arrow(Puppet):
    """
    La flèche qui montre une part, comme le curseur d'un jeu : à la couleur de celui qui choisit. Sa pointe est en (x, y) ; elle
    bat doucement. `who` : 0 pour la première couleur, 1 pour la seconde.
    """
    channels = dict(shown=0.0, who=0.0)

    def __init__(self, *paints, **pose):
        self.paints = paints
        super().__init__(**pose)

    def build(self):
        images = {}
        for k, paint in enumerate(self.paints):
            a = Art(13, 13)
            a.poly([(3, 0), (10, 0), (10, 5), (13, 5), (13, 7), (6.5, 13), (0, 7), (0, 5), (3, 5)], "#FFFFFF", rim=0)
            a.poly([(4, 1), (9, 1), (9, 6), (12, 6), (6.5, 12), (1, 6), (4, 6)], paint)
            images[str(k)] = a.image()
        self.sheet = Sheet(images, width=128)
        self.body = self.attach(Tiles(atlas=self.sheet), to=self.joint("body"))
        self.set_z_index(12)
        self._who = None

    def recall(self, note):
        super().recall(note)
        self._who = None

    def articulate(self, pose):
        s = crisp(pose.shown)
        beat = PIXEL if self.alive and np.sin(2 * np.pi * self.clock / 0.9) > 0 else 0
        self.bend("body", 0, (0, beat * FINE), (s, s))
        who = int(np.clip(round(pose.who), 0, len(self.paints) - 1))
        if who != self._who:
            self._who = who
            w, h = self.sheet[str(who)].size
            self.body.lay([(-(w // 2), 0, w - w // 2, h, self.sheet[str(who)])])


def cross() -> Tiles:
    """Une croix : « pas celle-là »."""
    a = Art(13, 13)
    a.fill(a.in_line([(2.5, 2.5), (10.5, 10.5)], 5.2) | a.in_line([(10.5, 2.5), (2.5, 10.5)], 5.2), "#FFFFFF", rim=0)
    a.fill(a.in_line([(2.5, 2.5), (10.5, 10.5)], 3) | a.in_line([(10.5, 2.5), (2.5, 10.5)], 3), "red")
    return a.stamp((0.5, 0.5))


def small_pizza() -> Tiles:
    """Une petite pizza, pour une bulle : « ce qu'on mange ». Sa taille compte son contour."""
    a = Art(15, 13)
    a.oval(7.5, 7, 7.5, 6, CRUST[0], rim=0).oval(7.5, 6, 7.5, 6, "#F0A33E")
    a.oval(7.5, 6, 5.5, 4.2, "#E43A2C", rim=0)
    a.dots([(4, 4), (5, 4), (4, 5), (5, 5), (9, 6), (10, 6), (9, 7), (10, 7), (6, 8), (7, 8)], "#960F0B")
    a.dots([(8, 3), (9, 3), (8, 4), (9, 4), (3, 7), (4, 7), (11, 5)], "#FFE6AC")
    drawing = a.stamp((0.5, 0.5))
    drawing.wide, drawing.top, drawing.low = drawing.wide + 2 * PIXEL, drawing.top + PIXEL, drawing.low - PIXEL
    return drawing
