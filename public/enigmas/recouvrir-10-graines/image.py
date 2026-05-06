from manim import *
import os, sys
from pathlib import Path
sys.path.append(str(Path("../../../code")))
from img_lib import characters, objects, img

class Img(img.Img_):
    def construct(self):
        self.init("#eff3ea")
        g = objects.Glass(stroke_width=self.stroke_width).make().rotate(PI+PI/2-.7, axis=LEFT).scale(.8).shift(LEFT)
        s = objects.Seed(stroke_width=self.stroke_width).make().shift(DOWN+LEFT)
        table = VGroup(
            Polygon([-.1,0,8], [.1,0,8],  [.4,0,0],[-.4,0,0], stroke_width=self.stroke_width, color=BLACK, fill_color="#75583d", fill_opacity=1).shift(2.5*LEFT-UP),
            Polygon([-.1,0,8], [.1,0,8],  [.4,0,0],[-.4,0,0], stroke_width=self.stroke_width, color=BLACK, fill_color="#75583d", fill_opacity=1).shift(2.5*RIGHT-UP),
            RoundedRectangle(width=6.5, height=6, corner_radius=0.3, color=BLACK, fill_color="#c0b1a3", stroke_width=self.stroke_width, fill_opacity=1).shift(3*DOWN),
            )
        self.add(
            table.rotate(PI+PI/2-.7, axis=LEFT),
            VGroup(
            s.copy(), 
            s.copy().shift(-2.25*LEFT-.5*UP), 
            s.copy().shift(-2.25*LEFT-.1*UP), 
            s.copy().shift(2*LEFT-1.5*UP), 
            s.copy().shift(-4*LEFT-1.5*UP), 
            s.copy().shift(-2.9*LEFT-1.8*UP), 
            s.copy().shift(2.4*LEFT-1.9*UP), 
            s.copy().shift(-4*LEFT-2.3*UP), 
            s.copy().shift(-0.7*LEFT-1.8*UP), 
            s.copy().shift(-1.25*LEFT-2.5*UP), 
            g.copy(), 
            g.copy().shift(-2.25*LEFT), 
            g.copy().shift(-3.43*LEFT-1.5*UP),
            g.copy().shift(2.23*LEFT-1.5*UP),
            g.copy().shift(-0.8*LEFT-2*UP),
            ).shift(1.5*UP)
            )

if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')
