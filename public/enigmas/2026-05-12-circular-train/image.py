from manim import *
import os, sys
from pathlib import Path
sys.path.append(str(Path("../../../code")))
from img_lib import characters, objects, img

class Img(img.Img_):
    def construct(self):
        self.init("#9FB397")
        # self.init("#DFEED9")
        c = objects.Railcar(stroke_width=self.stroke_width).make()

        self.add(
            Rectangle(width=15, height=.3, color=BLACK, fill_color="#636363", stroke_width=self.stroke_width, fill_opacity=1).shift(1.6*DOWN),
            objects.Railcar(stroke_width=self.stroke_width, color="#FEF9DA").make(),
            c.copy().shift(LEFT*5),
            c.shift(-LEFT*5)
            )

if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')
