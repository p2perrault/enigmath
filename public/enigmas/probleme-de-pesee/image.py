from manim import *
import os, sys
from pathlib import Path
sys.path.append(str(Path("../../../code")))
from img_lib import characters, objects, img

class Img(img.Img_):
    def construct(self):
        self.init("#f3f2e1")
        scale = objects.WeighingScale(stroke_width=self.stroke_width).make().scale(.45)

        self.add(
            Polygon([-6.1,-6.1,0],[-3,0,0],[3,0,0],[6.1,-6.1,0], stroke_width=self.stroke_width, color=BLACK, fill_opacity=1, fill_color="#835937"),
            scale,
               VGroup(Circle(radius=.5, stroke_width=self.stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([0,0.5,0]),
               Circle(radius=.5, stroke_width=self.stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([1,0.5,0]),
               Circle(radius=.5, stroke_width=self.stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([2,0.5,0]),
               Circle(radius=.5, stroke_width=self.stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([3,0.5,0]),
               Circle(radius=.5, stroke_width=self.stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([4,0.5,0]),
               Circle(radius=.5, stroke_width=self.stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([3.5,1.5,0]),
               Circle(radius=.5, stroke_width=self.stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([2.5,1.5,0]),
               Circle(radius=.5, stroke_width=self.stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([1.5,1.5,0]),
               Circle(radius=.5, stroke_width=self.stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([0.5,1.5,0]),
               Circle(radius=.5, stroke_width=self.stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([1,2.5,0]),
               Circle(radius=.5, stroke_width=self.stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([2,2.5,0]),
               Circle(radius=.5, stroke_width=self.stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([3,2.5,0]),
               Circle(radius=.5, stroke_width=self.stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([1.5,3.5,0]),
               Circle(radius=.5, stroke_width=self.stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([2.5,3.5,0]),
               Circle(radius=.5, stroke_width=self.stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([2,4.5,0]),
               ).scale(.45).shift(4*DOWN),
                 )

if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')
