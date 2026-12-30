"""
Fabrique la vidéo d'une énigme : une seule image, deux bandes son, et sa miniature. Chaque script finit par l'appeler
(public/enigmas/<énigme>/manim/video.py) :

    python video.py                      videos/<énigme>.mp4, <énigme>_fr.wav, <énigme>_en.wav et <énigme>.png (la miniature)
    python video.py 3840x2160            la vidéo en 4K (sinon 1920x1080 ; la miniature est toujours en 4K)
    python video.py miniature            seulement la miniature

Il faut manimgl et ffmpeg (voir README.md). Avec le manimgl de pip (1.7.2), sur une machine sans écran :
`xvfb-run -a python video.py`.

La scène est dessinée en petit (768 × 432), puis chaque image est relue case par case et rendue à la taille demandée
(pixels.py) : elle est aussi nette en 4K qu'en 1080p. Une image identique à la précédente n'est pas redessinée.

La vidéo contient les deux bandes son, la française par défaut. Les deux récits ont exactement les mêmes instants : la scène
anglaise est rejouée sans être dessinée, pour sa bande son, et l'on vérifie qu'elle donne bien les mêmes images.
"""
from __future__ import annotations

import hashlib
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
from pydub import AudioSegment

from manimlib.scene.scene import Scene

from .engine import drawn_state

DRAWN = (768, 432)                                 # la taille du dessin, avant la remise au net
THUMBNAIL = (3840, 2160)
CHECKS = 15                                        # une image sur quinze est comparée d'une langue à l'autre
COMPOSE = Path(__file__).resolve().parent / "outils" / "compose.py"
GITHUB = hasattr(Scene, "draw_frame")              # le manimgl de GitHub ; sinon, celui de pip


def make_video(french: type, english: type, image: type):
    """
    Fabrique, dans le dossier videos/ à côté du script, la vidéo `french`, sa bande son anglaise (`english` : la même scène, avec
    l'autre voix) et sa miniature (`image`). La ligne de commande peut dire `miniature`, ou une taille.
    """
    words, sys.argv = sys.argv[1:], sys.argv[:1]   # manimgl aussi lit la ligne de commande : on la vide
    size, everything = (1920, 1080), True
    for word in words:
        if word == "miniature":
            everything = False
        elif re.fullmatch(r"\d+x\d+", word.lower()):
            size = tuple(int(v) for v in word.lower().split("x"))
        else:
            sys.exit(f"« {word} » ? On peut dire : miniature, ou une taille comme 3840x2160.")
    script = Path(sys.modules[french.__module__].__file__).resolve()
    name, folder = script.parent.parent.name, script.parent / "videos"
    folder.mkdir(exist_ok=True)
    (folder / ".gitignore").write_text("*\n", encoding="utf-8")        # ces fichiers sont lourds, et le script sait les refaire
    if everything:
        video(french, english, folder, name, size)
    thumbnail(image, script.parent.parent / f"image.png")


def played(scene: type, size: tuple[int, int], on_frame):
    """Joue une scène du début à la fin et la renvoie. `on_frame(scene)` remplace le dessin de manim, image après image."""
    class Played(scene):
        if GITHUB:
            def draw_frame(self, dt=0, force_draw=False):
                if dt > 0:
                    on_frame(self)
        else:
            def update_frame(self, dt=0, force_draw=False):
                self.increment_time(dt)
                self.update_mobjects(dt)
                if dt > 0:
                    on_frame(self)

    Played.__name__, Played.__module__ = scene.__name__, scene.__module__
    stage = Played(camera_config=dict(resolution=size), file_writer_config=dict(write_to_movie=False),
                   show_animation_progress=False)
    stage.setup()
    stage.construct()
    return stage


def draw(stage) -> np.ndarray:
    """L'image du moment, telle que la carte graphique la dessine : (hauteur, largeur, 4), sa première ligne en haut."""
    if GITHUB:
        stage.camera.capture(*stage.mobjects)
        return np.asarray(stage.camera.get_image().convert("RGBA"))
    stage.camera.capture(*stage.render_groups)
    width, height = stage.camera.get_pixel_shape()
    return np.frombuffer(stage.camera.get_raw_fbo_data(), np.uint8).reshape(height, width, 4)[::-1]


def fingerprint(state) -> str:
    """L'empreinte de tout ce qui est à l'image."""
    mark = hashlib.blake2b(digest_size=12)
    for part in state:
        for piece in part[1]:
            mark.update(piece)
    return mark.hexdigest()


class Movie:
    """Reçoit les images d'une scène : les envoie à ffmpeg, si `path` est donné, et garde l'empreinte de quelques-unes."""

    def __init__(self, path: Path | None = None, size: tuple[int, int] = (1920, 1080)):
        self.path, self.size, self.encoder = path, size, None
        self.count, self.last, self.image = 0, None, b""
        self.marks: list[str] = []
        self.start = time.time()

    def __call__(self, stage):
        state = [(id(mob), drawn_state(mob)) for mob in stage.get_mobject_family_members()]
        if self.count % CHECKS == 0:
            self.marks.append(fingerprint(state))
        if self.path is not None:
            if self.encoder is None:
                stage.pixels.out = self.size
                self.encoder = subprocess.Popen(
                    ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb0", "-s", f"{self.size[0]}x{self.size[1]}",
                     "-r", str(stage.camera.fps), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                     "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-tune", "animation", "-g", str(2 * stage.camera.fps),
                     "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", str(self.path)],
                    stdin=subprocess.PIPE)
            if state != self.last:
                self.image, self.last = stage.pixels(draw(stage)).tobytes(), state
            self.encoder.stdin.write(self.image)
            if self.count and self.count % (10 * stage.camera.fps) == 0:
                print(f"   {self.count // stage.camera.fps} s d'image, {time.time() - self.start:.0f} s de calcul", flush=True)
        self.count += 1

    def close(self):
        self.encoder.stdin.close()
        if self.encoder.wait() != 0:
            sys.exit("ffmpeg n'a pas pu écrire l'image.")


def with_music(stage) -> AudioSegment:
    """La bande son de la scène : sa voix, et la musique dessous, recomposée si la vidéo n'a plus la même durée."""
    music = Path(stage.music)
    length = AudioSegment.from_file(str(music)).duration_seconds if music.exists() else 0.0
    if abs(length - stage.time) > 0.35:
        print(f"   la musique est recomposée : {stage.time:.2f} s au lieu de {length:.2f} s", flush=True)
        done = subprocess.run([sys.executable, str(COMPOSE), str(music), f"{stage.time:.3f}", f"{stage.time - stage.final_chord:.3f}"])
        if done.returncode != 0:
            print("   elle n'a pas pu l'être (voir ci-dessus) : la vidéo garde la musique d'avant", flush=True)
    stage.add_music()
    return stage.file_writer.audio_segment


def video(french: type, english: type, folder: Path, name: str, size: tuple[int, int]):
    """L'image, dessinée une fois ; les deux bandes son ; la vidéo qui contient les trois."""
    print(f"{name} : {size[0]} x {size[1]}", flush=True)
    with tempfile.TemporaryDirectory(dir=folder) as scratch:
        movie, copy = Movie(Path(scratch) / "image.mp4", size), Movie()
        stage = played(french, DRAWN, movie)
        movie.close()
        sounds = {"fr": with_music(stage)}
        print("   la bande son anglaise", flush=True)
        sounds["en"] = with_music(played(english, DRAWN, copy))
        if movie.count != copy.count or movie.marks != copy.marks:
            sys.exit("Les deux langues ne donnent pas les mêmes images : relancer outils/accorde.py (voir README.md).")
        for lang, sound in sounds.items():
            sound.export(str(folder / f"{name}_{lang}.wav"), format="wav")
        part = Path(scratch) / f"{name}.mp4"
        tracks = [option for i, (code, title) in enumerate((("fra", "Français"), ("eng", "English")))
                  for option in (f"-metadata:s:a:{i}", f"language={code}", f"-metadata:s:a:{i}", f"handler_name={title}")]
        done = subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(movie.path), "-i", str(folder / f"{name}_fr.wav"), "-i", str(folder / f"{name}_en.wav"),
             "-map", "0:v", "-map", "1:a", "-map", "2:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", *tracks,
             "-disposition:a:0", "default", "-disposition:a:1", "0", "-movflags", "+faststart", str(part)])
        if done.returncode != 0:
            sys.exit("ffmpeg n'a pas pu réunir l'image et les sons.")
        part.replace(folder / part.name)
    print(f"   videos/{name}.mp4 : {stage.time:.1f} s, en {(time.time() - movie.start) / 60:.1f} min", flush=True)


def thumbnail(image: type, path: Path):
    """La miniature : une image fixe, dessinée à sa taille."""
    stage = played(image, THUMBNAIL, lambda stage: None)
    stage.update_mobjects(0)
    draw(stage)
    stage.get_image().save(path)
    print(f"   videos/{path.name}", flush=True)
