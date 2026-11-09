"""YouTube Short (vertical, under 60 s): the spotlight analogy on its own.

Render:  PYTHONPATH=.. ../.venv/bin/manim --config_file shorts.cfg -qh shorts.py SpotlightShort
The config file makes the frame 9:16 (8 units wide, 14.2 tall), so layouts here use that frame.
Shorts draws its buttons along the right edge and its title/captions across the bottom, so text
stays left of x = 2.6 and above y = -4.5.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
from manim import *

from common.style import HIGHLIGHT, VOICE, T
from common.voice import EdgeTTSService
from scenes import (BIAS_COLOR, CEILING, SHADOW_COLOR, SPHERE_CENTER, TRUTH_COLOR, SpotlightBase,
                    floor_dot, lights, shadow_of)


MAX_TEXT_WIDTH = 6.6  # the frame is 8 units wide; leave a margin on both sides


def fit_width(mobject):
    if mobject.width > MAX_TEXT_WIDTH:
        mobject.scale_to_fit_width(MAX_TEXT_WIDTH)
    return mobject


class SpotlightShort(SpotlightBase):
    def construct(self):
        # Shorts move faster than the full video: same voice, 10% quicker.
        self.set_speech_service(EdgeTTSService(voice=VOICE, rate="+10%"))
        self.build()

    def heading(self, text, color=WHITE, size=64):
        new = fit_width(T(text, size, color)).move_to(UP * 5.6)
        self.fix_in_frame(new)
        old = getattr(self, "_heading", None)
        if old is None:
            self.play(FadeIn(new, shift=DOWN * 0.2), run_time=0.5)
        else:
            self.play(FadeOut(old), FadeIn(new), run_time=0.5)
        self._heading = new

    def build(self):
        floor, sphere = self.setup_world()
        self.set_camera_orientation(phi=64 * DEGREES, theta=-55 * DEGREES, zoom=1.3, frame_center=[0.3, 0.3, 1.7])
        # Opening: the title over a preview of the finished picture, then the equation it explains.
        spots = lights(12, seed=3)
        best = shadow_of(np.array([SPHERE_CENTER[0], SPHERE_CENTER[1], CEILING]))
        radius = np.sqrt(np.mean([np.sum((shadow_of(L)[:2] - best[:2]) ** 2) for L in spots]))
        preview = VGroup(
            *[Dot3D(L, radius=0.08, color=YELLOW) for L in spots],
            *[DashedLine(L, shadow_of(L), color=YELLOW, stroke_opacity=0.35, stroke_width=2) for L in spots],
            *[floor_dot(shadow_of(L), SHADOW_COLOR, 0.12) for L in spots],
            Circle(radius=radius, color=SHADOW_COLOR, stroke_width=4).move_to(best),
            floor_dot(best, WHITE, 0.17), Line(best, SPHERE_CENTER, color=BIAS_COLOR, stroke_width=9),
        )
        title = VGroup(T(r"\textbf{Spotlight on the}", 64), T(r"\textbf{bias-variance trade-off}", 64)
                       ).arrange(DOWN, buff=0.2)
        fit_width(title).move_to(UP * 5.5)
        formula = MathTex(r"\text{Error}^2 = \text{bias}^2 + \text{variance}", font_size=72)
        formula.scale_to_fit_width(MAX_TEXT_WIDTH).move_to(DOWN * 3.6)
        formula_box = BackgroundRectangle(formula, fill_opacity=0.85, buff=0.25)
        self.fix_in_frame(title, formula_box, formula)
        self.add(floor, sphere)
        self.begin_ambient_camera_rotation(rate=0.05)
        with self.voiceover(
            "Spotlight on the bias-variance trade-off. <bookmark mark='p'/>This picture of "
            "spotlights and shadows will help us understand an equation that's well known among "
            "ML engineers, but not so well understood intuitively: <bookmark mark='eq'/>error "
            "squared equals bias squared plus variance."
        ):
            self.play(FadeIn(title), LaggedStart(*[FadeIn(m) for m in preview], lag_ratio=0.03), run_time=1.5)
            self.wait_until_bookmark("eq")
            self.play(FadeIn(formula_box), Write(formula), run_time=1.5)
        self.play(FadeOut(preview, title, formula_box, formula, floor, sphere), run_time=0.7)
        self.stop_ambient_camera_rotation()
        floor, sphere = self.setup_world()  # fresh objects for the step-by-step build
        self.set_camera_orientation(phi=64 * DEGREES, theta=-55 * DEGREES, zoom=1.3, frame_center=[0.3, 0.3, 1.7])

        self.heading(r"Let's build it up")
        truth_tag = self.tag("the truth", SPHERE_CENTER + np.array([1.2, 0, 0.3]), TRUTH_COLOR, 44)
        floor_tag = self.tag(r"the model's world:\\the floor", np.array([0.6, -2.2, 0]), GREY_A, 40)
        with self.voiceover(
            "Picture the truth as a <bookmark mark='s'/>sphere floating in the air. Your model "
            "can only describe <bookmark mark='f'/>the floor, so its answer is a shadow."
        ):
            self.wait_until_bookmark("s")
            self.play(FadeIn(sphere), FadeIn(truth_tag))
            self.wait_until_bookmark("f")
            self.play(Create(floor), FadeIn(floor_tag))
        self.begin_ambient_camera_rotation(rate=0.04)

        overhead = np.array([SPHERE_CENTER[0], SPHERE_CENTER[1], CEILING])
        best = shadow_of(overhead)
        lamp = Dot3D(overhead, radius=0.12, color=YELLOW)
        beam = DashedLine(overhead, best, color=YELLOW, stroke_opacity=0.7)
        best_dot = floor_dot(best, WHITE, 0.17)
        bias_line = Line(best, SPHERE_CENTER, color=BIAS_COLOR, stroke_width=9)
        bias_tag = self.tag("bias", (best + SPHERE_CENTER) / 2 + np.array([0.5, 0.5, 0.4]), BIAS_COLOR, 48)
        with self.voiceover(
            "The best shadow sits <bookmark mark='u'/>right underneath. The sphere's "
            "<bookmark mark='h'/>height above it is the bias: error even the best model can't remove."
        ):
            self.wait_until_bookmark("u")
            self.heading(r"\textbf{Bias}", BIAS_COLOR, 80)
            self.play(FadeOut(floor_tag), FadeIn(lamp), Create(beam), FadeIn(best_dot))
            self.wait_until_bookmark("h")
            self.play(Create(bias_line), FadeIn(bias_tag))
        self.play(FadeOut(beam, truth_tag), lamp.animate.set_opacity(0.3), run_time=0.5)

        spots = lights(12, seed=3)
        lamps = VGroup(*[Dot3D(L, radius=0.08, color=YELLOW) for L in spots])
        beams = VGroup(*[DashedLine(L, shadow_of(L), color=YELLOW, stroke_opacity=0.35, stroke_width=2) for L in spots])
        shadows = VGroup(*[floor_dot(shadow_of(L), SHADOW_COLOR, 0.12) for L in spots])
        radius = np.sqrt(np.mean([np.sum((shadow_of(L)[:2] - best[:2]) ** 2) for L in spots]))
        spread = Circle(radius=radius, color=SHADOW_COLOR, stroke_width=4).move_to(best)
        # Label a lamp toward the left: the narrow frame clips labels on the right.
        k = int(np.argmin([L[0] - L[1] for L in spots]))
        lamp_tag = self.tag(r"one data\\sample", spots[k] + np.array([0.3, 0, 0.6]), YELLOW, 40)
        with self.voiceover(
            "But you never get that perfect light. <bookmark mark='l'/>Each sample of data is a "
            "spotlight somewhere else, casting its own shadow. <bookmark mark='v'/>Their spread "
            "is the sampling variance."
        ):
            self.wait_until_bookmark("l")
            self.play(LaggedStart(*[AnimationGroup(FadeIn(l), Create(b), FadeIn(s))
                                    for l, b, s in zip(lamps, beams, shadows)], lag_ratio=0.2),
                      FadeIn(lamp_tag), run_time=2.5)
            self.wait_until_bookmark("v")
            self.heading(r"\textbf{Variance}", SHADOW_COLOR, 80)
            self.play(FadeOut(lamp_tag), Create(spread))
        self.play(FadeOut(lamps, beams, lamp), run_time=0.5)

        # The triangle: one shadow's total error splits into bias (up) and sampling error (floor).
        one = max((shadow_of(L) for L in spots), key=lambda q: np.linalg.norm(q - best))
        away = (one - best) / np.linalg.norm(one - best)
        up = np.array([0, 0, 1.0])
        err_line = Line(one, SPHERE_CENTER, color=WHITE, stroke_width=7)
        samp_line = Line(best, one, color=SHADOW_COLOR, stroke_width=9)
        corner = VMobject(color=WHITE, stroke_width=4).set_points_as_corners(
            [best + 0.3 * away, best + 0.3 * away + 0.3 * up, best + 0.3 * up])
        err_tag = self.tag("error", (one + SPHERE_CENTER) / 2 + 0.7 * away + 0.2 * up, WHITE, 44)
        samp_tag = self.tag(r"sampling\\error", (best + one) / 2 + np.array([-away[1], away[0], 0]) * 0.7,
                            SHADOW_COLOR, 40)
        steps = VGroup(
            MathTex(r"\text{error}^2 = \text{bias}^2 + \text{sampling error}^2", font_size=60),
            MathTex(r"\text{average:}\;\; \text{Error}^2 = \text{bias}^2 + \text{variance}", font_size=60),
        ).arrange(DOWN, buff=0.3)
        steps.scale_to_fit_width(MAX_TEXT_WIDTH).move_to(UP * 3.5)
        steps_box = BackgroundRectangle(steps, fill_opacity=0.85, buff=0.25)
        self.fix_in_frame(steps_box, steps)
        with self.voiceover(
            "Pick one shadow. <bookmark mark='e'/>Its error, up to the sphere, is the long side of "
            "a right triangle: bias straight up, and <bookmark mark='s'/>sampling error along the "
            "floor. <bookmark mark='p'/>By Pythagoras, error squared equals bias squared plus "
            "sampling error squared. <bookmark mark='a'/>Averaged over spotlights, that last term "
            "is the variance."
        ):
            self.wait_until_bookmark("e")
            self.heading(r"\textbf{Pythagoras}", WHITE, 80)
            self.play(FadeOut(spread), Create(err_line), FadeIn(err_tag))
            self.wait_until_bookmark("s")
            self.play(Create(samp_line), Create(corner), FadeIn(samp_tag))
            self.wait_until_bookmark("p")
            self.play(FadeIn(steps_box), Write(steps[0]))
            self.wait_until_bookmark("a")
            self.play(Write(steps[1]))
        self.play(FadeOut(err_line, samp_line, corner, err_tag, samp_tag, steps_box, steps), run_time=0.5)

        line_y = -1.0
        rail = Line([-4, line_y, 0], [4, line_y, 0], color=GREEN, stroke_width=7)
        best1 = np.array([SPHERE_CENTER[0], line_y, 0])
        on_line = VGroup(*[floor_dot([shadow_of(L)[0], line_y, 0], SHADOW_COLOR, 0.12) for L in spots])
        with self.voiceover(
            "Give the model <bookmark mark='few'/>fewer dimensions, and bias grows while the "
            "spread shrinks."
        ):
            self.wait_until_bookmark("few")
            self.heading(r"Too few dimensions:\\more bias, less spread", GREEN, 56)
            self.play(Create(rail))
            self.play(Transform(best_dot, floor_dot(best1, WHITE, 0.17)),
                      Transform(bias_line, Line(best1, SPHERE_CENTER, color=BIAS_COLOR, stroke_width=9)),
                      bias_tag.animate.move_to((best1 + SPHERE_CENTER) / 2 + np.array([0.6, 0.4, 0.4])),
                      Transform(shadows, on_line), run_time=1.5)

        rng = np.random.default_rng(7)
        cloud = VGroup(*[Dot3D(SPHERE_CENTER + rng.normal(0, 0.75, 3), radius=0.08, color=SHADOW_COLOR)
                         for _ in range(24)])
        with self.voiceover(
            "Give it <bookmark mark='more'/>more, and bias vanishes, but the estimates scatter "
            "everywhere."
        ):
            self.wait_until_bookmark("more")
            self.heading(r"Too many dimensions:\\no bias, more spread", SHADOW_COLOR, 56)
            self.play(FadeOut(rail, shadows, bias_line, bias_tag, best_dot))
            self.play(LaggedStart(*[FadeIn(c, scale=0.5) for c in cloud], lag_ratio=0.06), run_time=1.5)

        end = VGroup(T(r"\textbf{The bias-variance}", 64), T(r"\textbf{trade-off}", 64),
                     T(r"Full video on the channel", 44, HIGHLIGHT)).arrange(DOWN, buff=0.25)
        fit_width(end).move_to(DOWN * 3.2)
        end.add_to_back(BackgroundRectangle(end, fill_opacity=0.85, buff=0.3))
        self.fix_in_frame(end)
        with self.voiceover("That's the bias-variance trade-off. Full video on the channel."):
            self.play(FadeOut(self._heading), FadeIn(end))
        self.wait(0.8)
        self.stop_ambient_camera_rotation()
