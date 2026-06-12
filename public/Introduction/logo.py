from enigmanim import *
import os

STROKE_WIDTH = 10


class LogoIntro(Scene):
    """Playful camera intro: the logo is already there, the camera discovers it
    through a bouncy swoop — far away & tilted → overshoots → settles.
    """

    def construct(self):
        # ── Background + logo sitting quietly in place ───────────────────────
        bg = Rectangle(
            width=32, height=18,
            fill_color=COLORS["darkcream"],
            fill_opacity=1,
            stroke_width=0,
        )
        self.add(bg)

        logo_path = os.path.join(os.path.dirname(__file__), "logo.svg")
        logo = SVGMobject(logo_path)
        logo.set_fill(BLACK, opacity=1)
        logo.set_stroke(BLACK, width=0)
        w = logo.get_width()
        logo.scale(5.5 / w if (w and w > 0) else 0.018)
        logo.move_to(ORIGIN + 0.4 * UP)
        self.add(logo)
        brand = Tex(
            r"\textbf{enigmath}",
            color=BLACK,
            fill_color=BLACK,
            font_size=72,
        ).next_to(logo, DOWN, buff=0.35)
        self.add(brand)
        self.camera.frame.set_focal_distance(20)
        self.camera.frame.reorient(0.0, 0.0, 25.0, (5.0, -3.0, 0.0), 22.0)
        self.play(
            self.camera.frame.animate
                .reorient(0.0, 0.0, -18.0, (-2.5, 2.2, 0.0), 11.0)
                .build()
                .set_run_time(1.1),
            rate_func=rush_into,
        )
        self.play(
            self.camera.frame.animate
                .reorient(0.0, 0.0, 8.0, (0.6, 0.6, 0.0), 8.8)
                .build()
                .set_run_time(0.55),
            rate_func=rush_from,
        )
        self.play(
            self.camera.frame.animate
                .reorient(0.0, 0.0, 0.0, (0.0, 0.4, 0.0), 8.0)
                .build()
                .set_run_time(0.35),
            rate_func=there_and_back_with_pause,
        )
        brand.set_opacity(0)
        self.play(
            FadeIn(brand, shift=0.1 * UP, run_time=0.4, rate_func=smooth),
        )
        self.wait(1.0)
        self.play(
            FadeOut(VGroup(logo, brand), run_time=0.5, rate_func=smooth),
        )
        self.wait(0.1)