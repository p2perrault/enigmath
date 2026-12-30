"""
Les bulles : paroles, pensées, et cadres posés dans le décor.

Une bulle est elle aussi une marionnette. Son point d'attache est la pointe de sa queue : elle s'ouvre à partir de là, comme
une fenêtre de jeu, et suit le personnage qui la porte. Elle est dessinée case par case, à la taille de ce qu'elle contient.
"""
from __future__ import annotations

import numpy as np

from manimlib.constants import UP
from manimlib.mobject.mobject import Mobject
from manimlib.utils.rate_functions import linear

from .pixelfont import write
from .puppet import BACK, Act, Puppet, anticipate, by, ease_out, overshoot
from .sprites import Tiles
from .theme import CREAM, FINE, INK, MARK, PIXEL, TAN

__all__ = ["Bubble", "Slate"]

# Une pensée : la même boîte qu'une parole, mais deux petits ronds à la place de la queue. Où sont ces ronds (leur milieu,
# leur taille en pixels) et le coin de la boîte le plus proche de la tête, en cases depuis le point d'accroche : au-dessus
# de la tête, puis à côté
TRAIL = ((0, 6, 1), (4, 18, 2), (0, 26)), ((3, -10, 1), (14, -3, 2), (10, 5))


class Bubble(Puppet):
    """
    content   une formule LaTeX (str), ou un objet déjà dessiné (`write`, `Art.stamp`, `stack`...)
    thought   True : bulle de pensée, reliée à la tête par des petits ronds
    side      où elle se place : UP, LEFT, RIGHT, ou UP + LEFT et UP + RIGHT
              pour une bulle au-dessus de la tête mais étendue de ce côté
    box       (largeur, hauteur) imposée ; sinon elle s'ajuste au contenu
    size      la taille de l'écriture (voir `write`)
    """
    channels = dict(
        grow=1.0,     # 0 = invisible, 1 = taille normale
        rise=0.0,     # hauteur gagnée quand une bulle plus récente pousse dessous
        slide=0.0,    # décalage de côté, en cases
        wide=1.0,     # dimensions de la boîte
        tall=1.0,
        swap=1.0,     # passage de l'ancien contenu (0) au nouveau (1)
        mark=0.0,     # nombre de passages déjà surlignés
        lift=0.0,     # la boîte monte : pour passer au-dessus d'un objet
    )
    keeps = (*Puppet.keeps, "content", "holder", "marks", "_old", "_old_holder")

    def __init__(self, content, thought=False, side=UP, box=None, size=68, **pose):
        self.thought, self.size = thought, size
        x, y = np.sign(np.round(np.asarray(side, dtype=float)[:2], 3))
        self.side = 0 if y else int(x)                                 # -1 ou 1 : à côté de la tête
        self.lean = float(np.clip(side[0], -1, 1)) if y else 0.0       # -1 à 1 : au-dessus, étendue de ce côté
        self.content = self._measured(content)
        self.holder = "text"                                 # l'articulation qui porte le contenu
        self.marks: list[tuple[str, Mobject]] = []           # les coups de surligneur : leur articulation, leur trait
        self._old: list[Mobject] = []                        # l'ancien contenu, le temps de passer au nouveau
        self._old_holder: str | None = None
        width, height = box or self._room_for(self.content)
        super().__init__(**{"wide": width, "tall": height, **pose})
        self.set_z_index(10)

    def _measured(self, content) -> Mobject:
        """Ce qu'elle contient : un écrit, ou un objet, mesuré en cases s'il ne dit pas lui-même sa taille (wide, top, low)."""
        content = write(content, self.size)
        if not hasattr(content, "wide"):
            content.center()
            content.wide, content.top = (int(np.round(v / FINE)) for v in (content.get_width(), content.get_height() / 2))
            content.low, content.lines = -content.top, 2
        return content

    def _room_for(self, content) -> tuple[float, float]:
        """La taille de la bulle, sans sa queue, d'après ce qu'elle contient."""
        if self.thought or self.side:
            return _room(content)
        w, h = max(content.wide + 22, 35), max(content.top - content.low + 13, 32)
        if content.wide <= 12:
            w = 35                                           # ? et ! : la bulle du haut de l'image modèle
        return (w + 1 - w % 2) * FINE, h * FINE              # un nombre impair : la queue tombe au milieu

    # ------------------------------------------------------------------ dessin

    def build(self):
        """La boîte est un seul objet, redessiné à chaque changement ; chaque contenu a sa propre articulation."""
        self.joint("box")
        self.body = self.attach(Tiles(room=64), to="box")
        self.attach(self.content, to=self.joint(self.holder, parent="box"))

    def articulate(self, pose):
        """La boîte s'ouvre, puis le texte apparaît ; un petit dépassement la gonfle d'une case de chaque côté."""
        cells = lambda length: int(np.round(length / FINE))
        self.bend("root", 0, (0, cells(pose.rise) * FINE))
        grow, lift = max(pose.grow, 0.0), cells(pose.lift)
        opened = grow > 0.93
        quads, seat = self._drawing(cells(pose.wide), cells(pose.tall), grow, 1 if grow > 1.04 else 0, round(pose.slide), lift)
        self.body.lay(quads)

        # Rien d'écrit tant que la boîte n'est pas ouverte ; un nouveau contenu remplace l'ancien d'un coup
        def settle(content, holder, seen):
            x, y = seat(content.top, content.low)
            self.bend(holder, 0, (x * FINE, (int(np.floor(y)) + lift) * FINE), (1, 1) if seen and opened else (0, 0))

        fresh = pose.swap > 0.5 or not self._old
        settle(self.content, self.holder, fresh)
        if self._old:
            settle(self._old[0], self._old_holder, not fresh)
            if pose.swap >= 1:
                self._drop_old()
        for i, (joint, _) in enumerate(self.marks):          # le surligneur avance de gauche à droite
            done = float(np.clip(pose.mark - i, 0, 1))
            self.bend(joint, scale=(done, 1) if done > 0 else (0, 0))

    def _drawing(self, w: int, h: int, grow: float, puff: int, slide: int, lift: int):
        """
        La boîte (w, h : sa taille, contour compris) et sa queue, à la taille `grow` ; et une fonction qui dit, d'après le haut
        et le bas de ce qui est écrit, où tombent le milieu de sa largeur et sa ligne d'écriture.
        """
        opened = grow > 0.93
        stretch = int(self.lean * max(w // 2 - 24, 0))       # au-dessus d'une tête, elle s'étend d'un côté ; la queue reste sur la tête
        if self.thought:
            quads = _thought(self.side, w, h, slide + stretch, grow, lift)
            cx, cy = TRAIL[self.side != 0][-1]
            x = self.side * (cx + w // 2) if self.side else slide + stretch
            return quads, lambda top, low: (x, cy + (14 if h <= 41 and top <= 20 else (h - top - low) / 2))
        if self.side:
            quads = _beside(w, h, self.side, puff) if opened else _window(self.side * w / 2, h / 2 - 6, w, h, grow)
            return _moved(quads, 0, lift), lambda top, low: (self.side * (w // 2), 8 if h <= 41 else (h - top - low) / 2 - 6)
        w += 1 - w % 2
        quads = _balloon(w + 2 * puff, h + puff, stretch) if opened else _window(0.5 + stretch, 12 + h / 2, w, h, grow)
        # le haut de l'écriture est à huit cases du haut de la bulle
        return _moved(quads, slide, lift), \
            lambda top, low: (slide + stretch, h + 12 - 8 - top if 8 < top - low <= 19 else 12 + (h - top - low) / 2)

    def _drop_old(self):
        if self._old:
            self.remove(*self._old)
        self._old = []

    # ----------------------------------------------------------------- actions

    def step(self) -> float:
        """La place qu'elle prend dans une pile de bulles."""
        return self.value("tall") + 7 * FINE

    def open(self, run_time=0.35) -> Act:
        self.put("grow", 0)
        self.settle()
        return Act(self, run_time, grow=[(1, 1, overshoot)])

    def close(self, run_time=0.22) -> Act:
        closing = Act(self, run_time, grow=[(1, 0, anticipate)])
        closing.remover = True
        return closing

    def rise_by(self, height: float, run_time=0.35) -> Act:
        """Monte pour laisser la place à une bulle plus récente."""
        return Act(self, run_time, rise=[(1, by(height), ease_out)])

    def turn_into(self, content, run_time=0.5, box=None, **channels) -> Act:
        """Change de contenu en gardant la même bulle, qui s'adapte."""
        self._drop_old()
        self.put("swap", 0).put("mark", 0)
        self._old, self._old_holder, self.marks = [self.content, *(stroke for _, stroke in self.marks)], self.holder, []
        self.content = self._measured(content)
        width, height = box or self._room_for(self.content)
        self.holder = self.joint(f"text{len(self.joints)}", parent="box")      # l'ancien garde son articulation ; le nouveau a la sienne
        self.attach(self.content, to=self.holder)

        # La boîte s'agrandit avant que le nouveau contenu n'apparaisse, ou rétrécit une fois l'ancien parti : rien ne
        # dépasse jamais
        def resize(name, size):
            return [(0.45, size)] if size > self.value(name) + 1e-6 else [(0.5, BACK), (1, size)]

        return Act(self, run_time, swap=[(1, 1, linear)], wide=resize("wide", width), tall=resize("tall", height), **channels)

    def highlight(self, part, run_time=0.5, color=MARK) -> Act:
        """Passe un coup de surligneur derrière une partie du contenu : un objet, ou des signes d'un texte (`texte[2:5]`)."""
        if hasattr(part, "box"):
            x0, y0, x1, y1 = part.box()
        else:
            corners = self.locate(part.get_bounding_box()[[0, 2]], self.holder) / FINE
            (x0, y0), (x1, y1) = np.round(corners.min(0)), np.round(corners.max(0))
        joint = self.joint(f"mark{len(self.joints)}", at=((x0 - 3) * FINE, 0), parent=self.holder)
        self.marks.append((joint, self.attach(Tiles([(x0 - 3, y0 - 3, x1 + 3, y1 + 3, color)]), to=joint, below=self.content)))
        return Act(self, run_time, mark=len(self.marks))

    def pulse(self, run_time=0.6, strength=0.10) -> Act:
        """Palpite, pour attirer l'œil sur le contenu."""
        return Act(self, run_time, grow=[(0.35, 1 + strength, ease_out), (1, 1)])


class Slate(Bubble):
    """
    Un cadre posé dans le décor, sans personne qui parle : ce que la voix montre. C'est une bulle sans queue ; son point
    d'attache (x, y) est sous le milieu du cadre, à `TAIL` de son bord du bas.

        slate = Slate(r"\\times 4", x=-3.8, y=1.0)
        self.play(slate.open())
    """
    TAIL = 0.40

    def _room_for(self, content):
        return _room(content)

    def _drawing(self, w, h, grow, puff, slide, lift):
        foot = int(np.round(self.TAIL / FINE))
        quads = _moved(_box(w + 2 * puff, h + 2 * puff), -(w // 2) - puff, foot + h + puff) if grow > 0.93 else \
            _window(0, foot + h / 2, w, h, grow)
        return _moved(quads, 0, lift), lambda top, low: (0, foot + (h - top - low) / 2)


# ------------------------------------------------------------------ les formes, en rectangles

def _room(content) -> tuple[float, float]:
    """La taille d'une boîte autour de ce qu'elle contient, avec sa marge."""
    tall = content.top - content.low
    return max(content.wide + 20, 35) * FINE, (39 if getattr(content, "lines", 1) == 1 and tall <= 24 else tall + 20) * FINE


def _moved(quads, dx: float, dy: float, mirror: bool = False) -> list[tuple]:
    """Les mêmes rectangles, ailleurs ; en miroir autour de la colonne 0, si on veut."""
    if mirror:
        quads = [(-x1, y0, -x0, y1, paint) for x0, y0, x1, y1, paint in quads]
    return [(x0 + dx, y0 + dy, x1 + dx, y1 + dy, paint) for x0, y0, x1, y1, paint in quads]


def _box(w: int, h: int) -> list[tuple]:
    """Une boîte aux coins cassés ; son coin en haut à gauche, contour compris, est en (0, 0)."""
    black = [(6, w // 2 + 1, 0, 3), (3, 7, 3, 7), (0, 3, 6, h - 6), (3, 7, h - 7, h - 3), (6, w // 2 + 1, h - 3, h)]
    out = []                                             # (colonne de gauche, colonne de droite, rang du haut, rang du bas), puis en miroir
    for x0, x1, top, low in black:
        out += [(x0, -low, x1, -top, INK), (w - x1, -low, w - x0, -top, INK)]
    return out + [(7, 3 - h, w - 7, -3, CREAM), (3, 7 - h, w - 3, -7, CREAM)]


def _window(x: float, y: float, w: int, h: int, grow: float) -> list[tuple]:
    """Une boîte qui s'ouvre, autour du point (x, y) : à la taille `grow`, de six en six cases."""
    if grow < 0.05:
        return []
    gw, gh = (max(PIXEL * 6, 6 * int(np.round(grow * size / 6))) for size in (w, h))
    return _moved(_box(gw, gh), int(np.round(x - gw / 2)), int(np.round(y + gh / 2)))


def _balloon(w: int, h: int, off: int = 0) -> list[tuple]:
    """
    Une bulle au-dessus d'une tête, relevée sur l'image modèle : la pointe de sa queue est en (0, 0). `w` impair, `h` sans la
    queue ; `off` : de combien de cases le milieu de la bulle est décalé par rapport à sa queue.
    """
    d = h - 32                                           # ce que la bulle a de plus haut que celle du modèle
    c = w // 2 - off                                     # la colonne de la queue

    def half(c):                                         # une moitié, vue depuis son bord : la queue à la colonne c
        black = [(7, c + 1, 0, 3), (3, 8, 3, 6), (3, 7, 6, 9), (0, 3, 8, 26 + d), (3, 7, 25 + d, 30 + d),
                 (6, c - 5, 29 + d, 32 + d), (c - 7, c - 4, 32 + d, 37 + d), (c - 5, c - 1, 36 + d, 41 + d),
                 (c - 2, c, 40 + d, 41 + d), (c - 2, c + 1, 41 + d, 44 + d)]
        cream = [(8, 3, 6), (7, 6, 9), (3, 9, 25 + d), (7, 25 + d, 29 + d), (c - 5, 29 + d, 32 + d),
                 (c - 4, 32 + d, 36 + d), (c - 2, 36 + d, 39 + d), (c - 1, 39 + d, 40 + d), (c, 40 + d, 41 + d)]
        return black, cream

    (black, cream), (other, crust) = half(c), half(w - 1 - c)
    out = [(x0, -low, x1, -top, INK) for x0, x1, top, low in black]
    out += [(w - x1, -low, w - x0, -top, INK) for x0, x1, top, low in other]
    out += [(x0, -low, w - x1, -top, CREAM) for (x0, top, low), (x1, _, _) in zip(cream, crust)]
    out += [(8, -28 - d, 10, -27 - d, TAN), (w - 10, -28 - d, w - 8, -27 - d, TAN)]
    return _moved(out, -c, h + 12)


def _beside(w: int, h: int, side: int, puff: int = 0) -> list[tuple]:
    """
    Une bulle à côté d'une tête (side = -1 : à gauche). (0, 0) est le coin de la tête : la bulle s'y arrête,
    et sa queue descend vers lui.
    """
    quads = _moved(_box(w + 2 * puff, h + 2 * puff), -w - puff, h - 6 + puff)
    tail = [(-9, 33, -5, 39, INK), (-7, 39, -3, 47, INK), (-16, 39, -11, 42, INK), (-13, 42, -10, 44, INK), (-10, 44, -3, 47, INK),
            (-15, 35, -9, 39, CREAM), (-11, 39, -7, 42, CREAM), (-10, 41, -7, 44, CREAM), (-5, 30, -3, 32, TAN)]
    quads += [(x0, 33 - low, x1, 33 - top, paint) for x0, top, x1, low, paint in tail]
    return _moved(quads, 0, 0, mirror=side > 0)


def _thought(side: int, w: int, h: int, off: int, grow: float, lift: int = 0) -> list[tuple]:
    """
    Une pensée, à la taille `grow` : un rond, puis l'autre, puis la boîte qui s'ouvre. `lift` : la boîte est plus haut d'autant ;
    les ronds restent près de la tête.
    """
    *dots, (cx, cy) = TRAIL[side != 0]
    cy += lift
    quads = []
    for (x, y, n), after in zip(dots, (0.08, 0.30)):
        if grow > after:
            x0, y0 = (int(np.floor(v - PIXEL * n / 2 + 0.5)) for v in (x * (side or 1), y))
            x1, y1 = x0 + PIXEL * n, y0 + PIXEL * n
            quads += [(x0 - PIXEL, y0 - 1, x1 + PIXEL, y1 + 1, INK), (x0, y0 - PIXEL, x1, y1 + PIXEL, INK), (x0, y0, x1, y1, CREAM)]
    x0 = off - w // 2 if not side else cx if side > 0 else -cx - w           # le bord gauche de la boîte
    if grow > 0.93:
        puff = 1 if grow > 1.04 else 0
        return quads + _moved(_box(w + 2 * puff, h + 2 * puff), x0 - puff, cy + h + puff)
    return quads + _window(x0 + w / 2, cy + h / 2, w, h, (grow - 0.40) / 0.6)
