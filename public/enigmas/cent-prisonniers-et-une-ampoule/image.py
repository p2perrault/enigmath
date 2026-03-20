from manim import *
import os, sys
from pathlib import Path
sys.path.append(str(Path("../../../code")))
from img_lib import characters, objects, img

class Img(img.Img_):
    def construct(self):
        self.init("#e1ebf3")
        b = objects.LightBulb(stroke_width=self.stroke_width).make().scale(.6).shift(2.3*UP)
        l = Line(stroke_width=2*self.stroke_width, color=BLACK).rotate(PI/2).shift(4.8*UP).scale(2)
        A = characters.Character(gaze_direction=UP, stroke_width=self.stroke_width)
        A.right_arm.rotate(PI/4, about_point=A.right_arm.get_center() + A.right_arm.height * UP/2).shift(A.right_arm.width * LEFT/8)
        s = objects.Switch(stroke_width=self.stroke_width, flip=True).make().shift(3.5*RIGHT+1.5*DOWN).scale(.8)



        self.add(
            VGroup(
            Square(fill_opacity=1, fill_color="#97b3ca", stroke_width=self.stroke_width, color=BLACK).scale(7.5).shift(-3*RIGHT),
            Polygon([4.5, -3.5, 0], [15,-15,0], [-15,-3.5,0], fill_color="#485b69", fill_opacity=1, stroke_width=self.stroke_width, color=BLACK),
            b, l, A.make().shift(-.3*UP), s, 
            ).shift(LEFT)
            )

if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')
