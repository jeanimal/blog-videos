"""Demo for deciding how to draw the spotlights (not part of the video).

    PYTHONPATH=.. ../.venv/bin/manim -qm spotlight_style_demo.py CurrentLamps
    PYTHONPATH=.. ../.venv/bin/manim -qm spotlight_style_demo.py FixtureLamps
    PYTHONPATH=.. ../.venv/bin/manim -qm spotlight_style_demo.py FixtureBeams
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
from manim import *

from common.style import T
from scenes import (BIAS_COLOR, CEILING, SHADOW_COLOR, SPHERE_CENTER, SpotlightBase, floor_dot, lights,
                    shadow_of)

SPOTS = lights(12, seed=3)
BEST = shadow_of(np.array([SPHERE_CENTER[0], SPHERE_CENTER[1], CEILING]))


def rotation_between_vectors(v1, v2):
    """Rotation matrix taking unit vector v1 to unit vector v2."""
    axis = np.cross(v1, v2)
    if np.linalg.norm(axis) < 1e-9:
        return np.eye(3) if np.dot(v1, v2) > 0 else rotation_matrix(PI, RIGHT)
    return rotation_matrix(np.arccos(np.clip(np.dot(v1, v2), -1, 1)), axis)


def fixture(position, target, size=0.16):
    """A small stage spotlight: a dark housing aimed at `target`, with a glowing rim at the open end
    (echoing the ring at the top of the logo)."""
    direction = (target - position) / np.linalg.norm(target - position)
    housing = Cone(base_radius=size, height=size * 2.2, direction=-direction, show_base=False,
                   fill_color=GREY_D, fill_opacity=1, stroke_width=0, resolution=(1, 16))
    housing.shift(position - housing.get_center())
    rim_center = position + direction * size * 1.1
    rim = Circle(radius=size, color=YELLOW, stroke_width=5)
    rim.apply_matrix(rotation_between_vectors(OUT, direction)).move_to(rim_center)
    lens = Circle(radius=size * 0.85, color=YELLOW, fill_color=YELLOW, fill_opacity=0.9, stroke_width=0)
    lens.apply_matrix(rotation_between_vectors(OUT, direction)).move_to(rim_center)
    return VGroup(housing, lens, rim)


def beam(position, target, end_radius=0.42, opacity=0.10):
    """A faint cone of light from the lamp toward its target."""
    direction = target - position
    length = np.linalg.norm(direction)
    # Manim's Cone puts its apex at the origin and its base `height` away, opposite `direction`.
    cone = Cone(base_radius=end_radius, height=length, direction=-direction / length, show_base=False,
                fill_color=YELLOW, fill_opacity=opacity, stroke_width=0, resolution=(1, 24))
    cone.shift(position)  # apex at the lamp; the base lands on the target
    return cone


class DemoBase(SpotlightBase):
    STYLE = ""

    def construct(self):  # no narration in the demo
        floor, sphere = self.setup_world()
        radius = np.sqrt(np.mean([np.sum((shadow_of(L)[:2] - BEST[:2]) ** 2) for L in SPOTS]))
        self.add(floor, sphere, *[floor_dot(shadow_of(L), SHADOW_COLOR, 0.11) for L in SPOTS],
                 Circle(radius=radius, color=SHADOW_COLOR, stroke_width=4).move_to(BEST),
                 floor_dot(BEST, WHITE, 0.15), Line(BEST, SPHERE_CENTER, color=BIAS_COLOR, stroke_width=8))
        self.add(*self.lamps())
        label = T(self.STYLE, 36)
        label.to_corner(UL, buff=0.4)
        self.add_fixed_in_frame_mobjects(label)
        self.begin_ambient_camera_rotation(rate=0.15)
        self.wait(6)


class CurrentLamps(DemoBase):
    STYLE = "Now: small spheres"

    def lamps(self):
        return [*[Dot3D(L, radius=0.08, color=YELLOW) for L in SPOTS],
                *[DashedLine(L, shadow_of(L), color=YELLOW, stroke_opacity=0.35, stroke_width=2) for L in SPOTS]]


class FixtureLamps(DemoBase):
    STYLE = "A: spotlight fixtures"

    def lamps(self):
        return [*[DashedLine(L, shadow_of(L), color=YELLOW, stroke_opacity=0.35, stroke_width=2) for L in SPOTS],
                *[fixture(L, SPHERE_CENTER) for L in SPOTS]]


class FixtureBeams(DemoBase):
    STYLE = "B: fixtures with light cones"

    def lamps(self):
        return [*[beam(L, SPHERE_CENTER) for L in SPOTS],
                *[DashedLine(L, shadow_of(L), color=YELLOW, stroke_opacity=0.25, stroke_width=2) for L in SPOTS],
                *[fixture(L, SPHERE_CENTER) for L in SPOTS]]
