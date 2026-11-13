"""Demo: how estimates go from 2D shadows to the 3D model (not part of the video).

    PYTHONPATH=.. ../.venv/bin/manim -qh estimate_style_demo.py GhostBalls    # option 1
    PYTHONPATH=.. ../.venv/bin/manim -qh estimate_style_demo.py ShadowsToDots # option 3
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
from manim import *

from common.style import T
from scenes import (BIAS_COLOR, SHADOW_COLOR, SPHERE_CENTER, SPHERE_RADIUS, TRUTH_COLOR, SpotlightBase,
                    best_cast, cast, floor_dot, lamp, lights, shadow_of)

SPOTS = lights(12, seed=3)
# Where each estimate lands in the 3D model: scattered around the truth in every direction.
CLOUD = [SPHERE_CENTER + d for d in np.random.default_rng(7).normal(0, 0.75, (12, 3))]


class EstimateDemo(SpotlightBase):
    LABEL = ""

    def construct(self):  # no narration in the demo
        floor, sphere = self.setup_world()
        lamps = VGroup(*[lamp(L) for L in SPOTS])
        beams = VGroup(*[DashedLine(L, shadow_of(L), color=YELLOW, stroke_opacity=0.3, stroke_width=2) for L in SPOTS])
        shadows = [cast(L, dot=0) for L in SPOTS]  # shadows without center dots
        best = best_cast()
        bias = Line(shadow_of(np.array([*SPHERE_CENTER[:2], 4.2])), SPHERE_CENTER, color=BIAS_COLOR, stroke_width=7)
        self.add(floor, lamps, beams, *shadows, best, bias, sphere)
        label = T(self.LABEL, 36)
        label.to_corner(UL, buff=0.4)
        caption = T("", 34)
        self.add_fixed_in_frame_mobjects(label)
        self.begin_ambient_camera_rotation(rate=0.05)
        self.wait(1.5)
        self.transition(shadows, lamps, beams, best, bias)
        self.wait(3)
        self.stop_ambient_camera_rotation()

    def caption(self, text):
        cap = T(text, 34, GREY_A).to_edge(DOWN, buff=1.2)
        self.add_fixed_in_frame_mobjects(cap)
        self.remove(cap)
        old = getattr(self, "_cap", None)
        self.play(*([FadeOut(old)] if old else []), FadeIn(cap), run_time=0.5)
        self._cap = cap


class GhostBalls(EstimateDemo):
    LABEL = "Option 1: shadows inflate into ghost balls"

    def transition(self, shadows, lamps, beams, best, bias):
        self.caption("A 2D model's guess of the ball is squashed flat: a shadow")
        self.wait(1.5)
        ghosts = [Sphere(center=shadow_of(L), radius=SPHERE_RADIUS * 0.8, resolution=(12, 12))
                  .set_color(SHADOW_COLOR).set_opacity(0.45).stretch(0.05, 2) for L in SPOTS]
        self.caption("Give the model height, and each guess becomes a ball")
        self.play(FadeOut(lamps, beams, best, bias), run_time=0.8)
        self.play(*[FadeOut(s[0]) for s in shadows], *[FadeIn(g) for g in ghosts], run_time=0.6)
        self.play(*[g.animate.stretch_to_fit_depth(SPHERE_RADIUS * 1.6).move_to(c) for g, c in zip(ghosts, CLOUD)],
                  run_time=2.5)
        self.caption("no bias, but guesses scatter in every direction")


class ShadowsToDots(EstimateDemo):
    LABEL = "Option 3: shadows hand off to dots"

    def transition(self, shadows, lamps, beams, best, bias):
        self.caption("Each shadow's center is the model's estimate")
        dots = [floor_dot(shadow_of(L), SHADOW_COLOR, 0.07) for L in SPOTS]
        self.play(*[ReplacementTransform(s[0], d) for s, d in zip(shadows, dots)], run_time=1.5)
        self.wait(1)
        self.caption("Give the model height, and the estimates lift off the floor")
        self.play(FadeOut(lamps, beams, best, bias), run_time=0.8)
        floating = [Dot3D(c, radius=0.07, color=SHADOW_COLOR) for c in CLOUD]
        self.play(*[ReplacementTransform(d, f) for d, f in zip(dots, floating)], run_time=2.5)
        self.caption("no bias, but estimates scatter in every direction")
