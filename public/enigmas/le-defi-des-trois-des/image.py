from manim import *
from pathlib import Path
import os, sys
sys.path.append(str(Path("../../../code")))
from img_lib import objects, characters, img


class Img(img.Img_):
    def construct(self):
        self.init("#8ab180")
        self.renderer.camera.set_focal_distance(300)
        c1 = characters.Character(gaze_direction=DOWN, stroke_width=self.stroke_width)
        player1 = VGroup(
            c1.make().shift(5*UP),
            objects.Bubble(ORIGIN, '?', stroke_width=self.stroke_width, is_thought=True).make().next_to(c1.head, UP, buff=0.2),
            VGroup(
            objects.Die([1,2,3], angle=0.4*PI/2, stroke_width=self.stroke_width).make(), 
            objects.Die([2,4,6], angle=0.3*PI/2, stroke_width=self.stroke_width).make().shift(2.6*LEFT), 
            objects.Die([1,3,5], angle=0.5*PI/2, stroke_width=self.stroke_width).make().shift(1.3*(DOWN+LEFT)), 
        ).move_to(ORIGIN)
        ).shift(3*(RIGHT+0.75*DOWN))

        c2 = characters.Character(gaze_direction=DOWN, color="#E24A4A", stroke_width=self.stroke_width)
        player2 = VGroup(
            c2.make().shift(5*UP),
            objects.Bubble(ORIGIN, '?', stroke_width=self.stroke_width, is_thought=True).make().next_to(c2.head, UP, buff=0.2),
            VGroup(
            objects.Die([6,2,4], angle=0.5*PI/2, stroke_width=self.stroke_width).make(), 
            objects.Die([4,5,6], angle=0.6*PI/2, stroke_width=self.stroke_width).make().shift(2.6*LEFT), 
            objects.Die([5,6,3], angle=0.5*PI/2, stroke_width=self.stroke_width).make().shift(1.3*(DOWN+LEFT)), 
        ).move_to(ORIGIN)
        ).shift(3*(LEFT+0.75*DOWN))

        self.add(
            Polygon([4.75,6.5,0], [4.75,-1.75,0], [-4.75,-1.75,0], [-4.75,6.5,0], color=BLACK, fill_color="#B2B5BE", fill_opacity=1, stroke_width=self.stroke_width).round_corners(radius=.05),
            Polygon([-6,-3,0], [-6,6,0], [-4.75,7.25,0], [-4.75,-1.75,0], color=BLACK, fill_color="#B2B5BE", fill_opacity=1, stroke_width=self.stroke_width).round_corners(radius=.05),
            Polygon([6,-3,0], [6,6,0], [4.75,7.25,0], [4.75,-1.75,0], color=BLACK, fill_color="#B2B5BE", fill_opacity=1, stroke_width=self.stroke_width).round_corners(radius=.05),
            Polygon([-6,-3,0], [-6,2,0], [-4.75,3.25,0], [-4.75,-1.75,0], color=BLACK, fill_color="#7f4016", fill_opacity=1, stroke_width=self.stroke_width).round_corners(radius=.05),
            Polygon([6,-3,0], [6,2,0], [4.75,3.25,0], [4.75,-1.75,0], color=BLACK, fill_color="#7f4016", fill_opacity=1, stroke_width=self.stroke_width).round_corners(radius=.05),
            Polygon([4.75,3.25,0], [4.75,-1.75,0], [-4.75,-1.75,0], [-4.75,3.25,0], color=BLACK, fill_color="#371d0e", fill_opacity=1, stroke_width=self.stroke_width).round_corners(radius=.05),
            RoundedRectangle(width=12, corner_radius=2, height=4, color=BLACK, fill_color="#2f5d1f", fill_opacity=1, stroke_width=self.stroke_width).shift(2.8*DOWN),
            player1, player2,
            Rectangle(width=.5, height=11, color=BLACK, fill_color="#7a7d84", fill_opacity=1, stroke_width=self.stroke_width).shift(DOWN),
            Polygon([-0.25,4.5,0], [0.25,4.5,0], [0.1,6,0], [-0.1,6,0], color=BLACK, fill_color="#c4b2a1", fill_opacity=1, stroke_width=self.stroke_width),
            )

if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')