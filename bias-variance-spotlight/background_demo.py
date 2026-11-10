"""Demo for choosing a background color: the spotlight scene, then the series end card.

Render twice and compare:
    PYTHONPATH=.. ../.venv/bin/manim -qm -c "#000000" background_demo.py BackgroundDemo
    PYTHONPATH=.. ../.venv/bin/manim -qm -c "#151518" background_demo.py BackgroundDemo
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
from manim import *

from common.style import T, end_card
from scenes import (BIAS_COLOR, SHADOW_COLOR, SPHERE_CENTER, CEILING, SpotlightBase, floor_dot, lights,
                    shadow_of)


class BackgroundDemo(SpotlightBase):
    def construct(self):
        floor, sphere = self.setup_world()
        spots = lights(12, seed=3)
        best = shadow_of(np.array([SPHERE_CENTER[0], SPHERE_CENTER[1], CEILING]))
        radius = np.sqrt(np.mean([np.sum((shadow_of(L)[:2] - best[:2]) ** 2) for L in spots]))
        self.add(floor, sphere,
                 *[Dot3D(L, radius=0.08, color=YELLOW) for L in spots],
                 *[DashedLine(L, shadow_of(L), color=YELLOW, stroke_opacity=0.35, stroke_width=2) for L in spots],
                 *[floor_dot(shadow_of(L), SHADOW_COLOR, 0.11) for L in spots],
                 Circle(radius=radius, color=SHADOW_COLOR, stroke_width=4).move_to(best),
                 floor_dot(best, WHITE, 0.15), Line(best, SPHERE_CENTER, color=BIAS_COLOR, stroke_width=8))
        hex_color = config.background_color.to_hex().lower().replace("#", r"\#")
        label = T(f"background {hex_color}", 34)
        label.to_corner(UL, buff=0.4)
        self.add_fixed_in_frame_mobjects(label)
        self.begin_ambient_camera_rotation(rate=0.12)
        self.wait(5)
        self.stop_ambient_camera_rotation()

        card = end_card("How millions of parameters can avoid overfitting")
        self.add_fixed_in_frame_mobjects(card)
        self.remove(card)
        everything = [m for m in self.mobjects if m is not label]
        self.play(*[FadeOut(m) for m in everything], FadeIn(card), run_time=1)
        self.wait(6)
