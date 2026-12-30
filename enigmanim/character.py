"""
Les personnages : leurs articulations, leur posture, leur voix.

Leur dessin est dans `costume.py` ; ce qu'ils savent faire (marcher, parler, réfléchir...), dans `actions.py`.
"""
from __future__ import annotations

import numpy as np

from manimlib.constants import PI

from . import theme
from .actions import MOODS, Actions
from .bubble import Bubble
from .costume import ADULT, CHILD, Shape, arm, bow_tie, costume, face, skin_tones
from .pixelfont import letter as big_letter, small_letter
from .puppet import Puppet
from .sprites import Tiles
from .theme import FINE, INK, rgb
from .voice import Line

__all__ = ["Character", "Teacher", "Child"]


class Character(Actions, Puppet):
    """
    letter   lettre sur le torse (facultative)
    color    un nom de theme.TONES, ou un code « #RRGGBB »
    x        position au sol

    Tout canal peut aussi être donné à la création :
        Character("P", "blue", x=-2, turn=10, look_x=1)
    """
    channels = dict(
        lift=0.0,          # hauteur au-dessus de la position normale
        lean=0.0,          # inclinaison de tout le corps, en degrés
        squash=0.0,        # écrasement (> 0) ou étirement (< 0)
        tilt=0.0,          # inclinaison de la tête, en degrés
        nod=0.0,           # hauteur de la tête
        turn=0.0,          # rotation du visage : 0 de face, 90 profil droit, 180 de dos
        look_x=0.0,        # regard, de -1 à 1
        look_y=0.0,
        left_arm=0.0,      # bras : 0 le long du corps, 90 à l'horizontale, 180 en l'air,
        right_arm=0.0,     #        négatif replié devant soi
        blink=0.0,         # 1 = yeux fermés
        badge=1.0,         # 1 : la lettre sur le torse, 0 : rien
        **MOODS["neutral"],
    )
    keeps = (*Puppet.keeps, "speech", "thought", "_next_blink", "_voice")

    GROUND = -1.69                     # hauteur du sol dans la scène : la case -37
    shape: Shape = ADULT               # ses mesures (costume.py)
    NECK, TALL = ADULT.neck, ADULT.tall                 # le cou et le sommet du crâne, en cases depuis le sol sous ses pieds
    FACE = (0.0, 0.90)                 # le milieu du visage, compté depuis le cou
    lenses: str | None = None          # la couleur de ses lunettes, s'il en a
    hat = 0                            # ce qu'il porte sur la tête la dépasse d'autant de cases : ses bulles partent de plus haut
    shadow = (34, 27)                  # son ombre par terre, en cases : sa demi-largeur, et celle de son bord doux
    ground: tuple[str, str] | None = None      # la couleur de cette ombre ; None : celle du décor
    leaning = False                    # ses bras sont posés sur quelque chose (un volant) : ils ne montent pas quand il respire

    def __init__(self, letter: str = "", color="blue", x: float = 0.0, **pose):
        self.letter = letter
        self.skin = skin_tones(color)
        self.speech: list[Bubble] = []       # de la plus ancienne à la plus récente
        self.thought: Bubble | None = None
        self._next_blink: float | None = None
        self._voice: tuple[Line, float, list[tuple[float, float]]] | None = None
        self._steps: dict[str, tuple[int, float]] = {}
        super().__init__(x=x, **{"y": self.GROUND, **pose})

    def copy(self, deep: bool = False):
        twin = super().copy(deep)
        twin.speech, twin.thought, twin._steps = [], None, dict(self._steps)
        return twin

    def face(self) -> np.ndarray:
        """Le centre du visage, dans la scène."""
        return self.anchor("head", self.FACE)

    # ----------------------------------------------------------------- Pièces

    def build(self):
        """Ses pièces, de l'ombre aux bras repliés devant lui, et leurs articulations : le corps, la tête, les bras."""
        sheet = self.sheet = costume(self.skin, self.shape)
        self.joint("shadow")
        self.joint("body")
        x, y = self.shape.shoulder
        for side, at in (("left", np.ceil(x)), ("right", np.floor(1 - x))):
            self.joint(f"{side}_arm", at=(at * FINE, np.floor(y) * FINE), parent="body")
        self.joint("head", at=(0, self.NECK * FINE), parent="body")
        self.parts = {
            "shadow": self.attach(Tiles(room=2), to="shadow"),
            "left": self.attach(Tiles(atlas=sheet), to="left_arm"),
            "right": self.attach(Tiles(atlas=sheet), to="right_arm"),
            "body": self.attach(Tiles(atlas=sheet), to="body"),
            "badge": self.attach(Tiles(room=60), to="body"),
            "head": self.attach(Tiles([(-self.shape.head[0] // 2, self.NECK, self.shape.head[0] // 2, self.TALL, sheet["tete"])], atlas=sheet),
                                to="head"),
            "face": self.attach(Tiles(room=40), to="head"),
            "left_front": self.attach(Tiles(atlas=sheet), to="left_arm"),
            "right_front": self.attach(Tiles(atlas=sheet), to="right_arm"),
        }
        self.head = self.parts["head"]
        self.dress()

    def dress(self):
        """Ses accessoires, à ajouter dans les sous-classes avec `self.pin(...)`."""

    def pin(self, item: Tiles, at=(0, 0), on: str = "body", tall: int = 0, front: bool = False) -> Tiles:
        """
        Lui met un accessoire. `at` : la case où il se pose, comptée depuis le sol sous ses pieds ; sur le torse
        (on="body"), il passe sous la tête, ou devant le menton (front=True), mais jamais devant un bras replié.
        `tall` : ce qu'il ajoute au-dessus du crâne, pour ses bulles.
        """
        self.hat = max(self.hat, tall)
        over = self.parts["left_front"] if front else self.head if on == "body" else None
        return self.attach(item.moved(*at), to=on, below=over)

    # ---------------------------------------------------------------- Posture

    def articulate(self, pose):
        """Traduit la posture en sprites : quel bras, quel pas, quels yeux, et de combien de cases tout se décale."""
        cells = lambda length: int(np.round(length / FINE))
        lift = cells(pose.lift)
        self.bend("body", 0, (0, lift * FINE))

        # L'ombre rétrécit quand il s'élève
        size = 1 / (1 + 0.45 * max(pose.lift, 0))
        wide, inner = (round(size * w) for w in self.shadow)
        dark, soft = self.ground or theme.shade
        self.parts["shadow"].lay([(-wide, 0, wide + 1, 4, dark), (-inner, -2, inner + 1, 0, soft)])

        # Quand il se tasse, sa tête et ses bras descendent. Il penche ou tourne la tête : elle se décale d'autant
        sink = int(np.clip(cells(pose.squash), -1, 4))
        side = pose.turn if abs(pose.turn) <= 90 else np.sign(pose.turn) * (180 - abs(pose.turn))       # de dos, elle revient au milieu
        self.bend("head", 0, (FINE * (int(np.round(0.15 * side)) - round(pose.tilt / 4) - round(0.35 * pose.lean)),
                              FINE * self._steady("nod", cells(pose.nod) - sink)))

        # Un pied levé, puis l'autre
        step = "corps"
        if abs(pose.lean) > 1.5 and lift > 1:
            far = self.value("x") - (self.value("y") - self.GROUND)       # le chemin parcouru, même vers le fond de la pièce
            step = "pas_gauche" if int(np.floor(far / 0.55)) % 2 else "pas_droit"
        w, h = self.shape.body
        self.parts["body"].lay([(-(w // 2), 0, w - w // 2, h, self.sheet[step])])
        light = rgb(self.skin[2]) @ (0.30, 0.59, 0.11) > 178              # sur une couleur claire, sa lettre est noire
        self.parts["badge"].lay(self.emblem(INK if light else "#FEFEFE") if pose.badge > 0.5 else [])

        # Les bras montent d'une case quand il inspire ; repliés, ils passent devant le corps
        breath = np.sin(2 * PI * self.clock / 2.6 - 0.7) if self.alive and not self.leaning else 0
        height = FINE * self._steady("arms", (1 if breath > 0.2 else 0) - sink // 2)
        for side, angle in (("left", pose.left_arm), ("right", pose.right_arm)):
            self.bend(f"{side}_arm", 0, (0, height))
            quads, front = arm(self.sheet, side, angle, self.shape)
            self.parts[side].lay([] if front else quads)
            self.parts[f"{side}_front"].lay(quads if front else [])

        self.parts["face"].lay(face(pose, self.skin[2], self.lenses, self.speaking(self.clock), self.shape))

    def emblem(self, color) -> list[tuple]:
        """La lettre sur son torse, en rectangles."""
        return big_letter(self.letter, color) or []

    def _steady(self, name: str, cells: int) -> int:
        """Rien ne tremble : un déplacement d'une seule case dure au moins trois images."""
        last, since = self._steps.get(name, (cells, -1.0))
        if cells != last and not (abs(cells - last) == 1 and 0 <= self.clock - since < 0.06):
            last, since = cells, self.clock
        self._steps[name] = last, since
        return last

    def idle(self, t):
        """Au repos, il respire : la tête monte et descend d'une case. Il cligne des yeux, et sa bouche suit sa voix."""
        mouth = {}
        if self.speaking(t):                    # la voix seule : une surprise ne la tient pas ouverte
            mouth = dict(gape=self.talking(t) - self.value("gape"), pinch=self.lips(t) - self.value("pinch"))
        return dict(nod=FINE if np.sin(2 * PI * t / 2.6) > 0 else 0.0, blink=self.blinking(t), **mouth)

    def blinking(self, t: float) -> float:
        """Clignements à intervalles irréguliers : 0 yeux ouverts, 1 yeux fermés."""
        length = 0.17
        if self._next_blink is None:
            self._next_blink = t + self.rng.uniform(0.8, 3.0)
        while t > self._next_blink + length:
            twice = self.rng.random() < 0.15
            self._next_blink += length + (0.12 if twice else self.rng.uniform(1.8, 4.6))
        into = (t - self._next_blink) / length
        return float(np.clip(2.4 * np.sin(PI * into), 0, 1)) if 0 < into < 1 else 0.0

    # ------------------------------------------------------------------- Voix

    def lend_voice(self, line: Line, delay: float = 0.0, turns=(("", ""),)):
        """
        Cette phrase est la sienne : sa bouche la suit. `turns` : ses répliques, chacune d'un repère à un autre (« » : le début
        ou la fin de la phrase).
        """
        at = lambda name, other: int(60 * line.cues[name]) / 60 if name else other           # à l'image près
        self._voice = line, self.clock + delay, [(at(first, 0.0), at(last, line.duration)) for first, last in turns]

    def _turn(self, t: float) -> float | None:
        """Le début de la réplique qu'il est en train de dire, ou None. Il ouvre la bouche juste avant son premier mot."""
        if self._voice is None:
            return None
        line, start, turns = self._voice
        return next((first for first, last in turns if first - (0.07 if first else 0) <= t - start <= last - 0.1), None)

    def speaking(self, t: float) -> bool:
        """Est-il en train de parler ?"""
        return self._turn(t) is not None

    def talking(self, t: float) -> float:
        """L'ouverture de sa bouche à cet instant, de 0 à 1."""
        first = self._turn(t)
        if first is None:
            return 0.0
        line, start, _ = self._voice
        into = t - start - first + (0.07 if first else 0)
        return float(line.at(line.opening, t - start) * np.clip(into / 0.03, 0, 1))

    def lips(self, t: float) -> float:
        """L'arrondi de ses lèvres à cet instant : -1 étirées (« i »), 1 arrondies (« ou »)."""
        if self._voice is None:
            return 0.0
        line, start, _ = self._voice
        return line.at(line.rounding, t - start)


class Teacher(Character):
    """Le professeur : lunettes carrées et nœud papillon ; dessous, une lettre au besoin."""

    def __init__(self, letter="", color="purple", **kwargs):
        super().__init__(letter, color, **kwargs)

    def emblem(self, color):
        return big_letter(self.letter, color, short=True) or []

    def dress(self):
        self.lenses = self.skin[0]               # ses lunettes sont dessinées avec ses yeux
        self.pin(Tiles([(-4, 50, 5, 53, self.skin[3])]))      # l'ombre du menton sur son cou
        self.pin(bow_tie(), at=(1, 35), front=True)           # contre le menton : la bouche grande ouverte ne le touche pas


class Child(Character):
    """Un enfant : plus petit, la tête plus grosse ; les mêmes pixels et les mêmes yeux que les adultes. Sa lettre est une minuscule."""
    shape = CHILD
    NECK, TALL = CHILD.neck, CHILD.tall
    FACE = (0.0, 0.84)
    shadow = (31, 24)

    def __init__(self, color="red", letter: str = "", **pose):
        super().__init__(letter, color, **pose)

    def emblem(self, color):
        return small_letter(self.letter, color)
