from manim import *
import os, sys
from pathlib import Path
sys.path.append(str(Path("../../../code")))
from img_lib import characters, objects, img

class Img(img.Img_):
    def construct(self):
        self.init("#f3e8e1")
        d = objects.Elevator(stroke_width=self.stroke_width).make()
        green_arrow = Arrow(color = "#14B814",end=[-3.8,3,0], start=[-3.8,1,0], stroke_width=3*self.stroke_width, max_stroke_width_to_length_ratio=100, tip_style={'stroke_width': 4}).scale([2,1,1], scale_tips=True).scale(1.2).move_to([0,3.5,0])
        red_arrow = Arrow(color = "#E24A4A",start=[-3.8,3,0], end=[-3.8,1,0], stroke_width=3*self.stroke_width, max_stroke_width_to_length_ratio=100, tip_style={'stroke_width': 4}).scale([2,1,1], scale_tips=True).scale(1.2).move_to([0,-3.5,0])


        self.add(
            d,
            red_arrow,
            Text('-11', fill_color="#E24A4A", font_size=200, weight=BOLD, stroke_width=0, fill_opacity =1).next_to(red_arrow, buff=1.6),
            green_arrow,
            Text('+8', fill_color="#14B814", font_size=200, weight=BOLD, stroke_width=0, fill_opacity =1).next_to(green_arrow, buff=1.6),
            )

if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')
