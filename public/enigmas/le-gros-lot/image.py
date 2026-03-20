from manim import *
from pathlib import Path
import os, sys
sys.path.append(str(Path("../../../code")))
from img_lib import objects, characters, img


class Img(img.Img_):
    def construct(self):
        self.init("#ebe5df")

        player1 = characters.Character(gaze_direction=RIGHT, stroke_width=self.stroke_width)
        bubble = objects.Bubble(ORIGIN, '?', stroke_width=self.stroke_width, is_thought=True).make().next_to(player1.head, UP, buff=0.2).shift(-DOWN)
        
        eps = 0.8
        tickets = VGroup(
            objects.Ticket(stroke_width=self.stroke_width, text_str='c_1,~p_1').make(), 
            objects.Ticket(stroke_width=self.stroke_width, text_str='c_2,~p_2').make().shift(1.2*DOWN), 
            objects.Ticket(stroke_width=self.stroke_width, text_str='c_3,~p_3').make().shift(2.4*DOWN), 
            Dot(stroke_width=self.stroke_width, color=BLACK).shift((2.4+1.2*eps)*DOWN),
            Dot(stroke_width=self.stroke_width, color=BLACK).shift((2.4+2*eps)*DOWN),
            Dot(stroke_width=self.stroke_width, color=BLACK).shift((2.4+2.8*eps)*DOWN),
            objects.Ticket(stroke_width=self.stroke_width, text_str='c_n,~p_n').make().shift((2.4+4*eps)*DOWN), 
        ).move_to([3.8,0,0])

        golden_ticket = objects.Ticket(color="#fcbe36", stroke_width=self.stroke_width, text_str='').make().move_to([-3.8,0,0]).shift(3.2*UP)
        cash = VGroup(
            objects.Cash(stroke_width=self.stroke_width).make(),
            objects.Cash(stroke_width=self.stroke_width).make().shift(.2*(DOWN+LEFT)),
            objects.Cash(stroke_width=self.stroke_width).make().shift(.4*(DOWN+LEFT)),
        )
        cash = VGroup(cash.copy(),cash.copy().shift(1.7*DOWN),cash.copy().shift(3.4*DOWN)).move_to([-3.8,-2,0])
        

        self.add(player1.make().shift(-DOWN), bubble, tickets, VGroup(cash, golden_ticket, Arrow(color = "#E24A4A",start=[-3.8,3,0], end=[-3.8,1,0], stroke_width=3*self.stroke_width, max_stroke_width_to_length_ratio=100, tip_style={'stroke_width': 4}).scale([2,1,1], scale_tips=True).shift(.5*DOWN)).move_to([-3.8,0,0]))

if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')