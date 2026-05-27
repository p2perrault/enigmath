from manim import *
from img_lib import objects

class Eye:
    def __init__(
        self,
        stroke_width=6,
        color=BLACK,
        gaze_direction=ORIGIN,
        emotion=None,
        side=LEFT,
        flip_light=False
    ):
        self.side = side

        self.sclera = Circle(
            radius=0.2,
            color=BLACK,
            fill_color=WHITE,
            fill_opacity=1,
            stroke_width=stroke_width
        )

        self.iris = Sector(
            radius=0.1,
            angle=7 * PI / 4,
            start_angle=0,
            fill_color=color,
            fill_opacity=1,
            stroke_color=BLACK
        ).shift(0.05 * gaze_direction)

        if flip_light:
            self.iris.flip(UP)

        self.lid = None
        if emotion == "angry":
            self.lid = Polygon(
                LEFT * 0.2 + UP * 0.1,
                RIGHT * 0.2 + UP * 0.02,
                RIGHT * 0.2 + UP * 0.15,
                LEFT * 0.2 + UP * 0.15,
                fill_color=BLACK,
                color=BLACK,
                fill_opacity=1,
                stroke_width=stroke_width/2
            )
            self.lid.rotate(PI / 8)
            self.lid.shift(0.09 * UP)

            if (self.side==LEFT).all():
                self.lid.flip(UP)

    def make(self):
        return VGroup(
            *[x for x in (self.sclera, self.iris, self.lid) if x]
        ).shift(self.side*0.3 + UP*0.2)

class Arm:
    def __init__(
            self,
            stroke_width=6,
            color="#4A90E2",
    ):
        self.arm = RoundedRectangle(width=0.5, corner_radius=0.25, height=1.9, color=BLACK, fill_color=color, fill_opacity=1, stroke_width=stroke_width)
    def make(self):
        return self.arm

class Character:
    def __init__(
            self, 
            stroke_width=6, 
            color="#4A90E2", 
            gaze_direction=ORIGIN,
            flip_light = {'right': False, 'left' : False},
            emotion=None,
            eye_color=BLACK,
            letter='',
            **kwargs
    ):
        self.stroke_width = stroke_width
        self.color = color

        self.head = Circle(
            radius=0.8,
            color=BLACK,
            fill_color=color,
            fill_opacity=1,
            stroke_width=stroke_width
        )

        self.body = RoundedRectangle(width=1.7, height=2.5, corner_radius=0.5, color=BLACK, fill_color=self.color, fill_opacity=1, stroke_width=stroke_width).next_to(self.head, DOWN, buff=0.1)
        
        self.right_arm = Arm(color=color, stroke_width=stroke_width).make().next_to(self.body, RIGHT, buff=0).shift(UP*.2)
        self.left_arm = Arm(color=color, stroke_width=stroke_width).make().next_to(self.body, LEFT, buff=0).shift(UP*.2)

        self.right_eye = Eye(side=RIGHT, gaze_direction=gaze_direction, flip_light=flip_light['right'], emotion=emotion, color=eye_color, stroke_width=stroke_width).make()
        self.left_eye = Eye(side=LEFT, gaze_direction=gaze_direction, flip_light=flip_light['left'], emotion=emotion, color=eye_color, stroke_width=stroke_width).make()

        self.letter = Text(letter, font_size=75, color=BLACK).move_to(self.body.get_center())

        self.prefix_attributes = []
        self.suffix_attributes = []

    def make(self):
        return VGroup(
            *[x for x in self.prefix_attributes + [self.head, self.left_eye, self.right_eye, self.body, self.right_arm, self.left_arm, self.letter] + self.suffix_attributes if x]
        )

class Devil(Character):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("color", "#8E0303")
        kwargs.setdefault("emotion", "angry")
        kwargs.setdefault("flip_light", {'right': True, 'left' : False})
        kwargs.setdefault("eye_color", "#AE0A0A")
        super().__init__(*args, **kwargs)
        self.horns = VGroup(self.devil_horn().shift(.5*RIGHT),self.devil_horn().flip(UP).shift(.5*LEFT)).next_to(self.head, UP).shift(1.4*DOWN)
        self.prefix_attributes.append(self.horns)
    
    def devil_horn(
        self,
        outer_radius=1.2,
        inner_radius=0.6,
        angle=2,
        center_shift=0.3
    ):
        # centre de l'arc extérieur
        outer_center = ORIGIN

        # centre de l'arc intérieur (décalé)
        inner_center = center_shift * DOWN

        start_angle = -PI / 3

        # arc extérieur
        outer_arc = Arc(
            radius=outer_radius,
            start_angle=start_angle,
            angle=angle,
            arc_center=outer_center
        )

        # arc intérieur (sens inverse)
        inner_arc = Arc(
            radius=inner_radius,
            start_angle=start_angle + angle,
            angle=-angle,
            arc_center=inner_center
        )

        # forcer la pointe commune
        tip = outer_arc.get_end()
        inner_arc.shift(tip - inner_arc.get_start())

        horn = VMobject()
        horn.set_points_as_corners([
            *outer_arc.get_points(),
            *inner_arc.get_points(),
            outer_arc.get_start()
        ])

        horn.set_fill(self.color, opacity=1)
        horn.set_stroke(BLACK, self.stroke_width)

        return horn

class Pirate(Character):
    def __init__(self, *args, **kwargs):
        skin_color = kwargs["skin_color"]
        bandana_color = kwargs["bandana_color"]
        bandana_side = kwargs["bandana_side"]
        eye_side = kwargs["eye_side"]

        kwargs.setdefault("color", skin_color)
        stroke_width = kwargs["stroke_width"]

        super().__init__(*args, **kwargs)
        head_center = self.right_eye.get_center()*.5 + self.left_eye.get_center()*.5 + UP * .1

        self.suffix_attributes = [
            Circle(radius=.25,color=BLACK, stroke_width=stroke_width).move_to(head_center).move_to(self.right_eye.get_center() if (eye_side == RIGHT).all() else self.left_eye.get_center()).set_fill(BLACK, 1),
            Sector(angle=PI,arc_center=head_center ,radius=0.75, color=BLACK, stroke_width=stroke_width).set_fill(bandana_color, 1),
            ]
        self.prefix_attributes = [
            Triangle(color=BLACK, stroke_width=stroke_width).scale(.3).rotate(-bandana_side[0]*PI/6).move_to(head_center).shift(bandana_side).set_fill(bandana_color, 1),
            Circle(radius=.2,color=BLACK, stroke_width=stroke_width).move_to(head_center).shift(bandana_side*.8).set_fill(bandana_color, 1),

        ]
        
class Duck:
    def __init__(self, stroke_width=6, r=1, color="#ffc400"):
        self.head = Circle(radius=r, fill_opacity=1, fill_color=color, color=BLACK, stroke_width=2*stroke_width)
        self.eyes = VGroup(
            Circle(radius=r*.2, fill_opacity=1, fill_color=BLACK, color=BLACK, stroke_width=0),
            Circle(radius=r*.2, fill_opacity=1, fill_color=BLACK, color=BLACK, stroke_width=0).shift(r*.9*RIGHT)
        ).shift(.7*r*LEFT)
        self.beak = Polygon([r * np.cos(PI*1.1)*1.5, r * np.sin(PI*1.1)*1.5, 0], [r * np.cos(PI)/3, r * np.sin(PI)/3, 0], [r * np.cos(-PI/2)/3, r * np.sin(-PI/2)/3,0], fill_color="#ff5e00", fill_opacity=1, stroke_width=stroke_width, color=BLACK).round_corners(radius=.05)
        self.body =  VGroup(
            Polygon([0, 0, 0], [-1.5*r,-2.2*r, 0], [1.5*r,-2.2*r,0], fill_color=color, fill_opacity=1, stroke_width=stroke_width, color=BLACK).round_corners(radius=.5*r),
            Circle(radius=r, fill_opacity=1, fill_color=color, color=BLACK, stroke_width=0),
            Polygon([-1.5*r*.475,-2.2*r*.475, 0], [-1.5*r,-2.2*r*.4, 0], [-1.5*r*.62,-2.2*r*.62, 0], fill_color=color, fill_opacity=1, stroke_width=0, color=BLACK).round_corners(radius=.05*r).shift(r*.15*RIGHT),
            Polygon([1.5*r*.475,-2.2*r*.475, 0], [1.5*r,-2.2*r*.4, 0], [1.5*r*.62,-2.2*r*.62, 0], fill_color=color, fill_opacity=1, stroke_width=0, color=BLACK).round_corners(radius=.05*r).shift(r*.15*LEFT)
        )
        self.wings = VGroup(
            Polygon([-1.5*r*.475,-2.2*r*.475, 0], [-1.5*r,-2.2*r*.4, 0], [-1.5*r*.62,-2.2*r*.62, 0], fill_color=color, fill_opacity=1, stroke_width=2*stroke_width, color=BLACK).round_corners(radius=.05*r).shift(r*.15*RIGHT),
            Polygon([1.5*r*.475,-2.2*r*.475, 0], [1.5*r,-2.2*r*.4, 0], [1.5*r*.62,-2.2*r*.62, 0], fill_color=color, fill_opacity=1, stroke_width=2*stroke_width, color=BLACK).round_corners(radius=.05*r).shift(r*.15*LEFT),
        )
    def make(self):
        return VGroup(self.head, self.wings, self.body, self.beak, self.eyes).scale(.65) 
    
class Cat:
    def __init__(self, stroke_width=6):
        self.body = VGroup(
            Polygon([0, 1, 0], [-1,-1, 0], [1,-1,0], fill_color="#c4c0b6", fill_opacity=1, stroke_width=stroke_width, color=BLACK).round_corners(radius=.5),
            Polygon([-.5, 0, 0], [-.5, .8, 0], [0, 0, 0], fill_color="#c4c0b6", fill_opacity=1, stroke_width=0, color=BLACK).round_corners(radius=.02).shift(.2*(DOWN+RIGHT)),
            Polygon([.5, 0, 0], [.5, .8, 0], [0, 0, 0], fill_color="#c4c0b6", fill_opacity=1, stroke_width=0, color=BLACK).round_corners(radius=.02).shift(.2*(DOWN-RIGHT)),
            Polygon([-.47, .5, 0], [-.47, .687, 0], [-.47*.8, .687*.8, 0], fill_color=BLACK, fill_opacity=.5, stroke_width=0).round_corners(radius=.02).shift(.2*(DOWN+RIGHT)),
            Polygon([.47, .5, 0], [.47, .687, 0], [.47*.8, .687*.8, 0], fill_color=BLACK, fill_opacity=.5, stroke_width=0).round_corners(radius=.02).shift(.2*(DOWN-RIGHT)),
        )
        self.ears = VGroup(
            Polygon([-.5, 0, 0], [-.5, .8, 0], [0, 0, 0], fill_color="#c4c0b6", fill_opacity=1, stroke_width=2*stroke_width, color=BLACK).round_corners(radius=.02).shift(.2*(DOWN+RIGHT)),
            Polygon([.5, 0, 0], [.5, .8, 0], [0, 0, 0], fill_color="#c4c0b6", fill_opacity=1, stroke_width=2*stroke_width, color=BLACK).round_corners(radius=.02).shift(.2*(DOWN-RIGHT)),
        )
        self.eyes = VGroup(
            Circle(radius=.05, fill_opacity=1, fill_color=BLACK, color=BLACK, stroke_width=0).scale([.7,1.4,0]),
            Circle(radius=.05, fill_opacity=1, fill_color=BLACK, color=BLACK, stroke_width=0).scale([.7,1.4,0]).shift(RIGHT*.3)
        ).shift(.15*(LEFT + UP))
        self.nose = Circle(radius=.05, fill_opacity=1, fill_color=BLACK, color=BLACK, stroke_width=0)
        self.mouth = VGroup(
            Arc(
            radius=.06,
            start_angle=PI,
            angle=PI,
            arc_center=self.nose.get_center(),
            stroke_width=stroke_width,
            color=BLACK
        ).shift(LEFT*.06),
            Arc(
            radius=.06,
            start_angle=PI,
            angle=PI,
            arc_center=self.nose.get_center(),
            stroke_width=stroke_width,
            color=BLACK
        ).shift(RIGHT*.06)
        )


        outer_arc = Arc(
            radius=1,
            start_angle=-PI/2,
            angle=3*PI/4,
            arc_center=ORIGIN
        )
        inner_arc = Arc(
            radius=.7,
            start_angle=PI/4,
            angle=-3*PI/4,
            arc_center=ORIGIN
        )
        tip = ArcBetweenPoints(outer_arc.get_end(), inner_arc.get_start(), radius=.5*np.linalg.norm(outer_arc.get_end() - inner_arc.get_start()))
        self.tail = VMobject()
        self.tail.set_points_as_corners([
            *outer_arc.get_points(),
            *tip.get_points(),
            *inner_arc.get_points(),
        ])
        self.tail.set_fill("#8f8d87", opacity=1)
        self.tail.set_stroke(BLACK, stroke_width)

        self.moustache = VGroup(
            Line([0,0,0],[.1,0,0], stroke_width=stroke_width).shift(.25*RIGHT),
            Line([0,0,0],[.1,0,0], stroke_width=stroke_width).shift(.25*RIGHT+.08*UP).rotate(.3),
            Line([0,0,0],[.1,0,0], stroke_width=stroke_width).shift(.25*RIGHT+.08*DOWN).rotate(-.3),
            Line([0,0,0],[-.1,0,0], stroke_width=stroke_width).shift(.25*LEFT),
            Line([0,0,0],[-.1,0,0], stroke_width=stroke_width).shift(.25*LEFT+.08*UP).rotate(-.3),
            Line([0,0,0],[-.1,0,0], stroke_width=stroke_width).shift(.25*LEFT+.08*DOWN).rotate(.3),
        )
        self.paw = VGroup(
            Line([0,0,0],[0,-1,0]),
            Line([1,0,0],[1,-1,0]),
            ArcBetweenPoints([0,-1,0], [1,-1,0], radius=.5),
        ).set_fill("#c4c0b6", opacity=1).set_stroke(BLACK, stroke_width).move_to(ORIGIN).scale(.2).shift(DOWN*.9)
    def make(self):
        return VGroup(self.tail, self.ears, self.body, self.eyes, self.nose, self.mouth, self.moustache, self.paw.copy().shift(.25*LEFT), self.paw.copy().shift(.25*RIGHT)).scale(2)

class Dog:
    def __init__(self, stroke_width=6, color="#ffffff", pattern = None):
        self.hears = VGroup(
            Circle(radius=.5, fill_color=color, fill_opacity=1, stroke_width=stroke_width, color=BLACK).scale([0.55,.9,1]).rotate(PI/7).shift(RIGHT*.4+.1*UP),
            Circle(radius=.5, fill_color=color, fill_opacity=1, stroke_width=stroke_width, color=BLACK).scale([0.55,.9,1]).rotate(-PI/7).shift(-RIGHT*.4+.1*UP),
        )
        self.head = VGroup(
            Circle(radius=.5, fill_color=color, fill_opacity=1, stroke_width=stroke_width, color=BLACK).scale([0.8,1,1]).shift(.1*UP),
            Circle(radius=.4, fill_color="#f8eabc", fill_opacity=1, stroke_width=stroke_width, color=BLACK).scale([1.2,.8,1]).shift(-.12*UP),
        )
        self.body = Polygon([0, 1, 0], [-1,-1, 0], [1,-1,0], fill_color=color, fill_opacity=1, stroke_width=stroke_width, color=BLACK).round_corners(radius=.5).scale([.8,1.2,1])

        self.eyes = VGroup(
            Circle(radius=.05, fill_opacity=1, fill_color=BLACK, color=BLACK, stroke_width=0),
            Circle(radius=.05, fill_opacity=1, fill_color=BLACK, color=BLACK, stroke_width=0).shift(RIGHT*.3),
            Arc(
            radius=.09,
            start_angle=PI*.1,
            angle=PI*.8,
            stroke_width=stroke_width,
            color=BLACK
        ).shift(UP*.04),
            Arc(
            radius=.09,
            start_angle=PI*.1,
            angle=PI*.8,
            stroke_width=stroke_width,
            color=BLACK
        ).shift(UP*.04+RIGHT*.3),
        ).shift(.15*(LEFT + 2.3*UP))
        self.nose = Polygon([0, 1, 0], [-1,-1, 0], [1,-1,0], fill_color=BLACK, fill_opacity=1, stroke_width=stroke_width, color=BLACK).round_corners(radius=.5).scale([.25,-.18,1]).shift(UP/2.1)
        self.mouth = VGroup(
            Arc(
            radius=.06,
            start_angle=PI,
            angle=PI,
            arc_center=self.nose.get_center(),
            stroke_width=stroke_width,
            color=BLACK
        ).shift(LEFT*.06),
            Arc(
            radius=.06,
            start_angle=PI,
            angle=PI,
            arc_center=self.nose.get_center(),
            stroke_width=stroke_width,
            color=BLACK
        ).shift(RIGHT*.06)
        ).scale(2).shift(DOWN*.27)

        outer_arc = Arc(
            radius=1,
            start_angle=-PI/2,
            angle=3*PI/4,
            arc_center=ORIGIN
        )
        inner_arc = Arc(
            radius=.7,
            start_angle=PI/4,
            angle=-3*PI/4,
            arc_center=ORIGIN
        )
        tip = ArcBetweenPoints(outer_arc.get_end(), inner_arc.get_start(), radius=.5*np.linalg.norm(outer_arc.get_end() - inner_arc.get_start()))
        self.tail = VMobject()
        self.tail.set_points_as_corners([
            *outer_arc.get_points(),
            *tip.get_points(),
            *inner_arc.get_points(),
        ])
        self.tail.set_fill(color, opacity=1)
        self.tail.set_stroke(BLACK, stroke_width)



        self.paw = VGroup(
            ArcBetweenPoints([1,-1,0], [0,-1,0], angle=-PI*1.3),
            Line([0,0,0],[0,-1.025,0]),
            Line([1,0,0],[1,-1.025,0]),
        ).set_fill(color, opacity=1).set_stroke(BLACK, stroke_width).move_to(ORIGIN).scale(.25).shift(DOWN*.95)
        self.paw2 = VGroup(
            Circle(radius=.25, fill_color=color, fill_opacity=1, stroke_width=stroke_width, color=BLACK).scale([1.7,.7,1]).rotate(PI/8).shift(DOWN*.85),
        )

        self.dog = VGroup().scale(2)
        
        self.dots = None
        if pattern is not None:
            self.dots = VGroup(*[
                Intersection(pattern.copy().scale(np.random.uniform(0.8, 1.3)).move_to([
                    x + np.random.uniform(-0.08, 0.08), y + np.random.uniform(-0.08, 0.08), 0
                ]), Union(self.hears[0],self.hears[1], self.body)).set_stroke(pattern.stroke_color, 0).set_fill(pattern.fill_color, 1)
                for x in np.arange(-5, 5, .25)
                for y in np.arange(-5, 5, .25)
            ])

    def make(self):
        return VGroup(*[x for x in (
            self.tail.scale(.4).shift(.5*DOWN).rotate(-PI/6),
            self.paw2.copy().shift(.25*LEFT), 
            self.paw2.copy().scale([-1,1,1]).shift(.25*RIGHT), 
            self.hears, 
            self.body, 
            self.paw.copy().shift(.25*LEFT), 
            self.paw.copy().shift(.25*RIGHT), 
            self.dots,
            self.head, 
            self.eyes, 
            self.nose, 
            self.mouth, 
            ) if x])


class God(Character):
    def __init__(self, *args, **kwargs):
        skin_color = kwargs["skin_color"]

        kwargs.setdefault("color", skin_color)
        stroke_width = kwargs["stroke_width"]

        super().__init__(gaze_direction=DOWN, *args, **kwargs)

        if "stick" in kwargs:
            stick = RoundedRectangle(width=0.1, corner_radius=0.05, height=6, color=BLACK, fill_color=BLACK, fill_opacity=1, stroke_width=stroke_width).rotate(PI/12).move_to(self.left_arm.get_center()).shift(LEFT)
            stick_tip = VGroup(Circle(radius=.4, fill_color=BLACK, fill_opacity=1, stroke_width=0).move_to(stick.get_corner(UP+LEFT)), Circle(stroke_width=stroke_width).move_to(stick.get_corner(UP+LEFT)))
        else:
            stick = None
            stick_tip = None
        if "crown" in kwargs:
            crown = objects.Crown(stroke_width=stroke_width).make().scale(.4).shift(1.1*UP)
        else:
            crown = None
        
        if 'laurels' in kwargs:
            laurels = objects.Laurels(stroke_width=stroke_width).make()
        else:
            laurels=None
        self.prefix_attributes = [
            stick_tip, stick, crown, laurels
            ]
        self.suffix_attributes = [
            objects.Cloud(stroke_width=stroke_width).make().shift(4.3*DOWN), 
        ]

class Musician(Character):
    def __init__(self, *args, **kwargs):
        stroke_width = kwargs["stroke_width"]

        super().__init__(*args, **kwargs)

        self.suffix_attributes = [objects.Headphones(stroke_width=stroke_width).make().scale(.4).shift(.6*DOWN), objects.MisicalNote(stroke_width=stroke_width).make().scale(.4).shift(-.5*DOWN)]
