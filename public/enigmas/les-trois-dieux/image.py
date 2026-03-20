from manim import *
import os, sys
from pathlib import Path
sys.path.append(str(Path("../../../code")))
from img_lib import characters, objects, img

class Img(img.Img_):
    def construct(self):
        self.init("#afcfe8")
        A = characters.God(skin_color="#9f9f9f",stroke_width=self.stroke_width, letter='A', laurels=True)
        B = characters.God(skin_color="#9f9f9f",stroke_width=self.stroke_width, letter='B', crown=True)
        C = characters.God(skin_color="#9f9f9f",stroke_width=self.stroke_width, letter='C', stick=True)
        C.left_arm.rotate(-PI/4, about_point=C.left_arm.get_center() + C.left_arm.height * UP/2).shift(C.left_arm.width * RIGHT/8)
        self.add(C.make().shift(4*RIGHT+1.8*UP), A.make().shift(4*LEFT+1.3*UP), B.make(), objects.Bubble(direction=DOWN,stroke_width=self.stroke_width, text_str='da').make().next_to(C.head, UP, buff=0.3), objects.Bubble(direction=DOWN,stroke_width=self.stroke_width, text_str='ja').make().next_to(A.head, UP, buff=0.6))

if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')