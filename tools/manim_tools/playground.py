try:
    from manim import *
except:
    from manimlib import *
from enigmanim import *

class MyScene(EnigmaScene):
    def construct(self):
        self.init("#eee1db")
        if hasattr(self.camera, "frame"):
            self.camera.frame.reorient(0.0, 0.0, 0.0, (-0.01, 1.64, 0.00), 8.0)
        else:
            self.camera.frame_center = [0.0, -1.5, 0.0]

        AB = AliceBob(stroke_width = self.stroke_width, letter = ('P', 'S'))
        p_thought = HeadCaption(AB.alice, is_thought=True, content=MathTex(r'x \times y', color=BLACK, fill_color=BLACK), stroke_width = self.stroke_width, direction=DOWN+RIGHT, start=UP+LEFT)
        s_thought = HeadCaption(AB.bob, is_thought=True, content=MathTex(r'x + y', color=BLACK, fill_color=BLACK), stroke_width = self.stroke_width, direction=DOWN-RIGHT, start=UP-LEFT)

        p_speech = HeadCaption(AB.alice, margin = (1,.7), content=Text('!!', fill_color=BLACK), stroke_width = self.stroke_width, direction=DOWN, start=UP)
        p_speech2 = Caption(margin = (1,.7), content=Text('?', fill_color=BLACK), stroke_width = self.stroke_width, direction=DOWN, start=UP).next_to(p_speech, UP, buff=0.15)
        
        s_speech = HeadCaption(AB.bob, margin = (1,.7), content=Text('!!', fill_color=BLACK), stroke_width = self.stroke_width, direction=DOWN, start=UP)
        s_speech2 = Caption(margin = (1,.7), content=Text('!', fill_color=BLACK), stroke_width = self.stroke_width, direction=DOWN, start=UP).next_to(s_speech, UP, buff=0.15)

        self.add(AB, p_thought, s_thought, p_speech, p_speech2, s_speech, s_speech2)


        # shape = svg_from_path("m 6.9783853,22.886458 c -4.1669196,4.873081 3.2287157,8.802954 6.5484377,5.159375 6.134858,-6.733346 -1.217618,-11.3936 -6.5484377,-5.159375 z")
        # self.add(shape)

        # # run
        # self.play(shape.animate.shift(RIGHT))
        # self.play(shape.animate.shift(-3*RIGHT))
        # self.camera.frame.reorient(-40.0, 70.0, 0.0, (0.00, 0.00, 0.00), 8.0)


if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -r 1024,1024 playground.py')