from manim import *
import os, sys
from pathlib import Path
sys.path.append(str(Path("../../../code")))
from img_lib import characters, objects, img

class Img(img.Img_):
    def construct(self):
        self.init("#eedbdb")
        c = characters.Character(stroke_width=self.stroke_width, gaze_direction=LEFT)
        c.left_arm.rotate(-PI/4, about_point=c.left_arm.get_center() + c.left_arm.height * UP/2).shift(c.left_arm.width * RIGHT/8)
        r = Rectangle(fill_color="#79432c",fill_opacity=1, width=2, height=.4,stroke_width=self.stroke_width, color=BLACK).rotate(-PI/4).move_to(c.left_arm.get_center()).shift(c.left_arm.height * (DOWN+LEFT)/2.2)
        fire = objects.Fire(r, stroke_width=self.stroke_width).make()
        clock = objects.Clock(stroke_width=self.stroke_width).make().move_to(2.5*UP+3.7*RIGHT)
        rope = objects.Rope(stroke_width=self.stroke_width).make().rotate(PI/2).shift(2*LEFT)
        rope_ = rope.copy().shift(2*LEFT)
        self.add(rope, rope_, clock,
            VGroup(fire, c.make(), objects.Bubble(LEFT, '?', is_thought=True, stroke_width=self.stroke_width).make().next_to(c.head, UP, buff=-.5).shift(UP*.6+RIGHT*1.3)).shift(3.7*RIGHT+DOWN)
                )

if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')