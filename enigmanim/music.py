"""
La musique de fond.

    class MaVideo(Stage):
        music = "musique.mp3"

Son niveau se règle tout seul : discret quand la voix parle, un peu plus présent
dans les silences. Quand l'image revient en arrière, la musique aussi ; elle
reprend ensuite de façon à se terminer en même temps que la vidéo.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from pydub import AudioSegment
from scipy.ndimage import binary_closing, gaussian_filter1d
from scipy.signal import butter, sosfiltfilt

__all__ = ["Music"]


class Music:
    TALK, REST = -19.0, -12.0       # niveau pendant le récit et dans les silences, en dB sous la voix
    PAUSE = 2.3                     # un silence plus court fait encore partie du récit, en secondes
    BACKWARD = 2                    # vitesse du retour en arrière : une octave plus haut
    STEP = 100                      # mesures du volume par seconde

    def __init__(self, path: str | Path):
        sound = AudioSegment.from_file(str(path))
        self.rate = sound.frame_rate
        self.tape = self._samples(sound)

    def _samples(self, sound: AudioSegment) -> np.ndarray:
        sound = sound.set_frame_rate(self.rate).set_channels(2).set_sample_width(2)
        return np.array(sound.get_array_of_samples(), dtype=float).reshape(-1, 2) / 2 ** 15

    def under(self, voice: AudioSegment, duration: float,
              rewinds: list[tuple[float, float]] = ()) -> AudioSegment:
        """La bande son complète. `rewinds` : début et fin de chaque retour en arrière, en secondes."""
        length = int(duration * self.rate)
        speech = self._samples(voice)[:length]
        speech = np.vstack([speech, np.zeros((length - len(speech), 2))])

        talking = self._talking(speech)
        voice_level = self._loudness(speech, talking) if talking.any() else 0.2
        gain = voice_level / self._loudness(self.tape)
        level = np.where(talking, self.TALK, self.REST).astype(float)
        level = np.interp(np.arange(length) / self.rate * self.STEP, np.arange(len(level)),
                          gaussian_filter1d(level, 0.35 * self.STEP))
        played = self._play(length, rewinds) * (gain * 10 ** (level / 20))[:, None]

        mix = speech + played
        mix *= min(1, 0.85 / np.abs(mix).max())         # une petite marge : rien ne sature
        return AudioSegment((mix * 2 ** 15).astype("<i2").tobytes(),
                            frame_rate=self.rate, sample_width=2, channels=2)

    def _play(self, length: int, rewinds) -> np.ndarray:
        """Ce que l'on entend de la bande, à l'endroit puis à l'envers."""
        time = np.arange(length) / self.rate
        speed = np.ones(length)
        volume = np.clip((time[-1] - time) / 2, 0, 1)
        for start, end in rewinds:
            back = (time >= start) & (time < end)
            speed[back] = np.interp(time[back], [start, start + 0.4, end - 0.6, end],
                                    [1, -self.BACKWARD, -self.BACKWARD, 0])
            volume *= np.where(time < end, 1, np.clip((time - end) / 1.5, 0, 1) ** 2)
        volume *= np.minimum(np.abs(speed), 1)          # une bande arrêtée ne s'entend pas
        where = np.cumsum(speed) - 1
        if rewinds:
            # La bande reprend là où il faut pour finir en même temps que la vidéo
            resume = int(np.ceil(rewinds[-1][1] * self.rate))
            where[resume:] = len(self.tape) - np.arange(length - resume, 0, -1)
        whole = np.floor(where).astype(int)
        part = (where - whole)[:, None]

        def read(tape):
            return (1 - part) * tape[whole % len(tape)] + part * tape[(whole + 1) % len(tape)]

        sound = read(self.tape)
        if rewinds:
            # À l'envers et plus vite, les aigus seraient stridents : ils sont adoucis
            softer = np.clip(1 - speed, 0, 1)[:, None]
            soft = sosfiltfilt(butter(2, 5000, fs=self.rate, output="sos"), self.tape, axis=0)
            sound += softer * (read(soft) - sound)
        return sound * volume[:, None]

    def _blocks(self, samples) -> np.ndarray:
        step = self.rate // self.STEP
        return np.sqrt(np.mean(samples[:len(samples) // step * step].reshape(-1, step * 2) ** 2, axis=1))

    def _talking(self, speech) -> np.ndarray:
        """Pour chaque centième de seconde : est-on pendant le récit, courtes pauses comprises ?"""
        loud = self._blocks(speech)
        talking = loud > 0.05 * max(loud.max(), 1e-9)
        pause = int(self.PAUSE * self.STEP)
        return binary_closing(np.pad(talking, pause), np.ones(pause))[pause:-pause]

    def _loudness(self, samples, chosen=None) -> float:
        """Le niveau moyen des passages choisis, sans compter les graves, que l'oreille entend peu."""
        blocks = self._blocks(sosfiltfilt(butter(2, 150, "highpass", fs=self.rate, output="sos"), samples, axis=0))
        if chosen is not None and chosen[:len(blocks)].any():
            blocks = blocks[chosen[:len(blocks)]]
        return max(float(np.sqrt(np.mean(blocks ** 2))), 1e-6)
