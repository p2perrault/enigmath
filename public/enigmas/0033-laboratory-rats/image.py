from manim import *
import os, sys
from pathlib import Path
sys.path.append(str(Path("../../../code")))
from img_lib import characters, objects, img

class Img(img.Img_):
    def construct(self):
        self.init("#D9DBEE")

        self.add(characters.Dog(stroke_width=self.stroke_width, pattern=ParametricFunction(
            lambda t: np.array([
                .05 * (1-1/8) * np.cos(t) + .05/10 * np.cos(t*2)**2,
                .05 * (1-1/8) * np.sin(t) + .05/10 * np.sin(t*4)**2,
                0
            ]),
            t_range=(0, TAU),
            stroke_width = 0,
            fill_color = BLACK,
            fill_opacity=1
        )).make().scale(3.5))

if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')
