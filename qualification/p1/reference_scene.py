"""Trusted Manim template, no generated Python. Fixture only."""
import json
from pathlib import Path
from manim import (Scene, Text, MathTex, Dot, Line, Arrow, ValueTracker,
                   VGroup, always_redraw, UP, DOWN, LEFT, RIGHT, WHITE,
                   BLUE, YELLOW, GREEN, linear)
from physics_autopilot.media.reference import SCENE

class ReferenceScene(Scene):
    def construct(self):
        cfg=json.loads(Path("/work/current.json").read_text())
        i=cfg["index"]
        duration=cfg["duration"]
        p=SCENE.payload
        h=p["parameters"]["height"]["value"]
        g=p["parameters"]["gravity"]["value"]
        self.camera.background_color="#111b2d"
        self.add(Text("FREE FALL  /  MECHANICS",font_size=30,color=BLUE).to_edge(UP))
        if i==0:
            self.add(Text("How far in two seconds?",font_size=54).shift(UP*0.4),
                     MathTex(r"h_0=20\,\mathrm{m}",color=YELLOW).shift(DOWN*0.8))
        elif i==1:
            ground=Line(LEFT*2,RIGHT*2,color=WHITE).shift(LEFT*3+DOWN*2)
            ball=Dot(LEFT*3+UP*1.6,color=YELLOW,radius=0.15)
            self.add(ground,ball,Text("20 m",font_size=32).next_to(ball,RIGHT),
                     VGroup(Text("Released from rest",font_size=38),
                            Text("No air resistance",font_size=38)).arrange(DOWN,buff=0.5).shift(RIGHT*3))
        elif i==2:
            self.add(MathTex(r"g=10\,\mathrm{m/s^2}",color=YELLOW).shift(UP*0.8),
                     MathTex(r"y=20-\frac{1}{2}gt^2").shift(DOWN*0.2),
                     MathTex(r"v_y=-gt").shift(DOWN*1.3),
                     Arrow(DOWN*0.8,UP*0.8,color=GREEN).shift(LEFT*5),
                     Text("+y",font_size=30,color=GREEN).shift(LEFT*5+UP*1.1))
        elif i==3:
            tracker=ValueTracker(0)
            top=1.6
            ground=-2.2
            def pos():
                y=max(0,h-0.5*g*tracker.get_value()**2)
                return LEFT*3+UP*(ground+0.13+(top-ground-0.13)*y/h)
            self.add(Line(LEFT*5+UP*ground,LEFT+UP*ground),
                     always_redraw(lambda: Dot(pos(),radius=0.13,color=YELLOW)),
                     Text("20 m",font_size=25).shift(LEFT*5+UP*top),
                     Text("0 m",font_size=25).shift(LEFT*5+UP*ground),
                     MathTex(r"y=20-5t^2").shift(RIGHT*2+UP*0.8),
                     always_redraw(lambda: Text(f"t = {tracker.get_value():.1f} s",
                         font_size=36).shift(RIGHT*2)),
                     always_redraw(lambda: Text(f"y = {max(0,h-0.5*g*tracker.get_value()**2):.1f} m",
                         font_size=36,color=YELLOW).shift(RIGHT*2+DOWN*0.8)))
            self.wait(0.5)
            self.play(tracker.animate.set_value(2),run_time=2,rate_func=linear)
            self.wait(duration-2.5)
            return
        elif i==4:
            self.add(MathTex(r"t=\sqrt{\frac{2h}{g}}=2\,\mathrm{s}",color=YELLOW).shift(UP*0.8),
                     MathTex(r"v_y=-gt=-20\,\mathrm{m/s}").shift(DOWN*0.3),
                     Text("Downward at impact",font_size=40).shift(DOWN*1.4))
        elif i==5:
            self.add(VGroup(MathTex(r"d=\frac{1}{2}gt^2",color=YELLOW),
                            MathTex(r"v_y=-gt",color=GREEN),
                            Text("Valid until impact",font_size=36)).arrange(DOWN,buff=0.65))
        else:
            raise ValueError("unknown fixture segment")
        self.wait(duration)
