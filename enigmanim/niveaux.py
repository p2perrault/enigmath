"""
Les niveaux : les décors, comme ceux d'un jeu de plateforme.

    self.add(Level("stagiaire", wind=0.5))     le niveau de LEVELS qui porte ce nom, derrière tout le reste

Dehors, un niveau, c'est un ciel ou une prairie, des nuages et ce qui pousse ; dedans, c'est une pièce, avec ses meubles, dont
la porte et les fenêtres laissent voir le dehors. Les places sont en cases : `x` depuis le milieu de la scène, `y` au-dessus
des pieds des personnages.
"""
from __future__ import annotations

import numpy as np

from manimlib.mobject.mobject import Group

from . import theme
from .atelier import Art
from .engine import put_on_layer
from .objets.meubles import MEUBLES, TROUS
from .puppet import Puppet
from .sprites import Sheet, Tiles, load
from .theme import FINE, GRASS_SHADE, INK, STREET, rgb

__all__ = ["Level", "INSIDE", "OUTSIDE", "LEVELS", "SHOT"]

INSIDE, OUTSIDE = -10, -20               # les couches d'une pièce et de ce qu'on voit dehors ; entre les deux, un passant
FEET = -37                               # la case du monde où sont les pieds des personnages (Character.GROUND)
BEHIND = 7                               # le bord du fond de l'herbe, au-dessus des pieds : ce qui pousse est posé là
GRASS = 220                              # dans fond.png : le rang du bord du fond de l'herbe
# Le cadrage de l'image modèle de l'énigme 1 : le milieu et la hauteur de l'image
SHOT = dict(x=-0.36 * FINE, y=37.08 * FINE, height=225.84 * FINE)
_IMAGES: dict[str, np.ndarray] = {}


def picture(name: str) -> np.ndarray:
    """L'image d'un objet : un meuble de MEUBLES, ou un fichier du dossier sprites/."""
    if name not in _IMAGES:
        image = MEUBLES[name]().image() if name in MEUBLES else load(name)
        if name == "nuage4":                              # sur le modèle, le bord droit le coupe : on le finit
            image = np.concatenate([image, load("nuage1")[:, 36:]], axis=1)
        _IMAGES[name] = image
    return _IMAGES[name]


# ----------------------------------------------------------------- les fonds, en cases

def _sized(image: np.ndarray, width: int, up: int, down: int) -> np.ndarray:
    """Le fond agrandi : le ciel se prolonge vers le haut, la terre se répète vers le bas et sur les côtés."""
    h, w = image.shape[:2]
    if up:
        image = np.concatenate([np.repeat(image[:1], up, 0), image])
    if down:
        image = np.concatenate([image, np.concatenate([image[-48:]] * (down // 48 + 1))[:down]])
    if width > w:
        first = (width // 2 - w // 2) % w                # le milieu reste au milieu
        image = image[:, (np.arange(width) - first - w * (width // w + 1)) % w]
    return image


def meadow(width: int = 1000, up: int = 100, down: int = 48) -> tuple[np.ndarray, int]:
    """La prairie de l'image modèle : ciel, collines, herbe et terre."""
    image = _sized(load("fond")[..., :3], width, up, down)
    return image, GRASS + up + BEHIND


def heaven(width: int = 1002, up: int = 100, down: int = 48, deep: int = 66) -> tuple[np.ndarray, int]:
    """Au-dessus des nuages : le ciel de l'image modèle, et tout en bas une mer de nuages, `deep` cases sous les pieds."""
    sky = load("fond")[:180, 0, :3]
    sky = sky[(sky != rgb("#71D7FD")).any(-1)]                        # sans la brume de l'horizon
    tall, feet = 306 + up + down, GRASS + up + BEHIND
    rows = np.clip((np.arange(tall) - up) * len(sky) // 290, 0, len(sky) - 1)
    image = np.repeat(sky[rows][:, None], width, axis=1)
    a, line, rng = Art(width // 3, tall // 3), (feet + deep) // 3, np.random.default_rng(3)
    for lower, size, paint in ((0, (9, 17), "#8CD6F8"), (6, (7, 14), "#B8E8FC"), (11, (6, 12), "#E4F7FF")):       # trois nappes de bosses
        mask, x = a.in_rect(0, line + lower, a.w, a.h), -6.0
        while x < a.w + 12:
            r = rng.uniform(*size)
            mask |= a.in_oval(x, line + lower + rng.uniform(-1, 2), r, 0.72 * r)
            x += 1.25 * r
        a.fill(mask, paint, rim=0)
    big, on = (np.repeat(np.repeat(v, 3, 0), 3, 1)[:tall, :width] for v in (a.rgb, a.on))
    image = image[:len(on), :on.shape[1]].copy()
    image[on] = big[on]
    return image, feet


def cliff(edge: int, height: int, width: int = 1002) -> tuple[np.ndarray, int, int]:
    """La prairie qui s'arrête au bord du vide : elle va jusqu'à la colonne `edge`, son herbe `height` cases au-dessus des pieds."""
    fond = load("fond")[GRASS:, :, :3]
    fond = np.concatenate([fond, fond[-48:], fond[-48:]])
    left = -(width // 2)
    image = np.dstack([fond[:, (np.arange(left, edge) + 282) % fond.shape[1]], np.full((len(fond), edge - left), 255, np.uint8)])
    dark = image[21:, -6:-3, :3]
    image[21:, -6:-3, :3] = (0.62 * dark).astype(np.uint8)            # la paroi, à l'ombre
    image[3:, -3:] = image[3:6, -6:-3] = (*rgb(INK), 255)             # son contour, au coin cassé
    image[:3, -6:] = 0
    return image, left, height + BEHIND


def street(width: int = 1002, up: int = 102, down: int = 99, horizon: int = 84, middle: int = 4) -> tuple[np.ndarray, int]:
    """
    Une rue, droit devant nous : la chaussée et ses trottoirs filent dans la prairie jusqu'à l'horizon, `horizon` cases au-dessus
    des pieds. À chaque rang, la chaussée s'élargit d'un pixel de chaque côté, et la rue de deux : toutes leurs marches sont égales.
    middle : de combien de pixels son milieu est décalé vers la droite.
    """
    sky = load("fond")[:GRASS, :, :3]
    sky = _sized(sky, width, up + 2, 0)                               # le ciel et les collines : un nombre entier de pixels
    a = Art(width // 3, (horizon + down) // 3)
    deep = np.floor(a._y)                                             # le rang, depuis l'horizon
    far = np.abs(np.floor(a._x) - a.w // 2 - middle)                  # la colonne, depuis le milieu de la rue
    band = lambda pace: np.floor(np.log(deep + 5) * pace).astype(int) % 2 == 0               # des bandes qui s'élargissent en venant vers nous
    ground = a.in_rect(0, 0, a.w, a.h)
    a.fill(ground, "#5CCB1E", rim=0).tint(band(4.0), "#6FD826")
    a.speckle(ground, "#46B01A", 0.03, seed=5, size=(3, 1)).speckle(ground, "#8FE83A", 0.02, seed=9, size=(2, 1))
    a.tint(deep < 1, "#0B4A12").tint(deep == 1, "#A6EE3C")            # le bord du fond de l'herbe, comme dans la prairie
    kerb, edge = 5 + deep, 11 + 2 * deep                              # le bord de la chaussée, le bout du trottoir
    walk = far < edge
    a.tint(walk, "#C9CFC0").tint(walk & band(9.0), "#D8DDD0")
    a.tint(walk & (far <= kerb + 2), "#F4F6F0").tint(walk & (far == kerb + 3), "#9FA795")               # la bordure, et son ombre
    a.tint((far == edge) | (far == edge + 1) | (far == kerb), INK)
    road = far < kerb
    a.tint(road, STREET[2]).tint(road & band(4.0), "#8D95A4")
    a.speckle(road & (far < kerb - 1), STREET[3], 0.05, seed=2, size=(3, 1)).speckle(road & (far < kerb - 1), STREET[1], 0.03, seed=6, size=(2, 1))
    a.tint(road & (deep < 1), "#4C5262").tint(walk & (far > kerb) & (deep < 1), "#8A917F")             # l'horizon, d'un seul trait
    image = np.concatenate([sky, np.repeat(np.repeat(a.rgb, 3, 0), 3, 1)[:, :sky.shape[1]]])
    return image, len(sky) + horizon


def desert(width: int = 1002, up: int = 102, down: int = 0) -> tuple[np.ndarray, int]:
    """Le ciel du désert : ses dunes et sa route, qui défilent, sont un objet de la scène (objets/desert.Highway)."""
    sky = _sized(load("fond")[:180, :, :3], width, up, 0)[::3, :1]                 # un rang sur trois : des bandes d'un pixel
    sky = np.concatenate([sky, np.repeat(sky[-1:], (57 + down) // 3, 0)])
    return np.repeat(np.repeat(sky, 3, 0), width, 1), 180 + up + 57


# Les murs : le papier peint (rayure claire, rayure foncée, motif), le lambris (reflet, clair, couleur, ombre, creux)
WALLS = dict(
    menthe=(("#A4EBCB", "#8EE0BC", "#6CCBA4"), ("#FFFFFF", "#F4FBF6", "#DDEFE4", "#B0CFC0", "#7FA596")),
    casino=(("#8A2038", "#821C34", "#9E3642"), ("#E8A85C", "#C47A38", "#A8602A", "#8A4A20", "#5E2C12")),               # bordeaux, à losanges dorés
    lilas=(("#E8D0FA", "#DABCF4", "#C49CE6"), ("#FFFFFF", "#FBF6FF", "#EBDDF8", "#C8AEE0", "#9678B6")),          # le mauve de l'illustration 2
    ocre=(("#FFE3A0", "#FBD688", "#EDBB5C"), ("#F4C684", "#DDA05C", "#C98844", "#A8682E", "#7A4A20")),
)
PLANKS = ("#F2A95C", "#E0914A", "#CC7A36", "#9A5222")                # le parquet : reflet, lame, veine, joint
# Les carrelages, en damier : le carreau clair, le foncé ; à combien de pixels au-dessus du mur fuient ses lignes (loin : on
# regarde de plus haut) ; la largeur d'un carreau, en pixels, au pied du mur, et leur profondeur (plus grand : plus serré)
TILES = dict(
    carreaux=("#F2F7F4", "#C6DDD5", 56.0, 9, 12),
    tomettes=("#E9A472", "#DB8E5A", 300.0, 9, 36),
)


def room(wall: str, width: int = 1002, up: int = 330, down: int = 99, deep: int = 78, dado: int = 42,
         sol: str = "parquet", trous=()) -> tuple[np.ndarray, int]:
    """
    Une pièce vue de face, un peu d'en haut : le sol va jusqu'à `deep` cases au-dessus des pieds, où commence le mur ; un
    lambris de `dado` cases (ou une simple plinthe, avec dado=0), puis du papier peint. Renvoie l'image, et le rang des pieds.

    sol     « parquet » : ses lames s'élargissent en venant vers nous ; ou un damier de TILES, en perspective
    trous   les ouvertures, par où l'on voit le dehors : (x0, y0, x1, y1), en cases, y compté depuis les pieds
    """
    paper, wood = WALLS[wall]
    w, back = width // 3, (up - deep) // 3                            # back : le rang du bas du mur
    h = back + (deep + down) // 3
    a = Art(w, h)
    x, y = np.floor(a._x).astype(int) - w // 2, np.floor(a._y).astype(int)
    a.fill(a.in_rect(0, 0, w, h), paper[0], rim=0)
    a.tint(np.mod(x, 16) < 8, paper[1])
    for dx, dy in ((3, 1), (2, 2), (4, 2), (3, 3), (11, 7), (10, 8), (12, 8), (11, 9)):          # un semis de losanges, en quinconce
        a.tint((np.mod(x, 16) == dx) & (np.mod(y, 12) == dy), paper[2])
    top, low = back - (dado // 3 or 6), back - 4
    if dado:
        a.tint(y >= top, wood[2]).tint(y == top - 1, INK).tint(y == top, wood[0]).tint(y == top + 1, wood[1]).tint(y == top + 2, wood[4])
    else:                                                             # une plinthe toute simple, sans trait noir : rien ne gêne ce qui est devant
        a.tint(y >= top, wood[1]).tint(y == top - 1, wood[4]).tint(y == top, wood[0])
    cell = np.mod(x + 9, 18)
    panel = (cell >= 2) & (cell <= 15) & (y >= top + 4) & (y <= low - 2)
    a.tint(panel, wood[1])
    a.tint(panel & ((cell == 2) | (y == top + 4)), wood[3]).tint(panel & ((cell == 15) | (y == low - 2)), wood[0])
    a.tint((y >= low) & (y < back), wood[1]).tint(y == low, wood[3]).tint(y == low + 1, wood[0]).tint(y == back - 1, INK if dado else wood[4])
    row, tall, k = back, 2, 0
    if sol in TILES:                                                  # un damier en perspective, fuyant vers le milieu, au-dessus du mur
        light, dark, far, wide, rows = TILES[sol]
        floor, depth = y >= back, far + a._y - back                   # depth : depuis la ligne d'horizon
        i, j = np.floor((a._x - w // 2) * far / depth / wide), np.floor(rows * far / depth)
        a.tint(floor, light).tint(floor & ((i + j) % 2 == 0), dark)
        row = h
    while row < h:                                                    # le parquet, lame par lame
        band = (y >= row) & (y < row + tall)
        a.tint(band, PLANKS[1]).tint(y == row, PLANKS[0]).tint(y == row + tall - 1, PLANKS[3])
        joint = np.mod(np.round(x / (1 + (row - back) / 40)) + 13 * (k % 3), 39)
        a.tint(band & (joint == 0) & (np.roll(joint, 1, axis=1) != 0), PLANKS[3])
        inner = band & (y > row) & (y < row + tall - 1)
        a.speckle(inner, PLANKS[2], 0.05, seed=20 + k, size=(5, 1)).speckle(inner, PLANKS[0], 0.035, seed=50 + k, size=(4, 1))
        row, tall, k = row + tall, tall + (k % 2), k + 1
    image = np.repeat(np.repeat(np.dstack([a.rgb, np.full((h, w), 255, np.uint8)]), 3, 0), 3, 1)[:, :width]
    feet = 3 * back + deep
    for x0, y0, x1, y1 in trous:
        image[feet - y1:feet - y0, width // 2 + x0:width // 2 + x1] = 0
    return image, feet


# ------------------------------------------------------------------ le niveau

class Clouds(Puppet):
    """
    Les nuages. Avec du vent, ils avancent case par case ; à l'instant `calm` (en secondes), ils sont à leur
    place d'origine. Le retour en arrière les fait reculer, comme le reste.
    """
    channels = dict(wind=0.0, calm=0.0)                  # cases par seconde ; secondes

    def __init__(self, drawing: Tiles, **pose):
        self.drawing = drawing
        super().__init__(**pose)

    def build(self):
        self.clock = 0.0
        self.attach(self.drawing)

    def articulate(self, pose):
        self.bend("root", 0, (FINE * round(pose.wind * (self.clock - pose.calm)), 0))


# Chaque décor : ses nuages et ce qui pousse dehors (nom, x, y) ; ou bien, dedans, la pièce (voir `room`), ses meubles (nom, x,
# y), l'ombre sur son sol, et de combien le dehors est plus haut que nos pieds (`monte`)
LEVELS: dict[str, dict] = {
    # 1. l'image modèle, à la case près
    "freudenthal": dict(
        nuages=[("nuage1", -168, 148), ("nuage2", 20, 154), ("nuage3", -1, 121), ("nuage4", 190, 101),
                ("nuage2", -247, 137), ("nuage3", 264, 142)],
        objets=[("soleil", -119, 149), ("arbre", -191, 7), ("buisson1", -144, 7), ("buisson2", 135, 7), ("sapin", 171, 6)],
    ),
    # 2. le bureau du professeur : la file entre par la porte, au fond à gauche ; dehors, la prairie de l'énigme 1
    "stagiaire": dict(
        monte=99,
        nuages=[("nuage2", -133, 75), ("nuage3", 40, 88), ("nuage1", -372, 88)],
        objets=[("arbre", -345, 7), ("sapin", -86, 19)],
        piece=dict(wall="lilas", deep=90, dado=54), ombre=("#6A3010", "#A85C28"),
        meubles=[("porte", -270, 90), ("fenetre", -112, 144)],
    ),
    # 3. la balance, dans une pièce claire ; par la petite fenêtre, la prairie
    "balance": dict(
        monte=114,
        nuages=[("nuage2", -200, 47)],
        objets=[("sapin", -176, 7)],
        piece=dict(wall="menthe", deep=96, dado=0, sol="carreaux"), ombre=("#86A59D", "#A9C4BC"),
        meubles=[("petite_fenetre", -190, 129)],
    ),
    # 4. la prairie de l'énigme 1, plus large : il y a de la place pour trois maires et leurs bulles
    "quadrivillage": dict(
        # avec le vent (une demi-case par seconde), chacun finit derrière une bulle ou dans un vide entre deux
        nuages=[("nuage1", -196, 184), ("nuage3", 120, 196), ("nuage2", -118, 92), ("nuage3", 58, 98), ("nuage2", -66, 146),
                ("nuage4", 224, 164), ("nuage1", -296, 150), ("nuage2", 292, 96), ("nuage3", -300, 246), ("nuage2", 190, 252)],
        objets=[("arbre", -252, 7), ("buisson1", -78, 7), ("buisson2", 78, 7), ("sapin", 238, 6)],
    ),
    # 5. la salle du casino, derrière la table ; à cette hauteur (`up`), le haut de l'image ne coupe aucune fleur du papier peint
    "casino": dict(piece=dict(wall="casino", dado=0, deep=0, up=327, down=30, width=900)),
    # 6. la pizzeria : la table est au milieu, on la voit d'en haut
    "pizza": dict(piece=dict(wall="ocre", deep=132, dado=0, up=336, sol="tomettes"), ombre=("#A65E34", "#C47A48")),
    # 7. chez les dieux, au-dessus des nuages
    "dieux": dict(
        fond=heaven, falaise=(-142, -30),
        nuages=[("nuage1", -170, 143), ("nuage3", 16, 146), ("nuage2", 218, 104)],
    ),
    # 8. la rue de l'illustration, à travers la prairie : l'arbre à gauche ; le panneau est un objet de la scène
    "ages": dict(
        fond=street, ombre=("#4C5262", "#6A7180"),
        nuages=[("nuage2", -105, 158), ("nuage1", 101, 134)],
        objets=[("arbre", -182, 70), ("buisson2", 114, 81)],
    ),
    # 9. le ciel du désert
    "camion": dict(
        fond=desert, ombre=("#565C6A", "#6C7382"),
        nuages=[("nuage2", -152, 117), ("nuage3", 194, 117)],
        objets=[("soleil", -196, 110)],
    ),
}


class Level(Group):
    """Le décor d'une scène : celui de LEVELS qui porte ce nom ; `changes` en remplace des réglages."""

    def __init__(self, name: str, wind: float | dict = 0.0, calm: float = 0.0, at: int = 0, **changes):
        """
        wind    la vitesse des nuages, en cases par seconde ; ou une par sorte : {"": 0.5, "nuage2": 2.0}
        calm    l'instant, en secondes, où ils sont exactement à leur place
        at      le décor est décalé d'autant de cases vers la droite
        """
        super().__init__()
        spec = {**LEVELS[name], **changes}
        lift = spec.get("monte", 0)
        theme.shade = spec.get("ombre", GRASS_SHADE)                    # l'ombre des personnages, sur ce sol
        self.clouds = None
        if "piece" not in spec or spec.get("meubles"):                  # dehors, ou ce qu'on en voit par les fenêtres
            self._outside(spec, lift, wind, calm)
        if "piece" in spec:                                             # le mur et le sol, puis les meubles
            furniture = spec.get("meubles", ())
            image, feet = room(**spec["piece"], trous=_openings(furniture))
            self.add(put_on_layer(Group(_wide(image, FEET + feet), _placed(furniture)), INSIDE))
        if at:
            for part in self.get_family():
                if isinstance(part, Tiles):
                    part.moved(at, 0)

    def _outside(self, spec: dict, lift: int, wind, calm: float):
        image, feet = spec.get("fond", meadow)()
        self.add(_wide(image, FEET + lift + feet))
        things, clouds = spec.get("objets", ()), spec.get("nuages", ())
        sun, plants = ([t for t in things if (t[0] == "soleil") == far] for far in (True, False))
        if sun:                                          # tout au fond : les nuages passent devant lui
            self.add(_placed(sun, lift))
        if clouds:                                       # une nappe par vitesse : les petits nuages, au loin, vont la leur
            speed = lambda name: wind.get(name, wind.get("", 0.0)) if isinstance(wind, dict) else wind
            self.clouds = Group()
            for pace in sorted({speed(cloud[0]) for cloud in clouds}):
                same = [cloud for cloud in clouds if speed(cloud[0]) == pace]
                self.clouds.add(Clouds(_placed(same, lift), wind=pace, calm=calm))
            self.add(self.clouds)
        if plants:
            self.add(_placed(plants, lift))
        if "falaise" in spec:
            image, left, top = cliff(*spec["falaise"])
            self.add(_laid(image, left, FEET + top))
        put_on_layer(self, OUTSIDE if "piece" in spec else INSIDE)


def _openings(things) -> list[tuple]:
    """Ce qu'il faut percer dans le mur pour ses portes et ses fenêtres : des rectangles, en cases."""
    holes = []
    for name, x, y in things:
        if name in TROUS:
            h, w = picture(name).shape[:2]
            x0, y0, x1, y1 = (3 * v for v in TROUS[name])
            left, top = x - w // 2 + 3, y + h - 3
            holes.append((left + x0, top - y1, left + x1, top - y0))
    return holes


def _wide(image: np.ndarray, top: int) -> Tiles:
    """Un grand fond d'une pièce : centré, son bord du haut à la case `top`."""
    return _laid(image, -(image.shape[1] // 2), top)


def _laid(image: np.ndarray, left: int, top: int) -> Tiles:
    """Une grande image d'une pièce, son coin en haut à gauche à la case (left, top)."""
    h, w = image.shape[:2]
    if image.shape[2] == 3:
        image = np.dstack([image, np.full((h, w), 255, np.uint8)])
    sheet = Sheet({"fond": image}, width=w + 1)
    return Tiles([(left, top - h, left + w, top, sheet["fond"])], atlas=sheet)


def _placed(things, lift: int = 0) -> Tiles:
    """Des objets (nom, x, y), en un seul dessin ; `y`, le bas de l'objet, est compté depuis les pieds."""
    sheet = Sheet({name: picture(name) for name in dict.fromkeys(thing[0] for thing in things)})
    quads = []
    for name, x, y in things:
        w, h = sheet[name].size
        left, low = x - w // 2, FEET + lift + y
        quads.append((left, low, left + w, low + h, sheet[name]))
    return Tiles(quads, atlas=sheet)
