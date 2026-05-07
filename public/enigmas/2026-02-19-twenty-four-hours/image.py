from manim import *
import os, sys
from pathlib import Path
sys.path.append(str(Path("../../../code")))
from img_lib import characters, objects, img

class Img(img.Img_):
    def construct(self):
        self.init("#eee1db")
        clock = objects.Clock(stroke_width=self.stroke_width, number=24).make()

        def create_character(direction, bubble_txt, letter="P", position=ORIGIN, color="#4A90E2"):

            character = characters.Character(stroke_width=self.stroke_width, gaze_direction=direction, color=color, letter=letter)
            
            bubble_1 = objects.Bubble(direction, bubble_txt[0], stroke_width=self.stroke_width, height=.75).make().next_to(character.head, UP, buff=0.2)
            bubble_2 = objects.Bubble(direction, bubble_txt[1], True, True, stroke_width=self.stroke_width, width=4, height=1).make().next_to(bubble_1, DOWN-direction, buff=0).shift(UP*.6)
            return VGroup(character.make(), bubble_1, bubble_2).move_to(position)
            
        character_p = create_character(RIGHT, ("?", r"a\times b\times c\times d\times e"), letter="P", position=LEFT*4, color="#4A90E2")
        character_s = create_character(LEFT, ("?", r"a+b+c+d+e"), letter="S", position=RIGHT*4, color="#E24A4A")
        character_c = create_character(RIGHT, ("?", r"a^2\!\!+\!b^2\!\!+\!c^2\!\!+\!d^2\!\!+\!e^2"), letter="C", position=4.9*DOWN -4*RIGHT, color="#E2DF4A")
        character_v = create_character(LEFT, ("?", r"(a+b+c)(d+e)"), letter="V", position=RIGHT*4-4.9*UP, color="#389712")

        self.add(VGroup(clock.shift(4*DOWN), character_s, character_p, character_c, character_v).scale(.8).move_to(ORIGIN).shift(.5*DOWN))

if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')