from manim import *
import os, sys
from pathlib import Path
sys.path.append(str(Path("../../../code")))
from img_lib import characters, objects, img

class Img(img.Img_):
    def construct(self):
        self.init("#e5f3ef")
        A = characters.Character(stroke_width=self.stroke_width, letter='A', gaze_direction=RIGHT)
        B = characters.Character(stroke_width=self.stroke_width, color="#E24A4A", letter='B', gaze_direction=LEFT)
        pizza = objects.Pizza(stroke_width=self.stroke_width).make().scale(1.4)
        self.add(A.make().shift(4.3*LEFT-1.2*UP), B.make().shift(-4.3*LEFT-1.2*UP), pizza.shift(UP))

if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')