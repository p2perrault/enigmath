"""
Les marionnettes et leurs actions.

Une `Puppet` est un objet articulé, décrit en trois temps :

    1. des pièces (des mobjects) accrochées à des articulations ;
    2. des canaux, c'est-à-dire des nombres qui résument la posture :
       inclinaison de la tête, angle d'un bras, direction du regard...
    3. `articulate(pose)`, qui traduit les canaux en mouvements d'articulations.

Une `Act` (action) fait varier des canaux, jamais des points. Deux actions qui
touchent des canaux différents se jouent donc ensemble sans se gêner : on peut
marcher, cligner des yeux et lever le bras en même temps.
"""
from __future__ import annotations

from types import SimpleNamespace
from typing import Callable

import numpy as np

from manimlib.mobject.mobject import Group
from manimlib.mobject.mobject import Mobject
from manimlib.utils.rate_functions import linear
from manimlib.utils.rate_functions import smooth

from .engine import Motion, put_on_layer, writing
from .theme import FINE

__all__ = ["Puppet", "Act", "BACK", "by", "around", "overshoot", "anticipate", "ease_out"]


# ------------------------------------------------------------ La marionnette

class Puppet(Group):
    """
    Un objet articulé. Les sous-classes définissent `channels`, `build()` et
    `articulate()`, et au besoin `idle()`.

    Trois points invisibles portent le repère de la marionnette, et sa pose est
    rangée avec eux. Les méthodes habituelles de manim (shift, scale, rotate,
    move_to, animate, FadeIn...) marchent donc normalement, y compris quand la
    marionnette est rangée dans un Group.
    """
    channels: dict[str, float] = {}
    # Ce qu'il faut retenir, en plus de la pose, pour revenir à un instant passé
    keeps: tuple[str, ...] = ("clock", "joints")

    _FRAME = np.array([(0, 0, 0), (0.1, 0, 0), (0, 0.1, 0)], dtype=float)
    count = 0                 # combien ont été créées : chacune a son propre hasard, le même à chaque rendu

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        cls.data_dtype = np.dtype([
            ("point", np.float32, (3,)),
            ("rgba", np.float32, (4,)),
            ("pose", np.float32, (max(len(cls.channels), 1),)),
        ])

    def __init__(self, **pose):
        super().__init__()
        Puppet.count += 1
        self.rng = np.random.default_rng(Puppet.count)
        self.clock = 10 * self.rng.random()   # chacun respire à son rythme
        self.alive = 1.0                      # 0 = parfaitement immobile au repos
        self.joints: dict[str, tuple[np.ndarray, str | None]] = {}
        self._leash: tuple | None = None
        self._built = False

        self.set_points(self._FRAME)
        for name, value in self.channels.items():
            self.put(name, value)
        self.joint("root")
        self.build()
        self._built = True
        for name, value in pose.items():
            self.put(name, value)
        self.settle()
        self.add_updater(_live)

    # --- à définir dans les sous-classes

    def build(self):
        """Fabrique les pièces et les accroche aux articulations."""

    def articulate(self, pose):
        """Traduit les canaux (pose.tilt, pose.lift...) en mouvements, avec `self.bend`."""

    def idle(self, t: float) -> dict[str, float]:
        """Petits mouvements permanents (respiration...), ajoutés à la pose."""
        return {}

    # --- construction

    def joint(self, name: str, at=(0, 0), parent: str | None = None) -> str:
        """Crée une articulation au point `at` ; elle suit `parent` (défaut : root)."""
        if name != "root":
            parent = parent or "root"
            if parent not in self.joints:
                raise ValueError(f"L'articulation « {parent} » doit être créée avant « {name} »")
        self.joints[name] = (np.array(at[:2], dtype=float), parent)
        return name

    def attach(self, part: Mobject, to: str = "root", below: Mobject | None = None) -> Mobject:
        """
        Accroche une pièce à une articulation : elle en suivra tous les
        mouvements. Sa position est celle de la marionnette au repos, dans son
        propre repère. `below` la glisse sous une pièce déjà en place.
        """
        if to not in self.joints:
            raise ValueError(f"Pas d'articulation « {to} ». Il y a : {', '.join(self.joints)}")
        for mob in _pieces(part):
            mob.rest_points = mob.get_points().astype(float)
            mob.joint_name = to
        if self.z_index:
            put_on_layer(part, self.z_index)
        self.add(part)
        if below is not None:
            order = [m for m in self.submobjects if m is not part]
            order.insert(order.index(below), part)
            self.submobjects[:] = order
            self.note_changed_family(only_changed_order=True)
        if self._built:
            self.settle()
        return part

    # --- canaux

    def value(self, name: str) -> float:
        """Valeur d'un canal ; x, y et size donnent la place de la marionnette."""
        return self._read(name, self.get_points(), self.data["pose"][0])

    def put(self, name: str, value: float):
        """Fixe un canal (ou x, y, size) sans animation."""
        with writing(self) as data:
            points = data["point"]
            if name in ("x", "y"):
                axis = "xy".index(name)
                points[:, axis] += value - points[0, axis]
            elif name == "size":
                points[:] = points[0] + (points - points[0]) * value / self.value("size")
            elif name in self.channels:
                data["pose"][:, list(self.channels).index(name)] = value
            else:
                self._unknown(name)
        return self

    def _read(self, name, points, pose) -> float:
        if name in ("x", "y"):
            return float(points[0]["xy".index(name)])
        if name == "size":
            return float(np.linalg.norm(points[1] - points[0]) / self._FRAME[1, 0])
        if name not in self.channels:
            self._unknown(name)
        return float(pose[list(self.channels).index(name)])

    def _unknown(self, name):
        known = ", ".join(("x", "y", "size", *self.channels))
        raise AttributeError(f"{type(self).__name__} n'a pas de canal « {name} ». Il y a : {known}")

    def remember(self):
        """
        Note la posture du moment. Les actions qui démarrent ensemble partent
        toutes de là, même si l'une d'elles a déjà commencé à bouger un canal.
        """
        self._memory = (self.get_points().copy(), self.data["pose"][0].copy())

    def remembered(self, name: str) -> float:
        return self._read(name, *self._memory)

    def note(self) -> dict:
        """Tout ce que le film doit garder de la marionnette, en plus de ses points."""
        return {name: _copied(getattr(self, name)) for name in self.keeps}

    def recall(self, note: dict):
        """Reprend une note prise plus tôt."""
        for name, value in note.items():
            setattr(self, name, _copied(value))

    # --- mise en place des pièces

    def bend(self, name: str, angle: float = 0, shift=(0, 0), scale=(1, 1)):
        """Tourne (degrés), déplace ou étire une articulation autour de son pivot."""
        self._bends[name] = (angle, shift, scale)

    def settle(self):
        """Place toutes les pièces selon la pose du moment."""
        pose = dict(zip(self.channels, self.data["pose"][0].tolist()))
        for name, offset in self.idle(self.clock).items():
            pose[name] += self.alive * offset
        self._bends = {}
        self.articulate(SimpleNamespace(**pose))
        self._placements = self._solve_joints()
        # Chaque pièce se pose sur la grille, comme un sprite : immobile, elle garde les mêmes points d'une
        # image à l'autre (rien ne scintille) ; en mouvement, elle avance case par case
        self._placements = {name: (matrix, np.round(offset / FINE) * FINE, depth)
                            for name, (matrix, offset, depth) in self._placements.items()}

        # Une pièce réduite à un point (échelle 0) s'efface : sinon elle laisse une tache à l'écran
        origin, right, up = self.get_points()[:3, :2].astype(float)
        scale = np.abs([right - origin, up - origin]).max() / self._FRAME[1, 0]
        if scale < 0.02:                    # toute la marionnette est réduite à un point
            gone = set(self._placements)
        else:
            gone = {name for name, (matrix, _, _) in self._placements.items() if np.abs(matrix).max() < 0.02 * scale}
        for part in self.submobjects:
            for mob in _pieces(part):
                matrix, offset, depth = self._placements[mob.joint_name]
                with writing(mob) as data:
                    data["point"][:, :2] = mob.rest_points[:, :2] @ matrix.T + offset
                    data["point"][:, 2] = mob.rest_points[:, 2] + depth
                    _hide(mob, data, mob.joint_name in gone)
                if isinstance(mob, Puppet):
                    mob.settle()
        self.refresh_bounding_box(recurse_down=True)
        return self

    def _solve_joints(self) -> dict:
        origin, right, up = self.get_points().astype(float)
        frame = np.array([right - origin, up - origin])[:, :2].T / self._FRAME[1, 0]
        placed = {}
        for name, (pivot, parent) in self.joints.items():
            angle, shift, scale = self._bends.get(name, (0, (0, 0), (1, 1)))
            c, s = np.cos(np.radians(angle)), np.sin(np.radians(angle))
            matrix = np.array([[c, -s], [s, c]]) * np.asarray(scale, dtype=float)
            offset = pivot + np.asarray(shift, dtype=float) - matrix @ pivot
            over, over_offset = (frame, origin[:2]) if parent is None else placed[parent][:2]
            placed[name] = (over @ matrix, over @ offset + over_offset, origin[2])
        return placed

    def anchor(self, joint: str, at=(0, 0)) -> np.ndarray:
        """
        Où se trouve maintenant, dans la scène, un point lié à une
        articulation. `at` est compté depuis le pivot de l'articulation.
        """
        matrix, offset, depth = self._placements[joint]
        x, y = matrix @ (self.joints[joint][0] + np.asarray(at[:2], dtype=float)) + offset
        return np.array([x, y, depth])

    def locate(self, points, joint: str = "root") -> np.ndarray:
        """L'inverse d'`anchor` : des points de la scène, vus depuis la position de repos."""
        matrix, offset, _ = self._placements[joint]
        return (np.atleast_2d(points)[:, :2] - offset) @ np.linalg.inv(matrix).T

    def follow(self, owner: "Puppet", joint: str = "root", at=(0, 0), lag: float = 0.06):
        """
        Reste accroché à un point d'une autre marionnette, avec un léger retard
        (`lag`, en secondes) qui donne l'impression de flotter.
        """
        self._leash = (owner, joint, at, lag)
        self.pull(np.inf)
        return self.settle()

    def unfollow(self):
        """Ne suit plus rien et reste où il est."""
        self._leash = None
        return self

    def pull(self, dt: float):
        """Se rapproche du point suivi."""
        owner, joint, at, lag = self._leash
        gap = owner.anchor(joint, at)[:2] - self.get_points()[0, :2]
        with writing(self) as data:
            data["point"][:, :2] += gap * (1 - np.exp(-dt / lag) if lag > 0 else 1)

    # --- manim

    def set_z_index(self, z_index: int, recurse: bool = True):
        return put_on_layer(self, z_index)

    def compute_bounding_box(self):
        # Les trois points du repère ne sont pas un dessin : on les ignore
        boxes = [m.get_bounding_box() for m in self.get_family()[1:] if m.has_points()]
        if not boxes:
            return np.repeat(self.get_points()[:1], 3, axis=0)
        corners = np.vstack(boxes)
        low, high = corners.min(0), corners.max(0)
        return np.array([low, (low + high) / 2, high])

    def copy(self, deep: bool = False):
        twin = super().copy(deep)
        twin.joints = dict(self.joints)
        return twin

    # --- actions

    def act(self, run_time: float = 1.0, **channels) -> "Act":
        """Raccourci pour `Act(self, run_time, ...)`."""
        return Act(self, run_time, **channels)


def _copied(value):
    return value.copy() if isinstance(value, (list, dict)) else value


def _hide(mob: Mobject, data, hidden: bool):
    """
    Une pièce réduite à un point ne se dessine pas du tout : son opacité passe à zéro, puis reprend sa valeur. On lit
    l'état dans les données, pas dans un drapeau, pour rester juste après un retour en arrière.
    """
    if "opacity" not in (data.dtype.names or ()):
        return
    seen, rest = np.any(data["opacity"] > 0), getattr(mob, "rest_opacity", None)
    if hidden and seen:
        mob.rest_opacity = np.array(data["opacity"], copy=True)
        data["opacity"][...] = 0
    elif not hidden and not seen and rest is not None:
        data["opacity"][...] = rest


def _pieces(part: Mobject):
    """Les mobjects à placer. Une marionnette accrochée à une autre s'occupe de ses propres pièces."""
    if part.has_points():
        yield part
    if not isinstance(part, Puppet):
        for child in part.submobjects:
            yield from _pieces(child)


def _live(puppet: Puppet, dt: float):
    """À chaque image : le temps passe, la marionnette respire et suit ce qu'elle doit suivre."""
    puppet.clock += dt
    if puppet._leash:
        puppet.pull(dt)
    puppet.settle()
    puppet.remember()


# ---------------------------------------------------------------- Les actions

class by(float):
    """Nombre relatif : `x=by(2)` avance de 2 à partir de la valeur du moment."""


class around:
    """Fonction relative : `nod=around(f)` ajoute f(avancement) à la valeur du moment."""

    def __init__(self, function: Callable[[float], float]):
        self.function = function


class _Back:
    def __repr__(self):
        return "BACK"


BACK = _Back()   # dans des images-clés : « la valeur de départ »


class Act(Motion):
    """
    Une action : des images-clés posées sur les canaux d'une marionnette.

        Act(bob, 0.5, tilt=10)                                  va à 10
        Act(bob, 0.5, x=by(2))                                  avance de 2
        Act(bob, 1.0, tilt=[(0.3, 12), (0.7, -12), (1, BACK)])  passe par ces valeurs
        Act(bob, 1.0, lift=lambda a: 0.2 * np.sin(PI * a))      suit une fonction

    Les instants sont des fractions de `run_time`. Chaque canal part de sa
    valeur au moment où l'action commence. `ease` règle l'accélération entre
    deux images-clés ; une image-clé peut imposer la sienne : (0.3, 12, linear).
    """
    def __init__(self, puppet: Puppet, run_time: float = 1.0, ease: Callable = smooth, **channels):
        super().__init__(puppet, run_time=run_time, rate_func=linear)
        self.ease = ease
        self.channels = channels
        self.paths: dict[str, Callable[[float], float]] = {}
        self.started = self.over = False

    def begin(self):
        self.started = self.over = False
        self.mobject.remember()
        super().begin()

    def interpolate(self, alpha: float):
        # Rien avant le premier mouvement, rien après le dernier : une action en
        # attente ou terminée ne retient pas les canaux dont une autre a besoin
        if alpha <= 0 or self.over:
            return
        if not self.started:
            self.paths = {name: self._path(name, plan) for name, plan in self.channels.items()}
            self.started = True
        alpha = min(alpha, 1.0)
        self.over = alpha == 1.0
        for name, path in self.paths.items():
            self.mobject.put(name, path(alpha))

    def _path(self, name: str, plan) -> Callable[[float], float]:
        """Traduit ce qui est demandé pour un canal en une fonction de l'avancement."""
        start = self.mobject.remembered(name)
        if isinstance(plan, around):
            return lambda a: start + plan.function(a)
        if callable(plan):
            return plan

        keys = [(0.0, start, self.ease)]
        for time, goal, *ease in plan if isinstance(plan, (list, tuple)) else [(1, plan)]:
            if goal is BACK:
                goal = start
            elif isinstance(goal, by):
                goal = start + goal
            keys.append((time, float(goal), ease[0] if ease else self.ease))

        def path(alpha):
            for (t0, v0, _), (t1, v1, ease) in zip(keys, keys[1:]):
                if alpha < t1:
                    return v0 + (v1 - v0) * ease((alpha - t0) / (t1 - t0))
            return keys[-1][1]
        return path


# Accélérations utiles en dessin animé

def overshoot(t: float, strength: float = 1.9) -> float:
    """Dépasse un peu le but puis revient : pour ce qui apparaît « pop »."""
    return 1 + (strength + 1) * (t - 1) ** 3 + strength * (t - 1) ** 2


def anticipate(t: float, strength: float = 1.6) -> float:
    """Recule un peu avant de partir : pour ce qui disparaît."""
    return (strength + 1) * t ** 3 - strength * t ** 2


def ease_out(t: float) -> float:
    """Part vite et finit doucement."""
    return 1 - (1 - t) ** 3
