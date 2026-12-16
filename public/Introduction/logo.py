import os
import numpy as np
from PIL import Image, ImageFilter
from manimlib import *

BLUR = 3  # blur radius in source-image pixels, tweak to taste


def blurred_copy(path, radius):
    """Gaussian-blur a PNG (alpha-safe) and cache it next to the original."""
    out = path.replace(".png", f"_blur{radius}.png")
    if not os.path.exists(out):
        im = Image.open(path).convert("RGBA")
        arr = np.asarray(im, dtype=np.float32)
        arr[..., :3] *= arr[..., 3:] / 255                      # premultiply alpha
        blurred = Image.fromarray(arr.round().astype(np.uint8)).filter(
            ImageFilter.GaussianBlur(radius)
        )
        b = np.asarray(blurred, dtype=np.float32)
        b[..., :3] /= np.maximum(b[..., 3:] / 255, 1e-3)        # un-premultiply
        Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).save(out)
    return out


class LogoIntro(Scene):
    def construct(self):
        bg = Rectangle(
            width=150, height=80,
            fill_color=WHITE,
            fill_opacity=1,
            stroke_width=0,
        )
        alpha = 1.1
        self.add(bg)
        self.camera.frame.reorient(0.0, 0.0, 0.0, (0, 0.0, 0.0), 30.0)

        path = os.path.join(os.path.dirname(__file__), "logo.png")
        logo = ImageMobject(blurred_copy(path, BLUR))
        self.add(logo.set_opacity(0))

        self.play(logo.animate.set_opacity(1), self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (0, 0.0, 0.0), 8.0), run_time=.4*alpha, rate_func=lambda t: 1-running_start(1-t))
        self.play(logo.animate.move_to((1,1,0)), run_time=.4*alpha, rate_func=lambda t: wiggle(t, 4))
        self.play(logo.animate.move_to((-1,1,0)), run_time=.4*alpha, rate_func=lambda t: wiggle(t, 4))
        self.wait(.1*alpha)
        self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (0, 0.0, 0.0), 0.03), run_time=.5*alpha, rate_func=running_start)
        self.wait(1*alpha)