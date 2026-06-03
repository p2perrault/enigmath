import os
import tempfile
try:
    from manim import *
    MyScene = ThreeDScene
except:
    from manimlib import *
    MyScene = Scene

COLORS = {
    'blue' : "#4A90E2",
    'red' : "#E24A4A",
    'purple' : "#80246C",
    'cream' : "#eee1db",
    'darkcream' : "#dbb8a8",
}

class EnigmaScene(MyScene):
    def init(self, background_color=COLORS['cream'], frame_width=16, frame_height=9):
        self.camera.frame_width = frame_width
        self.camera.frame_height = frame_height
        self.camera.background_color = background_color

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
    if (0 < local_t <= 1):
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
    if (0 < local_t <= 1):
        mob.scale((1 + amplitude * rate_func(local_t)) / (1 + amplitude * rate_func(local_t - local_dt)))
    return run_time

def blink(t, mob, start, run_time=0.2, rate_func=there_and_back):
    local_t = (t - start) / run_time
    if (0 < local_t <= 1):
        mob.closed_right_eye.set_opacity(rate_func(local_t))
        mob.right_eye.set_opacity(1-rate_func(local_t))
        mob.closed_left_eye.set_opacity(rate_func(local_t))
        mob.left_eye.set_opacity(1-rate_func(local_t))
    return run_time

def look(dt, t, mob, start, source, target, amplitude=0.05, run_time=.5, rate_func= lambda t: there_and_back_with_pause(t, pause_ratio=.5)):
    local_t = (t - start) / run_time
    local_dt = dt / run_time
    if (0 < local_t <= 1):
        mob.right_eye.iris.shift((rate_func(local_t) - rate_func(local_t - local_dt)) * amplitude * (target - source))
        mob.left_eye.iris.shift((rate_func(local_t) - rate_func(local_t - local_dt)) * amplitude * (target - source))
    return run_time

def head_rot(dt, t, mob, start, angle=PI/12, run_time=0.5, rate_func=wiggle):
    local_t = (t - start) / run_time
    local_dt = dt / run_time
    if (0 < local_t <= 1):
        mob.head.rotate(angle * (rate_func(local_t) - rate_func(local_t - local_dt)), about_point=mob.head.get_center())
    return run_time

def arm_rot(dt, t, mob, start, side='right', angle=PI/12, run_time=.5, rate_func=there_and_back_with_pause):
    local_t = (t - start) / run_time
    local_dt = dt / run_time
    if (0 < local_t <= 1):
        if side == 'right':
            mob.right_arm.rotate(angle * (rate_func(local_t) - rate_func(local_t - local_dt)), about_point=mob.right_shoulder.get_center())
        elif side == 'left':
            mob.left_arm.rotate(-angle * (rate_func(local_t) - rate_func(local_t - local_dt)), about_point=mob.left_shoulder.get_center())
    return run_time

def focus(dt, t, mob, start, amplitude=0.4, run_time=.5, rate_func=running_start):
    local_t = (t - start) / run_time
    local_dt = dt / run_time
    if (start < t < start + run_time):
        mob.right_eye.sclera.scale([1,(1 - amplitude * rate_func(local_t)) / (1 - amplitude * rate_func(local_t - local_dt)),1])
        mob.left_eye.sclera.scale([1,(1 - amplitude * rate_func(local_t)) / (1 - amplitude * rate_func(local_t - local_dt)),1])
    return run_time

def walk(dt, t, mob, start, amplitude=1.0, run_time=1.0, rate_func=linear):
    local_t = (t - start) / run_time
    local_dt = dt / run_time
    if (0 < local_t <= 1):
        mob.shift([amplitude * (rate_func(local_t) - rate_func(local_t - local_dt)), 0, 0])
    return run_time