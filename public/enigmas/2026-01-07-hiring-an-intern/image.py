from manim import *
import os, sys
from pathlib import Path
sys.path.append(str(Path("../../../code")))
from img_lib import characters, objects, img

class Img(img.Img_):
    def construct(self):
        self.init("#efe1f3")
        self.renderer.camera.set_focal_distance(10)
        c = characters.Character(stroke_width=self.stroke_width, gaze_direction=RIGHT)
        c.left_arm.rotate(-PI/4, about_point=c.left_arm.get_center() + c.left_arm.height * UP/2).shift(-c.left_arm.width * LEFT/8)
        
        c_ = lambda x: VGroup(objects.Paper(height=1.3, width=1.1, stroke_width=self.stroke_width, label=str(x)).make().rotate(PI/4).shift(1.8*DOWN+2.*LEFT), c.make().copy().scale(.8))
        c0 = characters.Character(stroke_width=self.stroke_width, color="#ff7300", gaze_direction=LEFT).make().scale(.8).shift([2.4,.7,4])
        b = objects.Bubble(text_str="?", stroke_width=self.stroke_width, direction=RIGHT, is_thought=True, font_size=65).make().next_to(c0, UP, buff=0.2)
        d = 1.3
        a = 6.5
        bb = 6.5


        self.add(
            c_(0.3).shift([-a+0*d,bb-0*d,-6]),
            c_(0.9).shift([-a+1*d,bb-1*d,-4]),
            c_(0.8).shift([-a+2*d,bb-2*d,-2]),
            c_(0.6).shift([-a+3*d,bb-3*d,0]),
            c_(0.4).shift([-a+4*d,bb-4*d,2]),
            c_(0.5).shift([-a+5*d,bb-5*d,4]),
            c0,
            b.shift([-1.2,-.2,0]),
            )

if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')
