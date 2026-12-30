"""
L'image, remise au net sur la grille.

La carte graphique dessine en lisse ; puis chaque image passe par `WorldPixels`, qui relit la couleur au centre de chaque
case et la rend en carrés nets, à la taille voulue. La grille est fixée au monde, pas à l'écran : le décor ne grésille pas
quand la caméra glisse. On peut donc dessiner petit (768 × 432) et sortir en 4K : c'est la même image, en plus grand.
"""
from __future__ import annotations

import numpy as np

from .engine import WEBGPU
from .theme import FINE

__all__ = ["WorldPixels", "PixelSink"]


class WorldPixels:
    """
    À chaque image, on prend la couleur au centre de chaque case (selon le cadre de la caméra, donné par `frame()` : centre
    x, centre y, hauteur), puis chaque case devient un rectangle uni, aux bords nets. Un pixel de l'écran à cheval sur deux
    cases prend un peu des deux : les traits gardent la même épaisseur à tout zoom.
    """

    def __init__(self, width: int, height: int, frame, out: tuple[int, int] | None = None):
        self.width, self.height = width, height          # l'image qui arrive
        self.out = out or (width, height)                # celle qui sort
        self.frame = frame

    def _axis(self, center: float, extent: float, size: int, out: int, up: bool):
        """
        Sur un axe : les cases visibles, le pixel de l'image où lire chacune ; puis, pour chaque pixel à
        écrire, sa case, et la part de la suivante qu'il recouvre.
        """
        low = (center - extent / 2) / FINE               # les bords de l'image, en cases
        high = (center + extent / 2) / FINE
        first, last = int(np.floor(low)), int(np.ceil(high)) - 1
        cells = np.arange(first, last + 1)
        read = np.clip(((cells + 0.5 - low) / (high - low) * size).astype(int), 0, size - 1)
        edges = low + (high - low) * np.arange(out + 1) / out
        here = np.clip(np.floor(edges[:-1] + 1e-9).astype(int), first, last)
        share = np.clip((edges[1:] - here - 1) / (edges[1] - edges[0]), 0, 1)     # au-delà du bord droit de la case
        index = here - first
        if up:                                           # les lignes de l'image descendent, les cases montent
            read = size - 1 - read
            index, share = index[::-1], share[::-1]
        return read, index, np.round(256 * share).astype(np.uint32)

    def __call__(self, image: np.ndarray) -> np.ndarray:
        """Une image (hauteur, largeur, 3 ou 4) d'octets, sa première ligne en haut ; rend la même, au net."""
        cx, cy, tall = self.frame()
        wide = tall * self.width / self.height
        cols, col, right = self._axis(cx, wide, self.width, self.out[0], up=False)
        rows, row, above = self._axis(cy, tall, self.height, self.out[1], up=True)
        four = image.shape[2] == 4
        cells = image[rows]
        if not four:
            cells = np.dstack([cells, np.full(cells.shape[:2], 255, np.uint8)])
        cells = np.ascontiguousarray(cells).view(np.uint32)[..., 0].take(cols, axis=1)      # un point : un entier
        big = self._spread(self._spread(cells, col, right, 1), row, above, 0)
        big = big.view(np.uint8).reshape(*big.shape, 4)
        return big if four else np.ascontiguousarray(big[..., :3])

    @staticmethod
    def _spread(cells: np.ndarray, index: np.ndarray, share: np.ndarray, axis: int) -> np.ndarray:
        """Étale les cases le long d'un axe ; `share` : la part de la case suivante, en 256es."""
        big = cells.take(index, axis=axis)
        mixed = np.flatnonzero(share)
        if len(mixed):
            after = np.minimum(index[mixed] + 1, cells.shape[axis] - 1)
            blend = _blend(cells.take(index[mixed], axis=axis), cells.take(after, axis=axis),
                           share[mixed][:, None] if axis == 0 else share[mixed][None])
            if axis == 0:
                big[mixed] = blend
            else:
                big[:, mixed] = blend
        return big


def _blend(a: np.ndarray, b: np.ndarray, s: np.ndarray) -> np.ndarray:
    """Mélange deux images dont chaque point est un entier (quatre octets) : s / 256 de b. Deux octets à la fois."""
    even = np.uint32(0x00FF00FF)
    half, r = np.uint32(0x00800080), np.uint32(256) - s
    low = (((a & even) * r + (b & even) * s + half) >> np.uint32(8)) & even
    high = (((a >> np.uint32(8)) & even) * r + ((b >> np.uint32(8)) & even) * s + half) & ~even
    return low | high


class PixelSink:
    """
    Se glisse entre manim et ffmpeg, quand c'est la commande `manimgl ... -w` qui écrit la vidéo : chaque image qui passe est
    remise au net. Les octets arrivent dans l'ordre où manim les envoie, quel qu'il soit.
    """

    def __init__(self, sink, pixels: WorldPixels):
        self.sink, self.pixels = sink, pixels
        self.way = 1 if WEBGPU else -1                   # le manimgl de pip envoie ses images de bas en haut
        self.shape = (pixels.height, pixels.width, 4)
        self.size = int(np.prod(self.shape))
        self.pending = bytearray()

    def write(self, data) -> int:
        if not self.pending and len(data) == self.size:
            self._send(data)
            return len(data)
        self.pending += data
        while len(self.pending) >= self.size:
            self._send(bytes(self.pending[:self.size]))
            del self.pending[:self.size]
        return len(data)

    def _send(self, frame):
        image = np.frombuffer(frame, dtype=np.uint8).reshape(self.shape)
        self.sink.write(self.pixels(image[::self.way])[::self.way].tobytes())

    def flush(self):
        self.sink.flush()

    def close(self):
        self.sink.close()

    def __getattr__(self, name):
        return getattr(self.sink, name)
