from manim import *
from pathlib import Path
import os, sys
sys.path.append(str(Path("../../../code")))
from img_lib import characters, objects, img

class Img(img.Img_):
    def construct(self):
        self.init("#cde7fc")
        pirates = []
        bandana_colors = ["#80246C", "#E77A3A", "#4CAF50", "#4A90E2","#E24A4A","#E8EB45", "#E77A3A", "#4CAF50", "#4A90E2","#80246C","#E8EB45", "#E24A4A"]
        skin_colors = ["#d9c7c1", "#bd9174", "#ae8781", "#662d30", "#45331F", "#8f4d43", "#d9c7c1", "#bd9174", "#ae8781", "#662d30", "#45331F", "#8f4d43"]
        bandana_sides = [RIGHT,LEFT,RIGHT,RIGHT,LEFT,RIGHT,LEFT,LEFT,LEFT,LEFT,RIGHT,RIGHT]
        eye_sides = [LEFT,RIGHT,LEFT,RIGHT,LEFT,RIGHT,LEFT,RIGHT,RIGHT,LEFT,LEFT,RIGHT]
        r = 2.7
        for i, (bandana_color, skin_color, bandana_side, eye_side) in enumerate(zip(bandana_colors, skin_colors, bandana_sides, eye_sides)):
            direction = np.array([np.cos(i * PI/6), np.sin(i * PI/6), 0])
            pirates.append(characters.Pirate(gaze_direction=DOWN * .5,stroke_width=self.stroke_width, skin_color=skin_color, bandana_color=bandana_color, bandana_side=bandana_side, eye_side=eye_side).make().move_to(r*direction))

        pirates.sort(key=lambda x: -x.get_center()[1])

        treasure = objects.Treasure(stroke_width=self.stroke_width).make().shift(UP*.8)

        self.add(VGroup(pirates[:6]), treasure, VGroup(pirates[6:]))


if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')