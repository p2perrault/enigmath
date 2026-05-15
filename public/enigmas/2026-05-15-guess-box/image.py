from manim import *
import os, sys
from pathlib import Path
sys.path.append(str(Path("../../../code")))
from img_lib import characters, objects, img

class Img(img.Img_):
    def construct(self):
        # self.init("#9FB397")
        self.init("#EED9D9")
        self.renderer.camera.set_focal_distance(17)
        c = lambda x: objects.Box(size=3, number=21-x,font_size=250, stroke_width=self.stroke_width).make().shift([-5*x,0,0])

        self.add(VGroup(*[c(i) for i in range(40)]).rotate(PI/4+PI/10, axis=UP).rotate(-PI/8, axis=LEFT).move_to(ORIGIN).shift(2*UP))

if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')
