"""Still images for the blog post (not part of the video).

Render all five (2400x1350 PNGs) and copy them into blog-images/:
    ./render_stills.sh
One:
    PYTHONPATH=.. ../.venv/bin/manim -s -r 2400,1350 blog_stills.py BlogSpotlight

Unlike the video, each still shows every label at once and has no slide title.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
from manim import *

from common.style import BlogScene, HIGHLIGHT, TEST_COLOR, TRAIN_COLOR, T, load_csv
from scenes import (BIAS_COLOR, CEILING, DATA, SHADOW_COLOR, SPHERE_CENTER, THRESHOLD, TRUTH_COLOR,
                    SpotlightBase, best_cast, cast, floor_dot, lamp, lights, shadow_of)

SPOTS = lights(12, seed=3)
OVERHEAD = np.array([SPHERE_CENTER[0], SPHERE_CENTER[1], CEILING])
BEST = shadow_of(OVERHEAD)
RADIUS = np.sqrt(np.mean([np.sum((shadow_of(L)[:2] - BEST[:2]) ** 2) for L in SPOTS]))


class StillBase(SpotlightBase):
    """A static 3D picture: no narration, no camera motion, labels placed once."""

    def construct(self):  # no speech service needed for stills
        self.build()

    def world(self, zoom=1.15, center=(0.3, 0.3, 1.4)):
        floor, sphere = self.setup_world()
        self.set_camera_orientation(phi=62 * DEGREES, theta=-55 * DEGREES, zoom=zoom, frame_center=list(center))
        self.add(floor, sphere)

    def label(self, text, point, color=WHITE, size=34):
        lab = self.tag(text, point, color, size)
        self.add(lab)
        return lab

    def spotlights(self, beam_opacity=0.35):
        self.add(*[lamp(L) for L in SPOTS],
                 *[DashedLine(L, shadow_of(L), color=YELLOW, stroke_opacity=beam_opacity, stroke_width=2)
                   for L in SPOTS],
                 *[cast(L) for L in SPOTS])

    def best_and_bias(self):
        self.add(best_cast(), Line(BEST, SPHERE_CENTER, color=BIAS_COLOR, stroke_width=8))


class BlogSpotlight(StillBase):
    """1. The whole analogy: truth, best model, bias, samples, fitted models, spread."""

    def build(self):
        self.world(zoom=0.95, center=(0.3, 0.3, 2.0))
        self.spotlights()
        self.best_and_bias()
        self.add(Circle(radius=RADIUS, color=SHADOW_COLOR, stroke_width=4).move_to(BEST))
        k = int(np.argmax([np.linalg.norm(L[:2] - OVERHEAD[:2]) for L in SPOTS]))
        self.label("the truth (3D)", SPHERE_CENTER + np.array([1.5, 0, 0.35]), TRUTH_COLOR)
        self.label("best model", BEST + np.array([-1.3, -0.8, 0]))
        self.label("bias", (BEST + SPHERE_CENTER) / 2 + np.array([0.45, 0.45, 0.55]), BIAS_COLOR)
        self.label("one data sample", SPOTS[k] + np.array([0, 0, 0.45]), YELLOW)
        fit = shadow_of(SPOTS[k])
        self.add(Circle(radius=0.2, color=WHITE, stroke_width=3).move_to(fit))  # ring the labeled shadow
        self.label("its fitted model", fit + np.array([-1.15, -0.15, 0]), SHADOW_COLOR)
        self.label(r"spread:\\sampling variance", BEST + np.array([RADIUS + 1.2, 0.2, 0]), SHADOW_COLOR)
        self.label("the model's world (2D)", np.array([-2.0, -2.5, 0]), GREY_A)


class BlogTriangle(StillBase):
    """2. Error² = bias² + variance, as a right triangle."""

    def build(self):
        self.world()
        self.spotlights(beam_opacity=0.12)
        self.best_and_bias()
        self.add(Circle(radius=RADIUS, color=SHADOW_COLOR, stroke_width=3, stroke_opacity=0.6).move_to(BEST))
        across = np.array([0.82, 0.57, 0])  # roughly screen-right for this camera angle
        one = max((shadow_of(L) for L in SPOTS), key=lambda q: abs((q - BEST) @ across))
        away = (one - BEST) / np.linalg.norm(one - BEST)
        self.add(floor_dot(one, SHADOW_COLOR, 0.07))  # the measured estimate
        up = np.array([0, 0, 1.0])
        self.add(Line(one, SPHERE_CENTER, color=WHITE, stroke_width=6),
                 Line(BEST, one, color=SHADOW_COLOR, stroke_width=8),
                 VMobject(color=WHITE, stroke_width=4).set_points_as_corners(
                     [BEST + 0.3 * away, BEST + 0.3 * away + 0.3 * up, BEST + 0.3 * up]))
        self.label("total error", (one + SPHERE_CENTER) / 2 + 0.8 * away + 0.2 * up)
        self.label("bias", (BEST + SPHERE_CENTER) / 2 + np.array([0.45, 0.45, 0.55]), BIAS_COLOR)
        self.label("sampling error", (BEST + one) / 2 + np.array([-away[1], away[0], 0]) * 0.55, SHADOW_COLOR)
        lines = VGroup(
            MathTex(r"\text{Error}^2 = \text{bias}^2 + (\text{sampling error})^2", font_size=44),
            MathTex(r"\text{average over samples:}\;\; \overline{\text{Error}^2} = \text{bias}^2 + \text{variance}",
                    font_size=40),
            MathTex(r"\text{variance} = (\text{std.\ dev.\ of sampling error})^2", font_size=36, color=SHADOW_COLOR),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).to_corner(UL, buff=0.4)
        lines.add_to_back(BackgroundRectangle(lines, fill_opacity=0.8, buff=0.15))
        self.add_fixed_in_frame_mobjects(lines)


class BlogTooFew(StillBase):
    """3. Too few dimensions: a one-line model. More bias, less spread."""

    LINE_Y = -1.0

    def build(self):
        self.world()
        best1 = np.array([SPHERE_CENTER[0], self.LINE_Y, 0])
        self.add(Line([-4, self.LINE_Y, 0], [4, self.LINE_Y, 0], color=GREEN, stroke_width=6),
                 *[floor_dot([shadow_of(L)[0], self.LINE_Y, 0], SHADOW_COLOR, 0.07) for L in SPOTS],
                 floor_dot(best1, WHITE, 0.09), Line(best1, SPHERE_CENTER, color=BIAS_COLOR, stroke_width=8),
                 DashedLine(np.array([SPHERE_CENTER[0], SPHERE_CENTER[1], 0]), SPHERE_CENTER,
                            color=BIAS_COLOR, stroke_opacity=0.4))
        self.label("model: one line (east-west only)", np.array([-2.4, self.LINE_Y - 0.55, 0]), GREEN)
        self.label("bias: larger", (best1 + SPHERE_CENTER) / 2 + np.array([1.1, 0.3, 0.4]), BIAS_COLOR)
        self.label("spread: smaller", np.array([2.6, self.LINE_Y + 0.45, 0]), SHADOW_COLOR)
        self.label("the truth", SPHERE_CENTER + np.array([1.2, 0, 0.35]), TRUTH_COLOR)


class BlogTooMany(StillBase):
    """4. Too many dimensions: estimates float in 3D. No bias, more spread."""

    def build(self):
        self.world()
        rng = np.random.default_rng(7)
        self.add(*[Dot3D(SPHERE_CENTER + rng.normal(0, 0.75, 3), radius=0.07, color=SHADOW_COLOR)
                   for _ in range(24)])
        self.label("bias: zero (the best model is the truth)", SPHERE_CENTER + np.array([0, 0, 1.05]), BIAS_COLOR)
        self.label("spread: larger, in every direction", SPHERE_CENTER + np.array([1.9, 0, -0.9]), SHADOW_COLOR)
        note = T(r"model: three dimensions (it can float)", 36, GREY_A).to_corner(UL, buff=0.45)
        self.add_fixed_in_frame_mobjects(note)


class BlogUCurve(BlogScene):
    """5. The U curve from the mtcars data, with its two sides labeled."""

    def construct(self):  # no speech service needed for stills
        self.build()

    def build(self):
        d = load_csv(DATA / "u_curve.csv")
        plot = self.error_axes(10.8, 16, 1, 4, y_title="Error (mpg)")
        ax = plot[0]
        test = self.dots(ax, d["params"], d["test"], TEST_COLOR, y_cap=16)
        train = self.dots(ax, d["params"], d["train"], TRAIN_COLOR)
        line = DashedLine(ax.c2p(THRESHOLD, 0), ax.c2p(THRESHOLD, 16), color=RED, stroke_opacity=0.7)
        th = T(r"interpolation\\threshold", 28, RED).next_to(ax.c2p(THRESHOLD, 7), LEFT, buff=0.15)
        legend = self.legend(("test error (new cars)", TEST_COLOR), ("training error", TRAIN_COLOR)
                             ).move_to(ax.c2p(3.2, 14))
        left = T(r"too few parameters:\\bias", 32, BIAS_COLOR).move_to(ax.c2p(2.6, 9))
        right = T(r"too many:\\sampling variance", 32, SHADOW_COLOR).move_to(ax.c2p(7.2, 10))
        sweet = Arrow(ax.c2p(4, 7.5), ax.c2p(4, 4.6), buff=0.1, color=HIGHLIGHT, stroke_width=6)
        sweet_lab = T("sweet spot", 32, HIGHLIGHT).next_to(sweet, UP, buff=0.05)
        note = T(r"mtcars: 10 training cars, test on the other 22, 1000 random samples", 26, GREY_B
                 ).next_to(plot, DOWN, buff=0.15)
        self.add(plot, test, train, line, th, legend, left, right, sweet, sweet_lab, note,
                 self.off_chart(test[-1], TEST_COLOR))


STILLS = [BlogSpotlight, BlogTriangle, BlogTooFew, BlogTooMany, BlogUCurve]


# ---------------------------------------------------------------------------
# Small unlabeled pictures shown as insets in the video's Summary and Beyond scenes.
# Rendered by render_insets.sh into insets/ (render.sh runs it first).
# ---------------------------------------------------------------------------
INSET_LINE_Y = -1.0


class InsetTooFew(StillBase):
    """The one-line model: estimates on the east-west line, long bias line. High bias, low variance."""

    def build(self):
        self.world(zoom=1.55, center=(0.4, -0.2, 1.1))
        best1 = np.array([SPHERE_CENTER[0], INSET_LINE_Y, 0])
        self.add(Line([-4, INSET_LINE_Y, 0], [4, INSET_LINE_Y, 0], color=GREEN, stroke_width=8),
                 *[floor_dot([shadow_of(L)[0], INSET_LINE_Y, 0], SHADOW_COLOR, 0.1) for L in SPOTS],
                 floor_dot(best1, WHITE, 0.12), Line(best1, SPHERE_CENTER, color=BIAS_COLOR, stroke_width=10))


class InsetTooMany(StillBase):
    """The 3D model: estimates scattered around the ball, no bias. Zero bias, high variance."""

    def build(self):
        self.world(zoom=1.55, center=(0.4, 0.4, 1.6))
        rng = np.random.default_rng(7)  # same cloud as the video's Dimensions scene
        pts = [SPHERE_CENTER + d for d in rng.normal(0, 1.0, (12, 3))]
        pts = [np.array([p[0], p[1], max(p[2], 0.25)]) for p in pts]
        r = np.sqrt(np.mean([np.sum((p - SPHERE_CENTER) ** 2) for p in pts]))
        shell = Sphere(center=SPHERE_CENTER, radius=r, resolution=(18, 18)).set_color(SHADOW_COLOR).set_opacity(0.08)
        self.add(shell, *[Dot3D(p, radius=0.09, color=SHADOW_COLOR) for p in pts])
