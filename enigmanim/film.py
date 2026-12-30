"""
Le film de la scène, pour revenir en arrière.

    self.bookmark("regles")                     # un instant à retrouver ; le film commence
    ...
    self.speak("retour")
    self.play(self.rewind(debut="regles"))      # au mot « debut », on y est revenu

Le film ne garde pas des images, mais l'état de chaque objet. À la fin du retour,
la scène est donc vraiment revenue en arrière : les personnages y sont vivants et
l'histoire peut repartir de là.
"""
from __future__ import annotations

from bisect import bisect_right
from typing import NamedTuple

import numpy as np
from pydub import AudioSegment
from scipy.interpolate import CubicHermiteSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter1d

from manimlib.mobject.mobject import Mobject

from .engine import Motion, drawn_state, restore_state
from .puppet import Puppet
from .sprites import Tiles
from .theme import CREAM, FINE, INK, PIXEL, WHITE

__all__ = ["Film", "Rewind"]


class State(NamedTuple):
    """Ce qu'il faut savoir d'un objet pour le remettre comme il était."""
    drawn: tuple[bytes, ...]
    parts: tuple[Mobject, ...]
    note: dict | None               # seulement pour les marionnettes


class Film:
    EVERY = 2                       # une image sur deux suffit

    def __init__(self, scene):
        self.scene = scene
        self.rolling = True
        self.times: list[float] = []
        self.shots: list[tuple[tuple[Mobject, ...], dict[Mobject, State]]] = []
        self._latest: dict[Mobject, State] = {}
        self._skipped = self.EVERY

    def roll(self):
        """Appelé à chaque image de la vidéo."""
        self._skipped += 1
        if self.rolling and self._skipped >= self.EVERY:
            self.capture()

    def capture(self):
        """Note l'état de la scène. Ce qui n'a pas changé n'est pas noté deux fois."""
        self._skipped = 0
        states = {}
        for mobject in self.scene.get_mobject_family_members():
            state = State(
                drawn_state(mobject),
                tuple(mobject.submobjects),
                mobject.note() if isinstance(mobject, Puppet) else None,
            )
            before = self._latest.get(mobject)
            states[mobject] = before if state == before else state
        self._latest = states
        self.times.append(self.scene.time)
        self.shots.append((tuple(self.scene.mobjects), states))

    def show(self, time: float, *extras: Mobject):
        """Remet la scène comme elle était à cet instant, avec des objets en plus par-dessus."""
        latest = bisect_right(self.times, time + 1e-6) - 1
        mobjects, states = self.shots[max(latest, 0)]
        for mobject, state in states.items():
            if tuple(mobject.submobjects) != state.parts:
                mobject.set_submobjects(list(state.parts))
            if drawn_state(mobject) != state.drawn:
                restore_state(mobject, state.drawn)
            if state.note is not None:
                mobject.recall(state.note)
        if tuple(self.scene.mobjects) != (*mobjects, *extras):
            self.scene.clear()
            self.scene.add(*mobjects, *extras)


class Rewind(Motion):
    """
    Le retour en arrière. `stops` associe des secondes de l'animation à des
    instants du film ; entre deux, le film défile plus ou moins vite, et il
    ralentit un peu à chaque étape pour qu'on la reconnaisse.
    """
    LINGER = 0.4                    # durée du ralenti autour d'une étape, en secondes

    def __init__(self, film: Film, stops: list[tuple[float, float]]):
        (start, now), *middle, last = [(0.0, film.scene.time), *stops]
        steps = [(start, now)]
        for time, moment in middle:
            steps += [(time, moment + 0.3), (time + self.LINGER, moment - 0.3)]
        steps.append(last)
        times, moments = np.array(steps, dtype=float).T
        # Une courbe sans à-coups, à l'arrêt aux deux bouts
        slopes = PchipInterpolator(times, moments).derivative()(times)
        slopes[[0, -1]] = 0
        self.path = CubicHermiteSpline(times, moments, slopes)
        self.film = film
        self.sign = RewindSign(film.scene.frame)
        super().__init__(film.scene.frame, run_time=times[-1])

    def begin(self):
        super().begin()
        self.film.rolling = False

    def interpolate(self, alpha):
        self.film.show(float(self.path(min(alpha, 1) * self.run_time)), self.sign)

    def finish(self):
        super().finish()
        self.film.show(float(self.path(self.run_time)))      # sans le signe

    def sound(self, tape: AudioSegment, gain: float = -14.0) -> AudioSegment:
        """La bande son, rembobinée exactement comme l'image. `gain` : niveau par rapport à la voix."""
        tape = tape.set_channels(1).set_sample_width(2)
        rate = tape.frame_rate
        samples = np.array(tape.get_array_of_samples(), dtype=float)
        # Le souffle de la bande, pour que le retour s'entende aussi entre les phrases
        hiss = gaussian_filter1d(np.random.default_rng(0).normal(size=len(samples)), 0.0004 * rate)
        samples += 0.05 * samples.std() * hiss / hiss.std()
        # Chaque échantillon est la moyenne de ce que la bande a parcouru : plus
        # elle défile vite, plus le son est aigu et léger, sans grésiller
        heard = np.concatenate([[0], np.cumsum(samples)])
        where = np.clip(self.path(np.arange(0, self.run_time, 1 / rate)) * rate, 0, len(samples))
        crossed = np.diff(where)
        crossed[np.abs(crossed) < 1e-3] = np.inf
        sound = np.diff(np.interp(where, np.arange(len(heard)), heard)) / crossed
        # Même volume à toutes les vitesses, et des bords en douceur
        volume = np.sqrt(gaussian_filter1d(sound ** 2, 0.04 * rate))
        sound /= np.maximum(volume, 0.1 * volume.max()) + 1e-9
        sound *= np.minimum(1, np.minimum(np.arange(len(sound)), np.arange(len(sound))[::-1]) / (0.15 * rate))
        sound *= np.abs(samples).max() * 10 ** (gain / 20) / max(np.abs(sound).max(), 1e-9)
        return AudioSegment(sound.astype("<i2").tobytes(), frame_rate=rate, sample_width=2, channels=1)


class RewindSign(Puppet):
    """Le signe « retour rapide » et ses lignes de balayage, collés à l'écran."""
    SPOT = (-0.74, -0.385)          # place du signe, en hauteurs d'image depuis le centre

    def __init__(self, frame):
        self.frame = frame
        super().__init__()
        self.set_z_index(90)
        self._leash = (frame,)
        self.pull(0)
        self.settle()

    def build(self):
        self.stripes = self.attach(Tiles(room=3)).set_opacity(0.30)
        self.sign = self.attach(Tiles(room=60))

    def articulate(self, pose):
        tall = self.frame.get_height() / FINE
        wide = tall * 16 / 9
        stripes = []
        for i in range(3):
            y = int(tall * (((self.clock * (0.9 + 0.35 * i) + 0.37 * i) % 1) * 1.1 - 0.55))
            stripes.append((-wide, y, wide, y + 6 + 4 * i, WHITE))
        self.stripes.lay(stripes)
        if (2.5 * self.clock) % 1 > 0.7:                     # il clignote
            self.sign.lay([])
            return
        x, y = (int(PIXEL * np.round(s * tall / PIXEL)) for s in self.SPOT)
        rows = [(x + PIXEL * (abs(j) + 6 * k), y + PIXEL * j, x + PIXEL * (5 + 6 * k), y + PIXEL * (j + 1))
                for k in range(2) for j in range(-4, 5)]
        around = [box for x0, y0, x1, y1 in rows
                  for box in ((x0 - PIXEL, y0 - 1, x1 + PIXEL, y1 + 1, INK), (x0, y0 - PIXEL, x1, y1 + PIXEL, INK))]
        self.sign.lay(around + [(*row, CREAM) for row in rows])

    def pull(self, dt):
        x, y = self.frame.get_center()[:2]
        self.put("x", x).put("y", y)
