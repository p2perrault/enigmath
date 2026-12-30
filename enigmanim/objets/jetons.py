"""
Les jetons sur la ligne (énigme 5).

    view = CasinoTable()                       la table de casino et sa ligne de cases, vues de face
    view.act(1.6, grid=1, **view.GRILLE)       la caméra tourne, et la ligne devient une grille

    row = Row()                                ce qui se passe sur la ligne
    row.act(0.8, c0=1, c3=2)                   le professeur pose un jeton sur la case 0, deux sur la case 3
    row.frame(0, 3)                            un cadre jaune autour des cases 0 à 3
"""
from __future__ import annotations

import numpy as np
from scipy.ndimage import binary_dilation, binary_erosion, label

from manimlib.utils.rate_functions import linear

from ..atelier import Art
from ..engine import put_on_layer
from ..pixelfont import text_quads
from ..puppet import Act, Puppet
from ..sprites import Sheet, Tiles, runs
from ..theme import FINE, INK, rgb

__all__ = ["CasinoTable", "Row"]

RED = ("#FF6A5A", "#F0383C", "#D8141E", "#AE0A12", "#7E060A")             # leur tranche, du bord éclairé au bord à l'ombre
WHITE = ("#FFFFFF", "#FFFFFF", "#FFFFFF", "#D5DAE8", "#AEB6CC")
FELT = ("#2BA560", "#218F52", "#187A45", "#136236")                       # le tapis vert, de plus en plus loin de la lampe ; à l'ombre d'une pile
WOOD = ("#8A4A20", "#C47A38", "#E8A85C")                                  # le bord de la table : ombre, couleur, reflet


class Row(Puppet):
    """
    Ce qui se passe sur la ligne quand on est devant la table (CasinoTable.FACE) : les numéros imprimés sous les cases, les piles de
    jetons, les cadres jaunes autour des cases choisies. Même origine que la table : le milieu du cadrage.

    Un canal par case pour sa pile : c0, c1... et cm1, cm2... à gauche de zéro. Un jeton arrive de la main du professeur, en
    cloche, et y repart (canaux handx, handy : la main, en cases). `labels=1` : les numéros, de la case `first` à la case `last`.
    """
    CELLS = range(-6, 10)
    SIDE, ZERO, FOOT = 45, -112, -69           # la largeur d'une case ; le milieu de la case 0 et le rang où se posent les jetons
    WIDE, THICK, ARC, MOST = 11, 3, 3, 11      # un jeton, en pixels ; la plus haute pile
    PRINT = -118                               # la ligne d'écriture de ce qui est imprimé sous les cases
    NAMES = (("A", "B"), ("P", "Q"))           # les noms des deux actions (canal `names`)
    channels = dict(labels=0.0, powers=0.0, names=0.0, first=-2.0, last=7.0, handx=-130.0, handy=14.0,
                    **{f"{n}{k}": 0.0 for k in "ab" for n in ("win", "lo", "hi")},
                    **{f"c{i}".replace("-", "m"): 0.0 for i in range(-6, 10)})

    @staticmethod
    def key(i: int) -> str:
        return f"c{i}".replace("-", "m")

    def build(self):
        w, n = self.WIDE, self.MOST
        tall = n * self.THICK + 2 * self.ARC
        pile = dict(n=n, thick=np.full(n, self.THICK), left=np.zeros(n + 1, int), right=np.full(n + 1, w), foot=tall - self.ARC, arc=self.ARC)
        images = {str(k): tower(pile, k, w, tall).image() for k in range(1, n + 1)}
        self.sheet = Sheet(images, width=400)
        self.windows = self.attach(Tiles(room=40))
        self.prints = self.attach(Tiles(room=500))
        self.chips = self.attach(Tiles(atlas=self.sheet, room=20))
        self.flying = put_on_layer(self.attach(Tiles(atlas=self.sheet, room=20)), 14)         # devant les formules
        self.tall = tall
        self._printed = None

    def _chip(self, x: float, y: float, k: int) -> tuple:
        """Les k jetons d'une pile, le pied au rang y, centrés sur la colonne x."""
        w, h = self.sheet[str(k)].size
        x0, y0 = int(round(x)) - w // 2, int(round(y)) - 3 * self.ARC - 3
        return x0, y0, x0 + w, y0 + h, self.sheet[str(k)]

    def articulate(self, pose):
        quads, flying = [], []
        for i in self.CELLS:
            n = max(getattr(pose, self.key(i)), 0)
            full = int(np.floor(n + 1e-3))
            x, y = self.ZERO + self.SIDE * i, self.FOOT
            if full:
                quads.append(self._chip(x, y, min(full, self.MOST)))
            left = n - full
            if left > 0.02:                                                    # il vole, de la main à la pile
                top = y + 3 * self.THICK * full
                flying.append(self._chip(pose.handx + (x - pose.handx) * left, pose.handy + (top - pose.handy) * left ** 1.5
                                         + 45 * left * (1 - left), 1))
        self.chips.lay(quads)
        self.flying.lay(flying)
        frames = []
        for k in "ab":
            if getattr(pose, f"win{k}") > 0.5:
                x0 = int(np.floor(self.ZERO + self.SIDE * (getattr(pose, f"lo{k}") - 0.5)))             # juste autour du trait des cases
                x1 = int(np.floor(self.ZERO + self.SIDE * (getattr(pose, f"hi{k}") + 0.5))) + 3
                y0, y1 = self.FOOT - 18, self.FOOT + 12
                for grow, color in ((3, INK), (0, "#FFD82A")):
                    for a, b, c, d in ((x0 - 3, y0 - 3, x1 + 3, y0), (x0 - 3, y1, x1 + 3, y1 + 3), (x0 - 3, y0, x0, y1), (x1, y0, x1 + 3, y1)):
                        frames.append((a - grow, b - grow, c + grow, d + grow, color))
        self.windows.lay(frames)
        middles = tuple(round((getattr(pose, f"lo{k}") + getattr(pose, f"hi{k}")) / 2, 2) if getattr(pose, f"win{k}") > 0.5 else None
                        for k in "ab")
        state = (pose.labels > 0.5, pose.powers > 0.5, int(round(pose.names)), middles if pose.names > 0.5 else (),
                 round(pose.first), round(pose.last))
        if state != self._printed:
            self._printed = state
            texts = []
            if state[0]:                                                       # sous chaque case : son numéro, ou la puissance de X qui va avec
                texts = [(i, str(i) if not state[1] else ("1", "X")[i] if i < 2 else f"X^{i}")
                         for i in range(max(state[4], 0 if state[1] else -99), state[5] + 1)]
            elif state[2]:                                                     # ou, sous chaque cadre, le nom de son action
                texts = [(i, name) for i, name in zip(middles, self.NAMES[state[2] - 1]) if i is not None]
            quads = []
            for i, text in texts:
                signs, wide, top, low, _ = text_quads(text, "#E4FBEC")
                x, y = int(round(self.ZERO + self.SIDE * i)), self.PRINT
                quads += [(x0 + x, y0 + y, x1 + x, y1 + y, c) for sign in signs for x0, y0, x1, y1, c in sign]
            self.prints.lay(quads)

    def recall(self, note):
        super().recall(note)
        self._printed = None

    def spot(self, i: float, up: float = 0.0) -> np.ndarray:
        """Le milieu de la case i, dans la scène ; `up` : tant de cases au-dessus."""
        return np.array([self.value("x") + (self.ZERO + self.SIDE * i) * FINE, self.value("y") + (self.FOOT + up) * FINE])

    def frame(self, lo: int | None, hi: int | None = None, k: str = "a", run_time: float = 0.35) -> Act:
        """Le cadre jaune `k` autour des cases lo à hi ; `frame(None)` l'enlève."""
        if lo is None:
            return self.act(run_time, **{f"win{k}": 0.0})
        if self.value(f"win{k}") < 0.5:
            self.put(f"lo{k}", lo).put(f"hi{k}", hi)
        return self.act(run_time, **{f"win{k}": 1.0, f"lo{k}": lo, f"hi{k}": hi})

    def set(self, i: int, piles, run_time: float = 0.8, lag: float = 0.06) -> Act:
        """Les piles des cases i, i + 1... deviennent celles-ci, jeton par jeton ; une case après l'autre, de `lag` en `lag`."""
        n, plan = len(piles), {}
        for j, new in enumerate(piles):
            now, first, last = self.value(self.key(i + j)), lag * j, 1 - lag * (n - 1 - j)
            if new != now:
                plan[self.key(i + j)] = [(max(first, 1e-3), now), (last, new, linear), (1, new)]
        return self.act(run_time, **plan)

    def melt(self, run_time: float = 0.9) -> Act:
        """Toutes les piles fondent sur place, jeton par jeton, de la case 0 vers les bords."""
        plan = {}
        for i in self.CELLS:
            if (n := self.value(self.key(i))) > 0:
                start = 0.6 * min(abs(i) / 5, 1)
                plan[self.key(i)] = lambda a, n=n, start=start: float(np.ceil(n * (1 - np.clip((a - start) / 0.4, 0, 1)) - 1e-6))
        return self.act(run_time, **plan)

    def clear(self, run_time: float = 0.6) -> Act:
        """Le professeur ramasse tout."""
        return self.act(run_time, **{self.key(i): [(1, 0.0, linear)] for i in self.CELLS if self.value(self.key(i)) > 0})


class CasinoTable(Puppet):
    """
    La table de casino, dessinée comme dans un jeu en « mode 7 » : le tapis, la ligne de cases, le bord de bois ; au-delà, on
    voit la salle. Au départ, on est juste devant elle. L'origine est le milieu du cadrage (160 pixels du dessin sur 90).

        view.act(1.6, grid=1, **view.GRILLE)  la caméra tourne et d'autres rangées s'ouvrent : la ligne devient une grille
        view.act(0.4, s2=1)                   un jeton tombe sur la case SPOTS[2] de la grille (dans la vue GRILLE seulement)
        view.act(0.1, fa=1)                   un cadre jaune sur la grille, autour des cases AREAS["fa"]
        view.act(1.0, lamp=-62)               la lampe se déplace au-dessus de la table

    Le tapis vient d'un lancer de rayons, au pixel.
    """
    # Les vues : la focale (son logarithme), de combien on regarde vers le bas, l'angle avec la ligne ; où tombe le milieu de la case
    # zéro, et combien de pixels y fait une case ; le point que vise l'œil ; à combien de cases de la ligne est le bord de la table
    FACE = dict(lens=np.log(1e5), down=np.degrees(np.arcsin(0.6)), turn=90, fx=42.5, fy=68.5, unit=15, mx=80, my=45, edge=18.5 / 9)
    GRILLE = dict(lens=np.log(150), down=38, turn=74, fx=36, fy=74, unit=18, mx=80, my=45, edge=40)

    ASIDE, AROUND = 50, 30                                # la feuille dépasse du cadrage d'autant, à gauche et à droite, en haut et en bas
    SPOTS = ((0, 0), (0, 1), (1, 1), (2, 1), (3, 1), (5, 0), (6, 0), (7, 0))           # où il peut y avoir un jeton, sur la grille
    AREAS = dict(fa=(0, 3, 0, 1), fb=(5, 7, 0, 0))      # les cadres jaunes de la grille : de la case i à la case i', du rang j au rang j'
    RADIUS, THICK, THIN = 0.28, 0.10, 3                   # un jeton, quand une case a un côté de 1 ; au moins trois pixels d'épaisseur
    SHADE = 0.14                                          # son ombre dépasse d'autant de son pied, vers la droite
    FALL = 9                                              # il tombe de neuf pixels : sous les formules
    LAMP = (62, ((88, 40), (120, 58)))                    # le rond de lumière de la lampe : son rang, ses deux bords, en pixels du cadrage
    LINE = 0.86                                           # le filet imprimé sur le tapis, de chaque côté de la ligne
    RAIL = 6 / 9                                          # l'épaisseur du bord de bois, au fond
    channels = {**FACE, "lamp": 0.0, "grid": 0.0, "fa": 0.0, "fb": 0.0, **{f"s{k}": 0.0 for k in range(len(SPOTS))}}

    # --- la caméra

    def _look(self, cam: dict):
        turn, down, self.focal = np.radians(180 + cam["turn"]), np.radians(cam["down"]), np.exp(cam["lens"])
        self.ahead = -np.array([np.cos(down) * np.cos(turn), np.cos(down) * np.sin(turn), np.sin(down)])
        self.right = np.array([-np.sin(turn), np.cos(turn), 0.0])
        self.up = np.cross(self.right, self.ahead)
        self.W, self.H = 160 + 2 * self.ASIDE, 90 + 2 * self.AROUND
        corner = np.array([self.ASIDE, self.AROUND], dtype=float)
        self.mid = corner + [cam["mx"], cam["my"]]
        foot = corner + [cam["fx"], cam["fy"]]
        self.eye = -(self.ahead * self.focal + self.right * (foot[0] - self.mid[0]) + self.up * (self.mid[1] - foot[1])) / cam["unit"]

    def _view(self, pose=None) -> dict:
        """Les réglages de la caméra, dans la posture `pose` ou dans celle du moment."""
        return {name: self.value(name) if pose is None else getattr(pose, name) for name in self.FACE}

    def _place(self, points) -> np.ndarray:
        """Des points de la table (x le long de la ligne, z la hauteur), en pixels de la feuille, y vers le bas."""
        d = np.asarray(points, dtype=float) - self.eye
        z = d @ self.ahead
        return np.column_stack([self.mid[0] + self.focal * (d @ self.right) / z, self.mid[1] - self.focal * (d @ self.up) / z])

    def spot(self, i: float, side: float = 0.0, up: float = 0.0) -> np.ndarray:
        """Un point de la scène, dans la vue du moment : la case i, `side` à côté du milieu de la ligne, `up` au-dessus du tapis."""
        self._look(self._view())
        x, y = self._place([[i, side, up]])[0]
        return np.array([self.value("x"), self.value("y")]) + 3 * FINE * np.array([x - self.W / 2, self.H / 2 - y])

    # --- la table

    def _ground(self, grid: float, edge: float, lamp: int, areas=()):
        """Chaque pixel de la table : sa couleur, sa couleur à l'ombre ; et l'endroit du tapis qu'on y voit."""
        X, Y = np.meshgrid(np.arange(self.W) + 0.5 - self.mid[0], self.mid[1] - np.arange(self.H) - 0.5)
        ray = self.ahead * self.focal + self.right * X[..., None] + self.up * Y[..., None]
        seen = ray[..., 2] < 0
        t = -self.eye[2] / np.where(seen, ray[..., 2], -1e-9)
        along, side = self.eye[0] + t * ray[..., 0], self.eye[1] + t * ray[..., 1]
        a = Art(self.W, self.H).rect(0, 0, self.W, self.H, FELT[0], rim=0)
        row, rounds = self.LAMP
        for (wide, high), color in zip(rounds, FELT[1:]):
            a.tint(np.hypot((a._x - self.W / 2 - lamp) / wide, (a._y - self.AROUND - row) / high) > 1, color)
        thin = np.maximum(0.035, 0.5 * np.abs(np.gradient(side, axis=0)))      # au loin, encore un pixel : il ne s'interrompt pas
        a.tint(np.abs(np.abs(side) - self.LINE) < thin, "#6FD79A")
        dark = Art(self.W, self.H).rect(0, 0, self.W, self.H, FELT[3], rim=0)
        cell, line = np.floor(along + 0.5).astype(int), np.floor(side + 0.5).astype(int)
        on, zone = np.abs(side) < 0.5 + 14 * grid ** 1.5, np.zeros((self.H, self.W), int)
        for even, color, shade in ((0, "#53516A", "#383648"), (1, "#FCEECD", "#CDB88E")):
            part = on & ((cell + line) % 2 == even)
            a.tint(part, color), dark.tint(part, shade)
        size = np.hypot(*np.diff(self._place([[i - 0.5, -0.5, 0] for i in range(40)]), axis=0).T)
        far = np.argmax(size < 5) if (size < 5).any() else 40                  # au loin, trop petites, les cases n'ont plus de trait entre elles
        zone[on] = 100 + np.minimum(cell[on], far) + 1000 * line[on]
        ink = np.zeros_like(on)
        ink[1:] |= zone[1:] != zone[:-1]
        ink[:, 1:] |= zone[:, 1:] != zone[:, :-1]
        a.tint(ink, INK), dark.tint(ink, INK)
        for i0, i1, j0, j1 in areas:                                           # les cadres jaunes, sur les traits de la grille
            inner = (np.abs(along - (i0 + i1) / 2) < (i1 - i0 + 1) / 2) & (np.abs(side - (j0 + j1) / 2) < (j1 - j0 + 1) / 2)
            ring = binary_dilation(inner)                                      # un trait jaune entre deux traits noirs, d'un pixel chacun
            for sheet in (a, dark):
                sheet.tint(binary_dilation(ring) & ~binary_erosion(inner), INK).tint(ring & ~inner, "#FFD82A")
            ink |= binary_dilation(ring) & ~binary_erosion(inner)
        beyond = (side - edge) / self.RAIL                                     # le bord de bois, puis plus rien : on voit la salle
        rail = np.floor(6 * beyond).astype(int)
        for k, color in enumerate((INK, WOOD[0], WOOD[1], WOOD[1], WOOD[2], INK)):
            a.tint(rail == k, color), dark.tint(rail == k, color)
        a.on &= beyond < 1
        return a, dark, along, side, on & ~ink & (beyond < 0)

    def _shadow(self, i: float, j: float, along, side) -> np.ndarray:
        """Les pixels de la table à l'ombre d'un jeton : son pied, étiré vers la droite."""
        x, y = along - i, side - j
        out = np.clip(x * self.right[0] + y * self.right[1], 0, self.SHADE)
        foot = self._place([[i, j, 0]])[0, 0]                                  # rien à gauche du pied : la lumière en vient
        return (np.hypot(x - out * self.right[0], y - out * self.right[1]) < self.RADIUS) & (np.arange(self.W) >= foot)

    # --- les jetons de la grille

    def _ring(self, i: float, j: float, z: float):
        """Le tour d'un jeton, à la hauteur z : son bord gauche, son bord droit, son milieu, sa demi-hauteur, en pixels."""
        turn = np.linspace(0, 2 * np.pi, 181)
        around = self._place(np.column_stack([i + self.RADIUS * np.cos(turn), j + self.RADIUS * np.sin(turn), 0 * turn + z]))
        level = self.RADIUS * self.ahead[:2] / np.hypot(*self.ahead[:2])
        front, back = self._place([[i - level[0], j - level[1], z], [i + level[0], j + level[1], z]])[:, 1]
        return around[:, 0].min(), around[:, 0].max(), (front + back) / 2, (front - back) / 2

    def _chip(self, i: float, j: float) -> Art:
        """Un jeton posé sur la case (i, j) de la grille, en pixels entiers."""
        (l0, r0, y0, b0), (l1, r1, y1, b1) = self._ring(i, j, 0), self._ring(i, j, self.THICK)
        half, middle = int(round((r0 - l0 + r1 - l1) / 4)), int((l0 + r0) / 2)
        shape = dict(n=1, thick=[max(int(round(y0 - y1)), self.THIN)], left=[middle - half] * 2, right=[middle + half] * 2,
                     foot=int(round(y0)), arc=max(int(round((b0 + 2 * b1) / 3)), 2))
        return tower(shape, 1, self.W, self.H)

    # --- la marionnette

    def build(self):
        self.page = self.attach(Tiles(room=9000))
        self._look(self.GRILLE)
        depth = lambda k: (np.array([*self.SPOTS[k], 0.0]) - self.eye) @ self.ahead
        self.order = sorted(range(len(self.SPOTS)), key=depth, reverse=True)                      # du plus lointain au plus proche
        images, self.corners, self.solid = {}, {}, {}
        for k in self.order:
            art = self._chip(*self.SPOTS[k])
            image = art.image()
            ys, xs = np.nonzero(image[..., 3])
            images[str(k)] = image[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
            self.corners[k] = -3 * (self.W // 2) + xs.min() - 3, 3 * (self.H - self.H // 2) - ys.max() + 2
            self.solid[k] = binary_dilation(art.on)
        self.sheet = Sheet(images, width=400)
        self.chips = self.attach(Tiles(atlas=self.sheet, room=len(self.SPOTS)))
        self._state = self._table = None

    def articulate(self, pose):
        grid_view = all(abs(getattr(pose, name) - value) < 1e-3 * max(abs(value), 1) for name, value in self.GRILLE.items())
        quads, laid = [], []
        for k in self.order if grid_view else ():
            n = float(np.clip(getattr(pose, f"s{k}"), 0, 1))
            if n > 0.02:
                (x, y), (w, h), spot = self.corners[k], self.sheet[str(k)].size, self.sheet[str(k)]
                y += 3 * int(round(self.FALL * (1 - n) ** 1.6))
                quads.append((x, y, x + w, y + h, spot))
                laid += [k] if n > 0.999 else []
        self.chips.lay(quads)
        areas = tuple(area for name, area in self.AREAS.items() if getattr(pose, name) > 0.5)
        table = *(round(value, 4) for value in self._view(pose).values()), round(pose.grid, 3), int(round(pose.lamp)), areas
        if (table, laid) == self._state:
            return
        self._state = table, laid
        if table != self._table:
            self._table = table
            self._look(self._view(pose))
            self.ground = self._ground(pose.grid, pose.edge, int(round(pose.lamp)), areas)
        a, dark, along, side, cells = self.ground
        seen, shade, cover = a.rgb.copy(), np.zeros_like(a.on), np.zeros_like(a.on)
        for k in laid:
            shade |= self._shadow(*self.SPOTS[k], along, side)
            cover |= self.solid[k]
        if laid:
            for lit in (True, False):                                          # ni miette de lumière contre une ombre, ni miette d'ombre
                crumbs, _ = label(cells & ~cover & (shade != lit))
                small = (np.bincount(crumbs.ravel()) <= 4)[crumbs] & (crumbs > 0)
                near, _ = label(small)
                shade[np.isin(near, np.unique(near[binary_dilation(shade) & small])) & small if lit else small] = lit
            seen[shade] = dark.rgb[shade]
        code = (seen.astype(int) @ [65536, 256, 1] + 1) * a.on                  # une étiquette par couleur ; 0 : on voit la salle
        colors, labels = np.unique(code, return_inverse=True)
        first = 0 if colors[0] == 0 else 1
        paints = {k + first: "#%06X" % (c - 1) for k, c in enumerate(colors) if c}
        self.page.lay(runs(labels.reshape(code.shape) + first, paints, corner=(-3 * (self.W // 2), 3 * (self.H // 2))))

    def recall(self, note):
        super().recall(note)
        self._state = self._table = None


def tower(pile: dict, n: int, width: int, height: int, first: int = 0) -> Art:
    """
    Les jetons `first` à `n` d'une pile : des tranches à carreaux, séparées d'un trait noir, et le dessus du dernier.
    `pile` : n, thick (l'épaisseur de chaque jeton), left, right (les bords, du pied au sommet), foot (le rang du pied), arc.
    """
    a, y, arc = Art(width, height), pile["foot"], pile["arc"]
    top = pile["right"][-1] - pile["left"][-1]
    marks = 12 if top > 26 else 10 if top > 19 else 8 if top > 13 else 6

    def column(x, y0, y1, color):                                          # de y0 (compris) à y1 (exclu)
        y0, y1 = max(y0, 0), max(min(y1, height), 0)
        if 0 <= x < width and y1 > y0:
            a.rgb[y0:y1, x], a.on[y0:y1, x] = rgb(color), True

    def bow(x0, x1):                                                       # pour chaque colonne : de combien l'arc descend, et où elle est (-1 à 1)
        u = (np.arange(x0, x1) + 0.5 - (x0 + x1) / 2) / ((x1 - x0) / 2)
        return np.round(arc * np.sqrt(np.maximum(1 - u * u, 0))).astype(int), u

    for k in range(n):
        x0, x1, tall = pile["left"][k + 1], pile["right"][k + 1], int(pile["thick"][k])
        if k >= first:
            sag, u = bow(x0, x1)
            white = np.floor(np.arcsin(np.clip(u, -1, 1)) / (np.pi / marks) + 0.5) % 2 == 0
            tone = np.select([u < -0.80, u > 0.86, u > 0.50], [1, 4, 3], 2)
            for j, x in enumerate(range(x0, x1)):
                low = y + sag[j]                                               # (deux pixels de plus vers le haut, sous le jeton suivant)
                column(x, low - tall - 2 * (k < n - 1), low, (WHITE if white[j] else RED)[tone[j]])
                if k > first:
                    column(x, low - 1, low, INK)
        y -= tall
    x0, x1 = pile["left"][n], pile["right"][n]
    sag, _ = bow(x0, x1)
    for j, x in enumerate(range(x0, x1)):
        column(x, y - sag[j], y + sag[j], RED[2])
        column(x, y - sag[j], y - sag[j] + 1, RED[0])
        column(x, y + sag[j] - 1, y + sag[j], INK)
    half, count = (x1 - x0) / 2, 10 if arc > 2 else 6                      # les encoches blanches, tout autour du dessus
    mw, mh = (4, 2) if half > 16 and arc > 7 else (3, 1) if half > 11 else (2, 1) if half > 7 else (1, 1)
    for f in range(count):
        t = 2 * np.pi * (f + 0.5) / count
        x = int(round((x0 + x1) / 2 + 0.75 * half * np.cos(t) - mw / 2))
        at = int(round(y - 0.75 * (arc - 0.5) * np.sin(t) - mh / 2))
        spots = [(x + q, at + r) for q in range(mw) for r in range(mh) if 0 <= x + q < width and 0 <= at + r < height]
        a.dots([(q, r) for q, r in spots if tuple(a.rgb[r, q]) == tuple(rgb(RED[2]))], "#FFFFFF")
    return a
