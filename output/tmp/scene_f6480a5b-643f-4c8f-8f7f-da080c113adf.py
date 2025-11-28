from manim import *
import numpy as np

class GeneratedScene(Scene):
    def construct(self):
        # Auto-generated educational animation
        # Description: Display three circles appearing one by one in different colors

        # Scene: Circle Properties
        # Show circle with radius

        circle = Circle(radius=2, color=BLUE)
        radius = Arrow(start=[0, 0, 0], end=[2, 0, 0], color=RED)
        label = Text("r", color=WHITE, font_size=48)

        self.play(Create(circle), run_time=2.0)
        self.play(Create(radius), run_time=1.0)
        self.play(Write(label), run_time=1.0)

        self.wait(0.5)

