from manim import *

class Img_(ThreeDScene):
    def init(self, background_color):
        self.camera.frame_width = 12
        self.camera.frame_height = 12
        self.stroke_width = 10
        self.camera.background_color = background_color