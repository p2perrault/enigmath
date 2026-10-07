import os
import tempfile
from manimlib import *

# Animations

class BobScene(InteractiveScene):
    _bob_mobs = []
    _bob_t = {}

    def remove_bob(self, *mobs):
        for mob in mobs:
            self._bob_mobs = [m for m in self._bob_mobs if m is not mob]
            self._bob_t.pop(id(mob), None)

    def remove(self, *mobs):
        self.remove_bob(*mobs)
        super().remove(*mobs)

    def add_bob(self, *mobs):
        for mob in mobs:
            self._bob_mobs.append(mob)
            self._bob_t[id(mob)] = 0.0

    def play(self, *args, **kwargs):
        run_time = kwargs.get('run_time', max(
            (getattr(a, 'run_time', 1.0) for a in args), default=1.0
        ))
        bob_anims = [LaggedStart(*[a for a in self._make_bob_anims(mob, run_time)], lag_ratio=1.0) for mob in self._bob_mobs]
        super().play(*args, LaggedStart(bob_anims, lag_ratio=0.0), **kwargs)

    def wait(self, run_time=1.0, **kwargs):
        bob_anims = [LaggedStart(*[a for a in self._make_bob_anims(mob, run_time)], lag_ratio=1.0) for mob in self._bob_mobs]
        if bob_anims:
            super().play(LaggedStart(bob_anims, lag_ratio=0.0), run_time=run_time)
        else:
            super().wait(run_time, **kwargs)

    def _make_bob_anims(self, mob, duration):
        anims = []
        t = self._bob_t[id(mob)]
        remaining = duration
        bob_rt = 1.0

        while remaining > 0:
            time_left_in_cycle = bob_rt - (t % bob_rt)
            chunk = min(time_left_in_cycle, remaining)
            phase_start = (t % bob_rt) / bob_rt
            phase_end = phase_start + chunk / bob_rt
            anims.append(Bob(mob, phase_start=phase_start, phase_end=phase_end, run_time=chunk))
            t += chunk
            remaining -= chunk

        self._bob_t[id(mob)] = t
        return anims

    def set_audio(self, path):
        self.audio = AudioSync(path)
        self.add_sound(path)

    def on_mouse_motion(self, point, d_point):
        assert self.window is not None
        self.mouse_point.move_to(point)

        event_data = {"point": point, "d_point": d_point}
        propagate_event = EVENT_DISPATCHER.dispatch(EventType.MouseMotionEvent, **event_data)
        if propagate_event is not None and propagate_event is False:
            return

        frame = self.camera.frame

        if self.window.is_key_pressed(ord(manim_config.key_bindings.pan_3d)):
            ff_d_point = frame.to_fixed_frame_point(d_point, relative=True)
            ff_d_point *= self.pan_sensitivity
            frame.increment_theta(-ff_d_point[0])
            frame.increment_phi(ff_d_point[1])
        elif self.window.is_key_pressed(ord("f")):
            ff_d_point = frame.to_fixed_frame_point(d_point, relative=True)
            ff_d_point *= self.pan_sensitivity
            frame.increment_gamma(ff_d_point[0])
        else:
            pass  # left-drag still handles panning via on_mouse_drag

class Together(Animation):
    def __init__(self, *animations, **kwargs):
        mob = animations[0].mobject
        self.sub_animations = animations
        run_time = kwargs.pop("run_time", max(a.run_time for a in animations))
        super().__init__(mob, run_time=run_time, **kwargs)

    def interpolate_mobject(self, alpha):
        for anim in self.sub_animations:
            sub_alpha = alpha * self.run_time / anim.run_time
            sub_alpha = min(sub_alpha, 1.0)
            anim.mobject = self.mobject  # force same live mob
            if not getattr(anim, '_initialized', True):
                anim._init_refs()
            anim.interpolate_mobject(sub_alpha)

class Shift(Animation):
    def __init__(self, mob, direction=RIGHT, run_time=1.0, rate_func=linear, **kwargs):
        self.direction = direction
        self._prev_alpha = 0.0
        super().__init__(mob, run_time=run_time, rate_func=rate_func, **kwargs)

    def interpolate_mobject(self, alpha):
        self.mobject.shift((self.rate_func(alpha) - self.rate_func(self._prev_alpha)) * self.direction)
        self._prev_alpha = alpha

class Blink(Animation):
    def __init__(self, mob, run_time=0.2, rate_func=there_and_back, **kwargs):
        super().__init__(mob, run_time=run_time, rate_func=rate_func, **kwargs)

    def interpolate_mobject(self, alpha):
        self.mobject.closed_right_eye.set_opacity(self.rate_func(alpha))
        self.mobject.right_eye.set_opacity(1 - self.rate_func(alpha))
        self.mobject.closed_left_eye.set_opacity(self.rate_func(alpha))
        self.mobject.left_eye.set_opacity(1 - self.rate_func(alpha))

class Bob(Animation):
    def __init__(self, mob, phase_start=0.0, phase_end=1.0, amplitude=0.08,
                 rate_func=lambda t: (max(0, 1 - np.abs(2*t - 1)) + there_and_back(t)) / 2,
                 **kwargs):
        self.phase_start = phase_start
        self.phase_end = phase_end
        self.amplitude = amplitude
        self._rate_func = rate_func
        self._prev_phase = phase_start
        super().__init__(mob, rate_func=linear, **kwargs)

    def interpolate_mobject(self, alpha):
        phase = self.phase_start + alpha * (self.phase_end - self.phase_start)
        delta_rf = self._rate_func(phase) - self._rate_func(self._prev_phase)
        try:
            self.mobject.shadow.shift([0, self.amplitude * delta_rf, 0])
            self.mobject.shadow.scale(
                (1 + self.amplitude * self._rate_func(phase)) /
                (1 + self.amplitude * self._rate_func(self._prev_phase))
            )
        except:
            pass
        self.mobject.shift([0, -self.amplitude * delta_rf, 0])
        self._prev_phase = phase

class Inflate(Animation):
    def __init__(self, mob, amplitude=.1, run_time=1.0, rate_func=there_and_back, **kwargs):
        self.amplitude = amplitude
        self._prev_alpha = 0.0
        super().__init__(mob, run_time=run_time, rate_func=rate_func, **kwargs)

    def interpolate_mobject(self, alpha):
        self.mobject.scale((1 + self.amplitude * self.rate_func(alpha)) / (1 + self.amplitude * self.rate_func(self._prev_alpha)))
        self._prev_alpha = alpha

class Happy(Animation):
    def __init__(self, mob, run_time=0.1, rate_func=linear, **kwargs):
        super().__init__(mob, run_time=run_time, rate_func=rate_func, **kwargs)

    def interpolate_mobject(self, alpha):
        self.mobject.happy_right_eye.set_stroke(opacity=self.rate_func(alpha))
        self.mobject.right_eye.set_opacity(1-self.rate_func(alpha))
        self.mobject.happy_left_eye.set_stroke(opacity=self.rate_func(alpha))
        self.mobject.left_eye.set_opacity(1-self.rate_func(alpha))

class Look(Animation):
    def __init__(self, mob, source, target, amplitude=0.05, run_time=.5, rate_func= lambda t: there_and_back_with_pause(t, pause_ratio=.5), **kwargs):
        self.amplitude = amplitude
        self.source = source
        self.target = target
        self._prev_alpha = 0.0
        super().__init__(mob, run_time=run_time, rate_func=rate_func, **kwargs)

    def interpolate_mobject(self, alpha):
        self.mobject.right_eye.iris.shift((self.rate_func(alpha) - self.rate_func(self._prev_alpha)) * self.amplitude * (self.target - self.source))
        self.mobject.left_eye.iris.shift((self.rate_func(alpha) - self.rate_func(self._prev_alpha)) * self.amplitude * (self.target - self.source))
        self._prev_alpha = alpha

class Headrot(Animation):
    def __init__(self, mob, angle=PI/12, run_time=0.5, rate_func=wiggle, **kwargs):
        self.angle = angle
        self._prev_alpha = 0.0
        super().__init__(mob, run_time=run_time, rate_func=rate_func, **kwargs)

    def interpolate_mobject(self, alpha):
        self.mobject.head.rotate(self.angle * (self.rate_func(alpha) - self.rate_func(self._prev_alpha)), about_point=self.mobject.head.get_center())
        self._prev_alpha = alpha

class Armrot(Animation):
    def __init__(self, mob, side='right', angle=PI/12, run_time=.5, rate_func=there_and_back_with_pause, **kwargs):
        self.angle = angle
        self.side = side
        self._prev_rf = 0.0  # track rate_func value, not alpha
        super().__init__(mob, run_time=run_time, rate_func=rate_func, **kwargs)

    def interpolate_mobject(self, alpha):
        rf = self.rate_func(alpha)
        delta = self.angle * (rf - self._prev_rf)
        arm = self.mobject.right_arm if self.side == 'right' else self.mobject.left_arm
        pivot = self.mobject.right_shoulder if self.side == 'right' else self.mobject.left_shoulder
        sign = 1 if self.side == 'right' else -1
        arm.rotate(sign * delta, about_point=pivot.get_center())
        self._prev_rf = rf

class Focus(Animation):
    def __init__(self, mob, amplitude=0.4, run_time=.5, rate_func=running_start, **kwargs):
        self.amplitude = amplitude
        self._prev_alpha = 0.0
        super().__init__(mob, run_time=run_time, rate_func=rate_func, **kwargs)

    def interpolate_mobject(self, alpha):
        self.mobject.right_eye.sclera.scale([1,(1 - self.amplitude * self.rate_func(alpha)) / (1 - self.amplitude * self.rate_func(self._prev_alpha)),1])
        self.mobject.left_eye.sclera.scale([1,(1 - self.amplitude * self.rate_func(alpha)) / (1 - self.amplitude * self.rate_func(self._prev_alpha)),1])
        self._prev_alpha = alpha

class NumberSequence(Animation):
    def __init__(self, mobject, start, target_string, run_time=1, **tex_kwargs):
        self.numbers = self.integer_sequence(
            start,
            target_string,
            mobject,
            **tex_kwargs
        )
        super().__init__(mobject, run_time=run_time)

    def interpolate_mobject(self, alpha):
        index = min(
            1 + int(alpha * (len(self.numbers) - 1)),
            len(self.numbers) - 1
        )
        self.mobject.become(self.numbers[index])

    def make_digit_tex(self, number, **tex_kwargs):
        return Tex(
            "{{" + "}}{{".join(str(number)) + "}}",
            **tex_kwargs
        )

    def integer_sequence(self, start, target_string, current_tex, **tex_kwargs):
        end = int(target_string)
        step = 1 if end > start else -1

        # Normalize: don't assume current_tex's internal digit-grouping.
        # Rebuild it the same way make_digit_tex builds every other frame.
        normalized_start = self.make_digit_tex(start, **tex_kwargs)
        normalized_start.move_to(current_tex)

        news = [current_tex.copy()]  # what's actually on screen at alpha=0
        current = normalized_start   # used only as an alignment reference

        for n in range(start + step, end + step, step):
            new = self.make_digit_tex(n, **tex_kwargs)
            shared = min(len(current), len(new))
            old_tail = list(current)[-shared:] if shared else []
            new_tail = list(new)[-shared:] if shared else []
            for old_digit, new_digit in zip(old_tail, new_tail):
                new_digit.move_to(old_digit)
            if len(new) > shared:
                anchor = new[len(new) - shared] if shared else new[-1]
                for digit in reversed(list(new)[: len(new) - shared]):
                    digit.next_to(anchor, LEFT, buff=0)
                    anchor = digit
            news.append(new)
            current = new
        return news

COLORS = {
    'blue' : "#4A90E2",
    'red' : "#E24A4A",
    'green' : "#389712",
    'purple' : "#80246C",
    'yellow' : "#ffc400",
    'grey' : "#9f9f9f",
    'cream' : "#eee1db",
    'darkcream' : "#dbb8a8",
    'browns' : ["#d9c7c1", "#bd9174", "#ae8781", "#662d30", "#8f4d43", "#45331F"],
    'blues' : ["#e1ebf3", "#7390a8", "#485b69"],
    'reds' : ["#8E0303", "#AE0A0A"],
}

def svg_from_path(path_data):
    svg_content = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 50 50">
      <path d="{path_data}"/>
    </svg>'''

    with tempfile.NamedTemporaryFile(suffix='.svg', delete=False, mode='w') as f:
        f.write(svg_content)
        tmp_path = f.name
    
    output = SVGMobject(tmp_path)
    os.unlink(tmp_path)

    return output

# audio_sync.py
import subprocess

class AudioSync:
    def __init__(self, path):
        self.path = path
        self.proc = None

    def play_from(self, t: float):
        self.stop()
        t = max(t, 0)
        self.proc = subprocess.Popen(
            [
                "ffplay", "-ss", str(t),
                "-nodisp", "-autoexit", "-loglevel", "quiet",
                self.path,
            ]
        )

    def stop(self):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            self.proc = None

