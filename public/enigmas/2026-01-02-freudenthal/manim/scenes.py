from enigmanim import *
import os, sys

STROKE_WIDTH = 10

# objects
ground = Rectangle(fill_color = COLORS['darkcream'], fill_opacity=1, stroke_color=BLACK, stroke_width=STROKE_WIDTH, width=32, height=2.5).shift(2*DOWN)
AB = AliceBob(stroke_width = STROKE_WIDTH, letter = ('P', 'S'))
priscillia, sofiane = AB.alice, AB.bob
teacher = Teacher(stroke_width = STROKE_WIDTH).move_to(ORIGIN)
p_thought = HeadCaption(priscillia, is_thought=True, content=MathTex(r'x \times y', color=BLACK, fill_color=BLACK), stroke_width = STROKE_WIDTH, direction=DOWN+RIGHT, start=UP+LEFT)
s_thought = HeadCaption(sofiane, is_thought=True, content=MathTex(r'x + y', color=BLACK, fill_color=BLACK), stroke_width = STROKE_WIDTH, direction=DOWN-RIGHT, start=UP-LEFT)
p_speech = HeadCaption(priscillia, margin = (1,.7), content=Text('!!', fill_color=BLACK), stroke_width = STROKE_WIDTH, direction=DOWN, start=UP)
p_speech2 = Caption(margin = (1,.7), content=Text('?', fill_color=BLACK), stroke_width = STROKE_WIDTH, direction=DOWN, start=UP).next_to(p_speech, UP, buff=0.15)
s_speech = HeadCaption(sofiane, margin = (1,.7), content=Text('!!', fill_color=BLACK), stroke_width = STROKE_WIDTH, direction=DOWN, start=UP)
s_speech2 = Caption(margin = (1,.7), content=Text('!', fill_color=BLACK), stroke_width = STROKE_WIDTH, direction=DOWN, start=UP).next_to(s_speech, UP, buff=0.15)
t_thought = HeadCaption(teacher, is_thought=True, content=MathTex(r'(x, y)\in \mathbb{N}^2~|~\left\{\begin{array}{ll} x > y\ge 2  \\ x+y \le 100\end{array}\right.', color=BLACK, fill_color=BLACK), stroke_width = STROKE_WIDTH, direction=DOWN, start=UP)
t_thought_compact = HeadCaption(teacher, is_thought=True, content=MathTex(r'(x, y)', color=BLACK, fill_color=BLACK), stroke_width = STROKE_WIDTH, direction=DOWN, start=UP)

class Image(EnigmaScene):
    def construct(self):
        self.init()
        if hasattr(self.camera, "frame"):
            self.camera.frame.reorient(0.0, 0.0, 0.0, (0.0, 1, 0.00), 8.0)
        else:
            self.camera.frame_center = [0.0, 1, 0.0]
        self.add(ground, priscillia, sofiane, p_thought, s_thought, p_speech, p_speech2, s_speech, s_speech2)

class Video(EnigmaScene):
    def construct(self):
        self.init()
        if hasattr(self.camera, "frame"):
            self.camera.frame.reorient(0.0, 0.0, 0.0, (0.0, 1, 0.00), 8.0 / 40)
        else:
            self.camera.frame_center = [0.0, 1, 0.0]
            self.camera.set_zoom(40)

        self.add(ground, teacher)
        @updater({"times": range(40)})
        def teacher_bob(mob, dt, t):
            for i in teacher_bob.meta["times"]:
                bob(dt, t, mob, i)
        @updater({"times": [2*i + np.random.rand() for i in range(1,20)]})
        def teacher_blink(mob, dt, t):
            for i in teacher_blink.meta["times"]:
                blink(t, mob, i)
        @updater()
        def teacher_timeline1(mob, dt, t):
            cursor = 0
            cursor += 7.6
            cursor += focus(dt, t, mob, cursor, run_time=.5)
            cursor += .5
            cursor += max(focus(dt, t, mob, cursor, run_time=.5, rate_func=lambda t : running_start(1 - t)), look(dt, t, mob, cursor, source=ORIGIN, target=UP, run_time=.2, amplitude=0.07, rate_func=linear))
            cursor += 6.
            cursor += look(dt, t, mob, cursor, source=UP, target=ORIGIN, run_time=.4, amplitude=0.07, rate_func=linear)
        @updater()
        def teacher_timeline2(mob, dt, t):
            cursor = 0
            cursor += 1.9
            cursor += max(arm_rot(dt, t, mob, cursor, side='right', angle=PI*5/6, run_time=.3, rate_func=linear), head_rot(dt, t, mob, cursor))
            cursor += arm_rot(dt, t, mob, cursor, side='right', rate_func=wiggle, angle=PI/8, run_time=.5)
            cursor += .2
            cursor += arm_rot(dt, t, mob, cursor, side='right', angle=-PI*5/6, run_time=.2, rate_func=linear)
            cursor += 4.
            cursor += inflate(dt, t, mob, cursor)

        teacher.add_updater(teacher_bob)
        teacher.add_updater(teacher_blink)
        teacher.add_updater(teacher_timeline1)
        teacher.add_updater(teacher_timeline2)

        if hasattr(self.camera, "frame"):
            self.play(self.camera.frame.animate.scale(40), run_time=.2)
        else:
            self.move_camera(zoom=1, run_time=.2)

        # play
        # self.wait(7.5)
        self.play(GrowFromPoint(t_thought, t_thought.start), run_time=.3, rate_func=linear)
        # self.wait(5)
        self.play(Transform(t_thought, t_thought_compact, run_time=.3, rate_func=linear))
        # self.wait(4)
        teacher.remove_updater(teacher_timeline1)
        teacher.remove_updater(teacher_timeline2)

        @updater()
        def teacher_timeline3(mob, dt, t):
            cursor = 0
            cursor += .5
            cursor += look(dt, t, mob, cursor, source=ORIGIN, target=LEFT, run_time=.3, amplitude=0.07, rate_func=linear)
            cursor += walk(dt, t, mob, cursor, run_time=1.5, amplitude=-2)
            # cursor += max(cursor, arm_rot(dt, t, mob, cursor, side='right'), arm_rot(dt, t, mob, cursor, side='left'))
        @updater()
        def t_thought_timeline3(mob, dt, t):
            cursor = 0
            cursor += .8
            cursor += walk(dt, t, mob, cursor, run_time=1.5, amplitude=-2)
            # cursor += max(cursor, arm_rot(dt, t, mob, cursor, side='right'), arm_rot(dt, t, mob, cursor, side='left'))

        teacher.add_updater(teacher_timeline3)
        t_thought.add_updater(t_thought_timeline3)
        
        # play
        self.add(priscillia.shift(7.5*LEFT), sofiane.shift(7.5*RIGHT))
        if hasattr(self.camera, "frame"):
            self.play(self.camera.frame.animate.move_to((-5.7, 1, 0.00)), run_time=1)
        else:
            self.move_camera(frame_center = (-5.7, 1, 0.00), run_time=1)
        self.wait(7.5)



if __name__ == "__main__":
    # os.system(f'{os.path.dirname(sys.executable)}/python -m manim -r 3840,2160 scenes.py Video')
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -r 640,360 scenes.py Video')