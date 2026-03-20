from manim import *
from pathlib import Path
import os, sys
sys.path.append(str(Path("../../../code")))
from img_lib import characters, objects, img

class Img(img.Img_):
    def construct(self):
        self.init("#d1a26c")
        self.renderer.camera.set_focal_distance(300)
        road = objects.Road(stroke_width=self.stroke_width).make().rotate(PI/4)
        truck = objects.Truck(stroke_width=self.stroke_width).make().scale(.6).rotate(-PI/4).flip(UP).shift(2*LEFT+2.1*(UP+RIGHT) + .05*(UP+LEFT))
        path = VGroup(
            objects.ArrowedLine(5.3*LEFT+ 4.*DOWN + (DOWN+LEFT)/2, 5.3*LEFT+ 4.*DOWN + 6*(UP + RIGHT), stroke_width=self.stroke_width, color=BLACK).make(),
            objects.ArrowedArc(5.3*LEFT+ 4.*DOWN + 6*(UP + RIGHT), 5.3*LEFT+ 4.*DOWN + 6*(UP + RIGHT) + (LEFT+UP)/2, flip_t=1, radius=.75/2, stroke_width=self.stroke_width, color=BLACK).make(),
            objects.ArrowedLine(5.3*LEFT+ 4.*DOWN + 6*(UP + RIGHT) + (LEFT+UP)/2, 5.3*LEFT+ 4.*DOWN + 6*(UP + RIGHT) + (LEFT+UP)/2 - 6*(UP + RIGHT), stroke_width=self.stroke_width, color=BLACK).make(),
            objects.ArrowedArc(5.3*LEFT+ 4.*DOWN + 6*(UP + RIGHT) + (LEFT+UP)/2 - 6*(UP + RIGHT), 5.3*LEFT+ 4.*DOWN + 6*(UP + RIGHT) + (LEFT+UP) - 6*(UP + RIGHT), radius=-.75/2, stroke_width=self.stroke_width, color=BLACK).make(),
            objects.ArrowedLine(5.3*LEFT+ 4.*DOWN + 6*(UP + RIGHT) + (LEFT+UP) - 6*(UP + RIGHT), 5.3*LEFT+ 4.*DOWN + 3*(UP + RIGHT) + (LEFT+UP), stroke_width=self.stroke_width, color=BLACK).make(),
        )
        barrel_group1 = VGroup(
            objects.Barrel(stroke_width=self.stroke_width).make(),
            objects.Barrel(stroke_width=self.stroke_width).make().shift(1.5*RIGHT+1.5*DOWN),
        )
        barrel_group2 = VGroup(
            objects.Barrel(stroke_width=self.stroke_width).make().shift(.5*RIGHT+.5*DOWN),
        )
        barrel_group3 = VGroup(
            objects.Barrel(stroke_width=self.stroke_width).make(),
            objects.Barrel(stroke_width=self.stroke_width).make().shift(1.5*RIGHT+1.5*DOWN),
            objects.Barrel(stroke_width=self.stroke_width).make().shift(1.5*LEFT+1.5*DOWN),
        )

        self.add(
            objects.CircleArea(radius=23, stroke_width=0, inner_color="#d1a26c", outer_color="#d1896c").make().shift(10*(DOWN+RIGHT)), 
            objects.CircleArea(radius=23, stroke_width=0, inner_color="#d1896c", outer_color="#d1a26c").make().shift(16*(DOWN+RIGHT)), 
            road, 
            MathTex("A", color=BLACK).scale(2).move_to(4.7*LEFT+ 4.5*DOWN), 
            MathTex("B", color=BLACK).scale(2).move_to(-4.7*LEFT+ -4.7*DOWN), 
            path.move_to(ORIGIN+DOWN+LEFT), 
            truck, 
            barrel_group1.scale(.5).shift(3.5*RIGHT+2*UP), 
            barrel_group2.scale(.5).shift(1.5*RIGHT), 
            barrel_group3.scale(.5).shift(2*DOWN),
            objects.House(stroke_width=self.stroke_width).make().scale(.5).shift(4.6*(DOWN+LEFT)+.1*LEFT),
            objects.House(stroke_width=self.stroke_width).make().scale(.5).shift(4.6*(DOWN+LEFT)+.1*LEFT + 1.5*UP + 1.7*LEFT),
            objects.House(stroke_width=self.stroke_width).make().scale(.5).shift(5.6*(DOWN+LEFT) + .7*UP+LEFT),
            objects.House(stroke_width=self.stroke_width).make().scale(.5).shift(-4.7*(DOWN+LEFT)+.1*LEFT),
            objects.House(stroke_width=self.stroke_width).make().scale(.5).shift(-4.6*(DOWN+LEFT)+.1*LEFT + 1.5*UP + 1.7*LEFT),
            objects.House(stroke_width=self.stroke_width).make().scale(.5).shift(-5.6*(DOWN+LEFT) + .7*UP+LEFT),
            )


if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')