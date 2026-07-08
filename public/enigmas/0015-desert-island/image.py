from manim import *
import os, sys
from pathlib import Path
sys.path.append(str(Path("../../../code")))
from img_lib import objects, img

class Img(img.Img_):
    def construct(self):
        self.init("#4A90E2")

        self.radius = 4

        grass = objects.CircleArea(self.radius, stroke_width=self.stroke_width, pattern=Polygon((0,0,0),(.2,.5,0),(.025,.2,0), (0,.5,0),(-.025,.2,0),(-.2,.5,0), fill_color="#2B992F"), pattern_step=.6).make()
        source = objects.CircleArea(.5, stroke_width=self.stroke_width, inner_color="#3272BB", outer_color="#4A90E2").make().move_to((2.3,1.5,0))
        cross = objects.Cross().make().set_stroke(BLACK, self.stroke_width).move_to((-2.3,0.5,0))

        path1 = objects.ArrowedLine(cross.get_center(), source.get_center(), stroke_width=self.stroke_width).make()

        path2 = VGroup(
        objects.ArrowedLine(
            source.get_center() / np.linalg.norm(source.get_center()) * self.radius,
            source.get_center(),
            stroke_width=self.stroke_width,
        ).make(),
        objects.ArrowedArc(
            cross.get_center() / np.linalg.norm(cross.get_center()) * self.radius * .99,
            Point((cross.get_center() / np.linalg.norm(cross.get_center()) * (self.radius + .5))).rotate(-.15, about_point=ORIGIN).get_center(),
            radius=-.6,
            stroke_width=self.stroke_width
        ).make(),
        objects.ArrowedArc(
            Point((cross.get_center() / np.linalg.norm(cross.get_center()) * (self.radius + .5))).rotate(-.14, about_point=ORIGIN).get_center(),
            Point((source.get_center() / np.linalg.norm(source.get_center()) * (self.radius + .5))).rotate(.14, about_point=ORIGIN).get_center(),
            radius=-self.radius - .5,
            stroke_width=self.stroke_width
        ).make(),
        objects.ArrowedArc(
            Point((source.get_center() / np.linalg.norm(source.get_center()) * (self.radius + .5))).rotate(.15, about_point=ORIGIN).get_center(),
            source.get_center() / np.linalg.norm(source.get_center()) * self.radius *.99,
            radius=-.6,
            stroke_width=self.stroke_width
        ).make(),
        objects.ArrowedLine(
            cross.get_center(),
            cross.get_center() / np.linalg.norm(cross.get_center()) * self.radius,
            stroke_width=self.stroke_width,
        ).make(),
        )

        def sine_waves(
            amplitude=0.25,
            frequency=0.8,
            color="#3272BB",
            stroke_width=2*self.stroke_width
        ):
            return VGroup([
                ParametricFunction(lambda t: np.array([t, amplitude * np.cos(frequency * TAU * t) + y,0]), t_range=[-self.camera.frame_width/2-1, self.camera.frame_width/2+1], color=color,stroke_width=stroke_width)
                for y in np.linspace(-self.camera.frame_height/2, self.camera.frame_height/2,10)
            ])
        
        self.raft = objects.Raft(stroke_width=self.stroke_width).make().move_to((-3.1-.35,3.95-.3,0))
        self.scooter = objects.Scooter(stroke_width=self.stroke_width).make().move_to((0,1,0))

        self.add(sine_waves(), grass, path2, path1, source, cross, self.raft, self.scooter)

if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')