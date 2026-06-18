from enigmanim import *
import os, sys

STROKE_WIDTH = 10

class Image(Scene):
    def construct(self):
        self.camera.frame.set_focal_distance(20)
        self.camera.frame.reorient(0.0, 0.0, 0.0, (0, 1.8, 0.00), 8.7)

        wall = Wall(width=32, height=10).shift(2*UP)
        ground = Rectangle(fill_color = COLORS['darkcream'], fill_opacity=1, stroke_color=BLACK, stroke_width=STROKE_WIDTH, width=32, height=2.5).shift(2*DOWN)
        AB = AliceBob(stroke_width = STROKE_WIDTH, letter = ('P', 'S'))
        priscillia, sofiane = AB.alice, AB.bob
        p_thought = HeadCaption(priscillia, is_thought=True, content=Tex(r'x \times y', color=BLACK, fill_color=BLACK, font_size=75), stroke_width = STROKE_WIDTH, direction=DOWN+RIGHT, start=UP+LEFT)
        s_thought = HeadCaption(sofiane, is_thought=True, content=Tex(r'x + y', color=BLACK, fill_color=BLACK, font_size=75), stroke_width = STROKE_WIDTH, direction=DOWN-RIGHT, start=UP-LEFT)
        p_speech = HeadCaption(priscillia, margin = (.7,.7), content=Tex('!!', fill_color=BLACK, font_size=75), stroke_width = STROKE_WIDTH, direction=DOWN, start=UP)
        p_speech2 = Caption(margin = (.7,.7), content=Tex('?', fill_color=BLACK, font_size=75), stroke_width = STROKE_WIDTH, direction=DOWN, start=UP).next_to(p_speech, UP, buff=0.15)
        s_speech = HeadCaption(sofiane, margin = (.7,.7), content=Tex('!!', fill_color=BLACK, font_size=75), stroke_width = STROKE_WIDTH, direction=DOWN, start=UP)
        s_speech2 = Caption(margin = (.7,.7), content=Tex('!', fill_color=BLACK, font_size=75), stroke_width = STROKE_WIDTH, direction=DOWN, start=UP).next_to(s_speech, UP, buff=0.15)

        self.add(wall, ground, priscillia, sofiane, p_thought, s_thought, p_speech, p_speech2, s_speech, s_speech2)

class VideoEnigmaPresentation(BobScene):
    def talk(self, character, other_character=None, content=Tex(''), direction=DOWN, start=UP):
        speech = HeadCaption(character, is_thought=False, content=content, stroke_width = STROKE_WIDTH, direction=direction, start=start)
        speech_deployed = speech.copy()
        character.add(speech.scale(0.2).set_opacity(0))
        if other_character:
            self.play(LaggedStart(Together(Armrot(character, side='right'), Armrot(character, side='left')), Transform(target_mobject=speech_deployed, mobject=speech.move_to(speech.start), run_time=.3, rate_func=linear), Look(character, source=-direction-[0,1,0], target=-direction, run_time=.2, amplitude=0.07, rate_func=linear), lag_ratio=.2))
            self.play(Blink(other_character))
            self.wait(.7)
            self.play(Blink(character))
            self.wait(.7)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-direction[0], 1.45, 0.00), 7.0).build().set_run_time(1.))
            self.play(Focus(other_character, run_time=.5, amplitude=0.25))
            self.play(Blink(other_character))
            self.play(Blink(character))
            self.wait(.7)
            self.play(Blink(other_character))
            self.play(Blink(character))
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (0, 1.95, 0.00), 9.0).build().set_run_time(1.))
            self.play(Focus(other_character, run_time=.5, amplitude=0.25, rate_func=lambda t : running_start(1 - t)))
            self.wait(.38)
            self.play(Blink(other_character))
            self.wait(.7)
            self.play(Blink(character), Look(character, target=-direction-[0,1,0], source=-direction, run_time=.2, amplitude=0.07, rate_func=linear))
        else:
            self.play(LaggedStart(Together(Armrot(character, side='right'), Armrot(character, side='left')), Transform(target_mobject=speech_deployed, mobject=speech.move_to(speech.start), run_time=.3, rate_func=linear), lag_ratio=.2))
        return speech
    
    def teacher_tell(self, teacher, character, direction=-1, txt=r'x + y', walk=True):
        if walk:
            self.play(Look(teacher, source=ORIGIN, target=LEFT * direction, run_time=.3, amplitude=0.07, rate_func=linear))
            self.play(LaggedStart(Shift(teacher, direction*5*LEFT, run_time=1.5, rate_func=linear), Blink(teacher), lag_ratio=.7))
        self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-direction*7.15, 1.45, 0.00), 8.0).build().set_run_time(1.))
        self.play(Blink(teacher))
        t_speech = self.talk(teacher, content=Tex(txt, color=BLACK, fill_color=BLACK, font_size=75), direction=DOWN-direction*LEFT, start=direction*LEFT)
        character_thought = HeadCaption(character, is_thought=True, content=Tex(txt, color=BLACK, fill_color=BLACK, font_size=75), stroke_width = STROKE_WIDTH, direction=direction*RIGHT, start=direction*LEFT)
        character_thought_deployed = character_thought.copy()
        character.add(character_thought.scale(0.2).set_opacity(0))
        self.play(Blink(character))
        self.wait(.4)
        self.play(Transform(target_mobject=character_thought_deployed, mobject=character_thought.move_to(character_thought.start), run_time=.3, rate_func=linear), Transform(t_speech, t_speech.copy().scale(0.2).set_opacity(0).move_to(t_speech.start), run_time=.3, rate_func=linear))     
        self.play(Blink(teacher))
        self.wait(.4)
        self.play(Blink(character))
        self.wait(.6)
        return character_thought

    def construct(self):

        # teacher introduction
        if True:
            self.camera.frame.set_focal_distance(20)
            self.camera.frame.reorient(0.0, 0.0, 0.0, (0.0, 1, 0.00), 9.0/40)
            self.add(RoundedRectangle(width=16+1, height=9.75+1, corner_radius=0.24999, stroke_width = STROKE_WIDTH, stroke_color=BLACK, fill_color=BLACK, fill_opacity=1).shift(1.625*UP))
            wall = Wall(width=32, height=10).shift(2*UP)
            ground = Rectangle(fill_color = COLORS['darkcream'], fill_opacity=1, stroke_color=BLACK, stroke_width=STROKE_WIDTH, width=32, height=2.5).shift(2*DOWN)
            teacher = Teacher(stroke_width = STROKE_WIDTH).move_to(ORIGIN)
            t_thought = HeadCaption(teacher, is_thought=True, content=Tex(r'(x, y)\in \mathbb{N}^2~|~\left\{\begin{array}{ll} x > y\ge 2  \\ x+y \le 100\end{array}\right.', color=BLACK, fill_color=BLACK, font_size=75), stroke_width = STROKE_WIDTH, direction=DOWN, start=UP)
            t_thought_compact = HeadCaption(teacher, is_thought=True, content=Tex(r'(x, y)', color=BLACK, fill_color=BLACK, font_size=75), stroke_width = STROKE_WIDTH, direction=DOWN, start=UP)
            self.add(wall, ground, teacher)
            self.add_bob(teacher)
            self.play((self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (0.00, 1.45, 0.00), 9.0)).build().set_run_time(.5))
            self.wait(.8)
            self.play(Blink(teacher))
            self.wait(.9)
            self.play(Together(Armrot(teacher, side='right', angle=PI*5/6, run_time=.3, rate_func=linear), Headrot(teacher), Happy(teacher)))
            self.play(Armrot(teacher, side='right', rate_func=wiggle, angle=PI/8, run_time=.6))
            self.wait(.2)
            self.play(Together(Armrot(teacher, side='right', angle=-PI*5/6, run_time=.2, rate_func=linear), Happy(teacher, rate_func=lambda t: 1-linear(t))))
            self.wait(1.)
            self.play(Blink(teacher))
            self.wait(1.8)
            self.play(Blink(teacher))
            self.wait(.8)

        # (x,y)
        if True:
            t_thought_deployed = t_thought.copy()
            teacher.add(t_thought.scale(0.2).set_opacity(0))
            self.play(LaggedStart(Inflate(teacher, amplitude=0.04), LaggedStart(Focus(teacher, run_time=.5), Transform(target_mobject=t_thought_deployed, mobject=t_thought.move_to(t_thought.start), run_time=.3, rate_func=linear), lag_ratio=.85), lag_ratio=.35))
            self.play(LaggedStart(Focus(teacher, run_time=.5, rate_func=lambda t : running_start(1 - t)), Look(teacher, source=ORIGIN, target=UP, run_time=.2, amplitude=0.07, rate_func=linear), lag_ratio=.9))
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (0.00, 2.1, 0.00), 6.9).build().set_run_time(.5))
            self.wait(.9)
            self.play(Blink(teacher))
            self.wait(2.)
            self.play(Blink(teacher))
            self.wait(2.)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (0.00, 1.45, 0.00), 9.0).build().set_run_time(.5), Transform(t_thought, t_thought_compact, run_time=.3, rate_func=linear))
            self.play(Look(teacher, source=UP, target=ORIGIN, run_time=.4, amplitude=0.07, rate_func=linear))
            self.play(Blink(teacher))

        # x+y and x*y
        if True:
            AB = AliceBob(stroke_width = STROKE_WIDTH, letter = ('P', 'S'))
            priscillia, sofiane = AB.alice, AB.bob
            self.add(priscillia.shift(7.5*LEFT), sofiane.shift(7.5*RIGHT))
            self.add_bob(priscillia)
            self.add_bob(sofiane)
            sofiane_thought = self.teacher_tell(teacher, sofiane, direction=-1, txt=r'x + y')
            self.play(Look(teacher, source=RIGHT, target=LEFT, run_time=.3, amplitude=0.07, rate_func=linear))
            self.play(Blink(teacher))
            self.play(LaggedStart(Shift(teacher, 10*LEFT, run_time=3, rate_func=linear), Blink(sofiane), LaggedStart(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-7.15, 1.45, 0.00), 9.0).build().set_run_time(1.), Blink(teacher), lag_ratio=.75), lag_ratio=.25))
            priscillia_thought = self.teacher_tell(teacher, priscillia, direction=1, txt=r'x \times y', walk=False)
            self.play(Look(teacher, source=LEFT, target=RIGHT, run_time=.3, amplitude=0.07, rate_func=linear))
            self.play(LaggedStart(Shift(teacher, -10*LEFT, run_time=3, rate_func=linear), Blink(teacher), Blink(priscillia), lag_ratio=.3))
            self.play(Blink(priscillia))
            self.wait(1.4)
            self.remove(teacher)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-7.15, 1.45, 0.00), 9.0).build().set_run_time(1.))
            self.wait(.4)
            self.play(Blink(priscillia))
            self.play(LaggedStart(LaggedStart(Shift(priscillia, -6*LEFT, run_time=1.8, rate_func=linear), Shift(sofiane, 6*LEFT, run_time=1.8, rate_func=linear), lag_ratio=0.2), self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (0.0, 1.95, 0.00), 9.0).build().set_run_time(1.4), lag_ratio=.25))
            self.wait(0.8)
            self.play(Blink(priscillia))
            self.wait(0.2)
            self.play(Blink(sofiane))

        # priscillia and sofiane meet
        if True:
            p_speech1 = self.talk(priscillia, sofiane, Tex(r'\begin{array}{ll} x =~?  \\ y =~?\end{array}', color=BLACK, fill_color=BLACK, font_size=75), direction=DOWN+LEFT, start=2*UP-LEFT)
            s_speech1 = self.talk(sofiane, priscillia, VGroup(priscillia.head.copy(), p_speech1.copy()).scale(.72), direction=DOWN-LEFT, start=2*UP+LEFT)
            self.play(Transform(p_speech1, p_speech1.copy().scale(0.2).set_opacity(0).move_to(p_speech1.start), run_time=.3, rate_func=linear))
            p_speech2 = self.talk(priscillia, sofiane, Tex(r'(x,y)~!', color=BLACK, fill_color=BLACK, font_size=75), direction=DOWN+LEFT, start=2*UP-LEFT)
            self.play(Transform(s_speech1, s_speech1.copy().scale(0.2).set_opacity(0).move_to(s_speech1.start), run_time=.3, rate_func=linear))
            s_speech2 = self.talk(sofiane, None, Tex(r'(x,y)~!', color=BLACK, fill_color=BLACK, font_size=75), direction=DOWN-LEFT, start=2*UP+LEFT)
            self.wait(0.9)
            self.play(Blink(priscillia))
            self.wait(0.9)
            self.play(Blink(sofiane))
            self.wait(0.9)
            self.play(Transform(s_speech2, s_speech2.copy().scale(0.2).set_opacity(0).move_to(s_speech2.start), run_time=.3, rate_func=linear), Transform(p_speech2, p_speech2.copy().scale(0.2).set_opacity(0).move_to(p_speech2.start), run_time=.3, rate_func=linear))
            self.play(Transform(sofiane_thought, sofiane_thought.copy().scale(0.2).set_opacity(0), run_time=.3, rate_func=linear), Transform(priscillia_thought, priscillia_thought.copy().scale(0.2).set_opacity(0), run_time=.3, rate_func=linear))
            self.wait(0.5)
            self.play(Blink(priscillia))
            self.wait(0.5)
            self.play(Blink(sofiane))
            self.wait(0.5)

        # viewer
        if True:
            wall.become(Wall(width=16, height=9).shift(2 * UP))
            ground.become(Rectangle(fill_color = COLORS['darkcream'], fill_opacity=1, stroke_color=BLACK, stroke_width=STROKE_WIDTH, width=16, height=2.5).shift(2*DOWN))
            tv = Rectangle(16,9, stroke_color=BLACK, stroke_width=STROKE_WIDTH).shift(2 * UP)
            tv_ = tv.copy()
            self.add(tv.set_opacity(0))
            tv_stand = Pave(14,2,2, fill_color=COLORS['brown'][3], stroke_color=BLACK, stroke_width=STROKE_WIDTH, fill_opacity=1).shift([0,-5,-1])
            self.add(tv_stand.side, tv_stand.top, tv_stand.front)
            self.play(Transform(tv, tv_), self.camera.frame.animate.reorient(0, 0, 0, (0, 1.6, 0.00), 14).build().set_run_time(2.))
            self.wait(2)
            viewer = Character(stroke_width = STROKE_WIDTH, gaze_direction=RIGHT, color=COLORS['green']).move_to([0,0,0]).rotate(PI/2, UP, about_point=ORIGIN)
            viewer.shift([0,-2.5,10])
            viewer_ = viewer.copy()
            self.add(viewer.set_opacity(0))
            self.add_bob(viewer)
            self.play(Transform(viewer, viewer_), self.camera.frame.animate.reorient(90, 45, -90, (0, .6, 0.00), 14).build().set_run_time(2.))
            self.play(self.camera.frame.animate.reorient(90, 90, -90, (0, -1, 9), 8).build().set_run_time(2.))
            self.wait(10)
            
            # self.play(self.camera.frame.animate.reorient(90, 70, -90, (0, 1.6, 0.00), 10).build().set_run_time(1.))
            # self.add(Intersection(wall,Rectangle(16,9, fill_opacity=1, fill_color=WHITE).move_to((0, 1.95, 0))).move_to([0,0,10]))
            # self.play(self.camera.frame.animate.reorient(90, 120, -90, (3.5, 1, 4.00), 3).build().set_run_time(1.))
            # self.camera.frame.reorient(90.6, 122.0, -90.0, (3.48, 1.08, 3.97), 2.8)

