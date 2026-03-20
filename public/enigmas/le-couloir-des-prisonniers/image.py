from manim import *
from pathlib import Path
import os, sys
sys.path.append(str(Path("../../../code")))
from img_lib import objects, img


class Img(img.Img_):
    def construct(self):
        self.init("#b19d80")
        self.renderer.camera.set_zoom(.3)
        self.wall_color = "#bdb7b0"
        self.ceil_color = "#998971"

        theta = PI/6
        n = 21
        height = 10
        width = 2
        h_up_wall = .6
        h_bar = 2

        ceil1 = VGroup(
            Rectangle(width=20, height=10, fill_opacity=1, color=BLACK, fill_color=self.ceil_color, stroke_width=0).rotate(PI/2, axis=LEFT),
            Rectangle(width=28 + 3, height=16 + 2, fill_opacity=.5, color=BLACK, fill_color=BLACK, stroke_width=0, grid_xstep=.25, grid_ystep=.25).grid_lines.set_stroke(BLACK, self.stroke_width).set_opacity(.5).rotate(PI/2, axis=LEFT)
        ).shift((height/2+2)*UP + [10,0,4])
        
        ceil2 = Rectangle(width=28, height=10, fill_opacity=1, fill_color=self.ceil_color).rotate(-theta).rotate(PI/2, axis=LEFT).shift((height/2 + 2 + h_up_wall) * UP + [10,0,12])
        
        floor = objects.ChessBoard(light_color = "#fceecd", dark_color = "#4e4c53", square_size=1, board_size=(15,25), stroke_width=self.stroke_width).make().rotate(PI/2, axis=LEFT).shift(-height*UP/2 + [11,0,10])
        rectangles = VGroup()
        for i in range(-1,n+2):
            i *= width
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
            ).rotate(-theta, axis=UP).move_to(
                np.array([
                    np.cos(theta)*i,
                    0,
                    np.sin(theta)*i,
                ])
            ) 
            up_wall = Rectangle(
                width=width,
                height=h_up_wall,
                fill_opacity=1,
                color=BLACK,
                fill_color=self.wall_color,
                stroke_width=self.stroke_width,
            ).rotate(-theta, axis=UP).move_to(
                np.array([
                    np.cos(theta)*i - np.sin(theta),
                    height/2 + 2 + h_up_wall/2,
                    np.sin(theta)*i + np.cos(theta),
                ])
            )
            bar = VGroup(
            Rectangle(
                width=width,
                height=h_bar,
                fill_opacity=0,
                color=BLACK,
                stroke_width=self.stroke_width,
            ).rotate(-theta, axis=UP).move_to(
                np.array([
                    np.cos(theta)*i - np.sin(theta),
                    height/2 +2+ h_up_wall + h_bar/2,
                    np.sin(theta)*i + np.cos(theta),
                ])
            ), 
            Rectangle(
                width=width,
                height=h_bar-.15,
                fill_opacity=0,
                color=BLACK,
                stroke_width=self.stroke_width,
            ).rotate(-theta, axis=UP).move_to(
                np.array([
                    np.cos(theta)*i - np.sin(theta),
                    height/2+ 2 + h_up_wall + (h_bar-.15)/2,
                    np.sin(theta)*i + np.cos(theta),
                ])
            ) 
            )
            rectangles.add(main_wall, up_wall, bar)
        self.add(VGroup(floor, ceil1, ceil2, rectangles).shift(19*LEFT))

if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')