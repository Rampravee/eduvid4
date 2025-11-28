from manim import *
import numpy as np

class GeneratedScene(Scene):
    def construct(self):
        # Auto-generated educational animation
        # Description: Show a simple red sine wave moving across the screen

        # Scene: Sine Wave Introduction
        # Show sine wave graph with labels

        axes = Axes(x_range=[-4.0, 4.0, 1.0], y_range=[-2.0, 2.0, 1.0], x_length=12, y_length=6)
        sine_graph_axes = Axes(x_range=[-3.141592653589793, 3.141592653589793], y_range=[-2, 2]); sine_graph = sine_graph_axes.plot(np.sin, color=BLUE)
        title_text = Text("y = sin(x)", color=WHITE, font_size=48)

        self.play(Create(axes), run_time=1.0)
        self.play(Create(sine_graph), run_time=2)
        self.play(Write(title_text), run_time=0.10000000000000009)

        self.wait(0.5)

        # Scene: Wave Properties
        # Highlight amplitude and period

        amplitude_line = Arrow(start=[0, 0, 0], end=[0, 1, 0], color=RED)
        period_arrow = Arrow(start=[0, 0, 0], end=[6.28, 0, 0], color=GREEN)

        self.play(Create(amplitude_line), run_time=2.0)
        self.play(Create(period_arrow), run_time=0.5)

        self.wait(0.5)

