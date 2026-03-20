from manim import *
from pathlib import Path
import os, sys
sys.path.append(str(Path("../../../code")))
from img_lib import objects, img


class Img(img.Img_):
    def construct(self):
        self.renderer.camera.set_focal_distance(3)
        self.init("#b19d80")
        self.wall_color = "#bdb7b0"
        self.ceil_color = "#998971"
        radius = 10
        n = 14
        height = 10
        width = TAU * radius / (2 * (n+1))
        h_up_wall = .6
        h_bar = 2

        rectangles = VGroup()
        ceil1 = VGroup(
            Rectangle(width=2*radius, height=radius, fill_opacity=1, color=BLACK, fill_color=self.ceil_color, stroke_width=0).rotate(PI/2, axis=LEFT),
            Rectangle(width=2*radius + 3, height=radius + 2, fill_opacity=.5, color=BLACK, fill_color=BLACK, stroke_width=0, grid_xstep=.25, grid_ystep=.25).grid_lines.set_stroke(BLACK, self.stroke_width).set_opacity(.5).rotate(PI/2, axis=LEFT)
        ).shift((height/2+2)*UP + [0,0,-6])
        floor = objects.ChessBoard(light_color = "#fceecd", dark_color = "#4e4c53", square_size=1, board_size=(13,16), stroke_width=self.stroke_width).make().rotate(PI/2, axis=LEFT).shift(-height*UP/2 + [0,0,-3])
        ceil2 = Circle(radius=radius- 3.5, fill_opacity=1, fill_color=self.ceil_color).rotate(PI/2, axis=LEFT).shift((height/2 + 2 + h_up_wall) * UP)
        for angle in np.linspace((n+1)/(2 * (n+1)) * TAU, (2 * (n+1))/(2 * (n+1)) * TAU, n+2):
            main_wall = VGroup(
                Rectangle(
                width=width,
                height=height,
                fill_opacity=1,
                color=self.wall_color,
                fill_color=self.wall_color,
                stroke_width=2,
            ),
            objects.Door(width=0.7*width, height=.85*height, stroke_width=self.stroke_width).make(),
            Rectangle(width=width, height=2, fill_opacity=1, color=self.wall_color, fill_color=self.wall_color, stroke_width=2).shift((height/2+1)*UP),
            Line(end=[1.15,0,0],color=BLACK, stroke_width=self.stroke_width).shift(height*DOWN/2),
            Line(end=[1.15,0,0],color=BLACK, stroke_width=self.stroke_width).shift((height/2+2)*UP),
            ).rotate(PI/2-angle, axis=UP).move_to(
                np.array([
                    radius * np.cos(angle),
                    0,
                    radius * np.sin(angle),
                ])
            ) 

            up_wall = Rectangle(
                width=TAU * (radius-3.5) / (2 * (n+1)),
                height=h_up_wall,
                fill_opacity=1,
                color=BLACK,
                fill_color=self.wall_color,
                stroke_width=self.stroke_width,
            ).rotate(PI/2-angle, axis=UP).move_to(
                np.array([
                    (radius-3.5) * np.cos(angle),
                    height/2 + 2 + h_up_wall/2,
                    (radius-3.5) * np.sin(angle),
                ])
            ) 
            bar = VGroup(
            Rectangle(
                width=TAU * (radius-3.5) / (2 * (n+1)),
                height=h_bar,
                fill_opacity=0,
                color=BLACK,
                stroke_width=self.stroke_width,
            ).rotate(PI/2-angle, axis=UP).move_to(
                np.array([
                    (radius-3.5) * np.cos(angle),
                    height/2 +2+ h_up_wall + h_bar/2,
                    (radius-3.5) * np.sin(angle),
                ])
            ), 
            Rectangle(
                width=TAU * (radius-3.5) / (2 * (n+1)),
                height=h_bar-.15,
                fill_opacity=0,
                color=BLACK,
                stroke_width=self.stroke_width,
            ).rotate(PI/2-angle, axis=UP).move_to(
                np.array([
                    (radius-3.5) * np.cos(angle),
                    height/2+ 2 + h_up_wall + (h_bar-.15)/2,
                    (radius-3.5) * np.sin(angle),
                ])
            ) 
            )
            rectangles.add(main_wall, up_wall, bar)
        self.add(floor, ceil1, ceil2, rectangles)


if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')