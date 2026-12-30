"""
La scène : la voix, les repères de temps, les cadrages, le début et la fin.

    class MaVideo(Stage):
        voice = Voice("voix/fr")                # une phrase par fichier
        music = "musique.mp3"                   # une musique de fond

        def construct(self):
            self.speak("bonjour", by=prof)      # lance la phrase
            self.play(prof.wave())
            self.speak("question", by=prof)     # attend la fin de la précédente
            self.cue("nombres")                 # attend ce mot-là
            self.play(prof.say("x = ?"))

L'image suit la voix : aucun instant n'est écrit dans une scène. Pour deux actions calées sur deux mots rapprochés :
`self.play(self.at("p", p.wave()), self.at("s", s.wave()))`.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image
from pydub import AudioSegment

from manimlib.animation.animation import Animation
from manimlib.animation.composition import AnimationGroup
from manimlib.logger import log
from manimlib.mobject.mobject import Group, Mobject
from manimlib.scene.scene import Scene
from manimlib.utils.rate_functions import linear, smooth

from . import theme
from .character import Character
from .engine import Layers, Motion, put_on_layer
from .film import Film, Rewind
from .music import Music
from .pixels import PixelSink, WorldPixels
from .puppet import Puppet
from .sprites import Tiles
from .theme import FINE, GRASS_SHADE, INK, PIXEL
from .voice import Voice

__all__ = ["Stage", "Later", "MoveCamera", "Dive", "Iris"]


class Stage(Scene):
    default_camera_config = dict(fps=60)    # 60 images par seconde, pour des mouvements fluides
    voice: Voice | None = None              # le récit, phrase par phrase
    music: str | Path | None = None         # une musique de fond
    OUTRO = 2.8                             # de la fin de « À vous de jouer ! » à la dernière image, pendant que l'accord final résonne

    def setup(self):
        theme.shade = GRASS_SHADE           # l'ombre sur le sol : le décor la change (niveaux.Level)
        Puppet.count = 0                    # chacun a toujours le même rythme (respiration, clignements), d'un rendu à l'autre
        super().setup()
        self.cues: dict[str, float] = {}    # les repères de la phrase en cours, en secondes ; « end » : sa fin
        self.silent_from = 0.0              # la même fin
        self.film: Film | None = None
        self.moments: dict[str, float] = {}
        self.rewinds: list[tuple[float, float]] = []
        self.final_chord: float | None = None    # l'instant de l'accord final de la musique
        frame = self.frame
        self.pixels = WorldPixels(*self.camera.get_pixel_shape(), frame=lambda: (*frame.get_center()[:2], frame.get_height()))
        self._sharpen_the_movie()

    def assemble_render_groups(self):
        """Ce que dessine le manimgl de pip ; celui de GitHub ne passe pas par là."""
        self.render_groups = [Layers(self)]

    def _sharpen_the_movie(self):
        """Quand c'est manimgl qui écrit la vidéo (-w), chaque image passe par la grille avant de partir à ffmpeg."""
        writer = self.file_writer
        process = getattr(writer, "writing_process", None)
        if not writer.write_to_movie or process is None:
            return
        frames = getattr(writer, "frames", None)        # version GitHub : les images passent par là
        if frames is not None:
            frames.sink = PixelSink(frames.sink, self.pixels)
        else:
            process.stdin = PixelSink(process.stdin, self.pixels)

    # ----------------------------------------------------------- voix et temps

    def speak(self, name: str, by: Character | dict[str, Character] | None = None, since: str = "",
              land: tuple[str, float] | None = None, pause: float = 0.35):
        """
        Lance une phrase du récit, une fois la précédente finie. Ses repères deviennent des `cues`, plus « end » pour la fin
        de la phrase.

        by      le personnage qui parle : sa bouche suit la voix ; dans un dialogue, qui parle à partir de chaque repère (« » :
                le début de la phrase) : by={"": prof, "question": ami, "reponse": prof}
        since   il ne parle qu'à partir de ce repère (« Sofiane répond : ... »)
        land    (repère, délai) : la phrase attend un peu, pour que ce mot tombe
                dans `délai` secondes, quand un personnage arrive par exemple
        """
        line = self.voice[name]
        self._wait_until(self.silent_from + pause)
        delay = max(land[1] - line.cues[land[0]], 0) if land else 0
        self.add_sound(str(line.path), time_offset=delay)
        start = self.time + delay
        self.silent_from = start + line.duration
        self.cues.update({word: start + time for word, time in line.cues.items()}, end=self.silent_from)
        roles = by if isinstance(by, dict) else {since: by} if by is not None else {}
        turns = list(zip(roles, [*list(roles)[1:], ""]))
        for who in dict.fromkeys(roles.values()):
            who.lend_voice(line, delay, [turn for turn in turns if roles[turn[0]] is who])

    def cue(self, name: str | float):
        """Attend un repère (ou un instant donné en secondes)."""
        time = self.cues[name] if isinstance(name, str) else name
        late = self.time - time
        if late > 1.5 / self.camera.fps:
            log.warning(f"Repère « {name} » dépassé de {late:.2f} s")
        self._wait_until(time)

    def at(self, name: str, *animations: Animation) -> "Later":
        """Des animations qui commenceront à ce repère, à donner à `play`."""
        return self.after(name, 0.0, *animations)

    def after(self, name: str, delay: float, *animations: Animation) -> "Later":
        """Comme `at`, mais `delay` secondes après ce repère."""
        together = animations[0] if len(animations) == 1 else AnimationGroup(*animations)
        return Later(together, self.cues[name] + delay - self.time)

    def meanwhile(self, animation: Animation) -> Mobject:
        """
        Joue une animation en arrière-plan : elle suit son cours pendant les `play` et les attentes qui viennent, sans
        les retarder. Quelqu'un traverse la scène, par exemple, pendant que les autres continuent.
        """
        runner = Mobject()
        runner.time = 0.0
        animation.begin()

        def step(mob, dt):
            if mob.time is None:
                return
            mob.time += dt
            if mob.time >= animation.run_time:
                mob.time = None
                animation.finish()
            else:
                animation.interpolate(mob.time / animation.run_time)

        runner.add_updater(step, call=False)
        self.bring_to_back(runner)                       # mis à jour avant ceux qu'il bouge : ils n'ont pas une image de retard
        return runner

    def _wait_until(self, time: float):
        frames = round((time - self.time) * self.camera.fps)
        if frames > 0:
            self.wait((frames - 0.5) / self.camera.fps)

    # ------------------------------------------------------------------ la fin

    def farewell(self, prof: Character | None = None, *also: Animation, hold: float = 1.0, at=None, crowd=()):
        """
        La fin de chaque vidéo : la dernière question reste `hold` secondes à l'écran, puis le professeur dit « À vous de
        jouer ! » et salue (`also` : ce qui se passe juste avant ; `crowd` : ceux qui saluent avec lui). L'accord final de la musique tombe à la fin de la phrase,
        puis l'iris se ferme sur lui, ou autour de `at` (x, y), pendant qu'il résonne. La caméra ne bouge pas.

        Sans professeur, la voix parle seule, et l'iris se ferme autour de `at`.
        """
        self._wait_until(self.cues["end"] + hold)
        if prof is not None:
            also = prof.look(), *also
        if also:
            self.play(*also)
        self.speak("fin", by=prof, pause=0.3)
        said = self.final_chord = self.cues["end"]
        if prof is not None:
            self.play(prof.wave(run_time=1.3), *(Later(one.wave(run_time=1.2), 0.07 * k) for k, one in enumerate(crowd, 1)))
            at = at if at is not None else (prof.value("x"), 1.9)
        self._wait_until(said + 0.6)
        self.play(self.close_iris(center=at if at is not None else self.frame.get_center()[:2], run_time=1.4))
        self._wait_until(said + self.OUTRO)

    # -------------------------------------------------------- retour en arrière

    def bookmark(self, name: str):
        """Retient l'instant présent sous un nom. Le premier lance l'enregistrement du film."""
        self.film = self.film or Film(self)
        self.moments[name] = self.time
        self.film.capture()

    def rewind(self, **stops: str) -> Rewind:
        """
        Retour rapide, image et son. Chaque étape associe un repère de la phrase
        en cours à un instant retenu ; la dernière est l'arrivée :

            self.play(self.rewind(produit="confidence", debut="regles"))
        """
        path = [(self.cues[cue] - self.time, self.moments[moment]) for cue, moment in stops.items()]
        animation = Rewind(self.film, path)
        writer = self.file_writer
        if writer.includes_sound and not self.skip_animations:
            writer.add_audio_segment(animation.sound(writer.audio_segment), self.time)
        self.rewinds.append((self.time, self.time + animation.run_time))
        return animation

    # --------------------------------------------------------------- cadrages

    def shot(self, x: float = 0.0, height: float = 9.0, y: float = 0.0, run_time: float = 1.0) -> Animation:
        """Mouvement de caméra : le milieu du cadre va en (x, y), sa hauteur devient `height`."""
        return MoveCamera(self.frame, (x, y), height, run_time=run_time)

    def cut(self, *args, **kwargs):
        """Comme `shot`, mais instantané."""
        move = self.shot(*args, **kwargs)
        move.begin()
        move.finish()

    def open_iris(self, center=(0, 2), run_time=0.9) -> Animation:
        """Ouverture à l'iris : un rond noir qui s'agrandit, jusqu'à découvrir toute l'image."""
        return MoveIris(Iris(center), 0, self._iris_reach(center), run_time)

    def close_iris(self, center=(0, 2), run_time=0.9) -> Animation:
        return MoveIris(Iris(center), self._iris_reach(center), 0, run_time)

    def _iris_reach(self, center) -> float:
        """Le rayon du rond qui découvre l'image jusqu'au coin le plus loin."""
        x, y = np.abs(self.frame.get_center()[:2] - np.asarray(center[:2], dtype=float))
        return max(12.0, 0.3 + float(np.hypot(x + self.frame.get_width() / 2, y + self.frame.get_height() / 2)))

    def freeze(self):
        """Fige tout le monde, yeux ouverts : pour une miniature."""
        for mobject in self.get_mobject_family_members():
            if isinstance(mobject, Puppet):
                mobject.alive = 0
                mobject.settle()

    # -------------------------------------------------------------- bande son

    def add_music(self):
        """Glisse la musique sous la voix, une fois toute la scène jouée."""
        writer = self.file_writer
        if not Path(self.music).exists():
            return log.warning(f"Musique introuvable : {self.music}")
        if not writer.includes_sound:
            writer.add_audio_segment(AudioSegment.silent(1), 0)
        writer.audio_segment = Music(self.music).under(writer.audio_segment, self.time, self.rewinds)

    def tear_down(self):
        if self.music and self.file_writer.write_to_movie:
            self.add_music()
        super().tear_down()

    # ------------------------------------------------------- rouages internes

    def emit_frame(self):
        super().emit_frame()
        if self.film:
            self.film.roll()

    def get_image(self):
        return Image.fromarray(self.pixels(np.asarray(super().get_image().convert("RGB"))))

    def begin_animations(self, animations):
        # Manim regroupe les objets d'une LaggedStart dans un nouveau Group, ce
        # qui les fait passer devant tout le reste. Ici, seuls les objets
        # absents de la scène y sont ajoutés : l'ordre des plans ne bouge pas.
        present = set(self.get_mobject_family_members())
        for animation in animations:
            animation.begin()
            for single in _singles(animation):
                if single.mobject not in present:
                    self.add(single.mobject)
                    present.update(single.mobject.get_family())

    def finish_animations(self, animations):
        super().finish_animations(animations)
        for animation in animations:
            for group in _groups(animation):
                group.group.clear()


def _singles(animation: Animation):
    if isinstance(animation, Later):
        yield from _singles(animation.animation)
    elif isinstance(animation, AnimationGroup):
        for part in animation.animations:
            yield from _singles(part)
    else:
        yield animation


def _groups(animation: Animation):
    if isinstance(animation, Later):
        yield from _groups(animation.animation)
    elif isinstance(animation, AnimationGroup):
        yield animation
        for part in animation.animations:
            yield from _groups(part)


class Later(Motion):
    """Une animation qui attend `delay` secondes avant de commencer."""

    def __init__(self, animation: Animation, delay: float):
        self.animation, self.delay = animation, max(delay, 0)
        self.started = False
        super().__init__(animation.mobject, run_time=self.delay + animation.run_time, rate_func=linear)

    def begin(self):
        self.started = False

    def interpolate(self, alpha):
        time = min(alpha, 1) * self.run_time - self.delay
        if time < 0 or self.animation.run_time == 0:
            return
        if not self.started:
            self.started = True
            self.animation.begin()
        self.animation.interpolate(time / self.animation.run_time)

    def finish(self):
        self.interpolate(1)
        self.animation.finish()

    def clean_up_from_scene(self, scene):
        self.animation.clean_up_from_scene(scene)


class MoveCamera(Motion):
    """Déplacement et zoom de la caméra, à vitesse perçue constante."""

    def __init__(self, frame, center, height, run_time=1.0, rate_func=smooth):
        super().__init__(frame, run_time=run_time, rate_func=rate_func)
        self.goal = np.array([center[0], center[1], height], dtype=float)

    def begin(self):
        super().begin()
        x, y, _ = self.mobject.get_center()
        self.start = np.array([x, y, self.mobject.get_height()])
        self.aspect = self.mobject.get_width() / self.mobject.get_height()

    def interpolate(self, alpha):
        a = self.rate_func(np.clip(alpha, 0, 1))
        self.place((1 - a) * self.start[:2] + a * self.goal[:2], self.start[2] ** (1 - a) * self.goal[2] ** a)

    def place(self, center, height: float):
        self.mobject.set_height(height, stretch=True)
        self.mobject.set_width(self.aspect * height, stretch=True)
        self.mobject.move_to([*center, 0])


class Dive(MoveCamera):
    """
    La caméra plonge dans une image posée dans la scène (le plan que montre une bulle, par exemple). Dès que cette image
    remplit l'écran, on passe sans que cela se voie dans ce qu'elle représente, dessiné ailleurs et plus grand ; la caméra
    y finit son mouvement. `out=True` : le chemin inverse, de l'intérieur vers `wide`.

    near   (x, y, hauteur) : le cadrage d'arrivée, dans l'image
    deep   (x, y, hauteur) : le même cadrage, dans ce qu'elle représente
    fills  la hauteur de cadrage, dans l'image, sous laquelle on n'en voit plus les bords
    wide   (x, y, hauteur) : le cadrage large ; par défaut, celui du moment
    """

    def __init__(self, frame, near, deep, fills, wide=None, out=False, run_time=1.0, rate_func=smooth):
        super().__init__(frame, deep[:2], deep[2], run_time=run_time, rate_func=rate_func)
        self.near, self.deep, self.wide = np.array(near, dtype=float), np.array(deep, dtype=float), wide
        self.fills, self.out = fills, out

    def begin(self):
        super().begin()
        self.wide = self.start if self.wide is None else np.array(self.wide, dtype=float)

    def interpolate(self, alpha):
        a = self.rate_func(np.clip(alpha, 0, 1))
        a = 1 - a if self.out else a
        far, near = self.wide, self.near
        height = far[2] ** (1 - a) * near[2] ** a                 # à vitesse perçue constante, droit sur l'image
        spot = near[:2] + (far[:2] - near[:2]) * (height - near[2]) / (far[2] - near[2])
        if height <= self.fills:
            scale = self.deep[2] / near[2]
            spot, height = self.deep[:2] + scale * (spot - near[:2]), scale * height
        self.place(spot, height)


class Iris(Group):
    """Un grand masque noir percé d'un rond en gros pixels."""

    def __init__(self, center):
        self.at = tuple(FINE * np.round(np.asarray(center[:2], dtype=float) / FINE))
        self.mask = Tiles(room=400)
        super().__init__(self.mask)
        self.set_aperture(0)
        put_on_layer(self, 100)

    def set_aperture(self, radius: float):
        r, far = radius / FINE / PIXEL, 600
        n = int(min(np.ceil(r), 170)) if r > 0.5 else 0
        quads = [(-far, PIXEL * n, far, far, INK), (-far, -far, far, -PIXEL * n, INK)]
        halves = [PIXEL * int(np.round(np.sqrt(max(r * r - (j + 0.5) ** 2, 0)))) for j in range(-n, n)]
        first = 0
        for j in range(1, 2 * n + 1):                        # les rangs pareils, d'un seul tenant
            if j == 2 * n or halves[j] != halves[first]:
                low, high, half = PIXEL * (first - n), PIXEL * (j - n), halves[first]
                quads += [(-far, low, -half, high, INK), (half, low, far, high, INK)]
                first = j
        self.mask.lay(quads if len(quads) <= 400 else [], self.at)
        return self


class MoveIris(Motion):
    def __init__(self, iris: Iris, start: float, end: float, run_time: float):
        super().__init__(iris, run_time=run_time, rate_func=smooth, remover=end > start)
        self.start, self.end = start, end

    def interpolate(self, alpha):
        a = self.rate_func(np.clip(alpha, 0, 1))
        self.mobject.set_aperture((1 - a) * self.start + a * self.end)
