"""
Des sprites : des petites images en pixels, posées telles quelles dans la scène. Tout ce qui est à l'image en est fait.

    Tiles(quads, atlas)     des rectangles, unis ou découpés dans une planche ; tout se compte en cases
    Sheet(images)           une planche : plusieurs petites images rangées dans un seul fichier
    load("arbre")           une image du dossier sprites/ (à retoucher dans n'importe quel éditeur de pixels)
    outline(mask, n)        le contour d'une forme, épais de n cases partout
    runs(etiquettes, ...)   une forme calculée à chaque image, en rectangles

Un rectangle s'écrit (x0, y0, x1, y1, peinture), y vers le haut ; la peinture est une couleur, ou la place
d'une image dans la planche : sheet["arbre"].
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import NamedTuple

import numpy as np
from PIL import Image

from manimlib.utils.color import color_to_rgb
from manimlib.utils.directories import get_cache_dir

from .engine import ShaderMobject, image_argument, writing
from .theme import FINE

__all__ = ["Tiles", "Sheet", "Spot", "load", "outline", "runs"]

FOLDER = Path(__file__).resolve().parent / "sprites"
CORNERS = np.array([(0, 1), (0, 0), (1, 1), (1, 0), (1, 1), (0, 0)], dtype=float)      # un rectangle : deux triangles


class Spot(NamedTuple):
    """La place d'une image dans la planche : son coin en haut à gauche, puis en bas à droite."""
    u0: float
    v0: float
    u1: float
    v1: float

    @property
    def size(self) -> tuple[int, int]:
        return int(abs(self.u1 - self.u0)), int(self.v1 - self.v0)

    def flipped(self) -> "Spot":
        """La même image, vue dans un miroir."""
        return Spot(self.u1, self.v0, self.u0, self.v1)


def load(name: str) -> np.ndarray:
    """Une image du dossier sprites/, tableau (hauteur, largeur, 4) d'octets."""
    return np.asarray(Image.open(FOLDER / f"{name}.png").convert("RGBA"))


def outline(mask: np.ndarray, n: int = 3) -> np.ndarray:
    """
    Le contour d'une forme : `n` cases partout. À chaque marche d'une diagonale, les blocs se chevauchent
    d'une case : le trait ne se casse pas.
    """
    grown = mask.copy()
    h, w = mask.shape
    for dy in range(-n, n + 1):
        for dx in range(-n, n + 1):
            if abs(dy) <= 1 or dx == 0:
                grown[max(0, dy):h - max(0, -dy), max(0, dx):w - max(0, -dx)] |= \
                    mask[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
    return grown & ~mask


def runs(labels: np.ndarray, paints: dict, px: int = 3, corner=(0, 0)) -> list[tuple]:
    """
    Une image d'étiquettes (0 : rien) en rectangles : chaque suite de pixels pareils d'un rang, les rangs identiques
    réunis. `corner` : la case de son coin en haut à gauche. Pour un dessin recalculé à chaque image.
    """
    quads, open_runs, h = [], {}, len(labels)
    cx, cy = corner
    for r in range(h + 1):
        here = {}
        if r < h:
            row = labels[r]
            cuts = np.flatnonzero(np.diff(row)) + 1
            starts, ends = np.concatenate([[0], cuts]), np.concatenate([cuts, [len(row)]])
            here = {(int(a), int(b), int(row[a])): r for a, b in zip(starts, ends) if row[a]}
        for key, first in open_runs.items():
            if key not in here:
                a, b, k = key
                quads.append((cx + px * a, cy - px * r, cx + px * b, cy - px * first, paints[k]))
        open_runs = {key: open_runs.get(key, r) for key in here}
    return quads


def _file(image: np.ndarray, kind: str) -> str:
    """Range une image dans le cache, sous un nom qui dépend de son contenu."""
    key = hashlib.sha1(image.tobytes() + str(image.shape).encode()).hexdigest()
    path = Path(get_cache_dir()) / "troupe" / f"{kind}_{key}.png"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(".part.png")
        Image.fromarray(image).save(part)
        part.replace(path)
    return str(path)


class Sheet:
    """Plusieurs petites images dans un seul fichier. `sheet[nom]` donne la place d'une image."""

    def __init__(self, images: dict[str, np.ndarray], width: int = 1024):
        self.spots: dict[str, Spot] = {}
        x = y = tall = 0
        width = max([width, *(image.shape[1] + 1 for image in images.values())])
        for name, image in images.items():
            h, w = image.shape[:2]
            if x + w + 1 > width:
                x, y, tall = 0, y + tall + 1, 0
            self.spots[name] = Spot(x, y, x + w, y + h)
            x, tall = x + w + 1, max(tall, h)
        page = np.zeros((y + tall + 1, width, 4), dtype=np.uint8)
        for name, image in images.items():
            u0, v0, u1, v1 = (int(v) for v in self.spots[name])
            page[v0:v1, u0:u1] = image
        self.path = _file(page, "planche")

    def __getitem__(self, name: str) -> Spot:
        return self.spots[name]

    def __contains__(self, name: str) -> bool:
        return name in self.spots


class Tiles(ShaderMobject):
    """
    Des rectangles dessinés d'un seul coup, les derniers par-dessus. Un mobject ordinaire (shift, scale, FadeIn...), mais
    pas un VMobject : on les réunit avec `Group`.

    room     le nombre de rectangles qu'il pourra y avoir (`lay` en change à volonté, jusque-là)
    """
    shader = "tiles"
    data_dtype = np.dtype([
        ("point", np.float32, (3,)),
        ("uv", np.float32, (2,)),
        ("texel", np.float32, (2,)),
        ("rgb", np.float32, (3,)),
        ("opacity", np.float32, (1,)),
    ])

    def __init__(self, quads=(), atlas: Sheet | None = None, room: int = 1, **kwargs):
        self.room = max(room, len(quads), 1)
        self.used = 0
        self.quads = []
        path = atlas.path if atlas else _file(np.full((1, 1, 4), 255, np.uint8), "uni")
        super().__init__(**image_argument("Atlas", path), **kwargs)
        with writing(self) as data:
            data["opacity"][:] = 1
        self.lay(quads, at=(0, 0))

    def init_data(self, length: int = 6):
        super().init_data(6 * self.room)

    def init_colors(self):
        pass

    def set_color(self, color, opacity=None, recurse=True):
        return self

    def set_opacity(self, opacity, recurse: bool = True):
        with writing(self) as data:
            data["opacity"][:] = opacity
        return self

    def get_opacity(self) -> float:
        return float(self.data["opacity"][0, 0])

    def fade(self, darkness=0.5, recurse=True):
        return self.set_opacity(1 - darkness)

    def lay(self, quads, at=None):
        """
        Pose ces rectangles à la place des précédents. Dans une marionnette, ils suivent leur
        articulation ; ailleurs, `at` donne l'endroit de la scène où tombe la case (0, 0).
        """
        if at is None and quads == self.quads:
            return self                                   # rien n'a changé
        n = len(quads)
        if n > self.room:
            raise ValueError(f"Tiles : {n} rectangles, mais room={self.room}")
        self.used, self.quads = n, list(quads)
        low, high = np.zeros((self.room, 2)), np.zeros((self.room, 2))
        first, last = np.full((self.room, 2), -1.0), np.full((self.room, 2), -1.0)
        rgb = np.zeros((self.room, 3))
        for i, (x0, y0, x1, y1, paint) in enumerate(quads):
            low[i], high[i] = (x0, y0), (x1, y1)
            if isinstance(paint, Spot):
                first[i], last[i] = (paint.u0, paint.v1), (paint.u1, paint.v0)       # le bas, puis le haut
            else:
                rgb[i] = _share(paint)
        if 0 < n < self.room:                             # ceux qui ne servent pas : réduits à un point du premier
            low[n:] = high[n:] = low[0]
        corners = CORNERS[None]
        uv = (low[:, None] + corners * (high - low)[:, None]).reshape(-1, 2) * FINE
        texel = (first[:, None] + corners * (last - first)[:, None]).reshape(-1, 2)
        with writing(self) as data:
            data["uv"][:] = uv
            data["texel"][:] = texel
            data["rgb"][:] = np.repeat(rgb, 6, axis=0)
            if at is not None:
                data["point"][:] = np.column_stack([uv + np.asarray(at[:2], dtype=float), np.zeros(len(uv))])
        if hasattr(self, "rest_points"):
            self.rest_points = np.column_stack([uv, np.zeros(len(uv))])
        self.refresh_bounding_box()
        return self

    def moved(self, dx: float, dy: float) -> "Tiles":
        """Décale le dessin de (dx, dy) cases, dans son propre repère."""
        for name, by in (("wide", 0), ("top", dy), ("low", dy)):
            if hasattr(self, name):
                setattr(self, name, getattr(self, name) + by)
        return self.lay([(x0 + dx, y0 + dy, x1 + dx, y1 + dy, paint) for x0, y0, x1, y1, paint in self.quads], at=(0, 0))

    def compute_bounding_box(self):
        points = self.data["point"][:6 * max(self.used, 1)].astype(float)
        low, high = points.min(0), points.max(0)
        return np.array([low, (low + high) / 2, high])


_SHARES: dict[str, np.ndarray] = {}


def _share(color: str) -> np.ndarray:
    """Une couleur en trois nombres de 0 à 1."""
    if color not in _SHARES:
        _SHARES[color] = np.array(color_to_rgb(color), dtype=float)
    return _SHARES[color]
