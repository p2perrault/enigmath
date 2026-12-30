"""
La voix : un récit enregistré phrase par phrase.

Un dossier contient un fichier son par phrase, et `cues.json`, qui donne la durée
de chacune et l'instant où tombent ses repères :

    { "somme": {"duration": 3.4, "cues": {"somme": 1.62}}, ... }

Dans une scène, `self.speak("somme")` lance la phrase, puis `self.cue("somme")`
attend ce mot-là. On peut remplacer n'importe quel fichier par son propre
enregistrement : les repères s'étirent avec la nouvelle durée.
"""
from __future__ import annotations

import json
from math import gcd
from pathlib import Path

import numpy as np
from pydub import AudioSegment
from scipy.ndimage import maximum_filter1d, median_filter, uniform_filter1d
from scipy.signal import butter, resample_poly, sosfiltfilt

__all__ = ["Voice"]          # « Line » (une phrase) reste interne : le nom est celui du segment de manim


class Voice:
    """
    Toutes les phrases d'un dossier : `voice["somme"]`.

    lips    un autre dossier, dont les bouches suivent la voix. Quand une vidéo a une seule image pour deux langues,
            les deux récits ont les mêmes durées (outils/accorde.py), et les bouches sont les mêmes dans les deux.
    """

    def __init__(self, folder: str | Path, lips: str | Path | None = None):
        self.folder = Path(folder)
        self.lips = Voice(lips) if lips is not None else None
        self._table = None

    @property
    def table(self) -> dict:
        """Lu à la première phrase demandée : une langue pas encore enregistrée ne gêne pas l'autre."""
        if self._table is None:
            self._table = json.loads((self.folder / "cues.json").read_text(encoding="utf-8"))
        return self._table

    def __getitem__(self, name: str) -> "Line":
        if name not in self.table:
            raise KeyError(f"Pas de phrase « {name} ». Il y a : {', '.join(self.table)}")
        path = self.folder / f"{name}.wav"
        if not path.exists() and (self.folder / f"{name}.flac").exists():
            path = self.folder / f"{name}.flac"      # le même son, compressé sans perte
        line = Line(path, **self.table[name])
        if self.lips is not None:
            model = self.lips[name]
            line.opening, line.rounding = model.opening, model.rounding
        return line


class Line:
    """Une phrase : son fichier, sa durée, ses repères, et la bouche au fil du temps : son ouverture, son arrondi."""
    OPENING_RATE = 200      # mesures de l'ouverture de la bouche par seconde
    QUIET = 12.0            # un mot plus doux que les autres, jusqu'à 12 dB, ouvre autant la bouche
    AJAR = 0.10             # au-dessus, la bouche est dessinée ouverte

    def __init__(self, path: Path, duration: float, cues: dict[str, float]):
        sound = AudioSegment.from_file(str(path)).set_channels(1).set_sample_width(2)
        self.path = path
        self.duration = sound.duration_seconds
        self.cues = {name: time * self.duration / duration for name, time in cues.items()}
        samples = np.array(sound.get_array_of_samples(), dtype=float)
        self.opening, self.rounding = self._mouth(samples, sound.frame_rate)

    def at(self, curve: np.ndarray, time: float) -> float:
        """La valeur d'une de ces deux courbes, `time` secondes après le début de la phrase ; 0 avant et après."""
        return float(np.interp(time * self.OPENING_RATE, np.arange(len(curve)), curve, left=0, right=0))

    @staticmethod
    def _formants(samples: np.ndarray, rate: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Les deux premières résonances de la bouche, tous les 10 ms (prédiction linéaire) : la première monte quand la
        mâchoire s'ouvre (« i » 270 Hz, « a » 750 Hz), la seconde baisse quand les lèvres s'arrondissent (« i » 2000 Hz,
        « ou » 800 Hz). Renvoie les instants, puis les deux.
        """
        fs, n, hop, order = 11000, 330, 110, 12
        g = gcd(rate, fs)
        sound = resample_poly(samples, fs // g, rate // g)
        sound = np.append(sound[:1], sound[1:] - 0.95 * sound[:-1])
        sound = np.pad(sound, (0, max(n + hop - len(sound), 0)))
        frames = np.lib.stride_tricks.sliding_window_view(sound, n)[::hop] * np.hamming(n)
        auto = np.fft.irfft(np.abs(np.fft.rfft(frames, 1024)) ** 2)[:, :order + 1]
        auto[:, 0] = 1.0001 * auto[:, 0] + 1e-6
        lag = np.abs(np.arange(order)[:, None] - np.arange(order))
        poles = np.zeros((len(frames), order, order))
        poles[:, 0] = np.linalg.solve(auto[:, lag], auto[:, 1:, None])[..., 0]
        poles[:, np.arange(1, order), np.arange(order - 1)] = 1
        z = np.linalg.eigvals(poles)
        pitch, width = np.angle(z) * fs / (2 * np.pi), -np.log(np.abs(z) + 1e-12) * fs / np.pi
        pitch = np.sort(np.where((pitch > 180) & (width < 500), pitch, 9999.0), axis=1)
        return (np.arange(len(frames)) * hop + n / 2) / fs, pitch[:, 0], pitch[:, 1]

    def _steady(self, opening: np.ndarray) -> np.ndarray:
        """Ni ouverture ni fermeture éclair : la bouche garde chaque état au moins trois images (`AJAR` : le seuil du dessin)."""
        opening, short = opening.copy(), int(0.055 * self.OPENING_RATE)
        for state in (True, False):                                   # d'abord les fermetures trop brèves, puis les ouvertures
            shut = np.concatenate([[False], (opening <= self.AJAR) == state, [False]])
            edges = np.flatnonzero(np.diff(shut.astype(int)))
            for first, last in zip(edges[::2], edges[1::2]):
                if last - first < short:
                    if state and 0 < first and last < len(opening):   # une fermeture entre deux syllabes : on reste entrouvert
                        opening[first:last] = self.AJAR + 0.01
                    elif not state:                                   # une ouverture : on la prolonge des deux côtés
                        middle = (first + last) // 2
                        spot = slice(max(middle - short // 2, 0), middle + short // 2 + 1)
                        opening[spot] = np.maximum(opening[spot], self.AJAR + 0.01)
        return opening

    def _mouth(self, samples: np.ndarray, rate: int) -> tuple[np.ndarray, np.ndarray]:
        """
        L'ouverture de la bouche, de 0 à 1, et son arrondi, de -1 (« i », lèvres étirées) à 1 (« ou »). Elle s'ouvre sur
        chaque voyelle (grand sur un « a », peu sur un « i ») et se referme entre les syllabes, en douceur, un peu
        avant le son, comme au dessin animé.
        """
        # Le volume, dans les fréquences des voyelles (les « s » n'ouvrent pas la bouche)
        voiced = sosfiltfilt(butter(2, (250, 3500), "bandpass", fs=rate, output="sos"), samples)
        step = max(rate // self.OPENING_RATE, 1)
        power = np.mean(voiced[:len(voiced) // step * step].reshape(-1, step) ** 2, axis=1)
        level = 10 * np.log10(np.maximum(uniform_filter1d(power, 5), 0) + 1e-9)     # fenêtres de 25 ms
        # Ouverte près du volume le plus fort des mots voisins (une fin de phrase, plus douce, ouvre aussi la bouche),
        # fermée 18 dB en dessous, et fermée aussi quand le son retombe entre deux syllabes
        around, top = maximum_filter1d(level, int(0.9 * self.OPENING_RATE)), np.percentile(level, 97)
        loud = np.clip((level - np.clip(uniform_filter1d(around, int(0.3 * self.OPENING_RATE)), top - self.QUIET, top) + 18) / 14, 0, 1)
        peak = maximum_filter1d(level, int(0.2 * self.OPENING_RATE))
        target = loud * np.clip((level - peak + 8) / 6, 0, 1)
        # La voyelle : la mâchoire et les lèvres, lues dans les résonances ; sur un « s » ou un « j », les dents se touchent
        times, first, second = self._formants(samples, rate)
        hiss = first > 1000
        jaw = np.where(hiss, 0.15, np.clip((first - 230) / 470, 0.32, 1))
        lips = np.where(hiss | (second > 5000), 0.0, np.clip((1300 - second) / 450, -1, 1))
        at = np.arange(len(target)) / self.OPENING_RATE
        jaw, lips = (np.interp(at, times, median_filter(curve, 5)) for curve in (jaw, lips))
        target = target * jaw
        # S'ouvre en 25 ms environ, se referme en 45 ms
        opening, value = np.empty_like(target), 0.0
        rise, fall = (1 - np.exp(-1 / (self.OPENING_RATE * seconds)) for seconds in (0.025, 0.045))
        for i, goal in enumerate(target):
            value += (rise if goal > value else fall) * (goal - value)
            opening[i] = value
        window = np.hanning(7)
        opening = self._steady(np.convolve(opening, window / window.sum(), mode="same"))
        rounding = uniform_filter1d(lips, 9)
        early = int(0.055 * self.OPENING_RATE)            # une bouche dessinée est en avance d'une ou deux images
        return tuple(np.concatenate([curve[early:], np.zeros(early)]) for curve in (opening, rounding))
