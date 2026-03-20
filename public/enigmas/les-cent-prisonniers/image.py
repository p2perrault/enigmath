from manim import *
import os, sys
from pathlib import Path
sys.path.append(str(Path("../../../code")))
from img_lib import characters, objects, img

class Img(img.Img_):
    def construct(self):
        self.init("#dbe3ee")
        self.renderer.camera.set_focal_distance(300)
        rack = objects.Rack(stroke_width=self.stroke_width,).make().shift(1.5*LEFT).scale([1,.5,1]).rotate(-PI/4, axis=UP).rotate(PI/6, axis=LEFT)
        c = characters.Character(stroke_width=self.stroke_width, gaze_direction=LEFT)
        self.add(
            Polygon([0,0,0], [0,10,0],[10,10,0],[10,-4,0], color=BLACK, stroke_width=self.stroke_width, fill_color="#eae2e2", fill_opacity=1).shift(4*RIGHT+2*UP),
            Polygon([0,0,0], [-20,-10,0],[-12,12,0],[0,10,0], color=BLACK, stroke_width=self.stroke_width,  fill_color="#d1c9c9", fill_opacity=1).shift(4*RIGHT+2*UP),
                rack, VGroup(c.make(), objects.Bubble(LEFT, '?', is_thought=True, stroke_width=self.stroke_width).make().next_to(c.head, UP, buff=-.5).shift(UP*.6+RIGHT*1.3)).shift(3.7*RIGHT+DOWN)
                )

if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')