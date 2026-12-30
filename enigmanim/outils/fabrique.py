"""
Enregistre le récit d'une énigme, à partir de son `voix/textes.py`. On la donne par son numéro :

    pip install supertonic faster-whisper soundfile
    python enigmanim/outils/fabrique.py 2                 refait tout
    python enigmanim/outils/fabrique.py 2 fr choix fin    refait deux phrases en français
    python enigmanim/outils/fabrique.py 2 fr --garde      garde les sons présents (votre propre voix,
                                                                 en .wav ou .flac) et ne refait que les repères

Chaque phrase est dite plusieurs fois par une voix de synthèse (Supertonic 3),
puis réécoutée par un outil de dictée (Whisper) qui garde la prise la plus
claire et note à quel instant tombe chaque repère. Les deux modèles se
téléchargent tout seuls au premier lancement.

Résultat : les prises, dans `voix/prises/fr` et `voix/prises/en`, un fichier par
phrase, et les instants des repères dans `cues.json`. Il reste à les accorder :

    python enigmanim/outils/accorde.py 2 choix fin
"""
import json
import os
import re
import sys
import unicodedata
from difflib import SequenceMatcher
from math import gcd

import numpy as np
import soundfile
from faster_whisper import WhisperModel
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.signal import butter, resample_poly, sosfiltfilt
from supertonic import TTS

from dossier import texts, voices

if len(sys.argv) < 2:
    sys.exit("usage : python fabrique.py <numéro de l'énigme> [fr|en] [phrases...] [--garde]")
VOICES = voices(sys.argv[1])
TEXTS, SPELLING = texts(VOICES).TEXTS, texts(VOICES).SPELLING
VOICE = "M1"        # M1 à M5 : voix masculines, F1 à F5 : voix féminines
SPEED = 1.0
TAKES = int(os.environ.get("PRISES", 6))   # nombre de prises par phrase
LOUDNESS = -14.5    # niveau de la voix, en dB
MARK = re.compile(r"\{(\w+)\+?([\d.]*)\}")      # {nom} ou {nom+0.8}
# Ce que l'outil de dictée écrit de plusieurs façons
SPOKEN = {"1": ["un"], "one": ["un"], "100": ["cent"], "hundred": ["cent"], "sans": ["cent"], "sang": ["cent"]}
# Les petits nombres : l'outil écrit souvent des chiffres là où le texte a des mots
for _value, _names in enumerate([("zero",), (), ("two", "deux"), ("three", "trois"), ("four", "quatre"),
                                  ("five", "cinq"), ("six",), ("seven", "sept"), ("eight", "huit"),
                                  ("nine", "neuf"), ("ten", "dix"), ("eleven", "onze"), ("twelve", "douze")]):
    for _name in (str(_value), *_names):
        SPOKEN.setdefault(_name, [f"n{_value}"])


def speak(tts, text, lang, seed):
    """Une prise : le son, sans les silences du début et de la fin."""
    np.random.seed(seed)
    sound, _ = tts.synthesize(text, tts.get_voice_style(VOICE), lang=lang, speed=SPEED, total_steps=16)
    sound = sosfiltfilt(butter(2, 70, "highpass", fs=tts.sample_rate, output="sos"), sound[0])
    loud = np.flatnonzero(np.abs(sound) > 0.015 * np.abs(sound).max())
    start = max(loud[0] - int(0.02 * tts.sample_rate), 0)
    sound = sound[start:loud[-1] + int(0.08 * tts.sample_rate)]
    fade = np.minimum(1, np.arange(len(sound)) / (0.01 * tts.sample_rate))
    return sound * fade * np.minimum(1, 3 * fade[::-1])


def normalize(word):
    """Un mot sans majuscule, ni accent, ni ponctuation."""
    letters = unicodedata.normalize("NFD", word.lower())
    return re.sub(r"[^a-z0-9]", "", letters)


def listen(whisper, sound, rate, lang):
    """Les mots entendus : (mot, début en secondes, confiance)."""
    step = gcd(rate, 16000)
    sound = resample_poly(sound, 16000 // step, rate // step).astype(np.float32)
    segments, _ = whisper.transcribe(sound, language=lang, word_timestamps=True, beam_size=5)
    heard = []
    for word in (word for segment in segments for word in segment.words):
        for part in re.split(r"[-'’]", word.word):
            for name in SPOKEN.get(normalize(part), [normalize(part)]):
                if name:
                    heard.append((name, word.start, word.probability))
    return heard


def follow(text, heard, duration):
    """Fait correspondre le texte et les mots entendus : note de la prise, instants des repères."""
    words, marks = [], {}
    for piece in re.split(r"(\{[^}]+\})", text):
        if mark := MARK.fullmatch(piece):
            marks[mark[1]] = len(words)
        else:
            for part in re.split(r"[\s\-'’]+", piece):
                words += [name for name in SPOKEN.get(normalize(part), [normalize(part)]) if name]

    known = {}
    blocks = SequenceMatcher(None, words, [word for word, _, _ in heard], autojunk=False).get_matching_blocks()
    for i, j, size in blocks:
        known.update({i + k: heard[j + k][1] for k in range(size)})
    # Un mot mal reconnu est placé entre ses voisins
    places = sorted({0: 0.0, len(words): duration, **known}.items())
    times = np.interp(list(marks.values()), *zip(*places))
    extra = len(heard) - len(known)     # des mots en trop : une prise qui bégaie
    score = (len(known) - 2 * extra) / len(words) + 0.2 * np.mean([p for _, _, p in heard] or [0])
    return score, dict(zip(marks, times))


def loudness(sound, rate):
    """Le niveau toutes les 10 ms."""
    step = rate // 100
    return np.sqrt(np.mean(sound[:len(sound) // step * step].reshape(-1, step) ** 2, axis=1))


def settle(marks, sound, rate, text=""):
    """
    Un repère tombé dans un silence avance jusqu'au mot qui suit. Après une virgule ou un point, il va à la fin de la pause la
    plus proche, même si la dictée l'a cru un peu avant ou un peu après.
    """
    quiet = loudness(sound, rate) < 0.04 * np.abs(sound).max()
    edges = np.flatnonzero(np.diff(np.concatenate([[0], quiet.astype(int), [0]]))) / 100
    pauses = [(a, b) for a, b in zip(edges[::2], edges[1::2]) if b - a >= 0.15 and a > 0]
    for name in re.findall(r"[,.;:!?]\s*\{(\w+)", text):
        near = [(b - a - 0.3 * abs(b - marks[name]), b) for a, b in pauses if abs(b - marks[name]) < 0.8]
        if near:
            marks[name] = max(near)[1]
    for name, time in marks.items():
        i = min(int(100 * time), len(quiet) - 1)
        while i < len(quiet) - 1 and quiet[i:i + 3].all():
            i += 1
        marks[name] = round(max(time, i / 100), 2)
    return marks


def breathe(text, sound, marks, rate):
    """Ajoute les silences demandés, chacun juste avant son repère."""
    for name, pause in MARK.findall(text):
        if not pause:
            continue
        cut = int((marks[name] - 0.03) * rate)
        fade = np.linspace(0, 1, int(0.01 * rate))
        before, after = sound[:cut].copy(), sound[cut:].copy()
        before[-len(fade):] *= fade[::-1]
        after[:len(fade)] *= fade
        sound = np.concatenate([before, np.zeros(int(float(pause) * rate)), after])
        start = marks[name]
        marks = {other: round(time + (time >= start) * float(pause), 2) for other, time in marks.items()}
    return sound, marks


def master(sound, rate):
    """Rapproche les passages forts des passages doux, puis règle le niveau sans rien saturer."""
    volume = np.sqrt(gaussian_filter1d(sound ** 2, 0.02 * rate))
    sound = sound * np.minimum(1, (volume / (0.35 * volume.max()) + 1e-9) ** -0.5)

    level = loudness(sound, rate)
    level = np.sqrt(np.mean(level[level > 0.1 * level.max()] ** 2))
    sound = sound * 10 ** (LOUDNESS / 20) / level

    # Les crêtes qui dépassent sont baissées un peu avant d'arriver
    peaks = maximum_filter1d(np.abs(sound), int(0.004 * rate))
    return sound * gaussian_filter1d(np.minimum(1, 0.8 / np.maximum(peaks, 1e-9)), 0.0008 * rate)


def best_take(tts, whisper, name, lang):
    """Plusieurs prises d'une phrase ; on garde la plus claire."""
    script = MARK.sub("", TEXTS[lang][name])
    for word, spelling in SPELLING[lang].items():
        script = script.replace(word, spelling)
    takes = []
    for seed in range(TAKES):
        sound = speak(tts, script, lang, seed)
        heard = listen(whisper, sound, tts.sample_rate, lang)
        score, marks = follow(TEXTS[lang][name], heard, len(sound) / tts.sample_rate)
        takes.append((score, -seed, sound, marks))
    score, _, sound, marks = max(takes, key=lambda take: take[:2])
    return score, sound, marks


def main():
    words = sys.argv[2:]
    keep = "--garde" in words
    langs = [word for word in words if word in TEXTS] or list(TEXTS)
    names = [word for word in words if word not in TEXTS and word != "--garde"]
    tts = None if keep else TTS()
    whisper = WhisperModel(os.environ.get("WHISPER_MODEL", "small"), device="cpu", compute_type="int8")
    for lang in langs:
        folder = VOICES / "prises" / lang
        folder.mkdir(parents=True, exist_ok=True)
        table = folder / "cues.json"
        cues = json.loads(table.read_text(encoding="utf-8")) if table.exists() else {}
        for name in names or TEXTS[lang]:
            if keep:
                path = next(p for p in (folder / f"{name}.wav", folder / f"{name}.flac") if p.exists())
                sound, rate = soundfile.read(path, always_2d=True)
                sound = sound.mean(axis=1)
                score, marks = follow(TEXTS[lang][name], listen(whisper, sound, rate, lang), len(sound) / rate)
                marks = settle(marks, sound, rate, TEXTS[lang][name])
            else:
                rate = tts.sample_rate
                score, sound, marks = best_take(tts, whisper, name, lang)
                sound, marks = breathe(TEXTS[lang][name], sound, settle(marks, sound, rate, TEXTS[lang][name]), rate)
                (folder / f"{name}.wav").unlink(missing_ok=True)
                soundfile.write(folder / f"{name}.flac", master(sound, rate), rate, subtype="PCM_16")
            cues[name] = dict(duration=round(len(sound) / rate, 2), cues=marks)
            table.write_text(json.dumps(cues, indent=2) + "\n", encoding="utf-8")
            print(f"{lang} {name} : {len(sound) / rate:.1f} s, clarté {score:.2f}", flush=True)


if __name__ == "__main__":
    main()
