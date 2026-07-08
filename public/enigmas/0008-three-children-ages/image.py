from manim import *
import os, sys
from pathlib import Path
sys.path.append(str(Path("../../../code")))
from img_lib import characters, objects, img

class Img(img.Img_):
    def construct(self):
        self.init("#dbe3ee")

        child1 = characters.Character(stroke_width=self.stroke_width, gaze_direction=DOWN, color="#E24A4A").make().scale(.6).shift(LEFT)
        child2 = characters.Character(stroke_width=self.stroke_width, gaze_direction=RIGHT, color="#E24A4A").make().scale(.6).shift(2.8*LEFT)
        child3 = characters.Character(stroke_width=self.stroke_width, gaze_direction=LEFT, color="#E24A4A").make().scale(.6).shift(4.6*LEFT)

        A = characters.Character(stroke_width=self.stroke_width, gaze_direction=LEFT, color="#DF7C3A", letter="A")
        B = characters.Character(stroke_width=self.stroke_width, gaze_direction=RIGHT, color="#4A90E2", letter="B")
        A.right_arm.rotate(PI/4, about_point=A.right_arm.get_center() + A.right_arm.height * UP/2).shift(A.right_arm.width * LEFT/8)

        bubble_A0 = objects.Bubble(RIGHT, '36', is_math=True, stroke_width=self.stroke_width, font_size=75).make().next_to(A.head, UP, buff=0.2)
        bubble_A1 = objects.Bubble(RIGHT, '!', stroke_width=self.stroke_width).make().next_to(bubble_A0, UP, buff=0.2)

        bubble_B0 = objects.Bubble(RIGHT, '?', stroke_width=self.stroke_width).make().next_to(B.head, UP, buff=0.2)
        bubble_B1 = objects.Bubble(RIGHT, '?', stroke_width=self.stroke_width).make().next_to(bubble_B0, UP, buff=0.2)

        sign = objects.Sign(stroke_width=self.stroke_width).make().shift(.2*RIGHT+1.4*DOWN)
        tree = objects.Tree(stroke_width=self.stroke_width).make()

        road = objects.Road(stroke_width=self.stroke_width, width=40, height=1.8, dash_denom=400).make().rotate(PI/2).rotate(PI/2.1, axis=LEFT)
        road0 = objects.Road(stroke_width=self.stroke_width, width=40,height=3, color="#C7CCB6").make().rotate(PI/2).rotate(PI/2.1, axis=LEFT)
        road00 = objects.Road(stroke_width=self.stroke_width, width=40,height=1.9, color="#C7CCB6").make().rotate(PI/2).rotate(PI/2.1, axis=LEFT)

        self.add(Rectangle(width=12.5, height=5.5, color=BLACK, fill_color="#b0da80", fill_opacity=1, stroke_width=self.stroke_width).shift(2*DOWN),
            tree.scale(.6), road0, road00, road,VGroup(A.make(), bubble_A0, bubble_A1, VGroup(B.make(), bubble_B0, bubble_B1).shift(3*LEFT),).move_to(ORIGIN).shift(-1.5*DOWN), VGroup(child1, child2, child3).move_to(ORIGIN).shift(3*DOWN), sign)

if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')