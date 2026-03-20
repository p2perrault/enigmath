from manim import *
import os, sys
from pathlib import Path
sys.path.append(str(Path("../../../code")))
from img_lib import characters, objects, img

class Img(img.Img_):
    def construct(self):
        self.init("#f3f2e1")
        self.renderer.camera.set_focal_distance(300)
        grass = objects.CircleArea(11, pattern=Polygon((0,0,0),(.2,.5,0),(.025,.2,0), (0,.5,0),(-.025,.2,0),(-.2,.5,0), fill_color="#2B992F"), pattern_step=.6).make()
        house = objects.House(stroke_width=self.stroke_width).make().scale(.5).rotate(-PI/12)
        road = objects.Road(stroke_width=2*self.stroke_width, width=95).road.scale(.18)
        line = objects.Road(stroke_width=self.stroke_width, width=95).line.scale(.18)

        self.add(
            grass,
            VGroup(road.copy().rotate(PI/5).scale(1.5).shift(1.07*DOWN),
                   road.copy().shift(-5*UP), 
                   road.copy().shift(-2.5*UP), 
                   road.copy().shift(2.5*UP), 
                   road.copy().shift(5*UP), 
                   road.copy(), 
                   road.copy().rotate(PI/2).shift(-5*RIGHT), 
                   road.copy().rotate(PI/2).shift(-2.5*RIGHT), 
                   road.copy().rotate(PI/2),
                   road.copy().rotate(PI/2).shift(2.5*RIGHT), 
                   road.copy().rotate(PI/2).shift(5*RIGHT), 
            ),
            VGroup(road.copy().set_stroke(BLACK,0).rotate(PI/5).scale(1.5).shift(1.07*DOWN), 
                   road.copy().set_stroke(BLACK,0), 
                   road.copy().set_stroke(BLACK,0).shift(-5*UP), 
                   road.copy().set_stroke(BLACK,0).shift(-2.5*UP), 
                   road.copy().set_stroke(BLACK,0).shift(5*UP), 
                   road.copy().set_stroke(BLACK,0).shift(2.5*UP),
                   road.copy().rotate(PI/2).shift(-5*RIGHT).set_stroke(BLACK,0), 
                   road.copy().rotate(PI/2).shift(-2.5*RIGHT).set_stroke(BLACK,0), 
                   road.copy().rotate(PI/2).set_stroke(BLACK,0),
                   road.copy().rotate(PI/2).shift(2.5*RIGHT).set_stroke(BLACK,0), 
                   road.copy().rotate(PI/2).shift(5*RIGHT).set_stroke(BLACK,0), 
            ),
            VGroup(line.copy().rotate(PI/5).scale(1.5).shift(1.07*DOWN), 
              #      line.copy(), 
              #      line.copy().shift(-5*UP), 
              #      line.copy().shift(-2.5*UP), 
              #      line.copy().shift(2.5*UP), 
              #      line.copy().shift(5*UP), 
              #      line.copy().rotate(PI/2).shift(-5*RIGHT),
              #      line.copy().rotate(PI/2).shift(-2.5*RIGHT),
              #      line.copy().rotate(PI/2),
              #      line.copy().rotate(PI/2).shift(2.5*RIGHT),
              #      line.copy().rotate(PI/2).shift(5*RIGHT),
            ),
            house.copy().move_to([2.5,5,0]),
            house.copy().move_to([0,0,0]),
            house.copy().move_to([-2.5,2.5,0]),
            house.copy().move_to([5,-5,0]),
            house.copy().move_to([-2.5,5,0]),
            house.copy().move_to([-5,0,0]),
            house.copy().move_to([0,-2.5,0]),
            )

if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')
