"""
La musique de fond : une ritournelle jouée par une console 8-bit (ondes carrées, triangle pour la basse), à la durée voulue.

    python enigmanim/outils/compose.py musique.mp3 180.95 3.6

compose un morceau de 180,95 s dont l'accord final tombe 3,6 s avant la fin. La forme s'allonge (A B A' B ... A2) et le tempo
s'ajuste un peu. Une vidéo dont la durée a changé s'en sert toute seule (render.py).

    pip install soundfile pyloudnorm            (et ffmpeg, pour le mp3)
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pyloudnorm
import soundfile
from scipy.signal import butter, sosfiltfilt

if len(sys.argv) != 4:
    sys.exit("usage : python compose.py sortie.mp3 durée accord_final   (en secondes ; l'accord, compté depuis la fin)")
OUT, LENGTH, ENDING = Path(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
RATE = 44100
LOUDNESS = -20                            # le niveau du morceau, en LUFS

# ------------------------------------------------------------------ la partition

# Les accords : la basse, la quinte (ou une autre note) du troisième temps, les quatre notes de la marimba
CHORDS = {
    "C": (48, 43, (60, 64, 67, 74)), "Fm6/C": (48, 41, (60, 65, 68, 74)), "E7/B": (47, 40, (59, 64, 68, 74)),
    "Am7": (45, 40, (57, 64, 67, 72)), "D9/F#": (42, 45, (57, 64, 66, 72)), "F": (41, 48, (57, 60, 64, 69)),
    "Fm6": (41, 44, (56, 60, 65, 74)), "Gsus": (43, 43, (55, 60, 62, 65)), "G7": (43, 47, (55, 59, 62, 65)),
    "Am9": (45, 40, (57, 60, 64, 71)), "Em7/G": (43, 47, (55, 62, 64, 71)), "C/E": (40, 43, (55, 60, 64, 67)),
    "Dm7": (38, 45, (57, 60, 62, 65)), "A7/C#": (37, 45, (57, 61, 64, 67)), "Fm6/Ab": (44, 41, (56, 60, 62, 65)),
    "C/G": (43, 48, (60, 64, 67, 72)),
}
INTRO = [("C",), ("C",)]
A = [("C",), ("Fm6/C",), ("C",), ("E7/B",), ("Am7",), ("D9/F#",), ("F",), ("Gsus", "G7")]
B = [("Am9",), ("Em7/G",), ("F",), ("C/E",), ("Dm7",), ("A7/C#",), ("Dm7", "Fm6/Ab"), ("Gsus", "G7")]
A2 = [("C",), ("Fm6/C",), ("C",), ("E7/B",), ("Am7",), ("D9/F#",), ("F", "Fm6"), ("C/G", "G7")]
END = [("C",), ("Fm6/C",)]

# Les mélodies : pour chaque mesure, des (temps, durée, note). Une question (qui monte), une réponse (qui descend) : toujours deux
# croches, puis une note tenue
THEME = [
    [(1, .5, 76), (1.5, .5, 79), (2, 2, 86)], [(1, .5, 86), (1.5, .5, 84), (2, 2, 80)],
    [(1, .5, 76), (1.5, .5, 79), (2, 2, 88)], [(1, .5, 86), (1.5, .5, 83), (2, 2, 80)],
    [(1, .5, 81), (1.5, .5, 84), (2, 2, 88)], [(1, .5, 84), (1.5, .5, 81), (2, 2, 78)],
    [(1, .5, 81), (1.5, .5, 84), (2, 1, 88), (3, 1, 84)], [(0, 1.5, 86), (2, 1.5, 83)],
]
THEME_LOW = [[(beat, long, pitch - 12) for beat, long, pitch in bar] for bar in THEME]
SECOND = [
    [(0, 3, 71), (3, 1, 72)], [(0, 2, 74), (2, 2, 71)], [(0, 3, 69), (3, 1, 71)], [(0, 3.5, 67)],
    [(0, 1, 65), (1, 1, 69), (2, 2, 72)], [(0, 2, 76), (2, 2, 73)], [(0, 2, 74), (2, 2, 72)], [(0, 2, 72), (2, 2, 71)],
]
ECHO = {1: (83, 86, 91), 3: (79, 84, 88), 5: (81, 85, 88)}
LAST = THEME[:6] + [[(1, .5, 81), (1.5, .5, 84), (2, 1, 86), (3, 1, 80)], [(0, .5, 79), (.5, .5, 84), (1, 1, 88), (2, 1.5, 86)]]

# La forme : autant de sections de huit mesures qu'il en faut (plus deux mesures d'entrée et deux de fin), au tempo le plus
# proche de 96 à la noire ; il ralentit sur les six derniers temps
SLOWER = (.97, .94, .90, .85, .78, .70)


def tempo_for(sections: int) -> float:
    """Le tempo pour que l'accord final tombe au bon moment."""
    beats = 4 * (8 * sections + 4)
    return ((beats - 6) * 60 + sum(60 / ratio for ratio in SLOWER)) / (LENGTH - ENDING)


count = min(range(2, 13), key=lambda n: abs(tempo_for(n) - 96))
BPM = tempo_for(count)
FORM = [("A", "B", "A'", "B")[k % 4] for k in range(count - 1)] + ["A2"]
FINAL = 4 * (8 * count + 4)               # le temps de l'accord final
TEMPO = [(0, BPM), *((FINAL - 6 + k, BPM * ratio) for k, ratio in enumerate(SLOWER))]

rng = np.random.default_rng(7)
notes = {name: [] for name in ("marimba", "basse", "pizz", "celesta", "vibra", "cordes", "harpe")}


def seconds(beat: float) -> float:
    """L'instant d'un temps de la partition."""
    total = 0.0
    for (start, bpm), (end, _) in zip(TEMPO, [*TEMPO[1:], (1e9, 0)]):
        if beat <= start:
            break
        total += (min(beat, end) - start) * 60 / bpm
    return total


def play(who: str, beat: float, length: float, pitch: int, strength: float, swing: float = 0.010):
    """Une note, jouée comme par une main : son instant et sa force varient un peu."""
    late = rng.normal(0, swing) * BPM / 60
    notes[who].append((max(beat + late, 0), length, pitch, int(np.clip(strength + rng.normal(0, 2.5), 8, 120))))


def accompany(bars, start: float, level: float = 1.0, offbeat: bool = True, pad: float = 0):
    """Un tic-tac de croches à la marimba, la basse, les contretemps, et une nappe."""
    for i, bar in enumerate(bars):
        share = 4 / len(bar)
        for j, name in enumerate(bar):
            (bass, fifth, tones), at = CHORDS[name], start + 4 * i + j * share
            for k, n in enumerate((0, 3, 1, 3, 2, 3, 1, 3) if len(bar) == 1 else (0, 3, 1, 2)):
                play("marimba", at + 0.5 * k, 0.45, tones[n], level * (54 if k == 0 else 46 if k % 2 == 0 else 37), 0.005)
            play("basse", at, 1.4 if share == 4 else 1.8, bass, level * 66)
            if share == 4:
                play("basse", at + 2, 1.2, fifth, level * 50)
            if offbeat:
                for beat in ((1, 3) if share == 4 else (1,)):
                    for pitch in tones[1:3]:
                        play("pizz", at + beat, 0.3, pitch, level * 44)
            if pad:
                for pitch in tones[:3]:
                    play("cordes", at, share * 0.98, pitch, pad, 0)


def sing(who: str, start: float, bars, strength: float):
    for i, bar in enumerate(bars):
        for beat, length, pitch in bar:
            play(who, start + 4 * i + beat, length, pitch, strength + (4 if length >= 1.5 else 0))


def score():
    """Tout le morceau, note par note."""
    accompany(INTRO, 0, 0.9, offbeat=False)
    play("harpe", 6, 2, 67, 46)
    play("harpe", 7, 1, 72, 48)
    at = 8
    for section in FORM:
        if section == "A":
            accompany(A, at, 0.95, pad=26)
            sing("celesta", at, THEME, 62)
        elif section == "A'":
            accompany(A, at, 0.95, pad=30)
            sing("vibra", at, THEME_LOW, 60)
        elif section == "B":
            accompany(B, at, 0.90, offbeat=False, pad=34)
            sing("vibra", at, SECOND, 54)
            for bar, pitches in ECHO.items():
                for k, pitch in enumerate(pitches):
                    play("celesta", at + 4 * bar + 2.5 + 0.5 * k, 0.6, pitch, 46)
        else:
            accompany(A2, at, 1.0, pad=32)
            sing("celesta", at, LAST, 65)
        at += 32
    accompany(END, at, 0.92, pad=32)
    for k, pitch in enumerate((72, 76, 79, 81, 86)):
        play("celesta", at + 0.5 + 0.5 * k, 0.8, pitch, 56)
    for k, pitch in enumerate((80, 84, 86)):
        play("celesta", at + 5 + k, 1.2, pitch, 54 - 3 * k)
    for k, pitch in enumerate((48, 55, 64, 67, 74, 79)):                  # l'accord final
        play("harpe", FINAL + 0.07 * k, 5, pitch, 62, 0)
    for pitch in (60, 64, 67):
        play("cordes", FINAL, 2.5, pitch, 30, 0)
    play("basse", FINAL, 4, 36, 66, 0)
    play("celesta", FINAL + 0.42, 4, 84, 60, 0)
    play("celesta", FINAL + 0.46, 4, 88, 56, 0)


# ------------------------------------------------------------------ la console

# Les voix : onde, rapport cyclique, attaque, chute (s), niveau tenu, relâchement, vibrato, volume, panoramique
VOICES = dict(
    celesta=dict(wave="pulse", duty=0.25, attack=0.004, decay=0.35, sustain=0.55, release=0.07, vibrato=0.22, gain=0.30, pan=0.0),
    vibra=dict(wave="pulse", duty=0.50, attack=0.006, decay=0.40, sustain=0.45, release=0.08, vibrato=0.15, gain=0.24, pan=-0.35),
    marimba=dict(wave="pulse", duty=0.125, attack=0.002, decay=0.22, sustain=0.0, release=0.03, vibrato=0.0, gain=0.24, pan=-0.5),
    basse=dict(wave="triangle", duty=0.5, attack=0.004, decay=0.60, sustain=0.75, release=0.05, vibrato=0.0, gain=0.30, pan=0.0),
    pizz=dict(wave="pulse", duty=0.25, attack=0.002, decay=0.10, sustain=0.0, release=0.03, vibrato=0.0, gain=0.14, pan=0.5),
    cordes=dict(wave="triangle", duty=0.5, attack=0.25, decay=1.0, sustain=0.8, release=0.30, vibrato=0.08, gain=0.16, pan=0.0),
    harpe=dict(wave="pulse", duty=0.125, attack=0.002, decay=0.70, sustain=0.0, release=0.20, vibrato=0.0, gain=0.18, pan=0.3),
)


def poly_blep(t: np.ndarray, dt: np.ndarray) -> np.ndarray:
    """La correction d'un saut de l'onde, pour qu'elle ne crisse pas (méthode PolyBLEP)."""
    out = np.zeros_like(t)
    first, last = t < dt, t > 1 - dt
    x = t[first] / dt[first]
    out[first] = x + x - x * x - 1
    x = (t[last] - 1) / dt[last]
    out[last] = x * x + x + x + 1
    return out


def pulse(freq: np.ndarray, duty: float) -> np.ndarray:
    dt = freq / RATE
    t = np.cumsum(dt) % 1
    wave = np.where(t < duty, 1.0, -1.0)
    wave += poly_blep(t, dt)
    wave -= poly_blep((t - duty) % 1, dt)
    return wave


def triangle(freq: np.ndarray) -> np.ndarray:
    """Le triangle des vieilles consoles : seize marches par demi-onde."""
    t = np.cumsum(freq / RATE) % 1
    return np.round(30 * np.abs(t - 0.5)) / 7.5 - 1


def note(voice: str, start: float, end: float, pitch: int, strength: float) -> np.ndarray:
    v = VOICES[voice]
    held = max(end - start, 0.03)
    time = np.arange(int((held + v["release"]) * RATE)) / RATE
    freq = 440.0 * 2 ** ((pitch - 69) / 12) * np.ones(len(time))
    if v["vibrato"]:                                          # il arrive après un temps, comme le ferait un musicien
        depth = v["vibrato"] * np.clip((time - 0.18) / 0.25, 0, 1)
        freq *= 2 ** (depth * np.sin(2 * np.pi * 5.5 * time) / 12)
    wave = triangle(freq) if v["wave"] == "triangle" else pulse(freq, v["duty"])
    env = np.minimum(time / v["attack"], 1.0)
    env *= v["sustain"] + (1 - v["sustain"]) * np.exp(-time / v["decay"])
    env *= (1 - np.clip((time - held) / v["release"], 0, 1)) ** 2
    return wave * env * v["gain"] * (strength / 100) ** 1.3


def perform() -> np.ndarray:
    """Le morceau joué, en stéréo."""
    end = int((seconds(FINAL) + ENDING) * RATE)
    track = np.zeros((end + RATE, 2))
    for voice, played in notes.items():
        pan = VOICES[voice]["pan"]
        left, right = np.sqrt((1 - pan) / 2), np.sqrt((1 + pan) / 2)
        for beat, duration, pitch, strength in played:
            start = seconds(beat)
            i = int(start * RATE)
            sound = note(voice, start, seconds(beat + duration), pitch, strength)[:len(track) - i]
            track[i:i + len(sound), 0] += left * sound
            track[i:i + len(sound), 1] += right * sound
    delay = int(0.135 * RATE)                                 # un peu d'espace : un écho court, croisé entre les deux côtés
    echo = np.zeros_like(track)
    echo[delay:] = track[:-delay, ::-1] * 0.16
    sound = (track + echo)[:end]
    sound = sosfiltfilt(butter(1, 45, "highpass", fs=RATE, output="sos"), sound, axis=0)           # les graves inutiles
    sound = sosfiltfilt(butter(2, 6000, "lowpass", fs=RATE, output="sos"), sound, axis=0)          # les aigus qui piquent
    sound = sound - 0.40 * sosfiltfilt(butter(1, (900, 3200), "bandpass", fs=RATE, output="sos"), sound, axis=0)      # de la place pour la voix
    sound *= np.clip((end - np.arange(end)) / (1.8 * RATE), 0, 1)[:, None] ** 1.5                  # la fin de la résonance
    return sound * 10 ** ((LOUDNESS - pyloudnorm.Meter(RATE).integrated_loudness(sound)) / 20)


score()
sound = perform()
with tempfile.TemporaryDirectory() as folder:
    wav = Path(folder) / "morceau.wav"
    soundfile.write(wav, sound, RATE, subtype="PCM_24")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-c:a", "libmp3lame", "-b:a", "192k", OUT], check=True)
print(f"{OUT} : {len(sound) / RATE:.2f} s, {len(FORM)} sections à {BPM:.0f} à la noire, accord final à {seconds(FINAL):.2f} s")
