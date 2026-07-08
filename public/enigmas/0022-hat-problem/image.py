from manim import *
import os, sys
from pathlib import Path
sys.path.append(str(Path("../../../code")))
from img_lib import characters, objects, img

class Img(img.Img_):
    def construct(self):
        self.init("#e1f3e4")
        self.renderer.camera.set_focal_distance(10)
        c = characters.Character(stroke_width=self.stroke_width, gaze_direction=RIGHT).make().scale(.8)
        c0 = characters.Devil(stroke_width=self.stroke_width, gaze_direction=LEFT).make().scale(.8).shift([2.9,.8,3])
        b = lambda x : objects.Bubble(width=1, text_str=f"{x}", stroke_width=self.stroke_width, direction=RIGHT, is_thought=False, is_math=True, font_size=50).make().next_to(c, UP, buff=0.7)
        d = 1.5
        h = lambda x : objects.Hat(stroke_width=self.stroke_width, number=x, font_size=100).make().scale(.5)


        self.add(
            VGroup(h('0'), c.copy(),b("0")).shift([-4.8+0*d,1.9,0]),
            VGroup(h('0'), c.copy(),b("1")).shift([-4.8+1*d,1.9,0]),
            VGroup(h('5'), c.copy(),b("7")).shift([-4.8+2*d,1.9,0]),
            VGroup(h('1'), c.copy(),b("4")).shift([-4.8+3*d,1.9,0]),
            VGroup(h('4'), c.copy(),b("8")).shift([-4.8+4*d,1.9,0]),
            VGroup(h('1'), c.copy(),b("6")).shift([-4.8+0*d,-1.8,0]),
            VGroup(h('2'), c.copy(),b("8")).shift([-4.8+1*d,-1.8,0]),
            VGroup(h('1'), c.copy(),b("8")).shift([-4.8+2*d,-1.8,0]),
            VGroup(h('5'), c.copy(),b("3")).shift([-4.8+3*d,-1.8,0]),
            VGroup(h('1'), c.copy(),b("0")).shift([-4.8+4*d,-1.8,0]),
            c0,
            )

if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')
