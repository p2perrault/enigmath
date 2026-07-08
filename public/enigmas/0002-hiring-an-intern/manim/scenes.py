from enigmanim import *
import moderngl
import PIL
from functools import lru_cache
import manimlib.shader_wrapper as shader_wrapper_module
from collections import defaultdict
STROKE_WIDTH = 10

@lru_cache()
def image_path_to_texture_nearest(path: str, ctx: moderngl.Context) -> moderngl.Texture:
    im = PIL.Image.open(path).convert("RGBA")
    texture = ctx.texture(
        size=im.size,
        components=len(im.getbands()),
        data=im.tobytes(),
    )
    texture.filter = (moderngl.NEAREST, moderngl.NEAREST)
    return texture

shader_wrapper_module.image_path_to_texture = image_path_to_texture_nearest

def red_cross(node, size=0.31, stroke_width=STROKE_WIDTH):
    center = node.get_center()
    line1 = Line(
        center + UL * size,
        center + DR * size,
        color=COLORS['red'],
        stroke_width=stroke_width
    )
    line2 = Line(
        center + UR * size,
        center + DL * size,
        color=COLORS['red'],
        stroke_width=stroke_width
    )
    return VGroup(line1, line2)

def make_node(txt, radius= 0.375):
    circle = Circle(
        radius=radius,
        stroke_width=STROKE_WIDTH,
        stroke_color=WHITE
    ).move_to(txt)
    return VGroup(circle, txt)

def make_line(n1, n2):
    v = n1[0].get_center() - n2[0].get_center()
    v /= np.linalg.norm(v)
    return Line(n1[0].get_center() - n1[0].get_radius() * v, n2[0].get_center() + n2[0].get_radius() * v, stroke_width=STROKE_WIDTH, stroke_color=WHITE)

def min_norm_on_segment(a, b):
    d = b - a
    denom = np.dot(d, d)
    t = -np.dot(a, d) / denom
    t = np.clip(t, 0.0, 1.0)
    return np.linalg.norm(a + t * d)

def pos(angle, r):
    return np.array([r * np.cos(angle), r * np.sin(angle), 0])

def draw_from_angles(sum_to_prods, prod_angles_, sum_angles_, R_outer=6.0, R_inner=2.0):
    prod_dots = VGroup(*[
        Dot(pos(pa, R_outer), radius=0.06, color=BLUE)
        for pa in prod_angles_.values()
    ])
    sum_dots = VGroup(*[
        Dot(pos(sa, R_inner), radius=0.06, color=YELLOW)
        for sa in sum_angles_.values()
    ])

    prod_labels = VGroup(*[
        Text(str(p), font_size=20, color=BLUE_B)
        .move_to(pos(pa, R_outer + 0.35))
        for p, pa in prod_angles_.items()
    ])
    sum_labels = VGroup(*[
        Text(str(s), font_size=20, color=YELLOW_B)
        .move_to(pos(sa, R_inner - 0.35))
        for s, sa in sum_angles_.items()
    ])

    edges = VGroup(*[
        Line(
            pos(prod_angles_[p], R_outer),
            pos(sum_angles_[s],  R_inner),
            stroke_width=7,
            stroke_opacity=0.7,
            color=WHITE,
        )
        for s in sum_angles_
        for p in sum_to_prods[s]
    ])

    return VGroup(edges, prod_dots, sum_dots, prod_labels, sum_labels)

def draw_bipartite_circles(
    prod_angles, 
    sum_angles,
    sum_to_prods,
    R_outer=6.0, R_inner=2.0,
    draw=False
):
    prod_angles_ = {p: 2 * PI * i / len(prod_angles) for i,p in enumerate(sorted(prod_angles, key=lambda p: prod_angles[p]))}
    sum_angles_ = {s: 2 * PI * i / len(sum_angles) for i,s in enumerate(sorted(sum_angles, key=lambda s: sum_angles[s]))}

    if not draw:
        cost = 0        
        for s in sum_angles_:
            for p in sum_to_prods[s]:
                d = min_norm_on_segment(pos(prod_angles_[p], R_outer), pos(sum_angles_[s],  R_inner))
                if d < R_inner: 
                    cost += R_inner - d
        return cost
    else:
        return prod_angles_, sum_angles_

def score_swaps(score_dict):
    keys = list(score_dict.keys())
    values = list(score_dict.values())
    n = len(values)
    for i in range(n):
        for j in range(i + 1, n):   # any later position
            swapped = values.copy()
            swapped[i], swapped[j] = swapped[j], swapped[i]
            yield dict(zip(keys, swapped))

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

class Video1(BobScene):
    def talk(self, character, other_character=None, content=Tex(''), direction=DOWN, start=UP):
        speech = HeadCaption(character, is_thought=False, content=content, stroke_width = STROKE_WIDTH, direction=direction, start=start)
        speech_deployed = speech.copy()
        character.add(speech.scale(0.222, about_point=speech.start).set_opacity(0))
        if other_character:
            self.play(LaggedStart(Together(Armrot(character, side='right'), Armrot(character, side='left')), Transform(target_mobject=speech_deployed, mobject=speech, run_time=.222, rate_func=linear), Look(character, source=-direction-[0,1,0], target=-direction, run_time=.2, amplitude=0.07, rate_func=linear), lag_ratio=.2))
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
            self.wait(.48)
            self.play(Blink(other_character))
            self.wait(.7)
            self.play(Blink(character), Look(character, target=-direction-[0,1,0], source=-direction, run_time=.2, amplitude=0.07, rate_func=linear))
        else:
            self.play(LaggedStart(Together(Armrot(character, side='right'), Armrot(character, side='left')), Transform(target_mobject=speech_deployed, mobject=speech, run_time=.222, rate_func=linear), lag_ratio=.2))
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
        character.add(character_thought.scale(0.222, about_point=character_thought.start).set_opacity(0))
        self.play(Blink(character))
        self.wait(.4)
        self.play(Transform(target_mobject=character_thought_deployed, mobject=character_thought, run_time=.222, rate_func=linear), Transform(t_speech, t_speech.copy().scale(0.222, about_point=t_speech.start).set_opacity(0), run_time=.222, rate_func=linear))     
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
            teacher.add(t_thought.scale(0.222, about_point=t_thought.start).set_opacity(0))
            self.play(LaggedStart(Inflate(teacher, amplitude=0.04), LaggedStart(Focus(teacher, run_time=.5), Transform(target_mobject=t_thought_deployed, mobject=t_thought, run_time=.222, rate_func=linear), lag_ratio=.85), lag_ratio=.35))
            self.play(LaggedStart(Focus(teacher, run_time=.5, rate_func=lambda t : running_start(1 - t)), Look(teacher, source=ORIGIN, target=UP, run_time=.2, amplitude=0.07, rate_func=linear), lag_ratio=.9))
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (0.00, 2.1, 0.00), 6.9).build().set_run_time(.5))
            self.wait(.9)
            self.play(Blink(teacher))
            self.wait(2.)
            self.play(Blink(teacher))
            self.wait(2.)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (0.00, 1.45, 0.00), 9.0).build().set_run_time(.5), Transform(t_thought, t_thought_compact, run_time=.222, rate_func=linear))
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
            self.play(Transform(p_speech1, p_speech1.copy().scale(0.222, about_point=p_speech1.start).set_opacity(0), run_time=.222, rate_func=linear))
            p_speech2 = self.talk(priscillia, sofiane, Tex(r'(x,y)~!', color=BLACK, fill_color=BLACK, font_size=75), direction=DOWN+LEFT, start=2*UP-LEFT)
            self.play(Transform(s_speech1, s_speech1.copy().scale(0.222, about_point=s_speech1.start).set_opacity(0), run_time=.222, rate_func=linear))
            s_speech2 = self.talk(sofiane, None, Tex(r'(x,y)~!', color=BLACK, fill_color=BLACK, font_size=75), direction=DOWN-LEFT, start=2*UP+LEFT)
            self.wait(0.9)
            self.play(Blink(priscillia))
            self.wait(0.9)
            self.play(Blink(sofiane))
            self.wait(0.9)
            self.play(Transform(s_speech2, s_speech2.copy().scale(0.222, about_point=s_speech2.start).set_opacity(0), run_time=.222, rate_func=linear), Transform(p_speech2, p_speech2.copy().scale(0.222, about_point=p_speech2.start).set_opacity(0), run_time=.222, rate_func=linear))
            self.play(Transform(sofiane_thought, sofiane_thought.copy().scale(0.222, about_point=sofiane_thought.get_start(sofiane, start=RIGHT, stroke_width=STROKE_WIDTH)).set_opacity(0), run_time=.222, rate_func=linear), Transform(priscillia_thought, priscillia_thought.copy().scale(0.222, about_point=priscillia_thought.get_start(priscillia, start=-RIGHT, stroke_width=STROKE_WIDTH)).set_opacity(0), run_time=.222, rate_func=linear))
            self.wait(0.5)
            self.play(Blink(priscillia))
            self.wait(0.5)
            self.play(Blink(sofiane))
            self.wait(0.5)

        # viewer
        if True:
            wall.become(Wall(width=16, height=9).shift(2 * UP))
            ground.become(Rectangle(fill_color = COLORS['darkcream'], fill_opacity=1, stroke_color=BLACK, stroke_width=STROKE_WIDTH, width=16, height=2.5).shift(2*DOWN))
            room = VGroup(
                Rectangle(fill_color = COLORS['blues'][2], fill_opacity=1, stroke_color=BLACK, stroke_width=STROKE_WIDTH, width=26, height=30).rotate(PI / 2, RIGHT).shift([0,-6,10]),
                Rectangle(fill_color = COLORS['blues'][1], fill_opacity=1, stroke_color=BLACK, stroke_width=STROKE_WIDTH, width=30, height=20).rotate(PI / 2, UP).shift([-13,4,10]),
                Rectangle(fill_color = COLORS['blues'][1], fill_opacity=1, stroke_color=BLACK, stroke_width=STROKE_WIDTH, width=4, height=20).rotate(PI / 2, UP).shift([13,4,-3]),
                Rectangle(fill_color = COLORS['blues'][0], fill_opacity=1, stroke_color=BLACK, stroke_width=STROKE_WIDTH, width=26, height=20).shift([0,4,-5]),
            )
            self.add(room.set_z_index(-4))
            tv = Rectangle(16,9, stroke_color=BLACK, stroke_width=STROKE_WIDTH).shift(2 * UP)
            tv_ = tv.copy()
            self.add(tv.set_opacity(0))
            tv_stand = Pave(14,2,2, fill_color=COLORS['browns'][3], stroke_color=BLACK, stroke_width=STROKE_WIDTH, fill_opacity=1).shift([0,-5,-1])
            self.add(tv_stand.side, tv_stand.top, tv_stand.front)
            self.play(Transform(tv, tv_), self.camera.frame.animate.reorient(0, 0, 0, (0, 1.6, 0.00), 14).build().set_run_time(2.))
            self.wait(2)
            viewer = Character(stroke_width = STROKE_WIDTH, gaze_direction=RIGHT, color=COLORS['green']).move_to([0,0,0]).rotate(PI/2, UP, about_point=ORIGIN)
            viewer.shift([0,-2.5,10])
            viewer_ = viewer.copy()
            self.add(viewer.set_opacity(0))
            self.add_bob(viewer)
            self.play(Transform(viewer, viewer_), self.camera.frame.animate.reorient(90, 45, -90, (0, .6, 0.00), 14).build().set_run_time(2.))
            self.wait(.5)
            self.play(self.camera.frame.animate.reorient(90, 90, -90, (0, -1, 9), 8).build().set_run_time(2.))
            self.wait(1)
            self.play(Blink(viewer))
            self.wait(1)
            self.play(FadeIn(VGroup(
                    Rectangle(40, 40, fill_color=WHITE, fill_opacity=1).rotate(PI / 2, UP), 
                    Tex(r'\begin{array}{ll} x =~?  \\ y =~?\end{array}', color=BLACK, fill_color=BLACK, font_size=175).rotate(PI / 2, UP).shift([0,-1.2,9])
            ).set_z_index(1)), run_time=.5)
            self.wait(5)
            self.play(FadeIn(Rectangle(40, 40, fill_color=WHITE, fill_opacity=1).rotate(PI / 2, UP).set_z_index(2)), run_time=.5)
            self.wait(1)
            
class Video2(BobScene):
    def construct(self):
        # viewer
        if True:
            self.camera.frame.set_focal_distance(20)
            self.camera.frame.reorient(0.0, 0.0, 0.0, (0.0, 0.5, 0.00), 8.79)
            pause_frame = Rectangle(40, 40, fill_color=WHITE, fill_opacity=1)
            ground = Rectangle(fill_color = COLORS['blues'][2], fill_opacity=1, stroke_color=BLACK, stroke_width=STROKE_WIDTH, width=32, height=2.5).shift(4.1*DOWN)
            wall = Rectangle(fill_color = COLORS['blues'][1], fill_opacity=1, stroke_color=BLACK, stroke_width=STROKE_WIDTH, width=32, height=15).shift(-DOWN)
            viewer = Character(stroke_width = STROKE_WIDTH, gaze_direction=RIGHT, color=COLORS['green']).shift(.3*UP)
            pause = VGroup(
                Rectangle(2, 5, fill_color=BLACK, fill_opacity=.5, stroke_width=0).shift(1.5*LEFT),
                Rectangle(2, 5, fill_color=BLACK, fill_opacity=.5, stroke_width=0).shift(1.5*RIGHT),
            )
            play_button = Triangle(fill_color=BLACK, fill_opacity=.5, stroke_width=0).scale(3).rotate(PI/6).set_z_index(1)
            self.add(wall, ground, viewer, ImageMobject(Path(__file__).resolve().parent / "tv.png").set_width(self.camera.frame.get_width()).shift((0,0.5,0)), pause_frame)
            self.wait(2)
            self.play(FadeIn(pause), run_time=.5)
            self.wait(4)
            self.play(FadeOut(pause_frame), run_time=.5)
            self.wait(2)
            self.add_bob(viewer)
            self.remove(pause)
            self.add(play_button)
            self.wait(.2)
            self.play(FadeOut(play_button))
            self.wait(.2)
            self.play(Blink(viewer), Look(viewer, source=RIGHT, target=.2*DOWN, run_time=.2, amplitude=0.05, rate_func=linear))
            self.wait(.7)
            self.play(Together(Armrot(viewer, side='right', angle=PI*5/6, run_time=.3, rate_func=linear), Headrot(viewer), Happy(viewer)))
            self.play(Armrot(viewer, side='right', rate_func=wiggle, angle=PI/8, run_time=.6))
            self.wait(.2)
            self.play(Together(Armrot(viewer, side='right', angle=-PI*5/6, run_time=.2, rate_func=linear), Happy(viewer, rate_func=lambda t: 1-linear(t))))
            self.wait(.2)
            self.play(Look(viewer, target=RIGHT, source=.2*DOWN, run_time=.1, amplitude=0.05, rate_func=linear))
            self.wait(2.)
            self.play(Blink(viewer), Look(viewer, source=RIGHT, target=UP+LEFT, run_time=.2, amplitude=0.05, rate_func=linear))
            self.wait(1)
            viewer_thought = HeadCaption(viewer, is_thought=True, content=Tex(r'\begin{array}{ll} x =~?  \\ y =~?\end{array}', color=BLACK, fill_color=BLACK, font_size=75), stroke_width = STROKE_WIDTH, direction=RIGHT+DOWN, start=LEFT+UP)
            simpler_constraint = Tex(r'\left( \begin{array}{ll} x =~?  \\ y =~?\end{array}\right) \in \mathbb{N}^2~|~\left\{\begin{array}{ll} x > y\ge 2  \\ x+y \le \mathbf{10}\end{array}\right.', color=BLACK, fill_color=BLACK, font_size=75)
            simpler_constraint[22:24].set_color(COLORS['red'])
            viewer_thought_simple = HeadCaption(viewer, is_thought=True, content=simpler_constraint, stroke_width = STROKE_WIDTH, direction=RIGHT+DOWN, start=LEFT+UP)
            viewer_thought_deployed = viewer_thought.copy()
            viewer.add(viewer_thought.scale(0.222, about_point=viewer_thought.start).set_opacity(0))
            self.play(LaggedStart(Inflate(viewer, amplitude=0.04), LaggedStart(Focus(viewer, amplitude=0.25, run_time=.5), LaggedStart(Armrot(viewer, side='right'), Armrot(viewer, side='left'), Transform(target_mobject=viewer_thought_deployed, mobject=viewer_thought, run_time=.222, rate_func=linear), lag_ratio=0), lag_ratio=.5), lag_ratio=.35))
            self.play(Blink(viewer))
            self.wait(1)
            self.play(self.camera.frame.animate.reorient(0, 0, 0, (-5.88, 3.11, 0), 8.79).build().set_run_time(2.), rate_func=smooth)
            self.wait(1)
            self.play(Transform(viewer_thought, viewer_thought_simple, run_time=.222, rate_func=linear))
            self.play(Focus(viewer, amplitude=0.25, run_time=.5, rate_func=lambda t : running_start(1 - t)))
            self.wait(1)
            self.play(Blink(viewer))
            self.play(LaggedStart(
                Inflate(viewer_thought.content[22:24], amplitude=.5),
                Inflate(viewer_thought.content[22:24], amplitude=.5),
                Inflate(viewer_thought.content[22:24], amplitude=.5),
                lag_ratio=.9
                ))
            self.wait(2)
            self.play(Blink(viewer))
            self.wait(1)
            self.play(Transform(viewer_thought, viewer_thought.copy().scale(0.222, about_point=viewer_thought.start).set_opacity(0)), run_time=.222, rate_func=linear)
            center = np.array((-6.5, 3.5, 0))
            x_vals = [2, 3, 4, 5, 6, 7, 8]
            y_vals = [2, 3, 4, 5, 6, 7, 8]
            cell_w = 1.4
            cell_h = 0.65
            hdr_w  = 1.4
            ox = -(hdr_w + len(x_vals) * cell_w) / 2
            oy =  (cell_h * (1 + len(y_vals))) / 2
            def cell_center(row, col):
                cx = ox + (hdr_w / 2 if col == 0 else hdr_w + cell_w * (col - 0.5))
                cy = oy - cell_h * (row + 0.5)
                return np.array([cx, cy, 0]) + center
            def make_cell(row, col, color=WHITE, fill_op=0.0):
                w = hdr_w if col == 0 else cell_w
                r = Rectangle(
                    width=w, height=cell_h,
                    fill_opacity=fill_op,
                    stroke_color=color, stroke_width=STROKE_WIDTH,
                )
                r.move_to(cell_center(row, col))
                return r
            grid = VGroup()
            cells = {}
            x_header_txts = VGroup()
            y_header_txts = VGroup()
            corner = make_cell(0, 0)
            grid.add(corner)
            cells[(0, 0)] = corner
            for ci, xv in enumerate(x_vals, 1):
                c = make_cell(0, ci)
                grid.add(c)
                cells[(0, ci)] = c
                x_header_txts.add(
                    Tex(str(xv), font_size=50).move_to(cell_center(0, ci))
                )
            for ri, yv in enumerate(y_vals, 1):
                rc = make_cell(ri, 0)
                grid.add(rc)
                cells[(ri, 0)] = rc
                y_header_txts.add(
                    Tex(str(yv), font_size=50).move_to(cell_center(ri, 0))
                )
                for ci, xv in enumerate(x_vals, 1):
                    c = make_cell(ri, ci)
                    grid.add(c)
                    cells[(ri, ci)] = c
            x_legend = Tex("x", font_size=80)
            x_legend.move_to(np.array([
                ox + hdr_w + len(x_vals) * cell_w / 2,
                oy + cell_h * 0.75,
                0,
            ]) + center)
            y_legend = Tex("y", font_size=80)
            y_legend.move_to(np.array([
                ox - cell_h * 0.75,
                oy - cell_h * (1 + len(y_vals) / 2),
                0,
            ]) + center)
            self.play(FadeIn(grid), run_time=0.5)
            self.play(Blink(viewer))
            self.play(
                LaggedStart(GrowFromCenter(x_legend), GrowFromCenter(y_legend), *[anim for lbl_x, lbl_y in zip(x_header_txts, y_header_txts) for anim in (GrowFromCenter(lbl_x), GrowFromCenter(lbl_y))], lag_ratio=0.5),
                run_time=1.75,
            )
            self.play(Blink(viewer))
            highlight_cells = [
                cells[(ri, ci)]
                for ri, yv in enumerate(y_vals, 1)
                for ci, xv in enumerate(x_vals, 1)
                if xv > yv
            ]
            swatch = Rectangle(
                width=cell_w, height=cell_h,
                fill_color=COLORS['green'], fill_opacity=0.6,
                stroke_color=WHITE, stroke_width=STROKE_WIDTH,
            )
            rule_label = Tex(r"= x > y", font_size=90, color=WHITE)
            rule_label.next_to(swatch, RIGHT, buff=0.3)
            rule = VGroup(swatch, rule_label)
            rule.move_to(np.array([0, - cell_h * (2 + len(y_vals) / 2), 0]) + center)
            self.wait(1.4)
            self.play(GrowFromCenter(rule), run_time=.25)
            self.play(
                LaggedStart(
                    *[c.animate.set_fill(COLORS['green'], opacity=0.6) for c in highlight_cells],
                    lag_ratio=0.05,
                ),
                run_time=1,
            )
            self.play(Blink(viewer))
            fail_sum10_cells = [
                cells[(ri, ci)]
                for ri, yv in enumerate(y_vals, 1)
                for ci, xv in enumerate(x_vals, 1)
                if xv + yv > 10
            ]
            swatch_red = Rectangle(
                width=cell_w, height=cell_h,
                fill_color=COLORS['red'], fill_opacity=0.6,
                stroke_color=WHITE, stroke_width=STROKE_WIDTH,
            )
            rule_label_red = Tex(r"= x + y > 10", font_size=90, color=WHITE)
            rule_label_red.next_to(swatch_red, RIGHT, buff=0.3)
            rule_red = VGroup(swatch_red, rule_label_red)
            rule_red.move_to(np.array([0, - cell_h * (2 + len(y_vals) / 2), 0]) + center)
            self.wait(1.4)
            self.play(GrowFromCenter(rule, rate_func=lambda t:1-t), GrowFromCenter(rule_red), run_time=0.25)
            self.play(
                LaggedStart(
                    *[c.animate.set_fill(COLORS['red'], opacity=0.6) for c in fail_sum10_cells],
                    lag_ratio=0.05,
                ),
                run_time=1,
            )
            self.play(
                LaggedStart(
                    *[c.animate.set_fill(opacity=0) for c in fail_sum10_cells],
                    lag_ratio=0.05,
                ),
                run_time=1,
            )
            self.play(GrowFromCenter(rule_red, rate_func=lambda t:1-t), run_time=0.25)
            self.play(
                y_legend.animate.shift(1.25*UP),
                LaggedStart(
                    *[anim for key, c in cells.items() if key[0]>=4 for anim in (FadeOut(y_header_txts[key[0]-1]), FadeOut(c))],
                    lag_ratio=0.03
                ),
                run_time=1
            )
            self.play(Blink(viewer))
            remaining_green = [
                (ri, ci, xv, yv)
                for ri, yv in enumerate(y_vals, 1)
                for ci, xv in enumerate(x_vals, 1)
                if xv > yv and xv + yv <= 10
            ]
            sum_txts = VGroup()
            for ri, ci, xv, yv in remaining_green:
                label = Tex(f"{xv} + {yv}", font_size=50)
                label.move_to(cell_center(ri, ci))
                sum_txts.add(label)
            prod_txts = VGroup()
            for ri, ci, xv, yv in remaining_green:
                label = Tex(fr"{xv} \times {yv}", font_size=50)
                label.move_to(cell_center(ri, ci))
                prod_txts.add(label)
            self.wait(1.4)
            self.play(Blink(viewer))
            self.play(
                LaggedStart(*[GrowFromCenter(t) for t in sum_txts], lag_ratio=0.4),
                run_time=1,
            )
            self.wait(1.4)
            sum_symbol = Tex(r"\sum", font_size=50)
            base_y = center[1] - cell_h*3
            base_x = center[0] - cell_w * len(x_vals) / 2
            sum_symbol.move_to([base_x, base_y, 0])
            value_labels = VGroup()
            spacing = .75
            for i, (_, _, xv, yv) in enumerate(remaining_green):
                val = Tex(str(xv + yv), font_size=50)
                val.move_to([base_x + 1 + i * spacing, base_y, 0])
                value_labels.add(val)
            self.play(
                LaggedStart(GrowFromCenter(sum_symbol), 
                    *[
                        Transform(old, new)
                        for old, new in zip(sum_txts, value_labels)
                    ],
                    lag_ratio=0.08
                ),
                run_time=1
            )
            self.play(Blink(viewer))
            self.wait(1)
            self.play(Blink(viewer))
            self.play(
                LaggedStart(*[GrowFromCenter(t) for t in prod_txts], lag_ratio=0.4),
                run_time=1,
            )
            prod_symbol = Tex(r"\prod", font_size=50)
            base_y = center[1] - cell_h*5
            base_x = center[0] - cell_w * len(x_vals) / 2
            prod_symbol.move_to([base_x, base_y, 0])
            value_labels = VGroup()
            spacing = .75
            for i, (_, _, xv, yv) in enumerate(remaining_green):
                val = Tex(str(xv * yv), font_size=50)
                val.move_to([base_x + 1 + i * spacing, base_y, 0])
                value_labels.add(val)
            self.wait(1.4)
            self.play(
                LaggedStart(GrowFromCenter(prod_symbol), 
                    *[
                        Transform(old, new)
                        for old, new in zip(prod_txts, value_labels)
                    ],
                    lag_ratio=0.08
                ),
                run_time=1
            )
            self.play(Blink(viewer))
            sum_nodes = VGroup(*[make_node(t) for t in sum_txts])
            prod_nodes = VGroup(*[make_node(t) for t in prod_txts])
            self.play(
                LaggedStart(*[FadeIn(n[0]) for n in sum_nodes], lag_ratio=0.2),
                LaggedStart(*[FadeIn(n[0]) for n in prod_nodes], lag_ratio=0.2),
                run_time=1,
            )
            self.play(
                FadeOut(y_legend),
                FadeOut(x_legend),
                *[anim for key, c in cells.items() if key[0]<4 for anim in (FadeOut(y_header_txts[max(0,key[0]-1)]), FadeOut(c))],
                *[FadeOut(x) for x in x_header_txts],
                *[s.animate.move_to(s.get_center()+4*UP+0.31*(i+1)*RIGHT - 2.5*RIGHT) for i,s in enumerate(sum_nodes)], 
                sum_symbol.animate.move_to(sum_nodes.get_center() + 5*UP + 0.31*len(sum_nodes)*RIGHT / 2 - 2.5*RIGHT),
                *[p.animate.move_to(p.get_center()+2.5*UP-2.5*RIGHT+0.31*(i+1)*RIGHT) for i,p in enumerate(prod_nodes)], 
                prod_symbol.animate.move_to(prod_nodes.get_center() + 1.5*UP-2.5*RIGHT + 0.31*len(sum_nodes)*RIGHT / 2),
                )
            lines = VGroup()
            lines_init = VGroup([make_line(s,p) for s, p in zip(sum_nodes, prod_nodes)])
            for s, p in zip(sum_nodes, prod_nodes):
                line = always_redraw(
                    lambda s=s, p=p: make_line(s, p)
                )
                lines.add(line)
            self.wait(.5)
            self.play(*[GrowFromCenter(l) for l in lines_init], run_time=.5, rate_func=linear)
            self.add(lines)
            self.play(lines_init.animate.set_opacity(0))
            self.play(Blink(viewer))
            self.wait(1)
            s_nodes = defaultdict(list)
            p_nodes = defaultdict(list)
            for s, p in zip(sum_nodes, prod_nodes):
                s_nodes[eval(s[1].get_tex())].append(s)
                p_nodes[eval(p[1].get_tex().replace(r'\times', '*'))].append(p)
            for nodes in s_nodes.values():
                if len(nodes) > 1:
                    self.play(*[Transform(n, nodes[0].copy().set_opacity(0)) for n in nodes[1:]])
            # self.play(sum_symbol.animate.move_to([s_nodes[7][0].get_center()[0]*.5 + s_nodes[8][0].get_center()[0]*.5, sum_symbol.get_center()[1], 0]))
            for nodes in p_nodes.values():
                if len(nodes) > 1:
                    self.play(*[Transform(n, nodes[0].copy().set_opacity(0)) for n in nodes[1:]])
            self.play(*[n.animate.shift(LEFT*(spacing + 0.31))for n in prod_nodes[7:]])
            # self.play(prod_symbol.animate.move_to([p_nodes[16][0].get_center()[0], prod_symbol.get_center()[1], 0]))
            self.play(Blink(viewer))
            self.wait(1)
            equivalence_psxy = Tex(r'\begin{array}{ll} s = x+y  \\ p = x\times y\end{array}~\Rightarrow~\begin{array}{ll} x=s/2+\sqrt{s^2/2-p} \\y=s/2-\sqrt{s^2/2-p}\end{array}', font_size=60).move_to((-7., 0.5, 0.))
            self.play(GrowFromCenter(equivalence_psxy), run_time=0.15)
            self.play(Blink(viewer), Look(viewer, target=LEFT, source=UP+LEFT, run_time=.2, amplitude=0.05, rate_func=linear))
            self.wait(3)
            self.play(Blink(viewer))
            self.wait(2)
            self.play(FadeOut(equivalence_psxy))
            self.play(Blink(viewer), Look(viewer, source=LEFT, target=UP, run_time=.2, amplitude=0.05, rate_func=linear))

        # thinking
        if True:
            AB = AliceBob(stroke_width = STROKE_WIDTH, letter = ('P', 'S'))
            priscillia, sofiane = AB.alice, AB.bob
            p_speech1 = HeadCaption(priscillia, is_thought=False, content=Tex(r'\begin{array}{ll} x =~?  \\ y =~?\end{array}', color=BLACK, fill_color=BLACK, font_size=75), stroke_width = STROKE_WIDTH, direction=DOWN, start=UP)
            self.play(GrowFromCenter(VGroup(priscillia, p_speech1).scale(.72).shift(1.75*RIGHT+2.7*UP)), run_time=0.2)
            self.play(Blink(viewer))
            self.wait(2.5)
            sofiane.scale(.72).move_to(priscillia)
            self.play(Transform(p_speech1, HeadCaption(priscillia, is_thought=False, content=Tex(r'x+y=~?', color=BLACK, fill_color=BLACK, font_size=75), stroke_width = STROKE_WIDTH, direction=DOWN, start=UP)), run_time=0.222)
            self.wait(2.5)
            self.play(Blink(viewer), Look(viewer, target=UP+LEFT, source=UP, run_time=.2, amplitude=0.05, rate_func=linear))
            self.play(LaggedStart(
                ShowCreation(red_cross(prod_nodes[0]), run_time=.4),
                ShowCreation(red_cross(prod_nodes[1]), run_time=.4),
                ShowCreation(red_cross(prod_nodes[2]), run_time=.4),
                ShowCreation(red_cross(prod_nodes[4]), run_time=.4),
                ShowCreation(red_cross(prod_nodes[5]), run_time=.4),
                ShowCreation(red_cross(prod_nodes[7]), run_time=.4),
                ShowCreation(red_cross(prod_nodes[8]), run_time=.4),
                ShowCreation(red_cross(prod_nodes[9]), run_time=.4),
                ShowCreation(red_cross(prod_nodes[10]), run_time=.4),
                ShowCreation(red_cross(prod_nodes[11]), run_time=.4),
            lag_ratio=.7))
            self.play(Blink(viewer))
            self.wait(2.5)
            s_speech1 = HeadCaption(sofiane, is_thought=False, content=VGroup(priscillia.head.copy(), p_speech1.copy()).scale(.72), stroke_width = STROKE_WIDTH, direction=RIGHT-UP, start=-RIGHT)
            self.play(Blink(viewer), Look(viewer, source=UP+LEFT, target=UP, run_time=.2, amplitude=0.05, rate_func=linear))
            self.play(GrowFromCenter(VGroup(priscillia, p_speech1), rate_func=lambda t: 1-t), GrowFromCenter(VGroup(sofiane, s_speech1)), run_time=0.2)
            self.wait(6)
            self.play(Blink(viewer))
            self.play(Transform(s_speech1, HeadCaption(sofiane, is_thought=False, content=VGroup(Tex(r'x\times y\neq', color=BLACK, fill_color=BLACK, font_size=75), red_cross(make_node(Tex(''))).move_to(ORIGIN).shift(1.8*RIGHT)), stroke_width = STROKE_WIDTH, direction=RIGHT-UP, start=-RIGHT)), run_time=0.2)
            self.wait(3)
            self.play(Blink(viewer))
            ccl1 = VGroup(red_cross(make_node(Tex(''))).move_to(ORIGIN).shift(-2.5*RIGHT), Tex(r'\notin \mathcal{N}(x + y)', font_size=75))
            self.play(LaggedStart(GrowFromCenter(VGroup(sofiane, s_speech1),  rate_func=lambda t: 1-t, run_time=0.15), ShowCreation(ccl1.move_to(sofiane).shift(LEFT+2*UP), run_time=0.3), lag_ratio=.5))
            self.wait(3)
            self.play(Blink(viewer), Look(viewer, target=UP+LEFT, source=UP, run_time=.2, amplitude=0.05, rate_func=linear))
            self.play(LaggedStart(
                ShowCreation(red_cross(sum_nodes[0]), run_time=.4),
                ShowCreation(red_cross(sum_nodes[1]), run_time=.4),
                ShowCreation(red_cross(sum_nodes[2]), run_time=.4),
                ShowCreation(red_cross(sum_nodes[3]), run_time=.4),
                ShowCreation(red_cross(sum_nodes[4]), run_time=.4),
                ShowCreation(red_cross(sum_nodes[5]), run_time=.4),
            lag_ratio=.7))
            self.wait(2)
            self.play(FadeIn(Rectangle(30,30,fill_color=WHITE, fill_opacity=1).set_z_index(2)), run_time=.5)
            self.wait(1)

class Video3(BobScene):
    def construct(self):
        if True:
            self.camera.frame.set_focal_distance(20)
            # wall = Rectangle(fill_color = COLORS['blues'][1], fill_opacity=1, stroke_color=BLACK, stroke_width=STROKE_WIDTH, width=32, height=15).shift(-DOWN).set_z_index(-2)
            pause_frame = Rectangle(40, 40, fill_color=WHITE, fill_opacity=1).set_z_index(2)
            self.add(pause_frame)
            self.wait(3)
            graph = {"p_1":["s_1"], "p_2":["s_1", "s_3"], "p_3":["s_2", "s_3"], "p_4":["s_3"], "p_5":["s_2", "s_3"], "p_6":["s_5","s_6"], "p_7":["s_3", "s_4"]}
            spacing = 1.6
            h_spacing = 1.2
            sums = VGroup()
            sums_dict = {}
            for i, s in enumerate(sorted(set(sum(graph.values(), [])))):
                sums_dict[s] = i
                sums.add(make_node(Tex(s, font_size=65).move_to([spacing*i,h_spacing,0]), radius=0.4))
            sums.add(Tex(f"\sum", font_size=60).move_to([spacing*i/2,h_spacing+1,0]))
            sums.shift([-spacing*i/2,0,0])
            prods = VGroup()
            edges = VGroup()
            for i, p in enumerate(graph):
                prods.add(make_node(Tex(p, font_size=65).move_to([spacing*i,-h_spacing,0]), radius=0.4))
            prods.add(Tex(f"\prod", font_size=60).move_to([spacing*i/2,-h_spacing-1,0]))
            prods.shift([-spacing*i/2,0,0])
            self.play(FadeOut(pause_frame), FadeIn(prods), FadeIn(sums), run_time=.5)
            for i, v in enumerate(graph.values()):
                for v_ in v:
                    edges.add(make_line(prods[i], sums[sums_dict[v_]]))
            self.wait(2)
            self.play(ShowCreation(edges), run_time=2.)
            self.wait(2)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-5.01, -0.98, 0.00), 3.4), run_time=1.0)
            AB = AliceBob(stroke_width = STROKE_WIDTH, letter = ('P', 'S'))
            priscillia, sofiane = AB.alice, AB.bob
            p_speech1 = HeadCaption(priscillia, is_thought=False, content=Tex(r'x+y =~?', color=BLACK, fill_color=BLACK, font_size=75), stroke_width = STROKE_WIDTH, direction=DOWN, start=UP)
            s_speech1 = HeadCaption(sofiane, is_thought=False, content=VGroup(priscillia.head.copy(), p_speech1.copy()).scale(.72), stroke_width = STROKE_WIDTH, direction=RIGHT-UP, start=-RIGHT)
            p_speech2 = HeadCaption(priscillia, is_thought=False, content=Tex(r'(x,y)~!', color=BLACK, fill_color=BLACK, font_size=75), stroke_width = STROKE_WIDTH, direction=DOWN, start=UP)
            s_speech2 = HeadCaption(sofiane, is_thought=False, content=Tex(r'(x,y)~!', color=BLACK, fill_color=BLACK, font_size=75), stroke_width = STROKE_WIDTH, direction=DOWN, start=UP)
            step1 = Tex("1.", font_size=30*3.4).set_color(COLORS['yellow'])
            priscillia_p_speech1 = VGroup(RoundedRectangle(height=3, width=2.5, fill_opacity=1, stroke_width=STROKE_WIDTH, fill_color=COLORS['grey']).move_to(prods[0][0].get_center()+[-1.8,.2,0]), VGroup(priscillia.copy(), p_speech1).scale(.4).move_to(prods[0][0].get_center()+[-1.5,.2,0]), step1.move_to(prods[0][0].get_center()+[-2.6,.2,0]))
            sofiane_s_speech1 = VGroup(sofiane.copy(), s_speech1).scale(.72).move_to(22*LEFT+3*UP)
            self.wait(2)
            self.play(GrowFromCenter(priscillia_p_speech1), run_time=0.222)
            self.wait(2)
            self.play(ShowCreation(red_cross(prods[0])), ShowCreation(red_cross(prods[3])), run_time=.4)
            self.wait(2)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (0.00, 0.00, 0.00), 6.8), FadeOut(priscillia_p_speech1), run_time=1.0)
            self.wait(2)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-5.14, -0.02, 0.00), 3.4), run_time=1.0)
            self.wait(2)
            step2 = Tex("2.", font_size=30*3.4).set_color(COLORS['red']).move_to(sums[0][0].get_center()+[-3.4,-.2,0])
            ccl1 = VGroup(RoundedRectangle(height=1.7, width=3.4, fill_opacity=1, stroke_width=STROKE_WIDTH, fill_color=COLORS['grey']).move_to(sums[0][0].get_center()+[-2.2,-.6,0]), step2, VGroup(red_cross(make_node(Tex(''))).move_to(ORIGIN).shift(-2.5*RIGHT), Tex(r'\notin \mathcal{N}(x + y)', font_size=75)).scale(.65).move_to(sums[0][0].get_center()+[-2.2,-1,0]))
            self.play(GrowFromCenter(ccl1), run_time=0.222)
            self.wait(2)
            self.play(ShowCreation(red_cross(sums[0])), ShowCreation(red_cross(sums[2])), run_time=.4)
            self.wait(2)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (0.00, 0.00, 0.00), 6.8), FadeOut(ccl1), run_time=1.0)
            self.wait(2)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-4.01, -0.36, 0.00), 4.1), run_time=1.0)
            self.wait(2)
            step3 = Tex("3.", font_size=30*4.1).set_color(COLORS['green'])
            ccl2 = VGroup(RoundedRectangle(height=3.2, width=2.2, fill_opacity=1, stroke_width=STROKE_WIDTH, fill_color=COLORS['grey']).move_to(prods[0][0].get_center()+[-1.6,.9,0]), step3.move_to(sums[0][0].get_center()+[-3,-1.2,0]), VGroup(priscillia, p_speech2).scale(.72).scale(.6).move_to(prods[0][0].get_center()+[-1.2,.8,0])).set_z_index(2)
            self.play(GrowFromCenter(ccl2), run_time=0.222)
            self.wait(2)
            self.play(ShowCreation(red_cross(prods[1])), run_time=.4)
            self.wait(2)
            self.play(ccl2.animate.shift((2.22+4.01,0,0)), self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (2.22, -0.36, 0.00), 4.1), run_time=1.0)
            self.wait(2)
            self.play(ShowCreation(red_cross(prods[5])), run_time=.4)
            self.wait(2)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (0.00, 0.00, 0.00), 6.8), FadeOut(ccl2), run_time=1.0)
            self.wait(2)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-1.61, 0.05, 0.00), 4.2), run_time=1.0)
            self.wait(2)
            step4 = Tex("4.", font_size=30*4.2).set_color(COLORS['purple'])
            ccl3 = VGroup(RoundedRectangle(height=3.4, width=2.3, fill_opacity=1, stroke_width=STROKE_WIDTH, fill_color=COLORS['grey']).move_to(prods[2].get_center()+[-2.45,1.1,0]), step4.move_to(prods[2].get_center()+[-3.1,2.2,0]), VGroup(sofiane, s_speech2).scale(.72).scale(.65).move_to(prods[2].get_center()+[-2.1,1.1,0])).set_z_index(2)
            self.play(GrowFromCenter(ccl3), run_time=0.222)
            self.wait(2)
            self.play(ShowCreation(red_cross(sums[1])), run_time=.4)
            self.wait(2)
            self.play(ccl3.animate.shift((2.75+1.61,0,0)), self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (2.75, 0.05, 0.00), 4.2), run_time=1.0)
            self.wait(2)
            self.play(ShowCreation(red_cross(sums[4])), ShowCreation(red_cross(sums[5])), run_time=.4)
            self.wait(2)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (0.00, 0.00, 0.00), 6.8), FadeOut(ccl3), run_time=1.0)
            self.wait(2)
            viewer = Character(stroke_width = STROKE_WIDTH, gaze_direction=LEFT, color=COLORS['green']).scale(.7)
            self.add(viewer.move_to(7.2*RIGHT-1.1*DOWN))
            self.add_bob(viewer)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (1.31, 1.18, 0.00), 8.0), run_time=1.0)
            self.wait(2)
            self.play(Blink(viewer))
            viewer_thought = HeadCaption(viewer, is_thought=True, content=Tex(r'\begin{array}{ll} x + y = s_4  \\ x \times y = p_7 \end{array}', color=BLACK, fill_color=BLACK, font_size=60), stroke_width = STROKE_WIDTH, direction=RIGHT+DOWN, start=LEFT+UP)
            viewer_thought_deployed = viewer_thought.copy()
            viewer.add(viewer_thought.scale(0.222, about_point=viewer_thought.start).set_opacity(0))
            self.play(Transform(target_mobject=viewer_thought_deployed, mobject=viewer_thought, run_time=.222, rate_func=linear))
            self.wait(2)
            self.play(Blink(viewer))
            self.wait(2)
            self.play(Transform(target_mobject=HeadCaption(viewer, is_thought=True, content=Tex(r'\begin{array}{ll} x=s_4/2+\sqrt{s_4^2/2-p_7} \\y=s_4/2-\sqrt{s_4^2/2-p_7}\end{array}', color=BLACK, fill_color=BLACK, font_size=60), stroke_width = STROKE_WIDTH, direction=RIGHT+DOWN, start=LEFT+UP), mobject=viewer_thought, run_time=.222, rate_func=linear))
            self.play(Blink(viewer))
            self.wait(2)
            self.play(Blink(viewer))
            self.wait(2)
            self.play(FadeIn(Rectangle(30,30,fill_color=WHITE, fill_opacity=1).set_z_index(2)), run_time=.5)
            self.wait(2)

class Video4(BobScene):
    def construct(self):
        if True:
            self.camera.frame.set_focal_distance(20)
            self.camera.frame.reorient(0.0, 0.0, 0.0, (-5.88, 3.11, 0), 8.79)
            pause_frame = Rectangle(40, 40, fill_color=WHITE, fill_opacity=1).set_z_index(2)
            ground = Rectangle(fill_color = COLORS['blues'][2], fill_opacity=1, stroke_color=BLACK, stroke_width=STROKE_WIDTH, width=32, height=2.5).shift(4*DOWN)
            wall = Rectangle(fill_color = COLORS['blues'][1], fill_opacity=1, stroke_color=BLACK, stroke_width=STROKE_WIDTH, width=32, height=15).shift(-DOWN).set_z_index(-2)
            viewer = Character(stroke_width = STROKE_WIDTH, gaze_direction=RIGHT, color=COLORS['green']).shift(.3*UP)
            self.add(wall, ground, viewer, pause_frame)
            self.wait(1)
            self.play(FadeOut(pause_frame), run_time=.5)
            self.add_bob(viewer)
            self.wait(2)
            self.play(Blink(viewer), Look(viewer, source=RIGHT, target=UP+LEFT, run_time=.2, amplitude=0.05, rate_func=linear))
            self.wait(1)
            self.play(Blink(viewer))
            constraint = Tex(r'\left( \begin{array}{ll} x =~?  \\ y =~?\end{array}\right) \in \mathbb{N}^2~|~\left\{\begin{array}{ll} x > y\ge 2  \\ x+y \le \mathbf{30}\end{array}\right.', color=BLACK, fill_color=BLACK, font_size=75)
            constraint[22:24].set_color(COLORS['red'])
            viewer_thought = HeadCaption(viewer, is_thought=True, content=constraint, stroke_width = STROKE_WIDTH, direction=RIGHT+DOWN, start=LEFT+UP)
            viewer_thought_deployed = viewer_thought.copy()
            viewer.add(viewer_thought.scale(0.222, about_point=viewer_thought.start).set_opacity(0))
            self.play(LaggedStart(Inflate(viewer, amplitude=0.04), LaggedStart(Focus(viewer, amplitude=0.25, run_time=.5), Transform(target_mobject=viewer_thought_deployed, mobject=viewer_thought, run_time=.222, rate_func=linear), lag_ratio=.85), lag_ratio=.35))
            self.wait(.4)
            self.play(Focus(viewer, amplitude=0.25, run_time=.5, rate_func=lambda t : running_start(1 - t)))
            self.wait(1.6)
            self.play(Blink(viewer))
            self.play(LaggedStart(
                Inflate(viewer_thought.content[22:24], amplitude=.5),
                Inflate(viewer_thought.content[22:24], amplitude=.5),
                Inflate(viewer_thought.content[22:24], amplitude=.5),
                lag_ratio=.9
                ))
            self.wait(1)
            self.play(Transform(viewer_thought, viewer_thought.copy().scale(0.222, about_point=viewer_thought.start).set_opacity(0)), run_time=.222, rate_func=linear)
            self.wait(1)
            self.play(Blink(viewer))
            prod_to_sums, sum_to_prods = {}, {}
            for x in range(2, 29):
                for y in range(2, x):
                    s = x + y
                    if s > 30:
                        break
                    p = x * y
                    prod_to_sums.setdefault(p, []).append(s)
                    sum_to_prods.setdefault(s, []).append(p)
            prods = sorted(prod_to_sums)
            sums  = sorted(sum_to_prods)
            sum_texts = VGroup(Tex("\sum", font_size=50),*[
                Tex(f"{s}", font_size=50)
                for s in sums
            ])
            sum_texts.arrange_in_grid(
            n_cols=10,
            buff=(0.3, 0, 0)
            )
            prod_texts = VGroup(Tex("\prod", font_size=50),*[
                Tex(f"{p}", font_size=50)
                for p in prods
            ])
            prod_texts.arrange_in_grid(
            n_cols=10,
            buff=(0.3, 0, 0)
            )
            sum_texts.shift((-5.88, 3.11, 0) - np.array((2.37-2.5, -2.55, 0.00)))
            prod_texts.set_z_index(-1).shift((-5.88, 3.11, 0) - np.array(((2.69-2.5, 0.57, 0.00))))
            self.play(FadeIn(sum_texts[0]))
            self.wait(1)
            self.play(ShowCreation(sum_texts[1:]))
            self.wait(3)
            self.play(Blink(viewer))
            self.play(FadeOut(sum_texts), run_time=0.222)
            self.wait(1)
            self.play(FadeIn(prod_texts[0]))
            self.wait(1)
            self.play(ShowCreation(prod_texts), self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-5.88, 0, 0.00), 8.8))
            self.play(Blink(viewer), Look(viewer, target=LEFT, source=UP+LEFT, run_time=.2, amplitude=0.05, rate_func=linear))
            self.wait(1)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-5.88, 3.11, 0), 8.8))
            self.play(Look(viewer, source=LEFT, target=UP+LEFT, run_time=.2, amplitude=0.05, rate_func=linear))
            self.wait(1.5)
            self.play(FadeOut(prod_texts), run_time=0.222)
            self.play(Blink(viewer))
            self.wait(1.5)
            self.play(FadeIn(Rectangle(30,30,fill_color=WHITE, fill_opacity=1).set_z_index(2)), run_time=.5)
           
class Video5(BobScene):
    def construct(self):
        if True:
            self.camera.frame.set_focal_distance(20)
            self.camera.frame.reorient(0.0, 0.0, 0.0, (0, 0, 0), 16)
            M = 30
            prod_to_sums, sum_to_prods, sum_to_prods_ = {}, {}, {}
            for x in range(2, M - 1):
                for y in range(2, x):
                    s = x + y
                    if s > M:
                        break
                    p = x * y
                    prod_to_sums.setdefault(p, []).append(s)
                    sum_to_prods.setdefault(s, []).append(p)
                    sum_to_prods_.setdefault(s, []).append(p)
            n_p, n_s = len(prod_to_sums), len(sum_to_prods)
            prods = sorted(prod_to_sums)
            sums  = sorted(sum_to_prods)
            prod_index = {p: i for i, p in enumerate(prods)}
            sum_index  = {s: j for j, s in enumerate(sums)}
            A = np.full((len(prods), len(sums)), -1, dtype=np.int8)
            for p, s_list in prod_to_sums.items():
                i = prod_index[p]
                for s in s_list:
                    j = sum_index[s]
                    A[i, j] = 0
            pa = {6: 0.5218483217500717,
            8: 0.6667667154456677,
            12: 0.6027633760716439,
            10: 0.5701967704178796,
            15: 0.6169339968747569,
            20: 0.5759464955561793,
            18: 0.5684339488686485,
            24: 0.8379449074988039,
            30: 0.7392635793983017,
            14: 0.5288949197529045,
            21: 0.1201965612131689,
            28: 0.5722519057908734,
            35: 0.9621885451174382,
            42: 0.925596638292661,
            16: 0.07103605819788694,
            32: 0.9636627605010293,
            40: 0.004695476192547066,
            48: 0.9292961975762141,
            56: 0.7781567509498505,
            27: 0.8700121482468192,
            36: 0.6531083254653984,
            45: 0.832619845547938,
            54: 0.46147936225293185,
            63: 0.6120957227224214,
            72: 0.039187792254320675,
            50: 0.4375872112626925,
            60: 0.9437480785146242,
            70: 0.9446689170495839,
            80: 0.6399210213275238,
            90: 0.27000797319216485,
            22: 0.6778165367962301,
            33: 0.7742336894342167,
            44: 0.592041931271839,
            55: 0.5761573344178369,
            66: 0.018789800436355142,
            77: 0.7163272041185655,
            88: 0.1289262976548533,
            99: 0.6818202991034834,
            110: 0.4236547993389047,
            84: 0.31542835092418386,
            96: 0.359507900573786,
            108: 0.5488135039273248,
            120: 0.2103825610738409,
            132: 0.11827442586893322,
            26: 0.6924721193700198,
            39: 0.6706378696181594,
            52: 0.10204481074802807,
            65: 0.7805291762864555,
            78: 0.24442559200160274,
            91: 0.3637107709426226,
            104: 0.6674103799636817,
            117: 0.2532916025397821,
            130: 0.9883738380592262,
            143: 0.5666014542065752,
            156: 0.2088767560948347,
            98: 0.604845519745046,
            112: 0.02021839744032572,
            126: 0.09710127579306127,
            140: 0.4146619399905236,
            154: 0.29743695085513366,
            168: 0.15896958364551972,
            182: 0.11037514116430513,
            75: 0.3834415188257777,
            105: 0.1381829513486138,
            135: 0.6976311959272649,
            150: 0.31856895245132366,
            165: 0.8209932298479351,
            180: 0.43703195379934145,
            195: 0.45615033221654855,
            210: 0.5232480534666997,
            64: 0.6563295894652734,
            128: 0.4686512016477016,
            144: 0.9767610881903371,
            160: 0.16130951788499626,
            176: 0.08712929970154071,
            192: 0.26455561210462697,
            208: 0.2828069625764096,
            224: 0.7917250380826646,
            34: 0.020107546187493552,
            51: 0.6458941130666561,
            68: 0.317983179393976,
            85: 0.13179786240439217,
            102: 0.06414749634878436,
            119: 0.7151893663724195,
            136: 0.11872771895424405,
            153: 0.952749011516985,
            170: 0.09609840789396307,
            187: 0.09394051075844168,
            204: 0.5680445610939323,
            221: 0.8917730007820798,
            162: 0.3687251706609641,
            198: 0.5448831829968969,
            216: 0.978618342232764,
            38: 0.6176354970758771,
            57: 0.2894060929472011,
            76: 0.18319136200711683,
            95: 0.5865129348100832,
            114: 0.29614019752214493,
            133: 0.8289400292173631,
            152: 0.41426299451466997,
            171: 0.1965823616800535,
            190: 0.4663107728563063,
            209: 0.7351940221225949,
            100: 0.24875314351995803,
            200: 0.7991585642167236,
            147: 0.43860151346232035,
            189: 0.06022547162926983,
            46: 0.2230816326406183,
            69: 0.9764594650133958,
            92: 0.2653894909394454,
            115: 0.44712537861762736,
            138: 0.1433532874090464,
            161: 0.6994792753175043,
            125: 0.8464086724711278,
            81: 0.8137978197024772}
            sa = {5: 0.43141843543397396,
            6: 0.6521032700016889,
            7: 0.5743252488495788,
            8: 0.5812728726358587,
            9: 0.5699649107012649,
            10: 0.019193198309333526,
            11: 0.6532008198571336,
            12: 0.6925315900777659,
            13: 0.7252542798196405,
            14: 0.9560836347232239,
            15: 0.6439901992296374,
            16: 0.660173537492685,
            17: 0.896546595851063,
            18: 0.8811031971111616,
            19: 0.29828232595603077,
            20: 0.6063932141279244,
            21: 0.5908727612481732,
            22: 0.39650574084698464,
            23: 0.29007760721044407,
            24: 0.6180154289988415,
            25: 0.30157481667454933,
            26: 0.13547406422245023,
            27: 0.4238550485581797,
            28: 0.42876870094576613,
            29: 0.5013243819267023,
            30: 0.8817353618548528}                        
            # pa = {p: np.random.rand() for p,v in prod_to_sums.items()}
            # sa = {s: np.random.rand() for s,v in sum_to_prods.items()}
            # cost = 1
            # while cost > 0.03988945740392458:
            #     pa = min(score_swaps(pa), key=lambda pa_: draw_bipartite_circles(pa_, sa, sum_to_prods, R_inner=3.0))
            #     sa = min(score_swaps(sa), key=lambda sa_: draw_bipartite_circles(pa, sa_, sum_to_prods, R_inner=3.0))
            #     cost = draw_bipartite_circles(self, pa, sa, sum_to_prods, R_inner=3.0)
            #     print(cost)
            pa, sa = draw_bipartite_circles(pa, sa, sum_to_prods, draw=True)
            G = draw_from_angles(sum_to_prods, pa, sa)
            self.add(G)
            self.wait(2)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (0, 0, 0), 6), run_time=3.)
            self.wait(1)
            self.play(GrowFromCenter(Tex("\sum", font_size=50)), run_time=.5)
            self.wait(1)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (0, 0, 0), 11), run_time=3.)
            self.wait(1)
            self.play(GrowFromCenter(Tex("\prod", font_size=50).move_to([-6.8,-2.8,0])), run_time=.5)
            self.wait(1)
            self.play(UpdateFromAlphaFunc(self.camera.frame, lambda m, t: m.reorient(0, 0, 0,(2.2*(np.cos(TAU * smooth(t)) - 1), 2.2*np.sin(TAU * smooth(t)), 0), 11-1.9*t)), run_time=14)
            self.wait(1)
            # 1
            for p, s_list in prod_to_sums.items():
                if len(s_list) == 1:
                    sum_to_prods_[s_list[0]].remove(p)
                    pa.pop(p, None)
                    j = sum_index[s_list[0]]
                    A[prod_index[p], j] = 1
            G_1 = draw_from_angles(sum_to_prods_, pa, sa)
            step1 = Tex("1.", font_size=150).set_color(COLORS['yellow']).move_to([-10,0,0])
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-2, 0, 0.00), 14.0), run_time=3)
            self.wait(1)
            G.set_color(COLORS['yellow'])
            self.add(G_1, step1)
            self.play(FadeOut(G), FadeOut(step1), run_time=2)
            self.wait(2)
            # 2
            for s, p_list in sum_to_prods.items():
                j = sum_index[s]
                if any(A[prod_index[p], j] == 1 for p in p_list):
                    for p in p_list:
                        if A[prod_index[p], j] == 0:
                            A[prod_index[p], j] = 2
                            sum_to_prods_[s].remove(p)
                        sa.pop(s, None)
            G_2 = draw_from_angles(sum_to_prods_, pa, sa)
            step2 = Tex("2.", font_size=150).set_color(COLORS['red']).move_to([-10,0,0])
            G_1.set_color(COLORS['red'])
            self.add(G_2, step2)
            self.play(FadeOut(G_1), FadeOut(step2), run_time=2)
            self.wait(2)
            # 3
            for p, s_list in prod_to_sums.items():
                zeros = [s for s in s_list if A[prod_index[p], sum_index[s]] == 0]
                if len(zeros) != 1:
                    for s in zeros:
                        A[prod_index[p], sum_index[s]] = 3
                        sum_to_prods_[s].remove(p)
                    pa.pop(p, None)
            G_3 = draw_from_angles(sum_to_prods_, pa, sa)
            step3 = Tex("3.", font_size=150).set_color(COLORS['green']).move_to([-10,0,0])
            G_2.set_color(COLORS['green'])
            self.add(G_3, step3)
            self.play(FadeOut(G_2), FadeOut(step3), run_time=2)
            self.wait(2)
            # 4
            for s, p_list in sum_to_prods.items():
                zeros = [p for p in p_list if A[prod_index[p], sum_index[s]] == 0]
                if len(zeros) != 1:
                    for p in zeros:
                        A[prod_index[p], sum_index[s]] = 4
                        sum_to_prods_[s].remove(p)
                    sa.pop(s, None)
            G_4 = draw_from_angles(sum_to_prods_, pa, sa)
            step4 = Tex("4.", font_size=150).set_color(COLORS['purple']).move_to([-10,0,0])
            G_3.set_color(COLORS['purple'])
            self.add(G_4, step4)
            self.play(FadeOut(G_3), FadeOut(step4), run_time=2)
            self.wait(2)

class Video6(BobScene):
    def construct(self):
        # viewer
        if True:
            self.camera.frame.set_focal_distance(20)
            self.camera.frame.reorient(0.0, 0.0, 0.0, (-5.88, 3.11, 0), 8.79)
            pause_frame = Rectangle(40, 40, fill_color=WHITE, fill_opacity=1).set_z_index(2)
            ground = Rectangle(fill_color = COLORS['blues'][2], fill_opacity=1, stroke_color=BLACK, stroke_width=STROKE_WIDTH, width=32, height=2.5).shift(4*DOWN)
            wall = Rectangle(fill_color = COLORS['blues'][1], fill_opacity=1, stroke_color=BLACK, stroke_width=STROKE_WIDTH, width=32, height=15).shift(-DOWN).set_z_index(-2)
            viewer = Character(stroke_width = STROKE_WIDTH, gaze_direction=RIGHT, color=COLORS['green']).shift(.3*UP)
            self.add(wall, ground, viewer, pause_frame)
            self.wait(1)
            self.play(FadeOut(pause_frame), run_time=.5)
            self.add_bob(viewer)
            self.wait(2)
            self.play(Blink(viewer), Look(viewer, source=RIGHT, target=UP+LEFT, run_time=.2, amplitude=0.05, rate_func=linear))
            self.wait(1)
            self.play(Blink(viewer))
            constraint = Tex(r'\left( \begin{array}{ll} x =~?  \\ y =~?\end{array}\right) \in \mathbb{N}^2~|~\left\{\begin{array}{ll} x > y\ge 2  \\ x+y \le \mathbf{100}\end{array}\right.', color=BLACK, fill_color=BLACK, font_size=75)
            constraint[22:25].set_color(COLORS['red'])
            viewer_thought = HeadCaption(viewer, is_thought=True, content=constraint, stroke_width = STROKE_WIDTH, direction=RIGHT+DOWN, start=LEFT+UP)
            viewer_thought_deployed = viewer_thought.copy()
            viewer.add(viewer_thought.scale(0.222, about_point=viewer_thought.start).set_opacity(0))
            self.play(LaggedStart(Inflate(viewer, amplitude=0.04), LaggedStart(Focus(viewer, amplitude=0.25, run_time=.5), Transform(target_mobject=viewer_thought_deployed, mobject=viewer_thought, run_time=.222, rate_func=linear), lag_ratio=.85), lag_ratio=.35))
            self.wait(.4)
            self.play(Focus(viewer, amplitude=0.25, run_time=.5, rate_func=lambda t : running_start(1 - t)))
            self.wait(1.6)
            self.play(Blink(viewer))
            self.play(LaggedStart(
                Inflate(viewer_thought.content[22:25], amplitude=.3),
                Inflate(viewer_thought.content[22:25], amplitude=.3),
                Inflate(viewer_thought.content[22:25], amplitude=.3),
                lag_ratio=.9
                ))
            self.wait(1)
            self.play(Transform(viewer_thought, viewer_thought.copy().scale(0.222, about_point=viewer_thought.start).set_opacity(0)), run_time=.222, rate_func=linear)
            self.wait(1)
            self.play(Blink(viewer))
            self.wait(2)

class Video7(BobScene):
    def construct(self):
        if True:
            # import cv2
            # def colorize(matrix):
            # # cv2.imwrite('manim/0.png', colorize(np.array((A,A,A)).T.astype(np.int8)))
            # out = np.empty_like(matrix).astype(np.uint8)
            # out[matrix == 0] = 255
            # out[matrix == -1] = 0
            # out[..., 2][matrix[..., 0] == 1] = 255
            # out[..., 1][matrix[..., 1] == 1] = 196
            # out[..., 0][matrix[..., 2] == 1] = 0
            # out[..., 2][matrix[..., 0] == 2] = 226
            # out[..., 1][matrix[..., 1] == 2] = 74
            # out[..., 0][matrix[..., 2] == 2] = 74
            # out[..., 2][matrix[..., 0] == 3] = 56
            # out[..., 1][matrix[..., 1] == 3] = 151
            # out[..., 0][matrix[..., 2] == 3] = 18
            # out[..., 2][matrix[..., 0] == 4] = 128
            # out[..., 1][matrix[..., 1] == 4] = 36
            # out[..., 0][matrix[..., 2] == 4] = 108
            # return out
            self.camera.frame.set_focal_distance(20)
            self.camera.frame.reorient(0.0, 0.0, 0.0, (0, 0, 0), 30)
            img0 = ImageMobject(Path(__file__).resolve().parent / "0.png")
            img1 = ImageMobject(Path(__file__).resolve().parent / "1.png")
            img2 = ImageMobject(Path(__file__).resolve().parent / "2.png")
            img3 = ImageMobject(Path(__file__).resolve().parent / "3.png")
            img4 = ImageMobject(Path(__file__).resolve().parent / "4.png")
            width_px, height_px, _ = img0.get_shape()
            w, h = img0.image.size
            px = width_px/w
            self.add(img0)
            self.wait(2)
            arrow = Line(LEFT * 24.5, RIGHT * 23.5, stroke_width=STROKE_WIDTH)
            arrow_ = Line(UP * 1.5, DOWN * 1.5, stroke_width=STROKE_WIDTH)
            arrow.add_tip(length=1, width=1.2)
            arrow_.add_tip(length=1, width=1.2)
            arrow.add_tip(length=1, width=1.2, at_start=True)
            arrow_.add_tip(length=1, width=1.2, at_start=True)
            arrow.add(Tex('1179', font_size=200).move_to([0,1.5,0]))
            arrow_.add(Tex('96', font_size=200).move_to([-1.5,-.5,0]))
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-1.50, 0.0, 0.0), 30.0), GrowFromCenter(arrow.move_to([0,3.5,0])), GrowFromCenter(arrow_.move_to([-26.25,0,0])), run_time=.5)
            self.wait(1)
            self.play(FadeOut(arrow), FadeOut(arrow_), self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (0, 0, 0), 4.2), run_time=8., rate_func=smooth)
            self.wait(1)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (21, 0, 0), 4.2), run_time=8., rate_func=smooth)
            self.wait(1)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-21, 0, 0), 4.2), run_time=8., rate_func=smooth)
            self.wait(1)
            prod_to_sums, sum_to_prods = {}, {}
            M = 100
            for x in range(2, M-1):
                for y in range(2, x):
                    s = x + y
                    if s > M:
                        break
                    p = x * y
                    prod_to_sums.setdefault(p, []).append(s)
                    sum_to_prods.setdefault(s, []).append(p)
            prods = sorted(prod_to_sums)
            sums  = sorted(sum_to_prods)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-24.5625, 2.00, 0.00), 0.2), run_time=2., rate_func=smooth)
            sums_txt = VGroup(map(lambda pair: Text(str(pair[1]), font_size=3).move_to((-24.5625 - px/2, 2.00 - px/2 -px*pair[0], 0.00)), enumerate(sums)))
            prods_txt = VGroup(map(lambda pair: Text(str(pair[1]), font_size=3).rotate(PI/4).move_to((-24.5625 + px/1.5 + px*pair[0], 2.00 + px/1.5, 0.00)), enumerate(prods)))
            self.wait(1)
            self.play(FadeIn(sums_txt), FadeIn(prods_txt), run_time=1.)
            self.wait(1)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-24.5625, -2, 0.0), 0.2), run_time=2.5, rate_func=smooth)
            self.wait(1)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-24.5625, 0, 0.0), 4.2), run_time=2.5, rate_func=smooth)
            self.wait(1)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (24.5625, 2.0, 0.0), 0.2), run_time=2.5, rate_func=smooth)
            self.wait(1)
            self.play(FadeOut(sums_txt), FadeOut(prods_txt), self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (0, 0, 0), 30), run_time=5., rate_func=smooth)
            self.wait(1)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-22.2, 0, 0.0), 4.2), run_time=2.5, rate_func=smooth)
            self.wait(1)
            step1 = Tex("1.", font_size=150).set_color(COLORS['yellow'])
            self.add(img1, step1.move_to([-25.2,0,0]))
            self.play(FadeOut(step1), FadeOut(img0), run_time=1)
            self.wait(1)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (22.2, 0, 0.0), 4.2), run_time=5, rate_func=smooth)
            self.wait(1)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-22.2, 0, 0.0), 4.2), run_time=2.5, rate_func=smooth)
            self.wait(1)
            step2 = Tex("2.", font_size=150).set_color(COLORS['red'])
            self.add(img2, step2.move_to([-25.2,0,0]))
            self.play(FadeOut(step2), FadeOut(img1), run_time=1)
            self.wait(1)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (22.2, 0, 0.0), 4.2), run_time=5, rate_func=smooth)
            self.wait(1)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-22.2, 0, 0.0), 4.2), run_time=2.5, rate_func=smooth)
            self.wait(1)
            step3 = Tex("3.", font_size=150).set_color(COLORS['green'])
            self.add(img3, step3.move_to([-25.2,0,0]))
            self.play(FadeOut(step3), FadeOut(img2), run_time=1)
            self.wait(1)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (22.2, 0, 0.0), 4.2), run_time=5, rate_func=smooth)
            self.wait(1)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-22.2, 0, 0.0), 4.2), run_time=2.5, rate_func=smooth)
            self.wait(1)
            step4 = Tex("4.", font_size=150).set_color(COLORS['purple'])
            self.add(img4, step4.move_to([-25.2,0,0]))
            self.play(FadeOut(step4), FadeOut(img3), run_time=1)
            self.wait(1)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (22.2, 0, 0.0), 4.2), run_time=5, rate_func=smooth)
            self.wait(1)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-22.2, 0, 0.0), 4.2), run_time=2.5, rate_func=smooth)
            self.wait(2)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-23.25, 1.48, 0.00), 0.1), run_time=8., rate_func=smooth)
            self.wait(2)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-23.25, 1.7, 0.0), 0.8), run_time=2.5, rate_func=smooth)
            self.wait(1)
            self.play(FadeIn(Line((-23.25, 2.0, 0.00), (-23.25, 1.48, 0.00), color=WHITE, stroke_width=STROKE_WIDTH)), FadeIn(prods_txt[31]), run_time=1.)
            self.wait(1)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-23.92, 1.7, 0.0), 0.8), run_time=2.5, rate_func=smooth)
            self.wait(1)
            self.play(FadeIn(Line((-24.56, 1.48, 0.00), (-23.25, 1.48, 0.00), color=WHITE, stroke_width=STROKE_WIDTH)), FadeIn(sums_txt[12]), run_time=1.)
            self.wait(2)
            self.play(self.camera.frame.animate.reorient(0.0, 0.0, 0.0, (-23.92, 1.84, 0.00), 0.8), run_time=2.5, rate_func=smooth)
            self.play(GrowFromCenter(Tex('x=13,~~y=4', font_size=15).move_to((-23.93, 2.16, 0.00))), run_time=0.5)
            self.wait(2)