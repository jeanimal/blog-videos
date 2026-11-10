"""Demo for deciding how to draw lamps and shadows (not part of the video).

Shadows are computed exactly: a point light casts a sphere's shadow as the cone of rays tangent to
the sphere, cut by the floor (an ellipse). Manim has no lighting engine, so we draw that ellipse.

    PYTHONPATH=.. ../.venv/bin/manim -qh -s shadow_style_demo.py RealDarkShadows
    PYTHONPATH=.. ../.venv/bin/manim -qh -s shadow_style_demo.py RealOrangeShadows
    PYTHONPATH=.. ../.venv/bin/manim -qh -s shadow_style_demo.py SmallerBall
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
from manim import *

from common.style import T
from scenes import BIAS_COLOR, CEILING, SHADOW_COLOR, SPHERE_CENTER, TRUTH_COLOR, SpotlightBase, lights

SPOTS = lights(12, seed=3)


def lamp_cone(position, target, size=0.09):
    """A small yellow cone, about the size of the old lamp dots, pointing at `target`."""
    direction = (target - position) / np.linalg.norm(target - position)
    # Manim's Cone puts its apex at the origin and its base opposite `direction`; we want the base
    # (the lit face) toward the target, so the apex points away from it.
    cone = Cone(base_radius=size, height=size * 2.2, direction=-direction, show_base=True,
                fill_color=YELLOW, fill_opacity=1, stroke_width=0, resolution=(1, 12))
    return cone.shift(position - cone.get_center())


def shadow_outline(light, center, radius, n=64):
    """Exact shadow of a sphere on the floor (z = 0) from a point light: project the sphere's
    silhouette circle (seen from the light) through the light onto the floor."""
    u = center - light
    d = np.linalg.norm(u)
    u = u / d
    sil_center = center - (radius ** 2 / d) * u
    sil_radius = radius * np.sqrt(1 - radius ** 2 / d ** 2)
    e1 = np.cross(u, [0, 0, 1.0])
    if np.linalg.norm(e1) < 1e-9:  # light straight overhead: any horizontal axis works
        e1 = np.array([1.0, 0, 0])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(u, e1)
    pts = []
    for th in np.linspace(0, TAU, n, endpoint=False):
        p = sil_center + sil_radius * (np.cos(th) * e1 + np.sin(th) * e2)
        t = light[2] / (light[2] - p[2])
        q = light + t * (p - light)
        pts.append([q[0], q[1], 0.004])  # a hair above the floor to avoid flicker
    return pts


def shadow_center(light, center):
    t = light[2] / (light[2] - center[2])
    q = light + t * (center - light)
    return np.array([q[0], q[1], 0.006])


class ShadowDemo(SpotlightBase):
    LABEL = ""
    RADIUS = 0.32
    FLOOR = GREY_E
    FLOOR_OPACITY = 0.6
    SHADOW = BLACK
    SHADOW_OPACITY = 0.35
    DOT = SHADOW_COLOR

    def construct(self):  # no narration in the demo
        self.set_camera_orientation(phi=62 * DEGREES, theta=-55 * DEGREES, zoom=1.05, frame_center=[0.3, 0.3, 1.4])
        grid = NumberPlane(x_range=[-4, 4, 1], y_range=[-3, 3, 1], x_length=8, y_length=6,
                           background_line_style={"stroke_color": GREY_C, "stroke_opacity": 0.5},
                           axis_config={"stroke_opacity": 0})
        floor = Rectangle(width=8, height=6, stroke_width=0, fill_color=self.FLOOR, fill_opacity=self.FLOOR_OPACITY)
        sphere = Sphere(center=SPHERE_CENTER, radius=self.RADIUS, resolution=(18, 18)).set_color(TRUTH_COLOR)
        overhead = np.array([SPHERE_CENTER[0], SPHERE_CENTER[1], CEILING])
        shadows = VGroup(*[
            Polygon(*shadow_outline(L, SPHERE_CENTER, self.RADIUS), stroke_width=0,
                    fill_color=self.SHADOW, fill_opacity=self.SHADOW_OPACITY)
            for L in SPOTS
        ])
        centers = VGroup(*[Dot3D(shadow_center(L, SPHERE_CENTER), radius=0.05, color=self.DOT) for L in SPOTS])
        best = shadow_center(overhead, SPHERE_CENTER)
        self.add(floor, grid, shadows, centers,
                 Dot3D(best, radius=0.07, color=WHITE),
                 Line(best, SPHERE_CENTER, color=BIAS_COLOR, stroke_width=7),
                 *[DashedLine(L, shadow_center(L, SPHERE_CENTER), color=YELLOW, stroke_opacity=0.3,
                              stroke_width=2) for L in SPOTS],
                 *[lamp_cone(L, SPHERE_CENTER) for L in SPOTS],
                 sphere)
        label = T(self.LABEL, 36)
        label.to_corner(UL, buff=0.4)
        self.add_fixed_in_frame_mobjects(label)


class RealDarkShadows(ShadowDemo):
    LABEL = r"1. Real shadows, dark, on a lighter floor"
    FLOOR = GREY_B
    FLOOR_OPACITY = 0.9
    SHADOW = BLACK
    SHADOW_OPACITY = 0.28


class RealOrangeShadows(ShadowDemo):
    LABEL = r"2. Real shadows, orange, on the dark floor"
    SHADOW = SHADOW_COLOR
    SHADOW_OPACITY = 0.22
    DOT = WHITE


class SmallerBall(RealOrangeShadows):
    LABEL = r"3. Same as 2, with a smaller ball"
    RADIUS = 0.18


class Option3Preview(SpotlightBase):
    """Option 3 as it would play in the video: smaller ball, orange real shadows, no center dots."""

    RADIUS = 0.18

    def construct(self):  # no narration in the demo
        self.set_camera_orientation(phi=62 * DEGREES, theta=-55 * DEGREES, zoom=1.05, frame_center=[0.3, 0.3, 1.4])
        grid = NumberPlane(x_range=[-4, 4, 1], y_range=[-3, 3, 1], x_length=8, y_length=6,
                           background_line_style={"stroke_color": GREY_C, "stroke_opacity": 0.5},
                           axis_config={"stroke_opacity": 0})
        floor = Rectangle(width=8, height=6, stroke_width=0, fill_color=GREY_E, fill_opacity=0.6)
        sphere = Sphere(center=SPHERE_CENTER, radius=self.RADIUS, resolution=(18, 18)).set_color(TRUTH_COLOR)
        self.add(floor, grid, sphere)
        self.begin_ambient_camera_rotation(rate=0.04)

        def shadow(light, color, opacity):
            return Polygon(*shadow_outline(light, SPHERE_CENTER, self.RADIUS), stroke_width=0,
                           fill_color=color, fill_opacity=opacity)

        overhead = np.array([SPHERE_CENTER[0], SPHERE_CENTER[1], CEILING])
        best = shadow_center(overhead, SPHERE_CENTER)
        best_lamp = lamp_cone(overhead, SPHERE_CENTER)
        best_shadow = shadow(overhead, WHITE, 0.55)
        bias = Line(best, SPHERE_CENTER, color=BIAS_COLOR, stroke_width=7)
        self.play(FadeIn(best_lamp), Create(DashedLine(overhead, best, color=YELLOW, stroke_opacity=0.5)),
                  FadeIn(best_shadow), run_time=1.5)
        self.play(Create(bias), run_time=1)

        lamps = [lamp_cone(L, SPHERE_CENTER) for L in SPOTS]
        beams = [DashedLine(L, shadow_center(L, SPHERE_CENTER), color=YELLOW, stroke_opacity=0.3, stroke_width=2)
                 for L in SPOTS]
        shadows = [shadow(L, SHADOW_COLOR, 0.22) for L in SPOTS]
        self.play(best_lamp.animate.set_opacity(0.3),
                  LaggedStart(*[AnimationGroup(FadeIn(l), Create(b), FadeIn(s))
                                for l, b, s in zip(lamps, beams, shadows)], lag_ratio=0.25), run_time=4)

        centers = [shadow_center(L, SPHERE_CENTER) for L in SPOTS]
        radius = np.sqrt(np.mean([np.sum((c[:2] - best[:2]) ** 2) for c in centers]))
        self.play(Create(Circle(radius=radius, color=SHADOW_COLOR, stroke_width=4).move_to(best)), run_time=1)

        across = np.array([0.82, 0.57, 0])
        one = max(centers, key=lambda q: abs((q - best) @ across))
        away = (one - best) / np.linalg.norm(one - best)
        up = np.array([0, 0, 1.0])
        self.play(*[b.animate.set_opacity(0.1) for b in beams], Create(Line(one, SPHERE_CENTER, color=WHITE, stroke_width=6)),
                  run_time=1)
        self.play(Create(Line(best, one, color=SHADOW_COLOR, stroke_width=8)),
                  Create(VMobject(color=WHITE, stroke_width=4).set_points_as_corners(
                      [best + 0.3 * away, best + 0.3 * away + 0.3 * up, best + 0.3 * up])), run_time=1)
        self.wait(4)
        self.stop_ambient_camera_rotation()
