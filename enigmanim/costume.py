"""
Le dessin d'un personnage, pièce par pièce (character.py les assemble et les fait bouger).

Sa tête, son corps et ses bras le long du corps viennent du dossier sprites/, à retoucher dans n'importe quel éditeur de
pixels. Les bras levés, les yeux et la bouche sont dessinés ici. Tout se compte en cases, depuis le sol sous ses pieds : le
torse d'un adulte va de 0 à 56, sa tête de 53 à 99.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .atelier import Art
from .sprites import Sheet, Tiles, load, outline
from .theme import INK, LIPS, PIXEL, WHITE, rgb, tones

__all__ = ["Shape", "ADULT", "CHILD", "skin_tones", "costume", "arm", "bow_tie", "face"]

# Les cinq teintes des deux personnages de l'image modèle ; les autres couleurs sont celles de theme.TONES
SKINS = {
    "blue": ("#42ACFE", "#1C91FF", "#027AF5", "#0161DD", "#004CC2"),
    "red": ("#FE6A40", "#FD462C", "#FE2620", "#DD050B", "#C80107"),
}
ARM_STEP = 15                            # les bras tournent de 15 degrés en 15 degrés
_SHEETS: dict[tuple, Sheet] = {}


@dataclass(frozen=True)
class Shape:
    """Les mesures d'un personnage, en cases."""
    body: tuple[int, int]                # la largeur et la hauteur de son corps, de sa tête, d'un bras
    head: tuple[int, int]
    arm: tuple[int, int]
    mouth: int                           # le haut de sa bouche, sous le sommet du crâne
    turn: int                            # de combien ses yeux peuvent se décaler sans sortir du visage
    reach: float                         # la moitié du cadre d'un bras tourné

    @property
    def neck(self) -> int:
        """Le bas de sa tête, au-dessus du sol : son contour et celui du corps n'en font qu'un."""
        return self.body[1] - PIXEL

    @property
    def tall(self) -> int:
        return self.neck + self.head[1]

    @property
    def shoulder(self) -> tuple[float, float]:
        """L'épaule gauche ; la droite est à 1 - x : le corps est décalé d'une demi-case."""
        return PIXEL - self.body[0] // 2 - self.arm[0] / 2, self.body[1] - self.arm[0] / 2


ADULT = Shape(body=(49, 56), head=(52, 46), arm=(19, 42), mouth=32, turn=5, reach=39)
# Un enfant : les mêmes pixels, les mêmes contours et les mêmes yeux ; la tête presque aussi grosse, sur un corps bien plus petit.
# Son image est celle d'un adulte dont on retire ces colonnes et ces rangs, là où elle est unie
CHILD = Shape(body=(43, 38), head=(48, 43), arm=(15, 27), mouth=31, turn=1, reach=31.5)
CUTS = {"tete": (np.r_[26:30], np.r_[20:23]), "corps": (np.r_[13:16, 33:36], np.r_[20:38])}


def skin_tones(color) -> tuple[str, ...]:
    return SKINS.get(color) or tones(color)


# ------------------------------------------------------------------ le corps et les bras

def costume(skin: tuple[str, ...], shape: Shape = ADULT) -> Sheet:
    """La planche d'un personnage : sa tête, son corps (et ses deux pas), ses bras à tous les angles."""
    if (skin, shape) in _SHEETS:
        return _SHEETS[skin, shape]
    drawn = "rouge" if skin == SKINS["red"] else "bleu"           # les autres : ceux du bleu, repeints
    parts = {}
    for name in ("tete", "corps", "bras_gauche", "bras_droit"):
        image = load(f"{drawn}_{name}").copy()
        if drawn == "bleu" and skin != SKINS["blue"]:
            flat = image[..., :3].astype(int)
            for old, new in zip(SKINS["blue"], skin):
                image[(np.abs(flat - rgb(old).astype(int)).max(-1) <= 3) & (image[..., 3] > 0), :3] = rgb(new)
        parts[name] = image
    if shape is CHILD:
        parts = {name: np.delete(np.delete(parts[name], cols, 1), rows, 0) for name, (cols, rows) in CUTS.items()}
    body, middle = parts["corps"], (shape.body[0] + 1) // 2
    for name, feet in (("pas_gauche", slice(0, middle)), ("pas_droit", slice(middle, None))):   # un pied levé d'un pixel
        step = body.copy()
        step[-12:-3, feet] = body[-9:, feet]
        step[-3:, feet] = 0
        parts[name] = step
    for side in ("gauche", "droit"):
        for angle in range(-120, 181, ARM_STEP):
            if angle or f"bras_{side}" not in parts:
                parts[f"{side}{angle}"] = _turned(angle, side, skin, shape)
    _SHEETS[skin, shape] = Sheet(parts)
    return _SHEETS[skin, shape]


def _turned(angle: float, side: str, skin, shape: Shape) -> np.ndarray:
    """
    Le bras tourné autour de l'épaule, redessiné en pixels de trois cases : on ne tourne pas l'image (ses carrés
    pencheraient). Il est éclairé d'en haut à gauche, comme tout le reste, quel que soit l'angle ; puis le contour.
    """
    sign = -1 if side == "gauche" else 1                 # lever le bras, c'est l'écarter du corps
    a = np.radians(angle)
    n = int(2 * shape.reach) // PIXEL
    at = (np.arange(n) + 0.5) * PIXEL - shape.reach
    dx, dy = np.meshgrid(at, at)                         # depuis l'épaule, y vers le bas
    # vu depuis le bras au repos
    x = np.cos(a) * dx - sign * np.sin(a) * dy
    y = sign * np.sin(a) * dx + np.cos(a) * dy
    half, long = shape.arm[0] / 2 - PIXEL, shape.arm[1] - shape.arm[0]        # la demi-largeur, sans le contour ; d'un bout rond à l'autre
    inside = np.hypot(x, np.maximum(np.abs(y - long / 2) - long / 2, 0)) < half + 0.1
    rim = lambda right, down: inside & ~np.roll(inside, (down, right), axis=(0, 1))
    small = np.zeros((n, n, 4), dtype=np.uint8)
    small[inside] = (*rgb(skin[2]), 255)
    for edge, paint in ((rim(1, 0), 1), (rim(-1, 0), 3), (rim(0, -1), 4), (rim(0, 1), 0)):       # gauche, droite, bas, haut
        small[edge, :3] = rgb(skin[paint])
    big = np.repeat(np.repeat(small, PIXEL, axis=0), PIXEL, axis=1)
    big[outline(big[..., 3] > 0, PIXEL)] = (*rgb(INK), 255)
    return big


def arm(sheet: Sheet, side: str, angle: float, shape: Shape = ADULT) -> tuple[list[tuple], bool]:
    """Le bras (« left » ou « right ») à cet angle ; et passe-t-il devant le corps ? (replié devant lui)"""
    near = int(np.clip(ARM_STEP * np.round(angle / ARM_STEP), -120, 180))
    if near == 0 and shape is ADULT:
        return [(-40, 14, -21, 56, sheet["bras_gauche"]) if side == "left" else (22, 14, 41, 56, sheet["bras_droit"])], False
    x, y = shape.shoulder
    x0, y0 = int(np.floor((x if side == "left" else 1 - x) - shape.reach)), int(np.floor(y - shape.reach))
    name, frame = "gauche" if side == "left" else "droit", int(2 * shape.reach)
    return [(x0, y0, x0 + frame, y0 + frame, sheet[f"{name}{near}"])], near < 0


def bow_tie() -> Tiles:
    """
    Le nœud papillon du professeur, trait noir compris ; l'origine au milieu de son bord du bas. Le carré du milieu est
    dessiné à la case près : cinq cases de côté, et le même trait de trois cases tout autour.
    """
    tie = Art(13, 7).rows(0, 0, """
kkkk.....kkkk
khhhk...khhhk
klgggkkkgggsk
klgggkkkgggsk
klgggkkkgggsk
kggsk...kgssk
kkkk.....kkkk
""", dict(h="#FFF6A0", l="#FFE24A", g="#FFC81E", s="#F09A08", k=INK))
    tie.signs += [(14, 5, 25, 16, INK), (17, 8, 22, 13, "#F0A010")]
    return tie.stamp(contour=False)


# ------------------------------------------------------------------ le visage

def face(pose, skin: str, lenses: str | None = None, speaking: bool = False, shape: Shape = ADULT) -> list[tuple]:
    """
    Les yeux et la bouche, en rectangles comptés depuis le haut de la tête, y vers le bas ; puis retournés. `skin` : la
    couleur du visage ; `lenses` : celle des verres, pour un visage à lunettes ; `speaking` : il est en train de parler.
    """
    out: list[tuple] = []

    def put(x0, y0, x1, y1, color):
        out.append((x0, shape.tall - y1, x1, shape.tall - y0, color))

    if abs(pose.turn) > 100:                                          # de dos
        return out
    turn = int(np.clip(np.round(0.4 * pose.turn), -shape.turn, shape.turn))              # les yeux restent dans le visage
    spread = 0
    if lenses:                                                        # de la place pour la monture
        turn, spread = int(np.clip(turn, -4, 4)), 1
    shut = pose.blink
    top = 2 + round(6.5 * float(np.clip(1 - pose.upper, 0, 2)))       # ce que les paupières laissent ouvert
    low = 15 - round(6.5 * float(np.clip(1 + pose.lower, 0, 2)))
    for ex in (turn - 17 - spread, turn + 1 + spread):
        ey = 12
        if lenses:
            _glasses(put, ex, ey, lenses, ex < turn)
        if low - top < 5 and pose.lower > 0.2:                        # content : deux arcs
            for x0, y0, x1, y1 in ((4, 3, 12, 6), (2, 5, 5, 9), (11, 5, 14, 9), (0, 8, 3, 12), (13, 8, 16, 12)):
                put(ex + x0, ey + y0, ex + x1, ey + y1, INK)
            continue
        if shut > 0.6 or low - top < 5:                               # fermés
            put(ex + 1, ey + 7, ex + 15, ey + 10, INK)
            continue
        for x0, y0, x1, y1 in ((4, 0, 12, 17), (2, 2, 14, 15), (0, 5, 16, 12)):
            put(ex + x0, ey + y0, ex + x1, ey + y1, INK)
        for x0, y0, x1, y1 in ((4, 2, 12, 15), (2, 5, 14, 12)):
            put(ex + x0, ey + y0, ex + x1, ey + y1, WHITE)
        w, h = (5, 7) if pose.pupil > 0.85 else (3, 5)
        px = 2 + int(np.round((12 - w) / 2 * (1 + np.clip(pose.look_x, -1, 1)) + 1e-6))
        py = 5 + (7 - h) // 2 - int(np.round(3 * np.clip(pose.look_y, -1, 1)))
        put(ex + px, ey + py, ex + px + w, ey + py + h, INK)
        lid = max(top, 7 if shut > 0.25 else 0)
        if lid > 2:                                                   # la paupière du haut descend
            put(ex, ey, ex + 16, ey + lid, lenses or skin)
            put(ex + 1, ey + lid - 2, ex + 15, ey + lid + 1, INK)
        if low < 14:                                                  # celle du bas monte
            put(ex, ey + low, ex + 16, ey + 17, lenses or skin)
            put(ex + 1, ey + low - 1, ex + 15, ey + low + 2, INK)
    y = shape.mouth + (2 if lenses else 0)
    _mouth(put, turn, y, shape.head[1] - PIXEL - y, pose, speaking)
    return out


def _glasses(put, ex: int, ey: int, lenses: str, left: bool):
    """Un verre carré du professeur, derrière son œil : la monture noire, et la branche qui file vers l'oreille."""
    put(ex - 3, ey - 3, ex + 19, ey + 20, INK)
    put(ex - 1, ey - 1, ex + 17, ey + 18, lenses)
    put(*((-25, ey + 6, ex - 3, ey + 8) if left else (ex + 19, ey + 6, 25, ey + 8)), INK)


def _mouth(put, x: int, y: int, room: int, pose, speaking: bool):
    """
    La bouche ; `x` son milieu, `y` son haut, `room` la place jusqu'au menton. Aucune au repos, comme sur le modèle. Quand il
    parle, elle suit la voix : sa hauteur, l'ouverture ; sa largeur, l'arrondi des lèvres (`pinch`, de -1 étirées à 1
    arrondies). Tous les traits ont l'épaisseur des contours.
    """
    gape = float(np.clip(pose.gape, 0, 1))
    if pose.smile > 0.5:
        if gape <= 0.10:                                              # il sourit
            put(x - 6, y + 3, x + 6, y + 6, INK)
            put(x - 9, y + 1, x - 5, y + 4, INK)
            put(x + 5, y + 1, x + 9, y + 4, INK)
            return
        w = 9 - round(3 * max(pose.pinch, 0)) if speaking else 9      # il rit, ou parle en souriant
        h = min(6 + round(5 * gape), room) if speaking else min(10, room)
        put(x - w, y, x + w, y + 4, INK)
        put(x - w + 1, y + 3, x + w - 1, y + h - 2, INK)
        put(x - w + 3, y + h - 4, x + w - 3, y + h, INK)
        put(x - w + 3, y + 3, x + w - 3, y + h - 3, LIPS)
        if h >= 9:
            put(x - w + 4, y + h - 4, x + w - 4, y + h - 2, LIPS)
        return
    if gape > 0.10:
        w = 7 + (1 if pose.pinch < -0.45 else 0) - round(2.6 * max(pose.pinch, 0))
        h = min(5 + round(7 * gape), room)
        put(x - w, y + 1, x + w, y + h - 1, INK)
        put(x - w + 1, y, x + w - 1, y + h, INK)
        put(x - w + 3, y + 3, x + w - 3, y + h - 2, LIPS)
    elif speaking:                                                    # entre deux syllabes, sa bouche se ferme sans disparaître
        w = 6 - round(2 * max(pose.pinch, 0))
        put(x - w, y + 2, x + w, y + 5, INK)
    elif pose.smile < -0.25:
        put(x - 6, y + 2, x + 6, y + 5, INK)
        put(x - 9, y + 4, x - 5, y + 7, INK)
        put(x + 5, y + 4, x + 9, y + 7, INK)
