"""
Accorde les récits français et anglais d'une énigme : mêmes durées, mêmes repères, phrase par phrase. L'image, calée sur
la voix, est alors la même dans les deux langues : une seule vidéo, deux bandes son. On donne l'énigme par son numéro :

    python enigmanim/outils/accorde.py 1                  tout le récit
    python enigmanim/outils/accorde.py 1 somme fin        deux phrases

Il lit les prises de voix/prises/fr et voix/prises/en (fabrique.py), et écrit les sons que joue la vidéo dans voix/fr et voix/en.
Une phrase qui n'a pas de prise dans une langue y garde le son de la vidéo, déjà accordé : on peut n'en refaire qu'une des deux.

Le français donne le rythme : il garde son débit, avec au besoin un peu plus de silence à une pause ou à la fin. L'anglais s'y
coule : ses silences s'étirent ou se resserrent, et ses mots ralentissent ou accélèrent un peu (de 18 % au plus), pour que ses
syllabes tombent sur les ouvertures de bouche du français. Un repère peut n'être que dans le texte français, là où l'ordre des
mots diffère : il ne contraint pas l'anglais.

Les phrases dites hors champ (`OFF` dans textes.py) n'ont pas de bouche à suivre : l'anglais y garde son propre débit, et
seuls ses silences changent, pour que les repères tombent au même instant. `OFF` est une liste de phrases, ou un
dictionnaire : à côté du nom, None (hors champ du début à la fin) ou les deux repères entre lesquels on voit parler
(« » : le début ou la fin de la phrase) ; la bouche ne compte qu'entre ces deux-là. Un troisième nombre, de 0 à 1, dit à
quel point elle compte : moins quand on le voit de loin.
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import soundfile
from dossier import texts, voices
from scipy.ndimage import uniform_filter1d

_spec = importlib.util.spec_from_file_location("voice", Path(__file__).resolve().parents[1] / "voice.py")      # sans manim
_voice = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_voice)

GRID = 0.01                  # le pas du calcul, en secondes
BLOCK = 5                    # la carte des instants est cherchée par blocs de 50 ms
SPEECH = range(4, 7)         # un bloc de parole anglaise dure de 40 à 60 ms : au plus 20 % plus lent ou plus vite
FAINT = range(3, 8)          # un creux entre deux syllabes est plus souple
QUIET = range(0, 13)         # un silence, lui, s'étire et se resserre à volonté...
REST = 15                    # ... s'il dure au moins 150 ms : un trou plus court, entre deux mots liés, reste court


def quiet(sound: np.ndarray, rate: int, floor: float = 0.03) -> np.ndarray:
    """Les silences, tous les 10 ms (vrai : personne ne parle), sans les creux de moins de 70 ms."""
    step = int(GRID * rate)
    level = np.sqrt(np.mean(sound[:len(sound) // step * step].reshape(-1, step) ** 2, axis=1))
    still = level < floor * level.max()
    edges = np.flatnonzero(np.diff(np.concatenate([[0], still.astype(int), [0]])))
    for a, b in zip(edges[::2], edges[1::2]):
        if b - a < 7 and a > 0 and b < len(still):
            still[a:b] = False
    return still


def rests(still: np.ndarray) -> np.ndarray:
    """Parmi les silences, les vraies pauses."""
    kept = still.copy()
    edges = np.flatnonzero(np.diff(np.concatenate([[0], still.astype(int), [0]])))
    for a, b in zip(edges[::2], edges[1::2]):
        if b - a < REST and a > 0 and b < len(still):
            kept[a:b] = False
    return kept


def faint(sound: np.ndarray, rate: int) -> np.ndarray:
    """Les creux entre les syllabes, tous les 10 ms : la voix y tombe sous un dixième de son niveau."""
    step = int(GRID * rate)
    level = np.sqrt(np.mean(sound[:len(sound) // step * step].reshape(-1, step) ** 2, axis=1))
    return level < 0.10 * level.max()


def mouth(sound: np.ndarray, rate: int) -> np.ndarray:
    """L'ouverture de la bouche, tous les 10 ms (le calcul de voice.py)."""
    probe = _voice.Line.__new__(_voice.Line)
    opening, _ = probe._mouth(32767 * sound, rate)
    return np.interp(np.arange(0, len(sound) / rate, GRID) * probe.OPENING_RATE, np.arange(len(opening)), opening)


def with_pauses(sound: np.ndarray, rate: int, marks: dict, more: list[tuple[float, float]]):
    """Ajoute des silences : (instant, durée), chacun au milieu d'un silence de la prise. Les repères suivent."""
    pieces, last, moved = [], 0, dict(marks)
    fade = int(0.008 * rate)
    for at, length in sorted(more):
        cut = int(at * rate)
        piece = sound[last:cut].copy()
        piece[-fade:] *= np.linspace(1, 0, fade)
        pieces += [piece, np.zeros(int(length * rate))]
        moved = {name: moved[name] + (length if marks[name] >= at else 0) for name in marks}
        last = cut
    rest = sound[last:].copy()
    if last:
        rest[:fade] *= np.linspace(0, 1, fade)
    return np.concatenate([*pieces, rest]), moved


def time_map(fr: dict, en: dict, off=False) -> np.ndarray:
    """
    Pour chaque instant français (tous les 10 ms), l'instant de la prise anglaise à y entendre. Programmation
    dynamique : parler en même temps, ouvrir la bouche en même temps, dire les repères ensemble, garder son débit.
    `off` : hors champ, le débit naturel passe avant tout, et les bouches ne comptent pas ; ou (de, à, combien) : les
    instants entre lesquels on voit parler, et à quel point la bouche compte.
    """
    seen, unseen = np.array([2.2, 1.6, 0.16, 0.25]), np.array([0.35, 0.0, 1.2, 2.4])
    if isinstance(off, tuple):
        rules = lambda t: off[2] * seen + (1 - off[2]) * unseen if off[0] <= t < off[1] else unseen
    else:
        rules = lambda t: unseen if off else seen
    n, m = len(fr["still"]) // BLOCK * BLOCK, len(en["still"])
    steps = n // BLOCK
    pause = rests(en["still"])
    silence, hollow, breath = (np.concatenate([[0], np.cumsum(k)]) for k in (en["still"], en["faint"], pause))
    best = np.full((steps + 1, m + 1), np.inf)
    came = np.zeros((steps + 1, m + 1), dtype=np.int16)
    best[0, 0] = 0
    goal = {int(round(fr["marks"][k] / GRID / BLOCK)): int(round(en["marks"][k] / GRID)) for k in fr["marks"]}
    j = np.arange(m + 1)
    for i in range(1, steps + 1):
        together, lips, slack, steady = rules((i - 0.5) * BLOCK * GRID)
        span = slice((i - 1) * BLOCK, i * BLOCK)
        talk, wide = 1 - fr["still"][span].mean(), fr["mouth"][span]
        for d in QUIET:
            start = j - d
            ok = start >= 0
            hush = np.where(ok, silence[j] - silence[np.maximum(start, 0)], 0) / max(d, 1)
            rest = np.where(ok, breath[j] - breath[np.maximum(start, 0)], 0) / max(d, 1)
            if d == 0:
                hush = rest = np.where(ok, pause[np.minimum(j, m - 1)], 0).astype(float)
            low = np.where(ok, hollow[j] - hollow[np.maximum(start, 0)], 0) / max(d, 1) > 0.75
            allowed = ok & ((rest > 0.55) | (d in SPEECH) | ((low | (hush > 0.55)) & (d in FAINT)))
            if not allowed.any():
                continue
            cost = together * np.abs(talk - (1 - hush))                             # parler et se taire ensemble
            where = np.clip(start[:, None] + np.linspace(0, d, BLOCK, endpoint=False)[None], 0, m - 1).astype(int)
            if lips:
                cost += lips * np.mean(np.abs(en["mouth"][where] - wide[None]), axis=1) * (1 - hush)
            cost += np.where(hush > 0.55, 0.02, np.where(low, slack, steady)) * abs(d - BLOCK) / BLOCK      # garder son débit
            total = np.where(allowed, best[i - 1, np.maximum(start, 0)] + cost, np.inf)
            better = total < best[i]
            best[i, better], came[i, better] = total[better], d
        if i in goal:
            best[i] += 0.12 * np.maximum(np.abs(j - goal[i]) - 4, 0) / BLOCK * 2
    # La fin : toute la prise doit être dite, à part son dernier silence
    tail = m - np.argmax(~en["still"][::-1]) if (~en["still"]).any() else m
    last = tail + int(np.argmin(best[steps, tail:]))
    path = [last]
    for i in range(steps, 0, -1):
        path.append(path[-1] - came[i, path[-1]])
    at = np.interp(np.arange(len(fr["still"])), np.arange(0, n + 1, BLOCK), path[::-1])
    return uniform_filter1d(at, 7, mode="nearest") * GRID


def warped(sound: np.ndarray, rate: int, source: np.ndarray, length: int) -> np.ndarray:
    """Le son relu selon la carte `source` (en secondes, tous les 10 ms), sans changer sa hauteur (WSOLA)."""
    hop, size, reach = int(0.010 * rate), int(0.040 * rate), int(0.008 * rate)
    window = np.hanning(size + 1)[:size]
    padded = np.concatenate([np.zeros(size), sound, np.zeros(2 * size)])
    out, weight = np.zeros(length + 2 * size), np.zeros(length + 2 * size)
    before = None
    for k in range(length // hop + 2):
        t = np.interp(k * hop / rate, np.arange(len(source)) * GRID, source)
        spot = int(t * rate) + size - size // 2
        if before is not None:
            follow = padded[before + hop:before + hop + size]
            low = max(spot - reach, 0)
            zone = padded[low:spot + reach + size]
            if len(zone) >= size and len(follow) == size and np.abs(follow).max() > 1e-4:
                scores = np.correlate(zone, follow, mode="valid")
                energy = np.sqrt(np.maximum(np.convolve(zone ** 2, np.ones(size), mode="valid"), 1e-9))
                spot = low + int(np.argmax(scores / energy))
        spot = min(max(spot, 0), len(padded) - size)
        out[k * hop:k * hop + size] += window * padded[spot:spot + size]
        weight[k * hop:k * hop + size] += window
        before = spot
    out = out / np.maximum(weight, 1e-3)
    return out[size // 2:size // 2 + length]


def read(folder: Path, lang: str, name: str, text: str) -> tuple[np.ndarray, int, dict]:
    """La prise d'une phrase, sa cadence et ses repères ; à défaut de prise, le son de la vidéo."""
    for place in (folder / "prises" / lang, folder / lang):
        for path in (place / f"{name}.wav", place / f"{name}.flac"):
            if path.exists():
                sound, rate = soundfile.read(path, always_2d=True)
                cues = json.loads((place / "cues.json").read_text(encoding="utf-8"))[name]["cues"]
                return sound.mean(axis=1), rate, {mark: at for mark, at in cues.items() if f"{{{mark}}}" in text or f"{{{mark}+" in text}
    sys.exit(f"Pas de son pour la phrase « {name} » ({lang}) : l'enregistrer avec fabrique.py.")


def fit(a: np.ndarray, marks: dict, b: np.ndarray, marks_en: dict, rate: int, off=False) -> dict:
    """
    Accorde deux prises de la même phrase, la française `a` et l'anglaise `b`. Renvoie les deux sons, de même durée,
    leurs repères communs, et ce que cela donne : `more` (le silence ajouté au français), `pace` (le débit de l'anglais,
    3e et 97e centiles), `together` (la part du temps où ils parlent ou se taisent ensemble), `lips` (à quel point les
    bouches s'ouvrent ensemble, de 0 à 1).
    """
    names = [k for k in sorted(marks, key=marks.get) if k in marks_en]      # un repère absent de l'anglais ne contraint rien
    still, still_en = quiet(a, rate), quiet(b, rate)
    # Le français attend l'anglais là où celui-ci ne peut pas tenir : entre deux repères, il lui faut au moins ses
    # mots, dits 12 % plus vite, et 80 ms par pause
    ends, ends_en = [0, *(marks[k] for k in names), len(a) / rate], [0, *(marks_en[k] for k in names), len(b) / rate]
    more, debt = [], 0.0
    for i, (x0, x1, y0, y1) in enumerate(zip(ends, ends[1:], ends_en, ends_en[1:])):
        spoken = still_en[int(y0 / GRID):int(y1 / GRID)]
        pauses = np.count_nonzero(np.diff(spoken.astype(int)) == 1)
        need = np.count_nonzero(~spoken) * GRID / 1.12 + 0.08 * pauses - (x1 - x0) + debt
        debt = 0.0
        if need <= 0.03:
            continue
        zone = still[int(x0 / GRID):int(x1 / GRID) + 2]
        runs = np.flatnonzero(np.diff(np.concatenate([[0], zone.astype(int), [0]])))
        runs = [(q - p, p, q) for p, q in zip(runs[::2], runs[1::2]) if q - p >= 25]          # une vraie pause : jamais au milieu d'un groupe de mots
        if runs:                                             # la plus longue pause du morceau
            _, p, q = max(runs)
            more.append((x0 + (p + q) / 2 * GRID, need))
        elif i == len(ends) - 2:
            a = np.concatenate([a, np.zeros(int(need * rate))])
        else:
            debt = need                                      # aucune pause ici : le morceau d'après s'en charge
    if more:
        a, marks = with_pauses(a, rate, marks, more)
    fr = dict(still=quiet(a, rate), mouth=mouth(a, rate), marks={k: marks[k] for k in names})
    if isinstance(off, tuple):                               # les repères entre lesquels on voit parler, en secondes
        off = (marks[off[0]] if off[0] else 0.0, marks[off[1]] if off[1] else len(a) / rate, off[2] if len(off) > 2 else 1.0)
    source = time_map(fr, dict(still=still_en, faint=faint(b, rate), mouth=mouth(b, rate), marks=marks_en), off)
    heard = {k: float(np.interp(marks_en[k], source, np.arange(len(source)) * GRID)) - marks[k] for k in names}
    a, b = a.copy(), warped(b, rate, source, len(a))
    for sound in (a, b):                                     # sans clic au début ni à la fin
        edge = int(0.006 * rate)
        sound[:edge] *= np.linspace(0, 1, edge)
        sound[-edge:] *= np.linspace(1, 0, edge)
    lips, talk, talk_en = mouth(b, rate), ~fr["still"], ~quiet(b, rate)
    k = min(len(lips), len(talk), len(talk_en), len(fr["mouth"]))
    seen = slice(*(int(t / GRID) for t in off[:2])) if isinstance(off, tuple) else slice(0, k)      # là où l'on voit la bouche
    speed = np.gradient(source) / GRID
    spoken = speed[(np.interp(source, np.arange(len(still_en)) * GRID, still_en) < 0.2)[:len(speed)]]
    return dict(fr=a, en=b, marks={key: round(float(marks[key]), 3) for key in sorted(marks, key=marks.get)}, more=sum(x for _, x in more),
                pace=(np.percentile(spoken, 3), np.percentile(spoken, 97)), strain=float(np.mean(np.abs(spoken - 1))),
                together=float(np.mean((talk[:k] == talk_en[:k])[seen])), late=heard,
                lips=float(np.corrcoef(fr["mouth"][:k][seen], lips[:k][seen])[0, 1]))


def off_screen(script) -> dict:
    """Les phrases que personne ne dit à l'image : `OFF`, dans textes.py. True, ou les repères entre lesquels on voit parler."""
    off = getattr(script, "OFF", ())
    return {name: (off[name] if isinstance(off, dict) and off[name] else True) for name in off}


def tune(folder: Path, name: str, script, off=False) -> dict:
    """Une phrase, dans les deux langues : écrit les deux sons, et renvoie leur durée et leurs repères communs."""
    a, rate, marks = read(folder, "fr", name, script.TEXTS["fr"][name])
    b, rate_en, marks_en = read(folder, "en", name, script.TEXTS["en"][name])
    assert rate == rate_en, f"{name} : les deux prises n'ont pas la même cadence"
    done = fit(a, marks, b, marks_en, rate, off)
    for lang in ("fr", "en"):
        (folder / lang).mkdir(exist_ok=True)
        soundfile.write(folder / lang / f"{name}.flac", done[lang], rate, subtype="PCM_16")
    print(f"{name:11s} {len(done['fr']) / rate:5.2f} s | français +{done['more']:.2f} s | anglais : débit {done['pace'][0]:.2f} à "
          f"{done['pace'][1]:.2f} | parlent ensemble {done['together']:.0%} | "
          + (f"hors champ, repères à {max(map(abs, done['late'].values()), default=0):.2f} s près" if off else "")
          + (f"{', ' if off else ''}bouches {done['lips']:.2f}" if off is not True else ""))
    return dict(duration=round(len(done["fr"]) / rate, 3), cues=done["marks"])


def main():
    if len(sys.argv) < 2:
        sys.exit("usage : python accorde.py <numéro de l'énigme> [phrases...]")
    folder = voices(sys.argv[1])
    script = texts(folder)
    table = folder / "fr" / "cues.json"
    done = json.loads(table.read_text(encoding="utf-8")) if len(sys.argv) > 2 and table.exists() else {}
    off = off_screen(script)
    for name in sys.argv[2:] or script.TEXTS["fr"]:
        done[name] = tune(folder, name, script, off.get(name, False))
    for lang in ("fr", "en"):
        (folder / lang / "cues.json").write_text(json.dumps(done, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
