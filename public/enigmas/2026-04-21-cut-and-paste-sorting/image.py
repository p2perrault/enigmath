from manim import *
import os, sys
from pathlib import Path
sys.path.append(str(Path("../../../code")))
from img_lib import characters, objects, img

class Img(img.Img_):
    def construct(self):
        self.init("#dbeede")
        radius = 4
        angle_span = PI / 2.5
        cards = [
            objects.Card(value='A', suit='spades', stroke_width=self.stroke_width).make(),
            objects.Card(value='4', suit='hearts', stroke_width=self.stroke_width).make(),
            objects.Card(value='6', suit='clubs', stroke_width=self.stroke_width).make(),
            objects.Card(value='5', suit='diamonds', stroke_width=self.stroke_width).make(),
            objects.Card(value='2', suit='diamonds', stroke_width=self.stroke_width).make(),
            objects.Card(value='8', suit='clubs', stroke_width=self.stroke_width).make(),
            objects.Card(value='3', suit='hearts', stroke_width=self.stroke_width).make(),
            objects.Card(value='3', suit='hearts', stroke_width=self.stroke_width).make(),
        ]
        n = len(cards)

        out = []

        for i, card in enumerate(cards):
            if i == 6:
                continue
            t = (i - (n - 1) / 2) / ((n - 1) / 2)
            angle = -t * angle_span / 2
            x = -radius * np.sin(angle)
            y = radius * np.cos(angle)
            if i in [1,2,3]:
                y += 2
            card.move_to(ORIGIN + [.9*t,0,0] + np.array([x, y, 0]))
            card.rotate(angle)
            out.append(card)
        self.add(VGroup(*out).move_to(ORIGIN).scale(1.1))
        self.add(CurvedArrow(color = "#4AB2E2",start_point=[3.45,.6,0], end_point=[.8,2.2,0], stroke_width=3*self.stroke_width, tip_style={'stroke_width': 11}))
    


if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')