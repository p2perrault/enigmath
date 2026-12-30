"""
Ce que les personnages savent faire.

Chaque méthode renvoie une animation, à passer à `play` :

    self.play(p.walk_to(-2), s.wave())
    self.play(p.say("x = ?"), p.shrug())

Ajouter une action, c'est ajouter ici une méthode de quelques lignes : des
images-clés (instant, valeur) sur les canaux décrits dans `character.py`.

    def salute(self, run_time=0.8):
        return self.act(run_time, right_arm=[(0.3, 150), (0.8, 150), (1, BACK)])
"""
from __future__ import annotations

import numpy as np

from manimlib.animation.animation import Animation
from manimlib.animation.composition import AnimationGroup
from manimlib.constants import ORIGIN, PI, RIGHT, UP
from manimlib.mobject.mobject import Mobject
from manimlib.utils.rate_functions import linear

from .bubble import Bubble
from .puppet import BACK, Act, Puppet, around, ease_out, overshoot
from .sprites import Tiles
from .theme import FINE, INK, MARK, PIXEL

__all__ = ["Actions", "MOODS"]

# Une humeur se lit dans les yeux : hauteur des paupières (1 = tout en haut, -1 = tout en bas), taille des pupilles ; et sur
# la bouche : sourire (-1 à 1), ouverture et resserrement (0 à 1).
MOODS = {
    "neutral":    dict(upper=1.00, lower=-1.00, pupil=1.00, smile=0.30, gape=0.00, pinch=0.00),
    "happy":      dict(upper=0.78, lower=0.62, pupil=1.00, smile=1.00, gape=0.28, pinch=0.00),
    "focused":    dict(upper=0.58, lower=-0.65, pupil=0.95, smile=0.00, gape=0.00, pinch=0.30),
    "suspicious": dict(upper=0.38, lower=-0.80, pupil=0.95, smile=-0.25, gape=0.00, pinch=0.20),
    "angry":      dict(upper=0.62, lower=-0.90, pupil=0.90, smile=-0.70, gape=0.00, pinch=0.10),
    "worried":    dict(upper=0.80, lower=-1.00, pupil=0.95, smile=-0.50, gape=0.06, pinch=0.20),
    "surprised":  dict(upper=1.12, lower=-1.12, pupil=0.72, smile=0.00, gape=0.55, pinch=0.55),
}


class Actions:
    """Les verbes d'un personnage. `Character` en hérite."""

    # -------------------------------------------------------- Regard, humeur

    def look(self, direction=ORIGIN, run_time=0.35, turn: float | None = None) -> Act:
        """Regarde dans une direction (LEFT, UP + RIGHT...) et tourne un peu la tête."""
        x, y = float(direction[0]), float(direction[1])
        if turn is None:
            turn = 10 * np.clip(x, -1, 1)
        return self.act(run_time, look_x=x, look_y=y, turn=turn)

    def look_at(self, target, run_time=0.35) -> Act:
        """Regarde un autre personnage, un mobject ou un point."""
        if isinstance(target, Actions):
            target = target.face()
        elif isinstance(target, Mobject):
            target = target.get_center()
        gap = (np.asarray(target) - self.face())[:2]
        distance = np.linalg.norm(gap)
        return self.look(gap / distance if distance > 0.05 else ORIGIN, run_time)

    def feel(self, mood: str, run_time=0.25, shut=False) -> Act:
        """
        Change d'humeur : neutral, happy, focused, suspicious, angry, worried, surprised.
        `shut=True` : la bouche fermée (il sourit sans rire, ou c'est sa voix qui l'ouvre).
        """
        if mood not in MOODS:
            raise ValueError(f"Humeur inconnue : {mood}. Choix : {', '.join(MOODS)}")
        return self.act(run_time, **{**MOODS[mood], **(dict(gape=0, pinch=0) if shut else {})})

    def blink(self, run_time=0.2) -> Act:
        """Cligne des yeux sur commande (il le fait déjà tout seul au repos)."""
        return self.act(run_time, blink=[(0.4, 1, ease_out), (1, 0)])

    # ------------------------------------------------------------------ Tête

    def tilt_head(self, angle=10, run_time=0.4) -> Act:
        return self.act(run_time, tilt=angle)

    def nod_yes(self, times=2, run_time=0.8) -> Act:
        return self.act(run_time, nod=around(lambda a: -0.11 * np.sin(PI * times * a) ** 2))

    def shake_head(self, times=2, angle=16, run_time=0.8) -> Act:
        return self.act(run_time, turn=around(
            lambda a: angle * np.sin(2 * PI * times * a) * (1 - a ** 3)
        ))

    # ------------------------------------------------------------------ Bras

    def raise_arm(self, side="right", angle=100, run_time=0.4) -> Act:
        return self.act(run_time, **{f"{side}_arm": [(1, angle, overshoot)]})

    def wave(self, side="right", times=2, run_time=1.5) -> Act:
        """Fait coucou, l'air content, puis reprend sa posture."""
        swings = 2 * times
        arm = [(0.2, 150, ease_out)]
        arm += [(0.2 + 0.6 * (i + 1) / swings, 155 if i % 2 else 122) for i in range(swings)]
        lean = -6 if side == "right" else 6
        happy = {channel: [(0.12, MOODS["happy"][channel]), (0.85, MOODS["happy"][channel]), (1, BACK)]
                 for channel in ("upper", "lower", "smile")}
        return self.act(
            run_time,
            **{f"{side}_arm": [*arm, (1, BACK)]},
            tilt=[(0.25, lean), (0.8, lean), (1, BACK)],
            **happy,
        )

    def gesture(self, run_time=1.1, angle=48) -> Act:
        """Écarte les mains, comme on le fait en parlant."""
        return self.act(
            run_time,
            left_arm=[(0.30, angle, ease_out), (0.60, 0.75 * angle), (1, BACK)],
            right_arm=[(0.35, angle, ease_out), (0.65, 0.75 * angle), (1, BACK)],
            nod=[(0.3, 0.05), (0.6, -0.02), (1, BACK)],
        )

    def shrug(self, run_time=1.0, angle=62) -> Act:
        """Hausse les épaules : « je ne sais pas »."""
        arms = [(0.3, angle, overshoot), (0.75, 0.94 * angle), (1, BACK)]
        return self.act(
            run_time, left_arm=arms, right_arm=arms,
            nod=[(0.30, -0.10), (0.75, -0.08), (1, BACK)],
            tilt=[(0.35, 8), (0.75, 8), (1, BACK)],
            smile=[(0.30, -0.35), (0.75, -0.35), (1, BACK)],
        )

    def ponder(self, side="right", run_time=0.5) -> Act:
        """Réfléchit, une main au menton. `rest()` pour en sortir."""
        tilt = 5 if side == "right" else -5
        return self.act(run_time, tilt=tilt, **{f"{side}_arm": -113}, **MOODS["focused"])

    # ----------------------------------------------------------------- Corps

    def walk_to(self, x: float, run_time: float | None = None, speed: float = 3.4,
                turn_head: bool = True) -> Act:
        """
        Avance jusqu'à l'abscisse `x` à petits bonds, les bras le long du corps.
        Avec `turn_head=False`, il garde les yeux où ils sont, pour un pas de
        côté par exemple.
        """
        distance = x - self.value("x")
        heading = np.sign(distance)
        run_time = run_time or max(abs(distance) / speed, 0.4)
        hops = max(round(run_time / 0.36), 1)

        def swing(a):      # change de signe à chaque bond
            return np.sin(PI * hops * a)

        arms = [(0.2, 6), (0.85, 6), (1, 0)]       # un peu écartés, sans balancer

        def effort(a):     # démarre et s'arrête en douceur
            return min(1, 7 * a, 7 * (1 - a))

        gaze = dict(
            turn=[(0.12, 21 * heading), (0.85, 21 * heading), (1, 10 * heading)],
            look_x=[(0.10, heading), (1, heading)],
            look_y=0,
        )
        return self.act(
            run_time, x=x,
            lift=lambda a: 0.17 * abs(swing(a)) * effort(a),
            squash=lambda a: 0.05 * (0.5 - abs(swing(a))) * effort(a),
            lean=lambda a: -5 * heading * effort(a),
            left_arm=arms, right_arm=arms,
            **(gaze if turn_head else {}),
        )

    def walk_along(self, *points, run_time: float | None = None, speed: float = 3.4, start=None,
                   turn_head: bool = True, arms: bool = True, facing=None) -> Act:
        """
        Va de point en point, des (x, y) de la scène, à petits bonds, sans ralentir aux virages. Il regarde où il va, et
        se montre de dos quand il s'éloigne tout droit. `start` : d'où il part, s'il n'y est pas encore ;
        `turn_head=False` : il garde les yeux où ils sont ; `arms=False` : ses bras aussi (il tient quelque chose) ;
        `facing` : où il regarde une fois arrivé.
        """
        here = np.array(start if start is not None else (self.value("x"), self.value("y")), dtype=float)
        path = [here]
        for point in points:
            if np.hypot(*(np.asarray(point, dtype=float)[:2] - path[-1])) > 1e-3:
                path.append(np.asarray(point, dtype=float)[:2])
        if len(path) < 2:
            return self.act(run_time or 0.1)
        path = np.array(path)
        steps = np.diff(path, axis=0)
        long = np.hypot(*steps.T)
        run_time = run_time or max(long.sum() / speed, 0.35)
        marks = np.concatenate([[0], np.cumsum(long)]) / long.sum()
        hops, ramp = max(round(run_time / 0.36), 1), min(0.16 / run_time, 0.45)

        def gone(a):       # la part du chemin déjà faite : il démarre et s'arrête en douceur, et va à vitesse constante
            a = np.clip(a, 0, 1)
            if a < ramp:
                return a * a / (2 * ramp) / (1 - ramp)
            if a > 1 - ramp:
                return 1 - (1 - a) ** 2 / (2 * ramp) / (1 - ramp)
            return (a - ramp / 2) / (1 - ramp)

        def bounce(a):
            return abs(np.sin(PI * hops * a)) * min(1, 7 * a, 7 * (1 - a))

        # Où il va, tronçon par tronçon : -1 à gauche, 1 à droite, 0 tout droit
        ways = [float(np.sign(dx)) if abs(dx) > 0.35 * abs(dy) else 0.0 for dx, dy in steps]
        way = lambda a: ways[min(int(np.searchsorted(marks, gone(a), side="right")) - 1, len(ways) - 1)]
        when = np.interp(marks, [gone(t) for t in np.linspace(0, 1, 201)], np.linspace(0, 1, 201))      # l'instant de chaque virage
        quick, looks = min(0.10 / run_time, 0.3), dict(turn=[], look_x=[], look_y=[])
        for i, (t, (dx, dy)) in enumerate(zip(when, steps)):
            view = (21 * ways[i], ways[i], 0) if ways[i] else (180, 0, 0) if dy > 0 else (0, 0, -0.4)
            end = when[i + 1] if i + 1 < len(steps) else 1.0
            soon = min(t + quick, (t + end) / 2)
            for name, value in zip(("turn", "look_x", "look_y"), view):
                looks[name] += [(soon, value), (max(end - 1e-3, soon), value)]
        looks["turn"].append((1, 10 * ways[-1]))
        if facing is not None:                           # il se tourne sur ses derniers pas
            turned = max(1 - 0.12 / run_time, 0.7)
            for name, value in zip(("turn", "look_x", "look_y"), (6 * float(facing[0]), float(facing[0]), float(facing[1]))):
                looks[name] = [key for key in looks[name] if key[0] < turned] + [(1, value)]
        swing = dict(left_arm=[(min(0.12 / run_time, 0.4), 0), (1, 0)], right_arm=[(min(0.12 / run_time, 0.4), 0), (1, 0)])
        return self.act(
            run_time,
            x=lambda a: float(np.interp(gone(a), marks, path[:, 0])),
            y=lambda a: float(np.interp(gone(a), marks, path[:, 1])),
            lift=lambda a: 0.17 * bounce(a),
            lean=lambda a: -5 * (way(a) or 0.5) * min(1, 7 * a, 7 * (1 - a)),
            **(swing if arms else {}),
            **(looks if turn_head else {}),
        )

    def jump(self, height=0.45, run_time=0.6) -> Act:
        return self.act(
            run_time,
            squash=[(0.18, 0.12), (0.45, -0.07), (0.80, 0.0), (0.88, 0.10), (1, 0)],
            lift=lambda a: height * max(0, np.sin(PI * np.clip((a - 0.18) / 0.66, 0, 1))),
        )

    def rest(self, run_time=0.4) -> Act:
        """Reprend une posture neutre, sans toucher au regard."""
        return self.act(run_time, lean=0, tilt=0, nod=0, left_arm=0, right_arm=0, **MOODS["neutral"])

    def eureka(self, run_time=1.0, height=0.32, shut=False) -> Animation:
        """Vient de comprendre : sursaute (de `height`), les bras en l'air, avec des étincelles. `shut` : voir `feel`."""
        arms = [(0.3, 138, ease_out), (0.7, 128), (1, 0)]
        return AnimationGroup(
            self.jump(height, run_time=0.65 * run_time),
            self.act(run_time, left_arm=arms, right_arm=arms, tilt=0, nod=0),
            self.feel("surprised", run_time=0.15, shut=shut),
            Sparks().follow(self, "head", self.FACE, lag=0).burst(0.6 * run_time),
        )

    def show_badge(self, run_time=0.6) -> Act:
        """Fait apparaître la lettre sur le torse."""
        return self.act(run_time, badge=[(1, 1, overshoot)], squash=[(0.4, 0.05), (1, 0)])

    # --------------------------------------------------- Paroles et pensées

    def say(self, content, side=UP, keep=False, gesture=True, run_time=0.5, **options) -> Animation:
        """
        Dit quelque chose. La nouvelle bulle remplace la précédente ; avec
        `keep=True` elle se glisse dessous et la pile monte. Le corps marque
        la réplique d'un petit rebond, sauf avec `gesture=False`.
        """
        new = self._new_bubble(content, side, **options)
        if keep:
            step = new.step()
            before = [old.rise_by(step, 0.7 * run_time) for old in self.speech]
        else:
            before = [old.close() for old in self.speech]
            self.speech = []
        self.speech = [*self.speech, new]
        talk = self.act(run_time, squash=[(0.25, 0.045), (0.6, -0.02), (1, 0)])
        return AnimationGroup(*before, *([talk] if gesture else []), new.open(0.7 * run_time))

    def whisper(self, listener: "Actions", content, run_time=0.5, **options) -> Animation:
        """Se penche vers quelqu'un et lui glisse un mot. `rest()` pour se redresser."""
        heading = np.sign(listener.value("x") - self.value("x"))
        near_arm = "right_arm" if heading > 0 else "left_arm"
        new = self._new_bubble(content, heading * RIGHT, **options)
        self.speech = [*self.speech, new]
        leaning = self.act(
            run_time, lean=-5 * heading, tilt=-5 * heading,
            look_x=heading, look_y=0, turn=16 * heading, **{near_arm: 46},
        )
        return AnimationGroup(leaning, new.open(0.7 * run_time))

    def hush(self, run_time=0.22) -> Animation:
        """Ferme toutes ses bulles de parole."""
        closing = [bubble.close(run_time) for bubble in self.speech]
        self.speech = []
        return AnimationGroup(*closing) if closing else self.act(run_time)

    def think(self, content, side=UP, run_time=0.4, **options) -> Animation:
        """Pense quelque chose. Une seule pensée à la fois."""
        new = self._new_bubble(content, side, thought=True, **options)
        before = [self.thought.close()] if self.thought else []
        self.thought = new
        return AnimationGroup(*before, new.open(run_time))

    def forget(self, run_time=0.22) -> Animation:
        """Ferme sa bulle de pensée."""
        if self.thought is None:
            return self.act(run_time)
        closing = self.thought.close(run_time)
        self.thought = None
        return closing

    def _new_bubble(self, content, side, **options) -> Bubble:
        """Une bulle accrochée à sa tête : au sommet de son crâne (ou de ce qu'il porte), ou au coin du côté où elle se met."""
        x, y = np.sign(np.round(np.asarray(side, dtype=float)[:2], 3))
        hook = (0, self.TALL - self.NECK + self.hat) if y > 0 else (26 * x, self.TALL - self.NECK)
        bubble = Bubble(content, side=side, **options).follow(self, "head", (hook[0] * FINE, hook[1] * FINE), lag=0)
        return bubble.set_z_index(self.z_index + 10)


class Sparks(Puppet):
    """Des étincelles autour d'une tête : une idée vient de jaillir."""
    channels = dict(spread=0.0)     # 0 : pas encore sorties, 1 : envolées
    ANGLES = (-78, -52, 52, 78)     # vers les côtés : au-dessus de la tête, il y a ses bulles

    def build(self):
        self.body = self.attach(Tiles(room=3 * len(self.ANGLES)))
        self.set_z_index(5)

    def articulate(self, pose):
        if not 0.02 < pose.spread < 0.92:
            self.body.lay([])
            return
        reach = 34 + 16 * (1 - (1 - pose.spread) ** 3)
        tall = PIXEL if pose.spread > 0.7 else 2 * PIXEL
        quads = []
        for angle in np.radians(1.2 * np.array(self.ANGLES)):
            x, y = (int(np.round(PIXEL * np.round(reach * f / PIXEL))) for f in (-np.sin(angle), np.cos(angle)))
            quads += [(x - 3, y, x + 6, y + tall, INK), (x, y - 3, x + 3, y + tall + 3, INK), (x, y, x + 3, y + tall, MARK)]
        self.body.lay(quads)

    def burst(self, run_time=0.6) -> Act:
        burst = self.act(run_time, spread=[(1, 1, linear)])
        burst.remover = True
        return burst
