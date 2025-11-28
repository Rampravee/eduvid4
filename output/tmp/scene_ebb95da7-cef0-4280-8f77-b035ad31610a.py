from manim import *
import numpy as np

class GeneratedScene(Scene):
    def construct(self):
        # Auto-generated educational animation
        # Description: 
Animate the Pythagorean theorem: show a right triangle with sides a=3, b=4, 
and hypotenuse c=5. Display squares on each side to visualize a^2 + b^2 = c^2.
Show the calculation: 9 + 16 = 25.


        # Scene: Right Triangle
        # Draw a right triangle

        triangle = Polygon(*[[0, 0, 0], [3, 0, 0], [0, 4, 0]], color=BLUE)
        formula = MathTex(r"a^2 + b^2 = c^2", color=WHITE)

        self.play(Create(triangle), run_time=2.0)
        self.play(Write(formula), run_time=2.0)

        self.wait(0.5)

        # Scene: Squares on Sides
        # Show squares growing on each side

        square_a = Square(side_length=3, color=RED)
        square_b = Square(side_length=4, color=GREEN)
        square_c = Square(side_length=5, color=YELLOW)

        self.play(Create(square_a), run_time=2.0)
        self.play(Create(square_b), run_time=2.0)

        self.wait(0.5)

