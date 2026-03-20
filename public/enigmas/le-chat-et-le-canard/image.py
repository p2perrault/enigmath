from manim import *
from pathlib import Path
import os, sys
sys.path.append(str(Path("../../../code")))
from img_lib import characters, objects, img

class Img(img.Img_):
    def construct(self):
        self.init("#d1a26c")
        pond_radius = 4
        self.renderer.camera.set_focal_distance(300)
        grass = objects.CircleArea(11, pattern=Polygon((0,0,0),(.2,.5,0),(.025,.2,0), (0,.5,0),(-.025,.2,0),(-.2,.5,0), fill_color="#2B992F"), pattern_step=.6).make()
        pond = objects.CircleArea(pond_radius, stroke_width=self.stroke_width, inner_color="#3272BB", outer_color="#4A90E2").make().move_to([-1.8,0,0])
        duck = characters.Duck(stroke_width=self.stroke_width).make().flip(UP).move_to([-1.8,0,0])
        cat = characters.Cat(stroke_width=self.stroke_width).make().move_to([4.1,0,0])

        self.add(
            grass,
            pond,
            objects.ArrowedArc(
                pond.get_center() + [(pond_radius+1)*np.cos(0),(pond_radius+1)*np.sin(0),0],
                pond.get_center() + [(pond_radius+1)*np.cos(PI/2-.2),(pond_radius+1)*np.sin(PI/2-.2),0],
                radius=(pond_radius+1),
                stroke_width=self.stroke_width,
                flip_t=1,
                color="#E24A4A"
            ).make(),
            objects.ArrowedArc(
                pond.get_center() + [(pond_radius+1)*np.cos(0),(pond_radius+1)*np.sin(0),0],
                pond.get_center() + [(pond_radius+1)*np.cos(-PI/2+.2),(pond_radius+1)*np.sin(-PI/2+.2),0],
                radius=-(pond_radius+1),
                stroke_width=self.stroke_width,
                color="#E24A4A"
            ).make(),
            objects.ArrowedLine(duck.get_center(), duck.get_center()+(pond_radius-.5)*UP, stroke_width=self.stroke_width, color=WHITE).make(),
            objects.ArrowedLine(duck.get_center(), duck.get_center()+(pond_radius-.5)*LEFT, stroke_width=self.stroke_width, color=WHITE).make(),
            objects.ArrowedLine(duck.get_center(), duck.get_center()+(pond_radius-.5)*(LEFT+DOWN)/np.sqrt(2), stroke_width=self.stroke_width, color=WHITE).make(),
            duck,
            cat,
            )


if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')