from manim import *
import os, sys
from pathlib import Path
sys.path.append(str(Path("../../../code")))
from img_lib import characters, objects, img

class Img(img.Img_):
    def construct(self):
        self.init("#eee1db")

        def create_character(direction, bubble_txt, letter="P", position=ORIGIN, color="#4A90E2"):

            character = characters.Character(stroke_width=self.stroke_width, gaze_direction=direction, color=color, letter=letter)
            
            bubble_0 = objects.Bubble(direction, bubble_txt[0], stroke_width=self.stroke_width).make().next_to(character.head, UP, buff=0.2)
            bubble_1 = objects.Bubble(direction, bubble_txt[1], stroke_width=self.stroke_width).make().next_to(bubble_0, UP, buff=0.2)
            bubble_2 = objects.Bubble(direction, bubble_txt[2], True, True, stroke_width=self.stroke_width).make().next_to(bubble_0, DOWN-direction, buff=0).shift(UP*.6)
            return VGroup(character.make(), bubble_0, bubble_1, bubble_2).move_to(position)
            
        character_p = create_character(RIGHT, ("!!","?", r"x \times y"), letter="P", position=LEFT*2, color="#4A90E2")
        character_s = create_character(LEFT, ("!!","!", r"x + y"), letter="S", position=RIGHT*2, color="#E24A4A")

        self.add(character_p, character_s)

if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')