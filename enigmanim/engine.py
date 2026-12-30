"""
Ce qui dépend de la version de manimgl, et rien d'autre.

Deux moteurs de dessin existent : OpenGL dans la version distribuée par pip
(1.7.2), WebGPU dans la version GitHub depuis août 2026. La troupe marche avec
les deux ; son seul shader est donc écrit deux fois, en GLSL et en WGSL.
"""
from __future__ import annotations

from contextlib import contextmanager
from importlib.util import find_spec
from pathlib import Path

import numpy as np

from manimlib.animation.animation import Animation
from manimlib.mobject.mobject import Mobject

__all__ = ["put_on_layer"]

WEBGPU = find_spec("manimlib.shader_wrapper") is None
SHADERS = Path(__file__).resolve().parent / "shaders"


class ShaderMobject(Mobject):
    """Un mobject dessiné par un de nos shaders, désigné par son nom."""
    shader: str = ""
    render_primitive = 4      # pour OpenGL : des triangles
    verts_per_record = 1      # pour WebGPU : une ligne de données par sommet

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        cls.shader_folder = str(SHADERS / "opengl" / cls.shader)
        cls.shader_file = str(SHADERS / "webgpu" / f"{cls.shader}.wgsl")


@contextmanager
def writing(mobject: Mobject):
    """Ouvre les données d'un mobject en écriture et signale qu'elles ont changé."""
    if WEBGPU:
        with mobject.data.being_written() as data:
            yield data
    else:
        yield mobject.data
        mobject.note_changed_data()


def drawn_state(mobject: Mobject) -> tuple[bytes, ...]:
    """Tout ce que le moteur dessine de cet objet : ses données, puis ses uniforms."""
    if WEBGPU:
        return mobject.data[:].tobytes(), mobject.uniforms[:].tobytes()
    return (
        mobject.data.tobytes(),
        *(np.asarray(value, dtype=float).tobytes() for value in mobject.uniforms.values()),
    )


def restore_state(mobject: Mobject, state: tuple[bytes, ...]):
    """Remet un objet dans l'état donné par `drawn_state`."""
    data, *uniforms = state
    mobject.set_data(np.frombuffer(data, dtype=mobject.data.dtype))
    if hasattr(mobject, "quads"):
        mobject.quads = None                 # ses rectangles (sprites.py) : à poser de nouveau la prochaine fois
    if WEBGPU:
        mobject.uniforms[:] = np.frombuffer(uniforms[0], dtype=mobject.uniforms.dtype)
    else:
        for (name, value), saved in zip(list(mobject.uniforms.items()), uniforms):
            saved = np.frombuffer(saved)
            mobject.uniforms[name] = saved.copy() if isinstance(value, np.ndarray) else float(saved[0])
    mobject.refresh_bounding_box()


def image_argument(name: str, path: str) -> dict:
    """L'argument qui donne une image à un mobject."""
    if WEBGPU:
        from manimlib.renderer.texture import ImageFile
        return dict(textures={name: ImageFile(path)})
    return dict(texture_paths={name: path})


def put_on_layer(mobject: Mobject, layer: int) -> Mobject:
    """Comme set_z_index, pour tout ce que contient le mobject."""
    for part in mobject.get_family():
        part.z_index = layer
    return mobject


class Layers:
    """
    Pour le manimgl de pip : toute la scène, dessinée pièce par pièce dans l'ordre des couches (`z_index`) du moment.
    Celui de GitHub le fait de lui-même ; celui de pip ne range que les objets entiers, et seulement quand on en ajoute un :
    quelqu'un qui passe derrière un autre, ou derrière un mur, resterait devant.
    """

    def __init__(self, scene):
        self.scene = scene

    def render(self, ctx, camera_uniforms):
        pieces = [piece for piece in self.scene.get_mobject_family_members() if piece.shader_folder and piece.has_points()]
        for piece in sorted(pieces, key=lambda piece: piece.z_index):
            wrapper = piece.get_shader_wrapper(ctx)
            if piece._data_has_changed or wrapper.vbo is None:
                wrapper.read_in([piece.get_shader_data()])
                piece._data_has_changed = False
            wrapper.update_program_uniforms(camera_uniforms)
            wrapper.pre_render()
            wrapper.render()


class Motion(Animation):
    """
    Une animation qui agit directement sur son objet. Celles de manim gardent
    des copies du départ et de l'arrivée ; ici, ce serait du travail perdu.
    """
    def begin(self):
        self.mobject.set_animating_status(True)

    def finish(self):
        self.interpolate(1)
        self.mobject.set_animating_status(False)

    def get_all_mobjects(self):
        return (self.mobject,)

    def update_mobjects(self, dt):                              # version pip
        pass

    def update_reference_mobjects(self, dt, frame_rate=None):   # version GitHub
        pass
