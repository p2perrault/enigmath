from manim import *
import os, sys
from pathlib import Path
sys.path.append(str(Path("../../../code")))
from img_lib import characters, objects, img

class Img(img.Img_):
    def construct(self):
        self.init("#e4e4e4")
        self.renderer.camera.set_focal_distance(10)
        light_color = "#fceecd"
        dark_color = "#4e4c53"

        chessboard = objects.ChessBoard(light_color, dark_color, 4, self.stroke_width, (1, 49)).make()
        chips=VGroup(*[
            objects.Chips(stroke_width=self.stroke_width, k=21).make().shift(4*LEFT),
            objects.Chips(stroke_width=self.stroke_width, k=17).make(),
            objects.Chips(stroke_width=self.stroke_width, k=8).make().shift(4*RIGHT),
            objects.Chips(stroke_width=self.stroke_width, k=10).make().shift(4*2*RIGHT),
            objects.Chips(stroke_width=self.stroke_width, k=8).make().shift(4*3*RIGHT),
            objects.Chips(stroke_width=self.stroke_width, k=8).make().shift(4*4*RIGHT),
            objects.Chips(stroke_width=self.stroke_width, k=6).make().shift(4*5*RIGHT),
            objects.Chips(stroke_width=self.stroke_width, k=5).make().shift(4*6*RIGHT),
            objects.Chips(stroke_width=self.stroke_width, k=5).make().shift(4*7*RIGHT),
        ][::-1])
        self.add(VGroup(chessboard, chips).rotate(PI/2-.5).rotate(PI/2-.7, axis=LEFT).shift(UP*1.4+1.1*RIGHT))

if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')