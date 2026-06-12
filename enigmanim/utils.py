import os
import tempfile
from manimlib import *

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













COLORS = {
    'blue' : "#4A90E2",
    'red' : "#E24A4A",
    'purple' : "#80246C",
    'grey' : "#9f9f9f",
    'cream' : "#eee1db",
    'darkcream' : "#dbb8a8",
    'green' : "#389712",
    'brown' : ["#d9c7c1", "#bd9174", "#ae8781", "#662d30", "#8f4d43", "#45331F"],
}

def updater(meta=None):
    meta = dict(meta or {})
    meta.setdefault("t", 0.0)

    def deco(fn):
        fn.meta = meta

        def wrapped(mob, dt):
            fn.meta["t"] += dt
            return fn(mob, dt, fn.meta["t"])

        wrapped.meta = fn.meta
        return wrapped
    
    return deco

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

def bob(dt, t, mob, start, amplitude=0.08, run_time=1.0, rate_func=lambda t: (max(0, 1 - np.abs(2*t - 1)) + there_and_back(t)) / 2):
    local_t = (t - start) / run_time
    local_dt = dt / run_time
    if (0 < local_t < 1):
        try:
            mob.shadow.shift([0, amplitude * (rate_func(local_t) - rate_func(local_t - local_dt)), 0])
            mob.shadow.scale((1 + amplitude * rate_func(local_t)) / (1 + amplitude * rate_func(local_t - local_dt)))
        except:
            pass
        mob.shift([0, -amplitude * (rate_func(local_t) - rate_func(local_t - local_dt)), 0])
    return run_time

def inflate(dt, t, mob, start, amplitude=0.1, run_time=1.0, rate_func=there_and_back):
    local_t = (t - start) / run_time
    local_dt = dt / run_time
    if (0 < local_t < 1):
        mob.scale((1 + amplitude * rate_func(local_t)) / (1 + amplitude * rate_func(local_t - local_dt)))
    return run_time

def blink(dt, t, mob, start, run_time=0.2, rate_func=there_and_back):
    local_t = (t - start) / run_time
    local_dt = dt / run_time
    if (0 < local_t < 1):
        mob.closed_right_eye.set_opacity(rate_func(local_t))
        mob.right_eye.set_opacity(1-rate_func(local_t))
        mob.closed_left_eye.set_opacity(rate_func(local_t))
        mob.left_eye.set_opacity(1-rate_func(local_t))
    elif local_t - local_dt < 1 <= local_t:
        mob.closed_right_eye.set_opacity(0)
        mob.right_eye.set_opacity(1)
        mob.closed_left_eye.set_opacity(0)
        mob.left_eye.set_opacity(1)
    return run_time

def happy(dt, t, mob, start, run_time=0.1, rate_func=linear):
    local_t = (t - start) / run_time
    local_dt = dt / run_time
    if (0 < local_t < 1):
        mob.happy_right_eye.set_stroke(opacity=rate_func(local_t))
        mob.right_eye.set_opacity(1-rate_func(local_t))
        mob.happy_left_eye.set_stroke(opacity=rate_func(local_t))
        mob.left_eye.set_opacity(1-rate_func(local_t))
    elif local_t - local_dt < 1 <= local_t:
        mob.happy_right_eye.set_stroke(opacity=rate_func(1))
        mob.right_eye.set_opacity(1-rate_func(1))
        mob.happy_left_eye.set_stroke(opacity=rate_func(1))
        mob.left_eye.set_opacity(1-rate_func(1))
    return run_time

def look(dt, t, mob, start, source, target, amplitude=0.05, run_time=.5, rate_func= lambda t: there_and_back_with_pause(t, pause_ratio=.5)):
    local_t = (t - start) / run_time
    local_dt = dt / run_time
    if (0 < local_t < 1):
        mob.right_eye.iris.shift((rate_func(local_t) - rate_func(local_t - local_dt)) * amplitude * (target - source))
        mob.left_eye.iris.shift((rate_func(local_t) - rate_func(local_t - local_dt)) * amplitude * (target - source))
    return run_time

def head_rot(dt, t, mob, start, angle=PI/12, run_time=0.5, rate_func=wiggle):
    local_t = (t - start) / run_time
    local_dt = dt / run_time
    if (0 < local_t < 1):
        mob.head.rotate(angle * (rate_func(local_t) - rate_func(local_t - local_dt)), about_point=mob.head.get_center())
    return run_time

def arm_rot(dt, t, mob, start, side='right', angle=PI/12, run_time=.5, rate_func=there_and_back_with_pause):
    local_t = (t - start) / run_time
    local_dt = dt / run_time
    if (0 < local_t < 1):
        if side == 'right':
            mob.right_arm.rotate(angle * (rate_func(local_t) - rate_func(local_t - local_dt)), about_point=mob.right_shoulder.get_center())
        elif side == 'left':
            mob.left_arm.rotate(-angle * (rate_func(local_t) - rate_func(local_t - local_dt)), about_point=mob.left_shoulder.get_center())
    return run_time

def focus(dt, t, mob, start, amplitude=0.4, run_time=.5, rate_func=running_start):
    local_t = (t - start) / run_time
    local_dt = dt / run_time
    if (0 < local_t < 1):
        mob.right_eye.sclera.scale([1,(1 - amplitude * rate_func(local_t)) / (1 - amplitude * rate_func(local_t - local_dt)),1])
        mob.left_eye.sclera.scale([1,(1 - amplitude * rate_func(local_t)) / (1 - amplitude * rate_func(local_t - local_dt)),1])
    return run_time

def walk(dt, t, mob, start, amplitude=1.0, run_time=1.0, rate_func=linear):
    local_t = (t - start) / run_time
    local_dt = dt / run_time
    if (0 < local_t < 1):
        mob.shift([amplitude * (rate_func(local_t) - rate_func(local_t - local_dt)), 0, 0])
    return run_time