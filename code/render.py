from manimlib import *
import numpy as np

# To watch one of these scenes, run the following:
# manimgl video_logo.py OpeningManimExample
# Use -s to skip to the end and just save the final frame
# Use -w to write the animation to a file
# Use -o to write it to a file and open it once done
# Use -n <number> to skip ahead to the n'th animation of a scene.


class OpeningManimExample(Scene):
    def construct(self):
        C = Circle(radius=2, fill_color=RED, fill_opacity=1)

        # move the circle
        self.play(C.animate.shift(RIGHT))

        checkpoint_paste()


