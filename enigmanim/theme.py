"""
Le style : la grille et les couleurs. Rien d'autre.

Tout est posé sur une grille de cases fixées au monde : une case mesure FINE unités de manim, et un « pixel » du dessin en
fait trois (PIXEL). Les contours noirs ont partout cette épaisseur ; les cases plus fines servent aux yeux, à l'écriture et
aux petits mouvements.

Chaque couleur vient avec cinq teintes : reflet, clair, couleur, ombre, ombre forte. Le bord du haut d'un dessin prend le
reflet, celui de gauche le clair, celui de droite et celui du bas les ombres.
"""
from __future__ import annotations

import numpy as np

from manimlib.utils.color import color_to_rgb

__all__ = ["FINE", "PIXEL", "INK", "COLORS", "TONES", "tones"]

FINE = 1 / 22                            # une case, en unités de la scène
PIXEL = 3                                # un pixel du dessin, en cases

INK = "#060608"                          # les contours et les écritures
WHITE = "#FDFDFD"
CREAM = "#FEF3D4"                        # le fond des bulles
TAN = "#F2D6AA"                          # ... et leurs coins à l'ombre
MARK = "#FFD85A"                         # le surligneur, les étincelles
LIPS = "#C81E30"
GRASS_SHADE = ("#083E0A", "#11530F")     # l'ombre des personnages sur l'herbe : sous les pieds, puis son bord
STREET = ("#B4BBC7", "#9DA5B3", "#868E9D", "#737B8A", "#616877")               # les rues, de la plus claire à la plus foncée

shade: tuple[str, str] = GRASS_SHADE     # la même, sur le sol du décor en cours : c'est lui qui la règle (niveaux.Level)

TONES: dict[str, tuple[str, ...]] = {
    "blue": ("#42ACFE", "#1C91FF", "#027AF5", "#0161DD", "#004CC2"),
    "red": ("#FE6A40", "#FD462C", "#FE2620", "#DD050B", "#B40107"),
    "green": ("#C8F53C", "#86E225", "#5CCB1E", "#13923A", "#04702F"),
    "forest": ("#5CCB1E", "#2BA836", "#0C8A34", "#04702F", "#03561F"),
    "dirt": ("#EE8240", "#DB652A", "#C2511F", "#943616", "#6A220C"),
    "wood": ("#F0A050", "#D67F34", "#B65E20", "#8E4012", "#6A2A0A"),
    "darkwood": ("#B4703A", "#96562A", "#7A3F1C", "#5E2C12", "#431C0A"),
    "gold": ("#FFF6A0", "#FFE24A", "#FFC81E", "#F09A08", "#C46C04"),
    "yellow": ("#FFF49A", "#FFE85C", "#FFD82A", "#F5AC0C", "#CE7E06"),
    "orange": ("#FFC45C", "#FFA62A", "#FF8C0A", "#E46C00", "#B84E00"),
    "cream": ("#FFFDF0", "#FFF8E0", "#FEF3D4", "#F2D6AA", "#D8AE7C"),
    "paper": ("#FFFFFF", "#FFFDF4", "#FFF8E4", "#EBD9B8", "#CDB48A"),
    "white": ("#FFFFFF", "#FFFFFF", "#F6FBFF", "#C6DAEC", "#98B4CE"),
    "stone": ("#D4DCE6", "#B4BFCE", "#94A1B4", "#6C7990", "#4C566C"),
    "slate": ("#8494AE", "#667694", "#4C5A78", "#364260", "#242C46"),
    "steel": ("#FFFFFF", "#DCE6F0", "#B4C2D2", "#7E8FA6", "#566680"),
    "iron": ("#7C8496", "#5C6476", "#424858", "#2E323E", "#1E212A"),
    "sea": ("#8CE4FE", "#4CC0FA", "#1E96F0", "#0E6CD4", "#084CAE"),
    "sand": ("#FFF0B0", "#FFE08A", "#F8CC66", "#E0A444", "#B87C2C"),
    "purple": ("#D48CFA", "#B45CEE", "#9434DA", "#7020B2", "#501288"),
    "pink": ("#FFB4D8", "#FF8CC2", "#F85CA4", "#D83484", "#A81C62"),
    "teal": ("#6CECD0", "#34D2B4", "#12B498", "#068A7C", "#04665E"),
    "navy": ("#5C7CD8", "#3C58BA", "#26409C", "#182C78", "#0E1C56"),
    "leather": ("#D89A5C", "#B87A3E", "#965A28", "#6E3E18", "#4C280E"),
    "brick": ("#F08A50", "#D9642A", "#BE4E20", "#8E3214", "#62200A"),
    "tomato": ("#FF8A5C", "#F85838", "#E83426", "#BC1816", "#8C0A0E"),
    "glass": ("#FFFFFF", "#E0FAFF", "#B4E8F8", "#84C8E4", "#5CA4C8"),
}
COLORS = {name: shades[2] for name, shades in TONES.items()}       # la couleur seule

_MADE: dict[str, tuple[str, ...]] = {}
_BYTES: dict[str, np.ndarray] = {}


def rgb(color: str) -> np.ndarray:
    """Une couleur en trois octets."""
    if color not in _BYTES:
        _BYTES[color] = np.round(255 * np.asarray(color_to_rgb(color))).astype(np.uint8)
    return _BYTES[color]


def _mixed(a: str, b: str, k: float) -> str:
    c = np.round((1 - k) * rgb(a).astype(float) + k * rgb(b).astype(float)).astype(int)
    return "#%02X%02X%02X" % tuple(c)


def tones(color) -> tuple[str, ...]:
    """Les cinq teintes d'une couleur : un nom de TONES, un code « #RRGGBB », ou déjà cinq teintes."""
    if isinstance(color, (tuple, list)):
        return tuple(color)
    if color in TONES:
        return TONES[color]
    if color not in _MADE:
        same = [shades for shades in TONES.values() if shades[2].lower() == color.lower()]
        _MADE[color] = same[0] if same else (_mixed(color, "#FFFFFF", 0.42), _mixed(color, "#FFFFFF", 0.18), color,
                                             _mixed(color, "#000818", 0.18), _mixed(color, "#000818", 0.36))
    return _MADE[color]
