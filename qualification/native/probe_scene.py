"""Trusted synthetic Manim/LaTeX fixture; never a published lesson."""
from manim import Scene, Dot, Line, MathTex, DOWN, UP, RIGHT, LEFT, BLUE, WHITE

class ProbeScene(Scene):
    def construct(self):
        title = MathTex(r"y=h-\frac{1}{2}gt^2").to_edge(UP)
        ground = Line(LEFT*2.0, RIGHT*2.0, color=WHITE).shift(DOWN*1.6)
        ball = Dot(point=UP*0.8, radius=0.16, color=BLUE)
        self.add(title, ground, ball)
        self.play(ball.animate.shift(DOWN*2.1), run_time=0.8, rate_func=lambda t: t*t)
        self.wait(0.2)
