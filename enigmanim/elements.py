from .utils import *

class Pave(VGroup):
    def __init__(
        self,
        width=4,
        height=2,
        depth=1,
        corner_radius=0.05,
        fill_color=WHITE,
        stroke_color=BLACK,
        stroke_width=6,
        fill_opacity=1,
        **kwargs
    ):
        super().__init__(**kwargs)

        shared = dict(
            corner_radius=corner_radius,
            fill_color=fill_color,
            stroke_color=stroke_color,
            stroke_width=stroke_width,
            fill_opacity=fill_opacity,
        )

        self.side = RoundedRectangle(width=depth, height=height, **shared)
        self.side.rotate(PI / 2, UP)
        self.side.shift(depth / 2 * OUT + width / 2 * RIGHT)
        self.side.set_z_index(-3)

        self.top = RoundedRectangle(width=width, height=depth, **shared)
        self.top.rotate(PI / 2, RIGHT)
        self.top.shift(depth / 2 * OUT + height / 2 * UP)
        self.top.set_z_index(-2)

        self.front = RoundedRectangle(width=width, height=height, **shared)
        self.front.shift(depth * OUT)
        self.front.set_z_index(-1)

        self.add(self.side, self.top, self.front)

    # def add_ordered(self, scene):
    #     scene.add(self)
    #     scene.add(VGroup(self[1].copy(), self[2].copy()))
    #     scene.add(self[2].copy())

class Wall(VMobject):
    def __init__(self, width, height, band_width = (.4,2.)):
        super().__init__()
        color_a = COLORS['cream']
        color_b = interpolate_color(COLORS['darkcream'], COLORS['cream'], 0.4)

        stripe_width, stripe_spacing = band_width

        bands = VGroup()
        bands.add(
            Rectangle(width=width, height=height)
            .set_stroke(width=0)
            .set_fill(color_a, opacity=1)
        )

        x = -width / 2 + stripe_spacing / 2

        while x < width / 2:
            band = (
                Rectangle(width=stripe_width, height=height)
                .set_stroke(width=0)
                .set_fill(color_b, opacity=1)
                .move_to([x, 0, 0])
            )
            bands.add(band)
            x += stripe_spacing

        self.add(bands)

class Eye(VMobject):
    def __init__(
        self,
        stroke_width=6,
        color=BLACK,
        emotion=None,
        side=LEFT,
        flip_light=False
    ):
        super().__init__()
        self.side = side
        self.sclera = Circle(
            radius=0.2,
            stroke_color=BLACK,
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
        )
        if flip_light:
            self.iris.flip(UP)
        self.eye = VGroup(self.sclera, self.iris)
        self.lid = None
        if emotion == "angry":
            self.lid = Polygon(LEFT * 0.2 + UP * 0.1,RIGHT * 0.2 + UP * 0.02,RIGHT * 0.2 + UP * 0.15,LEFT * 0.2 + UP * 0.15,fill_color=BLACK,color=BLACK,fill_opacity=1,stroke_width=stroke_width/2)
            self.lid.rotate(PI / 8)
            self.lid.shift(0.09 * UP)
            if (self.side==LEFT).all():
                self.lid.flip(UP)
            self.eye.add(self.lid)
        self.add(self.eye.shift(self.side*0.3 + UP*0.2))

    def look_at(self, gaze_direction, t=1):
        self.iris.move_to(self.sclera.get_center() + 0.05 * gaze_direction)

class Arm(RoundedRectangle):
    def __init__(
        self,
        stroke_width=6,
        color=COLORS['blue'],
        corner_radius=0.24999,
        **kwargs,
    ):
        self.corner_radius = corner_radius
        super().__init__(
            width=0.5,
            height=1.9,
            corner_radius=self.corner_radius,
            color=BLACK,
            fill_color=color,
            fill_opacity=1,
            stroke_width=stroke_width,
            **kwargs,
        )

class Character(VMobject):
    def __init__(
            self, 
            stroke_width=6, 
            color=COLORS['blue'], 
            gaze_direction=ORIGIN,
            flip_light = {'right': False, 'left' : False},
            emotion=None,
            eye_color=BLACK,
            letter=''
    ):
        super().__init__()
        self.stroke_width = stroke_width
        self.color = color
        self.head = Circle(radius=0.8, fill_color=color, stroke_color=BLACK, fill_opacity=1,stroke_width=stroke_width)
        self.body = RoundedRectangle(width=1.7, height=2.5, corner_radius=0.5, color=BLACK, fill_color=self.color, fill_opacity=1, stroke_width=stroke_width).next_to(self.head, DOWN, buff=0.1)
        self.right_arm = Arm(color=color, stroke_width=stroke_width).next_to(self.body, RIGHT, buff=0).shift(UP*.2)
        self.left_arm = Arm(color=color, stroke_width=stroke_width).next_to(self.body, LEFT, buff=0).shift(UP*.2)
        self.right_eye = Eye(side=RIGHT, flip_light=flip_light['right'], emotion=emotion, color=eye_color, stroke_width=stroke_width)
        self.left_eye = Eye(side=LEFT, flip_light=flip_light['left'], emotion=emotion, color=eye_color, stroke_width=stroke_width)
        self.letter = Tex(r'\textbf{' + letter + '}', font_size=100, fill_color=BLACK).move_to(self.body.get_center())
        self.closed_right_eye = self.right_eye.copy().scale([1,0.2,1]).set_opacity(0)
        self.closed_left_eye = self.left_eye.copy().scale([1,0.2,1]).set_opacity(0)
        self.happy_right_eye = Arc(stroke_width=1.5*stroke_width, color=BLACK, angle=PI*4/6, start_angle=PI/6, arc_center=self.right_eye.get_center()+.2*DOWN, radius=0.4).scale([0.5,1,1]).set_stroke(opacity=0)
        self.happy_left_eye = Arc(stroke_width=1.5*stroke_width, color=BLACK, angle=PI*4/6, start_angle=PI/6, arc_center=self.left_eye.get_center()+.2*DOWN, radius=0.4).scale([0.5,1,1]).set_stroke(opacity=0)
        self.right_shoulder = Dot().move_to(self.right_arm.get_center() + (self.right_arm.get_height() - self.right_arm.corner_radius) * UP/2).set_opacity(0)
        self.left_shoulder = Dot().move_to(self.left_arm.get_center() + (self.left_arm.get_height() - self.left_arm.corner_radius) * UP/2).set_opacity(0)
        self.look_at(gaze_direction)
        self.shadow =  Ellipse(width=1.7, height=0.35, fill_color=BLACK, fill_opacity=0.35, stroke_width=0).next_to(self.body, DOWN, buff=0.2)
        self.head.add(
            self.left_eye,
            self.right_eye,
            self.closed_left_eye,
            self.closed_right_eye,
            self.happy_left_eye,
            self.happy_right_eye,
        )
        self.add(
            self.head,
            self.body,
            self.letter,
            self.left_arm,
            self.right_arm,
            self.left_shoulder,
            self.right_shoulder,
            self.shadow,
        )
        
    def look_at(self, gaze_direction):
        self.right_eye.look_at(gaze_direction)
        self.left_eye.look_at(gaze_direction)

class Caption(VMobject):
    def __init__(
            self, 
            start=ORIGIN,
            stroke_width=6, 
            content=Text('Hello world', fill_color=BLACK),
            is_thought=False,
            margin=(.5,.7),
            direction=DOWN,
    ):
        super().__init__()
        self.content = content
        self.start = start
        self.direction = direction/np.linalg.norm(direction)
        self.bubble = RoundedRectangle(width=self.content.get_width() + margin[0], height=self.content.get_height() + margin[1], corner_radius=0.3)
        self.speech_pointer = Triangle().scale(.35).rotate(np.arctan2(self.direction[1], self.direction[0]) - PI/2)
        self.thought_pointer = VGroup(Circle(radius=.2), Circle(radius=0.15).shift(0.2*self.direction))
        if (direction==UP).all() or (direction==DOWN).all() or (direction==LEFT).all() or (direction==RIGHT).all():
            buff, thought_buff = -0.15, -0.21
        else:
            buff, thought_buff = -0.45, -0.35
        for p,b in [(self.speech_pointer, buff), (self.thought_pointer, thought_buff)]:
            p.next_to(self.bubble, direction, buff=b)
        
        if is_thought:
            self.pointer = [self.thought_pointer[0], self.thought_pointer[1]]
        else:
            self.pointer = [self.speech_pointer]
        self.caption = Union(*self.pointer, self.bubble).set_style(stroke_color=BLACK, fill_color=WHITE, stroke_width=stroke_width, fill_opacity=1)
        self.content.move_to(self.bubble.get_center())
        self.add(self.caption, self.content)
        self.put_at_start(start)

    def put_at_start(self, start):
        translation = start - self.speech_pointer.get_vertices()[0]
        self.shift(translation)

class HeadCaption(Caption):
    def __init__(
            self, 
            character,
            start = UP,
            stroke_width=6,
            **kwargs
    ):
        self._character = character
        self._start_direction = start / np.linalg.norm(start)
        self._stroke_width = stroke_width
        # Compute initial position as before
        initial_start = self.get_start(character, start, stroke_width)
        super().__init__(start=initial_start, stroke_width=stroke_width, **kwargs)

    def get_start(self, character, start=UP, stroke_width=6):
        return character.head.get_center() + start / np.linalg.norm(start) * (character.head.get_width() / 2 + stroke_width / 75)

    def attach_to_character(self):
        """Call this after adding the caption to the scene to make it follow the character."""
        def _follow(mob, dt):
            new_start = self.get_start(self._character, self._start_direction, self._stroke_width)
            mob.put_at_start(new_start)
        self.add_updater(_follow)
        return self

class Teacher(Character):
    def __init__(self, stroke_width=6, color=COLORS['purple'], *args, **kwargs):
        super().__init__(stroke_width=stroke_width, color=color, *args, **kwargs)
        self.right_eye.sclera.become(Square(fill_opacity=1, fill_color=WHITE, stroke_color=BLACK, stroke_width=stroke_width, side_length=self.right_eye.sclera.get_width()).move_to(self.right_eye.sclera.get_center()))
        self.left_eye.sclera.become(Square(fill_opacity=1, fill_color=WHITE, stroke_color=BLACK, stroke_width=stroke_width, side_length=self.left_eye.sclera.get_width()).move_to(self.left_eye.sclera.get_center()))
        self.left_eye.add(Line(self.right_eye.sclera.get_left(), self.left_eye.sclera.get_right(), stroke_color=BLACK, stroke_width=stroke_width))    

class AliceBob(VMobject):
    def __init__(
            self, 
            stroke_width=6, 
            position=(LEFT*2, RIGHT*2),
            color=(COLORS['blue'], COLORS['red']),
            gaze_direction=(RIGHT, LEFT),
            flip_light = ({'right': False, 'left' : False}, {'right': False, 'left' : False}),
            emotion=(None, None),
            eye_color=(BLACK, BLACK),
            letter = ('A', 'B'),
    ):
        super().__init__()
        character_params = {
            'color': color,
            'gaze_direction': gaze_direction,
            'flip_light': flip_light,
            'emotion': emotion,
            'eye_color': eye_color,
            'letter': letter,
        }
        self.alice, self.bob = [
            Character(stroke_width=stroke_width, **{kw: p[i] for kw,p in character_params.items()}).move_to(position[i])
            for i in range(2)
        ]
        self.add(self.alice, self.bob)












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
            crown = Crown(stroke_width=stroke_width).make().scale(.4).shift(1.1*UP)
        else:
            crown = None
        
        if 'laurels' in kwargs:
            laurels = Laurels(stroke_width=stroke_width).make()
        else:
            laurels=None
        self.prefix_attributes = [
            stick_tip, stick, crown, laurels
            ]
        self.suffix_attributes = [
            Cloud(stroke_width=stroke_width).make().shift(4.3*DOWN), 
        ]

class Musician(Character):
    def __init__(self, *args, **kwargs):
        stroke_width = kwargs["stroke_width"]

        super().__init__(*args, **kwargs)

        self.suffix_attributes = [Headphones(stroke_width=stroke_width).make().scale(.4).shift(.6*DOWN), MisicalNote(stroke_width=stroke_width).make().scale(.4).shift(-.5*DOWN)]


try:
    from manim import *
except:
    from manimlib import *

class Railcar:
    def __init__(self, stroke_width, color="#94AEBB"):
        self.car = Rectangle(width=4, height=4, color=BLACK, fill_color="#C6BAA2", stroke_width=stroke_width, fill_opacity=1)
        c = Rectangle(width=.4, height=4/3, color=BLACK, fill_color="#83584F", stroke_width=stroke_width, fill_opacity=1)
        self.c = VGroup(*[c.copy().shift(i*.4*LEFT) for i in range(10)]).move_to(ORIGIN).shift(4/3*DOWN)
        self.roof = Rectangle(width=4.4, height=.3, color=BLACK, fill_color="#636363", stroke_width=stroke_width, fill_opacity=1).shift(-2*DOWN)
        self.window = Rectangle(width=4/3, height=.25*4, color=BLACK, fill_color=color, stroke_width=stroke_width, fill_opacity=1).shift(-.2*DOWN)
        self.wheel = Wheel().make().scale(.7).shift(2*DOWN)
    def make(self):
        return VGroup(self.car, self.c, self.roof, self.window.copy().shift(LEFT),  self.window.copy().shift(-LEFT), self.wheel.copy().shift(LEFT), self.wheel.copy().shift(-LEFT))
    
class Wheel:
    def __init__(self, color="#777777"):
        epsilon = .17
        self.wheel = VGroup(
                    Circle(radius=1.2, fill_opacity=1, fill_color=BLACK, stroke_width=0), 
                    Circle(radius=.7,  fill_opacity=1, fill_color=color, stroke_width=0),
                    Circle(radius=3*epsilon, fill_opacity=1, fill_color=BLACK, stroke_width=0)
                    )
    def make(self):
        return self.wheel
    
class Glass:
    def __init__(self, color="#777777", stroke_width=6):
        self.g = VGroup(
                    Circle(radius=1, stroke_width=stroke_width, color=color), 
                    Circle(radius=1.4, stroke_width=stroke_width, color=color).shift([0,0,4]),
                    Line([-1.4,0,4], [-1,0,0], stroke_width=stroke_width, color=color),
                    Line([1.4,0,4], [1,0,0], stroke_width=stroke_width, color=color),
                    Polygon([-1.4,0,4], [1.4,0,4],  [1,0,0],[-1,0,0], stroke_width=0).set_fill("#24A4A8", 0.1),
                    Arc(radius=1, angle=-PI, stroke_width=0).set_fill("#24A4A8", 0.1),
                    Arc(radius=1.4, angle=PI, stroke_width=0).shift([0,0,4]).set_fill("#24A4A8", 0.1),
                    )
    def make(self):
        return self.g
    
class Seed:
    def __init__(self, color="#695633", stroke_width=6):
        self.s = Circle(radius=1.4, stroke_width=stroke_width, fill_color=color, fill_opacity=1, color=BLACK).scale([.2,0.08,0])

    def make(self):
        return self.s
        
class Scooter:
    def __init__(self, color="#E24A4A", stroke_width=6):
        epsilon = .17
        l = 2
        self.wheel1 = Wheel().make().move_to([-1 + epsilon-1.5*l, 2 + epsilon/2 -2*l, 0])
        self.wheel0 = self.wheel1.copy().move_to([-1 + epsilon + l, 2 + epsilon/2 -2*l, 0])
        self.body = VGroup(
            Rectangle(width=2*l, height=.5, color=BLACK, stroke_width=stroke_width, fill_color=color, fill_opacity=1).move_to(self.wheel1.get_center()).shift(.25*UP + l*RIGHT),
            Polygon([-1 + epsilon-.8*l, 2 + epsilon/2 -2*l, 0], [-.8 + epsilon-1*l, 2 + epsilon/2 -1*l, 0], [-.8 + epsilon-2*l, 2 + epsilon/2 -1*l, 0], [-1 + epsilon-2.2*l, 2 + epsilon/2 -2*l, 0], fill_opacity=1, color=BLACK, fill_color=color, stroke_width=stroke_width),
            Rectangle(width=l, height=.5, color=BLACK, stroke_width=stroke_width, fill_color=BLACK, fill_opacity=1).move_to([-.8 + epsilon-1.5*l, 2 + epsilon/2 -1*l, 0]),
            Triangle(fill_opacity=1, fill_color=color, stroke_width=stroke_width, color=BLACK).scale(.8).rotate(-PI/6).shift(UP*1.2+RIGHT/2),
            Polygon([0,0,0], [-1, 2,0], [-1 + 2*epsilon, 2 + epsilon, 0], [-1 + 2*epsilon + l, 2 + epsilon -2*l, 0], [0, 2 + epsilon -2*l, 0], fill_opacity=1, color=BLACK, fill_color=color, stroke_width=stroke_width),
            Circle(radius=.4, fill_opacity=1, color=BLACK, fill_color=color, stroke_width=stroke_width).move_to([-1,2,0]),
            Sector(angle=PI,arc_center=self.wheel0.get_center() ,radius=1.3, color=BLACK, stroke_width=stroke_width, fill_color=color, fill_opacity=1).rotate(PI/6, about_point=self.wheel0.get_center()),
            Sector(angle=PI,arc_center=self.wheel1.get_center() ,radius=1.3, color=BLACK, stroke_width=stroke_width, fill_color=color, fill_opacity=1)
            )
        
    def make(self):
        return VGroup(self.wheel0, self.wheel1, self.body).scale(.35)

class Raft:
    def __init__(self, color="#976417", stroke_width=6):
        self.hull = Rectangle(width=2.5, height=.5, color=BLACK, stroke_width=stroke_width, fill_color=color, fill_opacity=1)
        self.mast = Rectangle(width=.25, height=1.5, color=BLACK, stroke_width=stroke_width, fill_color=color, fill_opacity=1).shift(UP)
        self.sail = Polygon([0,0,0],[.8,0,0],[0,1.2,0],fill_color=WHITE, fill_opacity=1, color=BLACK, stroke_width=stroke_width).shift(UP*.4+RIGHT*.3)
    
    def make(self):
        return VGroup(self.hull, self.mast,  self.sail).scale(.9)

class ArrowedArc:
    def __init__(self, source, target, radius, color=WHITE, stroke_width=6, flip_t=0):
        self.source = source
        self.target = target
        self.radius = radius
        self.color = color
        self.stroke_width = stroke_width
        self.flip_t = flip_t

        self.line = ArcBetweenPoints(
            source,
            target,
            radius = self.radius,
            stroke_width=stroke_width,
            color=color
        )

        self.tot_len = int(self.line.angle * self.radius) + 2
        self.range = np.linspace(self.line.stop_angle() - self.line.angle + self.line.angle/self.tot_len, self.line.stop_angle(), self.tot_len)
        self.points = [self.line.get_arc_center() + self.line.radius * np.array([np.cos(theta), np.sin(theta), 0]) for theta in self.range]
        self.v = [np.array([np.cos(theta-PI/2), np.sin(theta-PI/2), 0]) for theta in self.range]
        
    def make(self):
        self.triangles = [(
            Triangle(fill_color = self.color, fill_opacity=1, stroke_width=0)
            .flip(LEFT*self.flip_t)
            .move_to(p-v*.05)
            .scale(.02 * self.stroke_width)
            .rotate(-PI/2 + np.arctan2(v[1], v[0]))
        ) for p, v in zip(self.points, self.v)]
        return VGroup(self.line, *self.triangles)
    
class ArrowedLine(ArrowedArc):
    def __init__(self, source, target, color="#E24A4A", stroke_width=6, flip_t=0):
        self.source = source
        self.target = target
        self.color = color
        self.stroke_width = stroke_width
        self.flip_t = flip_t

        self.line = Line(
            self.source,
            self.target,
            stroke_width=stroke_width,
            color = color
        )
        self.tot_len = int(np.linalg.norm(target - source)) + 2
        v = (target - source) / self.tot_len
        self.points = np.linspace(source + v, target, self.tot_len)
        self.v = 0*self.points + v

class Cross:
    cross = VGroup(
    Line((UP+LEFT)/2, (DOWN+RIGHT)/2),
    Line((UP+RIGHT)/2, (DOWN+LEFT)/2)
    )
    def make(self):
        return self.cross

class CircleArea:
    def __init__(
        self,
        radius,
        inner_color = "#4CAF50",
        outer_color = "#E8EB45",
        stroke_width = 6,
        pattern = None,
        pattern_step = .5,
    ):
        self.radius = radius

        self.outer = Circle(
            radius=max(self.radius, stroke_width/17),
            fill_color=outer_color,
            fill_opacity=1,
            stroke_width=stroke_width,
            color=BLACK
        )

        self.inner = ParametricFunction(
            lambda t: np.array([
                self.radius * (1-1/8) * np.cos(t) + self.radius/10 * np.cos(t*2)**2,
                self.radius * (1-1/8) * np.sin(t) + self.radius/10 * np.sin(t*4)**2,
                0
            ]),
            t_range=(0, TAU),
            stroke_width = 0,
            fill_color = inner_color,
            fill_opacity=1
        ).rotate(PI/4).shift(.15 * self.radius * LEFT / 4)

        self.dots = None
        if pattern is not None:
            self.dots = VGroup(*[
                Intersection(pattern.copy().move_to([
                    x, y, 0
                ]), self.inner).set_stroke(pattern.stroke_color, 0).set_fill(pattern.fill_color, 1)
                for x in np.arange(-self.radius, self.radius, pattern_step)
                for y in np.arange(-self.radius, self.radius, pattern_step)
            ])

    def make(self):
        return VGroup(
            *[x for x in (self.outer, self.inner, self.dots) if x]
        )

class ChessBoard:
    def __init__(self, light_color, dark_color, square_size, stroke_width=6, board_size=(10,10)):
        self.squares = VGroup()
        self.positions_to_squares = {}
        for row in range(board_size[0]):
            for col in range(board_size[1]):
                color = light_color if (row + col) % 2 == 0 else dark_color
                square = Square(
                    side_length=square_size,
                    fill_color=color,
                    fill_opacity=1,
                    stroke_color=BLACK,
                    stroke_width=stroke_width
                )
                square.move_to(
                    RIGHT * (col - (board_size[1] / 2 - 0.5)) * square_size +
                    UP * (row - (board_size[0] / 2 - 0.5)) * square_size
                )
                self.squares.add(square)
                self.positions_to_squares[(col, row)] = square

        self.border = SurroundingRectangle(
            self.squares, color=BLACK, stroke_width=stroke_width, buff=0
        )

    def make(self):
        return VGroup(self.squares, self.border)
    
class Pawn:
    def __init__(self, color=WHITE, stroke_width=6):
        self.head = Circle(
            radius=0.12, fill_color=color, fill_opacity=1, stroke_color=BLACK, stroke_width=stroke_width
        )
        # Body as a sector pointing down
        angle = PI/4
        self.body = Sector(
            radius=0.47, angle=angle, start_angle=-PI/2 - angle/2, 
            fill_color=color, fill_opacity=1, stroke_color=BLACK, stroke_width=stroke_width
        )
        self.foot = Sector(
            radius=0.6, angle=angle, start_angle=-PI/2 - angle/2,  
            fill_color=color, fill_opacity=1, stroke_color=BLACK, stroke_width=stroke_width
        )
    def make(self):
        return VGroup(self.foot, self.body,  self.head)
    
class Bubble:
    def __init__(self, direction, text_str='', is_math=False, is_thought=False, stroke_width=6, width=1.5, height=1, **kwargs):
        self.bubble = RoundedRectangle(width=width, height=height, corner_radius=0.3, color=BLACK, fill_color=WHITE, stroke_width=stroke_width, fill_opacity=1)
        if not is_thought:
            self.pointer_border = Triangle(fill_color=WHITE, fill_opacity=1, color=BLACK, stroke_width=2*stroke_width).scale(.3).rotate(PI).next_to(self.bubble, DOWN, buff=-0.1)
            self.pointer = Triangle(fill_color=WHITE, fill_opacity=1, stroke_width=0).scale(.3).rotate(PI).next_to(self.bubble, DOWN, buff=-0.1)
        else:
            self.pointer_border = Circle(
                radius=0.15,
                color=BLACK,
                fill_color=WHITE,
                fill_opacity=1,
                stroke_width=2*stroke_width
            ).next_to(self.bubble, DOWN+direction, buff=-0.18)
            self.pointer = Circle(
                radius=0.15,
                fill_color=WHITE,
                fill_opacity=1,
                stroke_width=0
            ).move_to(self.pointer_border.get_center())
        if is_math:
            self.bubble_text = Tex('$'+text_str+'$', color=BLACK, **kwargs)
        else:    
            self.bubble_text = Text(text_str, color=BLACK, **kwargs).move_to(self.bubble.get_center())
    def make(self):
        return VGroup(self.pointer_border, self.bubble, self.pointer, self.bubble_text)

class Treasure:
    def __init__(self, color="#753E19", stroke_width=6):
        self.chest = VGroup(
            Rectangle(width=2.39, height=2.4, color=BLACK, stroke_width=2*stroke_width, fill_opacity=0).shift(1.17*DOWN),
            Sector(angle=PI ,radius=1.2, color=BLACK, stroke_width=2*stroke_width, fill_opacity=0),
            Rectangle(width=2.39, height=2.4, stroke_width=0, fill_color="#727272", fill_opacity=1).shift(1.17*DOWN),
            Sector(angle=PI ,radius=1.2, stroke_width=0).set_fill("#727272", 1),
            Rectangle(width=2, height=2, color=BLACK, stroke_width=stroke_width, fill_color=color, fill_opacity=1).shift(1.24*DOWN),
            Sector(angle=PI ,radius=1, color=BLACK, stroke_width=stroke_width).set_fill(color, 1),
        )

        self.lock = VGroup(
            Triangle(fill_opacity=1, fill_color=BLACK, stroke_width=0, color=BLACK).scale(.3).shift(DOWN),
            Circle(radius=.2, fill_opacity=1, fill_color=BLACK, stroke_width=0).shift(.6*DOWN)
        )
    def make(self):
        return VGroup(self.chest, self.lock)    

class Headphones:
    def __init__(self, color="#575757", stroke_width=6):
        self.headphones = VGroup(
            AnnularSector(
            inner_radius=2.4,
            outer_radius=2.8,
            angle=PI,
            start_angle=0,
            fill_opacity=1,
            fill_color=color,
            stroke_width=stroke_width,
            color=BLACK,
            ).shift(UP),
            RoundedRectangle(corner_radius=0.5, width=1.7, height=3, color=BLACK, fill_color=color, fill_opacity=1, stroke_width=stroke_width).shift(2.7*LEFT),
            RoundedRectangle(corner_radius=0.5, width=1.7, height=3, color=BLACK, fill_color=color, fill_opacity=1, stroke_width=stroke_width).shift(2.7*RIGHT),
            Line([4,0,0], [5,0,0], stroke_width=stroke_width, color=BLACK),
            Line([4,1,0], [5,2,0], stroke_width=stroke_width, color=BLACK),
            Line([4,-1,0], [5,-2,0], stroke_width=stroke_width, color=BLACK),
            Line([-4,0,0], [-5,0,0], stroke_width=stroke_width, color=BLACK),
            Line([-4,1,0], [-5,2,0], stroke_width=stroke_width, color=BLACK),
            Line([-4,-1,0], [-5,-2,0], stroke_width=stroke_width, color=BLACK),
        )
    def make(self):
        return self.headphones 

class Door:
    def __init__(self, width, height,radius=.2, color="#575757", stroke_width=6, lock=True):
        self.body = VGroup(
            RoundedRectangle(corner_radius=0.05, width=width, height=height, color=BLACK, fill_color=color, fill_opacity=1, stroke_width=stroke_width),
            RoundedRectangle(corner_radius=0.05, width=width*.5, height=height*.8, color=BLACK, fill_color=BLACK, fill_opacity=.4, stroke_width=0),
        )
        if lock:
            self.lock = VGroup(
                Circle(radius=radius, fill_opacity=1, fill_color=BLACK, stroke_width=0).shift(.4*LEFT)
            )
        else:
            self.lock = VGroup()
    def make(self):
        return VGroup(self.body, self.lock)    
    
class Elevator:
    def __init__(self, stroke_width=6):
        self.p= Dot()
        self.d = VGroup(Door(stroke_width=stroke_width, width=2, height=4, lock=False).make(),
        Door(stroke_width=stroke_width, width=2, height=4, lock=False).make().shift(2*RIGHT))

        self.t = RoundedRectangle(corner_radius=0.05, width=4, height=2, stroke_width=stroke_width, fill_color="#5F3D3D", fill_opacity=1, color=BLACK).shift(RIGHT+2*UP+[0,0,-1]).rotate(PI/2, RIGHT)
        self.s = RoundedRectangle(corner_radius=0.05, width=2, height=4, stroke_width=stroke_width, fill_color="#383636", fill_opacity=1, color=BLACK).shift(-RIGHT+[0,0,-1]).rotate(PI/2, UP)
        f = RoundedRectangle(corner_radius=0.05, width=2, height=2, stroke_width=stroke_width, fill_color="#C5C5C5", fill_opacity=1, color=BLACK).move_to(ORIGIN).shift([-3,0,-1]).rotate(PI/2, UP)
        g = RoundedRectangle(corner_radius=0.05, width=4, height=2, stroke_width=stroke_width, fill_color="#313030", fill_opacity=1, color=BLACK).shift([0,0,-2])
        self.floors = VGroup(
            f.copy().shift(-10*UP),
            f.copy().shift(-8*UP),
            f.copy().shift(-6*UP),
            f.copy().shift(-4*UP),
            f.copy().shift(-2*UP),
            f.copy(),
            f.copy().shift(2*UP),
            f.copy().shift(4*UP),
            f.copy().shift(6*UP),
        )
        self.rears = VGroup(
            g.copy().shift(-10*UP),
            g.copy().shift(-8*UP),
            g.copy().shift(-6*UP),
            g.copy().shift(-4*UP),
            g.copy().shift(-2*UP),
            g.copy(),
            g.copy().shift(2*UP),
            g.copy().shift(4*UP),
            g.copy().shift(6*UP),
        )

    def make(self):
        return VGroup(
            self.floors.copy().shift(5*RIGHT), 
            self.rears, 
            VGroup(self.d, self.t, self.s).shift(LEFT), 
            self.floors.copy().shift([-1,0,0]), 
            self.floors.copy().rotate(PI/2, UP).shift([0,0,1]), 
            self.floors.copy().rotate(PI/2, UP).shift([0,0,1]).shift(6*RIGHT), 
            self.p).rotate(PI/4, UP).rotate(PI/8, RIGHT)    
    
class Truck:
    def __init__(self, color="#E24A4A", stroke_width=6):
        self.wheel0 =  VGroup(Wheel().make(), VMobject().set_stroke(BLACK, 2*stroke_width).set_points_as_corners(np.array([[0,0,0],[1,1,0],[2,1,0],[3,0,0]])).scale(.9).move_to(ORIGIN).shift(UP))
        self.wheel1 = self.wheel0.copy().shift(3*LEFT)
        self.wheel2 = self.wheel1.copy().shift(9*LEFT)
        self.glass = Polygon([-2.95,-1,0], [1,-1,0], [1,1,0], [-1.55,1,0] , color=BLACK, fill_color="#000000", fill_opacity=1, stroke_width=0).shift(LEFT*10+5*UP)
        self.body = VGroup(
            RoundedRectangle(width=16, corner_radius=.2, height=1, color=BLACK, fill_color="#353333", fill_opacity=1, stroke_width=stroke_width).shift(LEFT*.5),
            Polygon([-2.,6,0], [-4.5,2.5,0], [-4.5,0,0], [-3.9,0,0],[-2.8,1.1,0],[-1.8,1.1,0],[-.7,0,0],[1,0,0],[1,6,0], color=BLACK, fill_color=color, fill_opacity=1, stroke_width=stroke_width).shift(4.7*LEFT+.7*DOWN)
        ).shift(UP + 5*LEFT)
        self.tank = VGroup(
            RoundedRectangle(width=11, corner_radius=2, height=5, color=BLACK, fill_color="#575757", fill_opacity=1, stroke_width=0),
            RoundedRectangle(width=11, corner_radius=1.5, height=3.5, color=BLACK, fill_color="#8A8A8A", fill_opacity=1, stroke_width=0),
            RoundedRectangle(width=11, corner_radius=1, height=2, color=BLACK, fill_color="#C7C7C7", fill_opacity=1, stroke_width=0),
            RoundedRectangle(width=11, corner_radius=2, height=5, color=BLACK,fill_opacity=0, stroke_width=stroke_width),
        ).shift(4*UP+3*LEFT)
    def make(self):
        return VGroup(self.body, self.tank, self.wheel0, self.wheel1, self.wheel2, self.glass).scale(.5).move_to(ORIGIN)    
    
class Road:
    def __init__(self, color="#777777", stroke_width=6, width=17, height=2.3, dash_denom=17):
        self.road = Rectangle(width=width, height=height, fill_color=color, stroke_width=stroke_width, color=BLACK, fill_opacity=1)
        self.line = DashedLine(6.*LEFT*width/dash_denom, 6.*RIGHT*width/dash_denom, dash_length=.5, stroke_width=stroke_width)
    def make(self):
        return VGroup(self.road, self.line)   
    
class Barrel:
    def __init__(self, color="#2887B3", stroke_width=6, h=3, r=1):
        self.barrel = VGroup(
            Circle(radius=r, fill_color=color, background_stroke_width=2*stroke_width, color=BLACK, fill_opacity=1, stroke_width=0),
            Rectangle(width=2*r, height=h/1.1, fill_color=color, background_stroke_width=2*stroke_width, color=BLACK, fill_opacity=1, stroke_width=0).rotate(PI/2, axis=RIGHT).shift([0,0,h/2]),
            Circle(radius=r, fill_color=color, color=BLACK, background_stroke_width=0, fill_opacity=1, stroke_width=0),
            Circle(radius=r, fill_color=color, color=BLACK, background_stroke_width=2*stroke_width, fill_opacity=1, stroke_width=0).shift([0,0,h/2]),
            Rectangle(width=2*r, height=h/2/1.1, fill_color=color, background_stroke_width=0, color=BLACK, fill_opacity=1, stroke_width=0).rotate(PI/2, axis=RIGHT).shift([0,0,h/2 + h/4]),
            Circle(radius=r, fill_color=color, background_stroke_width=2*stroke_width, color=BLACK, fill_opacity=1, stroke_width=0).shift([0,0,h]),
                      )
    def make(self):
        return self.barrel.scale(.8).rotate(PI/4, axis=LEFT)  
    
class House:
    def __init__(self, color="#b69b6d", color_shadow ="#6a5536", stroke_width=6, h=3, r=1):
        self.roof = Polygon([0,0,0], [1,1,0], [1,1,1.5], [0,0,1.5], fill_color="#8b5f34", fill_opacity=1, stroke_width=stroke_width, color=BLACK).round_corners(radius=.05)
        self.roof_shadow = Polygon([0,0,0], [1,1,0], [2,0,0], fill_color="#503719", fill_opacity=1, stroke_width=stroke_width, color=BLACK).round_corners(radius=.05)
        self.roof_shadow2 = Polygon([2,0,0], [1,1,0], [1,1,1.5], [2,0,1.5], fill_color=BLACK, fill_opacity=1, stroke_width=6, color=BLACK).round_corners(radius=.4)
        self.wall = Polygon([0,0,0], [0,-1.5,0], [0,-1.5,1.5], [0,0,1.5], fill_color=color, fill_opacity=1, stroke_width=stroke_width, color=BLACK).round_corners(radius=.05)
        self.wall_shadow = Polygon([0,0,0], [2,0,0], [2,-1.5,0], [0,-1.5,0], fill_color=color_shadow, fill_opacity=1, stroke_width=stroke_width, color=BLACK).round_corners(radius=.05)
        self.window = Polygon([0,0-.5,0+.5], [0,-1.5+.5,0+.5], [0,-1.5+.5,1.5-.5], [0,0-.5,1.5-.5], fill_color=BLACK, fill_opacity=1, stroke_width=stroke_width, color=BLACK)
        self.door = Door(radius=.1, width=1, height=2.5).make().shift(RIGHT+.88*DOWN).scale(.5)
    def make(self):
        return VGroup(self.wall, self.wall_shadow, self.roof_shadow,self.roof_shadow2, self.roof, self.window, self.door).rotate(-PI/8, axis=UP).rotate(PI/8).rotate(PI/4, axis=LEFT-UP)

class Die:
    def __init__(self, faces, angle=PI/4, stroke_width=6):
        self.angle = angle
        dot = Dot(color=BLACK, stroke_width=stroke_width)
        square = Square(fill_color="#ffffff", fill_opacity=1, stroke_width=stroke_width, color=BLACK).round_corners(radius=.05)
        
        def face(i):
            if i == 1:
                return VGroup(dot.copy()).move_to(ORIGIN)
            if i == 2:
                return VGroup(dot.copy(), dot.copy().shift(UP+LEFT)).move_to(ORIGIN)
            if i == 3:
                return VGroup(dot.copy(), dot.copy().shift(UP/2+LEFT/2), dot.copy().shift(UP+LEFT)).move_to(ORIGIN)
            if i == 4:
                return VGroup(dot.copy(), dot.copy().shift(UP+LEFT), dot.copy().shift(LEFT), dot.copy().shift(UP)).move_to(ORIGIN)                 
            if i == 5:
                return VGroup(dot.copy(),dot.copy().shift(UP/2+LEFT/2), dot.copy().shift(UP+LEFT), dot.copy().shift(LEFT), dot.copy().shift(UP)).move_to(ORIGIN)
            if i == 6:
                return VGroup(dot.copy(), dot.copy().shift(UP+LEFT), dot.copy().shift(LEFT), dot.copy().shift(UP), dot.copy().shift(UP/2), dot.copy().shift(UP/2+LEFT)).move_to(ORIGIN)

        self.faces = []
        self.faces.append(VGroup(square.copy(), face(faces[0])))
        self.faces.append(VGroup(square.copy(), face(faces[1])).shift(LEFT+[0,0,-1]).rotate(PI/2, UP))
        self.faces.append(VGroup(square.copy(), face(faces[2])).shift(UP+[0,0,-1]).rotate(PI/2, LEFT))
            
    def make(self):
        return VGroup(*self.faces).scale(.5).rotate(self.angle, UP).rotate(PI/4, RIGHT)

class Ticket:
    def __init__(self, color="#ddd0b8", text_str='c_i,~p_i',stroke_width=6, width=2.5):
        t = Rectangle(width=width, height=1)
        self.ticket = Difference(Difference(t, Circle(radius=.2).shift(RIGHT*width/2)), Circle(radius=.2).shift(LEFT*width/2)).set_fill(color, 1).set_stroke(BLACK, stroke_width)
        self.line1 = DashedLine([0,.4,0], [0,-.4,0], stroke_width=stroke_width/1.7, color=BLACK, dash_length=0.08, dashed_ratio=0.55).shift(LEFT*.6*width/2)
        self.line2 = DashedLine([0,.4,0], [0,-.4,0], stroke_width=stroke_width/1.7, color=BLACK, dash_length=0.08, dashed_ratio=0.55).shift(RIGHT*.6*width/2)
        self.text = MathTex(text_str, color=BLACK)

    def make(self):
        return VGroup(self.ticket, self.line1, self.line2, self.text)

class Cash:
    def __init__(self, text_str='$',stroke_width=6, width=2.5):
        self.note = VGroup(
            Rectangle(width=width, height=1, fill_color="#087a21", color=BLACK, fill_opacity=1, stroke_width=stroke_width),
            Rectangle(width=width-0.4, height=1-0.4, fill_color="#62af73", color=BLACK, fill_opacity=1, stroke_width=0),
        )
        self.text = Text(text_str, color=BLACK, weight=BOLD)

    def make(self):
        return VGroup(self.note, self.text)

class Tree:
    def __init__(self,stroke_width=6):
        self.trunk = Rectangle(width=.5, height=4, color=BLACK, fill_color="#7f4016", fill_opacity=1, stroke_width=stroke_width).shift(UP)

        leaves = [
            Circle(radius=.6, fill_opacity=1, color=BLACK, fill_color="#129123", stroke_width=2*stroke_width).shift([np.cos(i*2*PI/6), np.sin(i*2*PI/6), 0])
            for i in range(6)
        ]

        self.leaves = VGroup(*([l for l in leaves] + [l.copy().set_stroke(BLACK, 0) for l in leaves] + [leaves[0].copy().move_to(ORIGIN).set_stroke(BLACK, 0)])
        ).shift(UP*3.5)

    def make(self):
        return VGroup(self.trunk, self.leaves).shift(LEFT*4)

class Sign:
    def __init__(self, stroke_width=6):
        self.sign = VGroup(
            RoundedRectangle(width=2, corner_radius=0.25, height=2, color=BLACK, fill_color="#B09090", fill_opacity=1, stroke_width=stroke_width),
            Rectangle(width=.2, height=9, color=BLACK, fill_color="#3D3D3D", fill_opacity=1, stroke_width=stroke_width).shift(UP*.7),
            Polygon([-2,0,0],[1.5,0,0], [2,-1,0], [1.5,-2,0], [-2,-2,0], color=BLACK, fill_color="#B09090", fill_opacity=1, stroke_width=stroke_width).scale(.5).shift(5*UP).rotate(-PI/3.8, axis=UP)
        ).shift(4.6*RIGHT)

    def make(self):
        return VGroup(self.sign)

class Rack:
    def __init__(self, stroke_width=6, width=10, height=10, oppened=[35,21,39,94,62,79,88], ticket=[95,15,91,7,44,6,23]):
        self.boxes = VGroup(*[
            VGroup(
            Square(1, color=BLACK, fill_color="#746060", fill_opacity=1, stroke_width=stroke_width).round_corners(radius=.05),
            Dot(fill_color=BLACK, fill_opacity=1).scale([1,2,1])
            )
        for _ in range(width*height)])
        self.boxes.arrange_in_grid(rows=height, buff=0).shift([0,0,-1])

        self.drawers = []
        for i in range(width*height):
            if i in oppened:
                self.drawers += [
                    self.boxes.__getitem__(i).copy().rotate(PI/2, axis=UP).set_fill("#746060", 1).shift([0,0,-.25]).scale([1,1,.5]).shift(RIGHT/2),
                    Paper(stroke_width=stroke_width, label=str(ticket[oppened.index(i)])).make().move_to(self.boxes.__getitem__(i)).rotate(-PI/8, axis=LEFT).shift(UP*.5).shift([0,-.1,-.25]),
                    self.boxes.__getitem__(i).copy().shift([0,0,-.5]),
                    self.boxes.__getitem__(i).copy().rotate(PI/2, axis=UP).set_fill("#746060", 1).shift([0,0,-.25]).scale([1,1,.5]).shift(LEFT/2),
                ]
                # self.boxes.__getitem__(i).set_fill("#423737", 1)
                
        self.sides = VGroup(
            RoundedRectangle(width=2, corner_radius=0.05, height=10, color=BLACK, fill_color="#B09090", fill_opacity=1, stroke_width=stroke_width).shift(5*RIGHT).rotate(PI/2, axis=UP),
            RoundedRectangle(width=2, corner_radius=0.05, height=10, color=BLACK, fill_color="#B09090", fill_opacity=1, stroke_width=stroke_width).rotate(PI/2).shift(5*UP).rotate(PI/2, axis=RIGHT),
            RoundedRectangle(width=2, corner_radius=0.05, height=10, color=BLACK, fill_color="#B09090", fill_opacity=1, stroke_width=stroke_width).rotate(PI/2).shift(5*DOWN).rotate(PI/2, axis=RIGHT),
            RoundedRectangle(width=2, corner_radius=0.05, height=10, color=BLACK, fill_color="#B09090", fill_opacity=1, stroke_width=stroke_width).shift(5*LEFT).rotate(PI/2, axis=UP),
        )

    def make(self):
        return VGroup(self.sides, self.boxes, self.drawers)

class Paper:
    def __init__(self, stroke_width=6, width=1,height=1.4, label="0"):
        self.p = VGroup(
            Rectangle(width=width,height=height, color=BLACK, fill_color="#DDC7C7", fill_opacity=1, stroke_width=stroke_width).round_corners(radius=.05),
            MathTex(label, color=BLACK, font_size=75).shift(.3*UP)
            )

    def make(self):
        return self.p

class Clock:
    def __init__(self, stroke_width=6, number='15'):
        self.c = Circle(fill_color=WHITE, fill_opacity=1, stroke_width=2*stroke_width, color=BLACK)
        self.h = VGroup(Circle(radius=.9, fill_color=WHITE, fill_opacity=1, stroke_width=stroke_width, color=BLACK), VGroup(Line([.75*np.cos(i*2*PI/8), .75*np.sin(i*2*PI/8), 0],[.9*np.cos(i*2*PI/8), .9*np.sin(i*2*PI/8), 0], stroke_width=stroke_width, color=BLACK)for i in range(8)))

        self.p0 = RoundedRectangle(width=.7, height=.5, corner_radius=.2, fill_color=WHITE, fill_opacity=1, stroke_width=2*stroke_width, color=BLACK).shift(1.4*UP)
        self.p1 = Rectangle(width=.3, height=.7, fill_color=WHITE, fill_opacity=1, stroke_width=2*stroke_width, color=BLACK).shift(1.2*UP)
        self.t = MathTex(number, color=BLACK, font_size=100)

        self.p0_ = self.p0.copy().scale(.5).rotate(PI/4, about_point=self.c.get_center())
        self.p1_ = self.p1.copy().scale(.6).rotate(PI/4, about_point=self.c.get_center())

        self.p0__ = self.p0.copy().scale(.5).rotate(-PI/4, about_point=self.c.get_center())
        self.p1__ = self.p1.copy().scale(.6).rotate(-PI/4, about_point=self.c.get_center())

    def make(self):
        return VGroup(self.c, self.p1, self.p0, self.p0_, self.p1_,self.p0__, self.p1__, VGroup(self.c.copy().set_stroke(BLACK, 0), self.p1.copy().set_stroke(BLACK, 0), self.p0.copy().set_stroke(BLACK, 0), self.p0_.copy().set_stroke(BLACK, 0), self.p1_.copy().set_stroke(BLACK, 0), self.p0__.copy().set_stroke(BLACK, 0), self.p1__.copy().set_stroke(BLACK, 0)), self.h, self.t)

class Fire:
    def __init__(self, r, stroke_width=6):
        self.flame = lambda c: VGroup(
            Circle(radius=.48,fill_color=c, fill_opacity=1, stroke_width=2*stroke_width, color=BLACK).move_to(r.get_corner(UP+LEFT)),
            Triangle(fill_color=c, fill_opacity=1, stroke_width=2*stroke_width, color=BLACK).move_to(r.get_corner(UP+LEFT)).shift(UP).scale([.5,1,1]),
            Triangle(fill_color=c, fill_opacity=1, stroke_width=0).move_to(r.get_corner(UP+LEFT)).shift(UP).scale([.5,1,1]),
            Circle(radius=.5,fill_color=c, fill_opacity=1, stroke_width=0).move_to(r.get_corner(UP+LEFT)),
        )
        self.r = r
    def make(self):
        return VGroup(self.r, self.flame("#FFD900"), self.flame("#C90A0A").set_stroke(BLACK, 0).scale(.6, about_point=self.r.get_corner(UP+LEFT)))

class Rope:
    def __init__(self, stroke_width=6, rope_len=14, rope_width=6, color="#D9B07F"):
        f = lambda t: np.array([
                2*((t<0)*(t-np.sin(t)) - (t>=0)*(t-np.sin(t))),
                (t<0)*(rope_width-np.cos(t))-(t>=0)*(rope_width-np.cos(t)),
                0
            ])
        self.r = ParametricFunction(
            f,
            t_range=(-rope_len*TAU, rope_len*TAU, 0.1),
            stroke_width = stroke_width,
            fill_color = color,
            fill_opacity=1,
            color=BLACK,
        )
        self.r_ = VGroup(Line(
            f((i+1)*TAU),
            f(-i*TAU-1e-10),
            stroke_width=stroke_width,
            color=BLACK
        ).scale(1.1) for i in range(rope_len))
        self.b = Line(f(0),f(-1e-10),stroke_width=1.1*stroke_width,color=BLACK).scale(1.25)
        self.b_ = Line(f(-rope_len*TAU),f(rope_len*TAU),stroke_width=1.1*stroke_width,color=BLACK).scale(1.25)
    def make(self):
        return VGroup(self.r, self.r_, self.b, self.b_).move_to(ORIGIN).scale(.05)

class Cloud:
    def __init__(self, stroke_width=6, R=4, r=.25):
        f = lambda t: np.array([
                (2*R+r)*np.cos(t) - r*np.cos((R+r)/r*t),
                (R+r)*np.sin(t) - r*np.sin((R+r)/r*t),
                0
            ])
        self.r = ParametricFunction(
            f,
            t_range=(0, TAU, 0.1),
            stroke_width = stroke_width,
            fill_color = "#FFFFFF",
            fill_opacity=1,
            color=BLACK,
        )
    def make(self):
        return VGroup(self.r).move_to(ORIGIN).scale(.3)

class Crown:
    def __init__(self, stroke_width=6, color="#FFDD00"):
        self.t = Triangle(      
            stroke_width = 2*stroke_width,
            fill_color = color,
            fill_opacity=1,
            color=BLACK).scale([.5,1,1]).round_corners(radius=.05)
        self.t_ = Polygon([0,-.5,0],[1,-.5,0],[0,1,0],             
            stroke_width = 2*stroke_width,
            fill_color = color,
            fill_opacity=1,
            color=BLACK).shift(LEFT).round_corners(radius=.05)
        self.t__ = self.t_.copy().flip(UP).shift(RIGHT)
        self.c = Circle(
            radius=.2,
            stroke_width = 2*stroke_width,
            fill_color = color,
            fill_opacity=1,
            color=BLACK
        ).shift(UP*1.05)
        self.c_ = self.c.copy().shift(LEFT)
        self.c__ = self.c.copy().shift(RIGHT)
    def make(self):
        return VGroup(self.c, self.c_, self.c__, self.t, self.t_, self.t__, VGroup(self.c, self.c_, self.c__, self.t, self.t_, self.t__).copy().set_stroke(BLACK,0)).move_to(ORIGIN)
    
class Laurels:
    def __init__(self, stroke_width=6, color="#FFDD00"):
        f = lambda t: np.array([
                2*((t<0)*(t-np.sin(t)) - (t>=0)*(t-np.sin(t))),
                (t<0)*(1-np.cos(t))-(t>=0)*(1-np.cos(t)),
                0
            ])
        leave = ParametricFunction(
            f,
            t_range=(-TAU, TAU, 0.1),
            stroke_width = stroke_width,
            fill_color = "#4CAF50",
            fill_opacity=1,
            color=BLACK,
        ).scale(.2)
        self.leaves = [leave.copy().rotate(PI/2 - i*PI/8).move_to([np.cos(i*PI/8), -np.sin(i*PI/8), 0]) for i in range(-1, 10)]

    def make(self):
        return VGroup(*sorted(self.leaves,key=lambda x:-x.get_center()[1])).scale(.6).shift(UP*.5)
    
class Pizza:
    def __init__(self, stroke_width=6, radius=2.6, cut_angles=[PI*.2, PI*.25, PI*.3, PI*.7, PI*.9, PI*1.2, PI*1*4, PI*1.6, PI*1.7, PI*1.75], 
                 ham_positions=[(.3, .1, TAU*.4), (.3, .5, TAU*.6), (.3, .5, TAU*.1), (.3, .7, TAU*.8), (.2, .8, TAU*.3), (.3, .7, TAU*.5), (.3, .7, TAU*.99), (.3, .3, TAU*.9)],
                 ham2_positions=[(.2, .25, TAU*.55), (.3, .45, TAU*.8), (.3, .5, TAU*.3), (.3, .4, TAU), (.2, .4, TAU*.5), (.3, .7, TAU*.7), (.3, .7, TAU*.15), (.2, .7, TAU*.05)],
                 cheese_positions=[(.4, .1, TAU*.2), (.3, .5, TAU*.4), (.5, .5, TAU*.9), (.3, .7, TAU*.6), (.2, .8, TAU*.1), (.3, .7, TAU*.2), (.3, .7, TAU*.8), (.4, .3, TAU*.7)]):
        self.p = CircleArea(radius=radius, stroke_width=stroke_width, inner_color = "#E24A4A", outer_color = "#EB9E45").make()
        self.cheese = VGroup(CircleArea(radius=s, inner_color="#FDD0A6", outer_color="#E24A4A", stroke_width=0).make().move_to([radius * r * np.cos(a), radius * r * np.sin(a), 0]) for s,r,a in cheese_positions)
        self.ham = VGroup(Circle(radius=s, fill_color="#8E0303", fill_opacity=1, stroke_width=0).move_to([radius * r * np.cos(a), radius * r * np.sin(a), 0]) for s,r,a in ham_positions)
        self.ham2 = VGroup(CircleArea(radius=s, inner_color="#FDA6B2", outer_color="#E24A4A", stroke_width=0).make().scale([.5,1,1]).rotate(np.random.rand()*TAU).move_to([radius * r * np.cos(a), radius * r * np.sin(a), 0]) for s,r,a in ham2_positions)
        self.lines = VGroup(Line(self.p.get_center(), self.p.get_center() + [radius * np.cos(a), radius * np.sin(a), 0], stroke_width=stroke_width, color=BLACK) for a in cut_angles)
    def make(self):
        return VGroup(self.p, self.cheese, self.ham, self.ham2, self.lines)
    
class Chips:
    def __init__(self, stroke_width=6, color="#8E0303", radius=1, h=.2, k=5):
        r = []
        self.h = h
        self.k = k
        n = 50
        n_=10
        self.top = VGroup(
            Circle(radius=radius*1.02, fill_opacity=1, fill_color=color, stroke_width=stroke_width, color=BLACK),
            VGroup(Square(fill_opacity=1, fill_color=WHITE, stroke_width=0).scale(.1).rotate(angle*TAU/n_).move_to([radius*.7*np.cos(angle*TAU/n_), radius*.7*np.sin(angle*TAU/n_), 0]) for angle in range(n_))
        ).shift([0,0,k*h - h/2])    
        for angle in range(n):
            angle *= TAU/n
            r.append(Rectangle(
                width=TAU * radius/n,
                height=h,
                fill_opacity=1,
                color=color if (int(angle/(TAU/n)) % 2)==0 else WHITE,
                fill_color=color if (int(angle/(TAU/n) % 2))==0 else WHITE,
                stroke_width=2,
            ).rotate(PI/2-angle, axis=UP).move_to(
                np.array([
                    radius * np.cos(angle),
                    0,
                    radius * np.sin(angle),
                ])
            )) 
        self.chip = VGroup(Circle(radius=radius, fill_opacity=1, fill_color=color, stroke_width=2*stroke_width, color=BLACK).shift([0,0,-h/2]),VGroup(*sorted(r, key=lambda x:-x.get_center()[0])).rotate(PI/2, axis=LEFT))

    def make(self):
        return VGroup(*[self.chip.copy().shift([0,0,self.h*k_]).rotate(np.random.rand()*TAU) for k_ in range(self.k)], self.top)

class WeighingScale:
    def __init__(self, stroke_width=6, angle=PI/20, plateau_l=6, color="#FF8C00"):
        f = lambda x: np.array([
                x,
                np.cos(x)*(np.abs(x)<PI) + (np.abs(x)>=PI)*(-1-(np.abs(x)-PI)**2),
                0
            ])
        self.r = ParametricFunction(
            f,
            t_range=(-PI-.4,PI+.4, 0.1),
            stroke_width = 2*stroke_width,
            fill_color = color,
            fill_opacity=1,
            color=BLACK,
        )
        self.s = Rectangle(
            width=2.6,
            height=2,
            stroke_width = 2*stroke_width,
            fill_color = color,
            fill_opacity=1,
            color=BLACK,
        ).round_corners(radius=.1).scale(PI).shift(DOWN*(PI+1)).scale([1.15,1,1])
        self.p = VGroup(
            Rectangle(
            width=.5,
            height=2,
            stroke_width = stroke_width,
            fill_color = color,
            fill_opacity=1,
            color=BLACK,
        ).move_to(8*LEFT+UP).rotate(-angle ,about_point=8*LEFT),
            Rectangle(
            width=.5,
            height=2,
            stroke_width = stroke_width,
            fill_color = color,
            fill_opacity=1,
            color=BLACK,
        ).move_to(-8*LEFT+UP).rotate(-angle ,about_point=-8*LEFT),
            Rectangle(
            width=15,
            height=.5,
            stroke_width = stroke_width,
            fill_color = color,
            fill_opacity=1,
            color=BLACK,
        ),
        Circle(color=BLACK, fill_color=BLACK, fill_opacity=1, stroke_width=stroke_width).scale(.5).move_to(8*LEFT),
        Circle(color=BLACK, fill_color=BLACK, fill_opacity=1, stroke_width=stroke_width).scale(.5).move_to(-8*LEFT),
        VGroup(Polygon([plateau_l,1,0],[plateau_l - 1,0,0],[-1,0,0],[-2,1,0],[-1,0,0],[plateau_l-1,0,0], stroke_width = stroke_width, color=BLACK),
               Circle(radius=.5, stroke_width=stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([0,0.5,0]),
               Circle(radius=.5, stroke_width=stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([1,0.5,0]),
               Circle(radius=.5, stroke_width=stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([2,0.5,0]),
               Circle(radius=.5, stroke_width=stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([3,0.5,0]),
               Circle(radius=.5, stroke_width=stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([4,0.5,0]),
               ).move_to(8*LEFT+2.5*UP).rotate(-angle ,about_point=8*LEFT),
        VGroup(Polygon([plateau_l,1,0],[plateau_l - 1,0,0],[-1,0,0],[-2,1,0],[-1,0,0],[plateau_l-1,0,0], stroke_width = stroke_width, color=BLACK),
               Circle(radius=.5, stroke_width=stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([0,0.5,0]),
               Circle(radius=.5, stroke_width=stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([1,0.5,0]),
               Circle(radius=.5, stroke_width=stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([2,0.5,0]),
               Circle(radius=.5, stroke_width=stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([3,0.5,0]),
               Circle(radius=.5, stroke_width=stroke_width, color=BLACK, fill_opacity=1, fill_color=RED).shift([4,0.5,0]),
               ).move_to(-8*LEFT+2.5*UP).rotate(-angle ,about_point=-8*LEFT),
        ).shift(UP*.7).rotate(angle, about_point=ORIGIN)
        self.d = Dot(stroke_width = stroke_width).shift(UP*.7).scale(2)
        self.b = VGroup(Circle(radius=3, stroke_width = stroke_width, color=BLACK, fill_color=WHITE, fill_opacity=1).shift(3.5*DOWN),
        Polygon([-.5,0,0],[.5,0,0],[0,2,0], stroke_width = stroke_width, color=BLACK, fill_color=color, fill_opacity=1).shift(3.5*DOWN)).rotate(angle)

    def make(self):
        return VGroup(self.p, self.r, self.s, VGroup(self.r.copy(), self.s.copy()).set_stroke(BLACK, 0), self.d, self.b).shift(2*UP)

class Hat:
    def __init__(self, stroke_width=6, color="#E7BE73", number="x", **kwargs):
        self.r = Rectangle(
            width=2.6,
            height=2,
            stroke_width = 2*stroke_width,
            fill_color = color,
            fill_opacity=1,
            color=BLACK,
        ).round_corners(radius=1).shift(UP*.5)
        self.n = MathTex(str(number), color=BLACK, **kwargs).shift(UP)

        self.c = Circle(radius=2, stroke_width=2*stroke_width, color=BLACK, fill_opacity=1, fill_color=color).scale([1,.5,1])

    def make(self):
        return VGroup(self.c, self.r, VGroup(self.c.copy(), self.r.copy()).set_stroke(BLACK,.0), self.n)

class LightBulb:
    def __init__(self, stroke_width=6, color="#E7BE73", **kwargs):
        self.r = Rope(stroke_width=stroke_width, rope_len=4, rope_width=6, color="#000000").make().scale([.3,1.2,1]).rotate(PI/2).shift(UP*1.3)


        self.l = VGroup(
            Polygon([0, 1, 0], [-1,-1, 0], [1,-1,0], fill_color=color, fill_opacity=1, stroke_width=2*stroke_width, color=BLACK).round_corners(radius=.5).scale([1,2,1]),
            Circle(radius=1, stroke_width=2*stroke_width, color=BLACK, fill_opacity=1, fill_color=color).shift([0,-1.,0]),
            Circle(radius=1, stroke_width=0, color=BLACK, fill_opacity=1, fill_color=color).shift([0,-1.,0]),
            Polygon([0, 1, 0], [-1,-1, 0], [1,-1,0], fill_color=color, fill_opacity=1, stroke_width=0, color=BLACK).round_corners(radius=.5).scale([1,2,1])
        )

        f = lambda t: np.array([
                sum([np.sin(i*t) for i in range(1,3)]),
                sum([np.cos(i*t) for i in range(1,3)]),
                0
            ])
        self.s = ParametricFunction(
            f,
            t_range=(-1*TAU, 1*TAU, 0.1),
            stroke_width = stroke_width,
            color=BLACK,
        ).scale([.2,.8,1])


    def make(self):
        return VGroup(self.l, self.r, self.s)
    
class Switch:
    def __init__(self, stroke_width=6, color=GREY, flip=False, **kwargs):

        self.r = VGroup(
            Rectangle(height=4, width=1.5, stroke_width=stroke_width, fill_color=color, color=BLACK, fill_opacity=1),
            Rectangle(height=2, width=1, stroke_width=stroke_width, fill_color=color, color=BLACK, fill_opacity=1),
            Polygon([-.5, 0, 0], [0.5,0, 0], [1,-1,0], [.5,-1,0], fill_color=color, fill_opacity=1, stroke_width=stroke_width, color=BLACK).round_corners(radius=.01),
            Polygon([.5,-1.2,0], [1,-1.2,0], [1,-1,0], [.5,-1,0], fill_color=color, fill_opacity=1, stroke_width=stroke_width, color=BLACK).round_corners(radius=.01),
            Polygon([.5,-1.2,0], [.5,-1,0], [-.5, 0, 0], [-.5, -.2, 0], fill_color=color, fill_opacity=1, stroke_width=stroke_width, color=BLACK).round_corners(radius=.01),
            )
        if flip:
            self.r = self.r.flip(UP).shift(.25*LEFT)

    def make(self):
        return VGroup(self.r, Text('ON', color=BLACK).shift(UP*1.5),Text('OFF', color=BLACK).shift(-UP*1.5))
    
class Card:
    def __init__(self, value='A', suit='spades', stroke_width=6):
        hearts = ParametricFunction(
            lambda t: np.array([
                np.sin(t)**3,
                0.8125*np.cos(t)
                - 0.3125*np.cos(2*t)
                - 0.125*np.cos(3*t)
                - 0.0625*np.cos(4*t),
                0
            ]),
            t_range=[0, 2 * PI, 0.1],
            color=RED
        ).set_fill(RED, opacity=1).set_stroke(width=0).scale(0.119)

        spades = VGroup(ParametricFunction(
            lambda t: np.array([
                16 * np.sin(t)**3,
                -(13 * np.cos(t)
                - 5 * np.cos(2*t)
                - 2 * np.cos(3*t)
                - np.cos(4*t)),
                0
            ]),
            t_range=[0, 2 * PI, 0.1],
            color=BLACK
        ).scale(0.0075).move_to(ORIGIN-UP*.04), 
            Polygon(
            [-0.005, -0.083, 0],
            [0.005, -0.083, 0],
            [0.03, -0.18, 0],
            [-0.03, -0.18, 0],
            )
            ).set_fill(BLACK, opacity=1).set_stroke(width=0)

        clubs = VGroup(
            Circle(radius=0.04).shift(- UP*.06),
            Circle(radius=0.06).shift(UP * 1.4*0.06 - UP*.07),
            Circle(radius=0.06).shift(LEFT * 1.4*0.05 * 0.9 - UP*.08),
            Circle(radius=0.06).shift(RIGHT * 1.4*0.05 * 0.9 - UP*.08),
            Polygon(
            [-0.005, -0.083, 0],
            [0.005, -0.083, 0],
            [0.03, -0.18, 0],
            [-0.03, -0.18, 0],
            )
            ).set_fill(BLACK, opacity=1).set_stroke(width=0)
        
        diamonds = Square(side_length=.17).rotate(PI/4).scale([.85, 1.05, 1]).set_fill(RED, opacity=1).set_stroke(width=0)

        self.suit = eval(suit)

        self.card = RoundedRectangle(width=2, corner_radius=0.2, height=3.5, color=BLACK, fill_color="#FFFFFF", fill_opacity=1, stroke_width=stroke_width)
        self.text = Tex(value, color=BLACK if suit in ['spades', 'clubs'] else RED)
        self.value1 = self.text.copy().next_to(self.card, UP-RIGHT, buff=0).shift(-UP*.5+RIGHT*(self.text.width+.1))
        self.suit1 = self.suit.copy().move_to(self.value1).shift(DOWN*self.text.height)
        self.value2 = self.text.copy().rotate(PI).next_to(self.card, -UP+RIGHT, buff=0).shift(UP*.5-RIGHT*(self.text.width+.1))
        self.suit2 = self.suit.copy().rotate(PI).move_to(self.value2).shift(-DOWN*self.text.height)

    def make(self):
        return VGroup(self.card, self.value1, self.value2, self.suit1, self.suit2, self.suit.copy().scale(5).move_to(ORIGIN))
    
class Box:
    def __init__(self, size=2, stroke_width=6, color="#E7BE73", number="x", **kwargs):
        self.size= size
        self.r = RoundedRectangle(
            corner_radius=0.05,
            width=size,
            height=size,
            stroke_width = stroke_width,
            fill_color = color,
            fill_opacity=1,
            color=BLACK,
        )
        self.n = MathTex(str(number), color=BLACK, **kwargs)

    def make(self):
        size = self.size
        return VGroup(self.r.copy().rotate(-PI/2, axis=UP).shift([size/2,0,size/2]), self.r.copy().rotate(-PI/2, axis=UP).shift([-size/2,0,size/2]), self.r.copy().shift([0,0,size]), self.r.copy().rotate(-PI/2, axis=LEFT).shift([0,size/2,size/2]), self.n.shift([0,0,size]))
    

class MisicalNote:
    def __init__(self, stroke_width=6):
        self.n = VGroup(
            Circle(fill_opacity=1,color=BLACK, stroke_width=0).scale([1,0.8,1]).rotate(PI/6),
            Circle(fill_opacity=1,color=BLACK, stroke_width=0).scale([1,0.8,1]).rotate(PI/6).shift(4*RIGHT+UP/1.5),
            Line([.725,0,0],[.725,4.995,0], stroke_width=2*stroke_width, color=BLACK),
            Line([.725,0,0],[.725,4.995,0], stroke_width=2*stroke_width, color=BLACK).shift(4*RIGHT+UP/1.5),
            Line([.725,3.5,0],[4.725,3.5 + 1/1.5,0], stroke_width=2*stroke_width, color=BLACK),
            Polygon([.725-.21,4,0], [4.725+.21,4+1.105/1.5,0], [4.725+.21,5.5+1.105/1.5,0], [.725-.21,5.5,0], stroke_width=0, color=BLACK, fill_opacity=1)
        )

    def make(self):
        return self.n