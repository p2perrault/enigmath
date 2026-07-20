from enigmanim import *
import os

STROKE_WIDTH = 10


class LogoIntro(Scene):
    def construct(self):
        bg = Rectangle(
            width=150, height=80,
            fill_color=WHITE,
            fill_opacity=1,
            stroke_width=0,
        )
        self.add(bg)
        self.camera.frame.reorient(0.0, 0.0, 0.0, (0, 0.0, 0.0), 30.0)
        logo = ImageMobject(os.path.join(os.path.dirname(__file__), "logo.png"))
        self.add(logo.set_opacity(0))
        self.play(logo.animate.set_opacity(1), self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (0, 0.0, 0.0), 8.0), run_time=.4, rate_func=lambda t: 1-running_start(1-t))
        self.play(logo.animate.move_to((1,1,0)), run_time=.4, rate_func=lambda t: wiggle(t, 4))
        self.play(logo.animate.move_to((-1,1,0)), run_time=.4, rate_func=lambda t: wiggle(t, 4))
        self.wait(.1)
        self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (0, 0.0, 0.0), 0.03), run_time=.5, rate_func=running_start)
        self.wait(1)
        
class LogoIntro_slow(Scene):
    def construct(self):
        bg = Rectangle(
            width=150, height=80,
            fill_color=WHITE,
            fill_opacity=1,
            stroke_width=0,
        )
        self.add(bg)
        self.camera.frame.reorient(0.0, 0.0, 0.0, (0, 0.0, 0.0), 30.0)
        logo = ImageMobject(os.path.join(os.path.dirname(__file__), "logo.png"))
        self.add(logo.set_opacity(0))
        self.play(logo.animate.set_opacity(1), self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (0, 0.0, 0.0), 8.0), run_time=.4*1.5, rate_func=lambda t: 1-running_start(1-t))
        self.play(logo.animate.move_to((1,1,0)), run_time=.4*1.5, rate_func=lambda t: wiggle(t, 4))
        self.play(logo.animate.move_to((-1,1,0)), run_time=.4*1.5, rate_func=lambda t: wiggle(t, 4))
        self.wait(.1*1.5)
        self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (0, 0.0, 0.0), 0.03), run_time=.5*1.5, rate_func=running_start)
        self.wait(1*1.5)

