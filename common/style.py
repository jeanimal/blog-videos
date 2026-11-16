"""Shared look and helpers for the blog videos (3Blue1Brown-style dark slides).

Used by the videos made after double-descent-interpolation-threshold/ (which predates this
module and keeps its own copy). Text sizes here are a bit larger than in that first video
because thin, small text was hard to read.
"""
import csv
from pathlib import Path

import numpy as np
from manim import *
from manim_voiceover import VoiceoverScene

from common.voice import EdgeTTSService

VOICE = "en-US-AvaMultilingualNeural"

TEST_COLOR = BLUE
TRAIN_COLOR = ORANGE
HIGHLIGHT = YELLOW
TITLE_SIZE = 46
LABEL_SIZE = 30
# Players and YouTube draw captions over roughly the bottom 15% of the frame. Keep slide text and
# plots above this y-coordinate (the frame runs from y = -4 to y = 4).
CAPTION_SAFE_BOTTOM = -2.7


def T(text, size=LABEL_SIZE, color=WHITE):
    """Plain text set in LaTeX, so it matches the math fonts."""
    return Tex(text, font_size=size, color=color)


def load_csv(path):
    """Read a CSV of numbers into {column: [floats]} (blank cells become None)."""
    with open(path) as f:
        rows = list(csv.DictReader(f))
    return {k: [float(r[k]) if r[k] != "" else None for r in rows] for k in rows[0]}


class BlogScene(VoiceoverScene):
    """Base scene: the narration voice, slide titles, and plot helpers. Subclasses define build()."""

    def construct(self):
        self.set_speech_service(EdgeTTSService(voice=VOICE))
        self.build()

    def build(self):
        raise NotImplementedError

    def slide_title(self, text):
        """Show the slide title at the top, replacing the previous one. Returns it for layout."""
        new = T(text, TITLE_SIZE).to_edge(UP, buff=0.3)
        self.fix_in_frame(new)
        old = getattr(self, "_title", None)
        if old is None:
            self.play(FadeIn(new, shift=DOWN * 0.2), run_time=0.6)
        else:
            self.play(FadeOut(old, shift=UP * 0.2), FadeIn(new, shift=UP * 0.2), run_time=0.6)
        self._title = new
        return new

    def fix_in_frame(self, *mobjects):
        """No-op in 2D scenes; 3D scenes override to keep text flat on screen."""

    def error_axes(self, x_max, y_max, x_step, y_step, x_length=10.5, y_length=4.1,
                   x_title="Number of parameters", y_title="Error", x_tick=None, y_tick=None):
        """Numbers every x_step / y_step. Optional x_tick / y_tick put a (smaller) tick mark at every
        multiple of the tick, e.g. one per parameter count, while still numbering only every step."""
        ax = Axes(
            x_range=[0, x_max, x_tick or x_step],
            y_range=[0, y_max, y_tick or y_step],
            x_length=x_length,
            y_length=y_length,
            tips=False,
            axis_config={"include_numbers": False, "font_size": 28, "tick_size": 0.06 if (x_tick or y_tick) else 0.1},
        )
        def marks(step, top):
            k = int(np.floor(top / step + 1e-9))
            return [step * i if isinstance(step, int) else round(step * i, 6) for i in range(1, k + 1)]
        ax.x_axis.add_numbers(marks(x_step, x_max), font_size=28)
        ax.y_axis.add_numbers(marks(y_step, y_max), font_size=28)
        for axis, step, top, tick in ((ax.x_axis, x_step, x_max, x_tick), (ax.y_axis, y_step, y_max, y_tick)):
            if tick:   # longer ticks at the numbered values
                for v in marks(step, top):
                    axis.add(axis.get_tick(v, size=0.12))
        x_label = T(x_title).next_to(ax.x_axis, DOWN, buff=0.45)
        y_label = T(y_title).rotate(PI / 2).next_to(ax.y_axis, LEFT, buff=0.45)
        return VGroup(ax, x_label, y_label).center().shift(UP * 0.05)

    @staticmethod
    def dots(ax, xs, ys, color, y_cap=None, radius=0.08):
        group = VGroup()
        for x, y in zip(xs, ys):
            if y is None:
                continue
            shown = min(y, y_cap) if y_cap else y
            group.add(Dot(ax.c2p(x, shown), radius=radius, color=color))
        return group

    @staticmethod
    def off_chart(dot, color):
        """Small upward arrow marking a point clipped at the top of the axes."""
        return Arrow(dot.get_center(), dot.get_center() + UP * 0.5, buff=0.1, color=color,
                     stroke_width=5, max_tip_length_to_length_ratio=0.4)

    @staticmethod
    def legend(*entries):
        return VGroup(*[
            VGroup(Dot(color=c, radius=0.09), T(t)).arrange(RIGHT, buff=0.15)
            for t, c in entries
        ]).arrange(DOWN, aligned_edge=LEFT, buff=0.15)


class BlogScene3D(BlogScene, ThreeDScene):
    """BlogScene with a 3D camera. Titles and labels added via fix_in_frame stay flat."""

    def fix_in_frame(self, *mobjects):
        self.add_fixed_in_frame_mobjects(*mobjects)
        for m in mobjects:
            self.remove(m)  # add_fixed_in_frame_mobjects also adds; let animations add them


BRAND = Path(__file__).parent / "brand"


def end_card(next_title=None):
    """Series end card: a modest logo on the left, the right half left empty for YouTube's
    end-screen elements (next video, subscribe), which YouTube overlays there. Hold it for 5-20 s.

    Uses logo_black.png: the logo re-rendered from its SVG with a pure black background, so it
    blends into the videos (Manim's own SVG import drops the logo's gradients)."""
    logo = ImageMobject(str(BRAND / "logo_black.png")).set_height(3.2).move_to(LEFT * 3.6 + UP * 0.9)
    parts = [logo]
    if next_title:
        nxt = VGroup(T("Next:", 30, GREY_B), T(next_title, 32)).arrange(DOWN, buff=0.12)
        nxt.scale_to_fit_width(min(nxt.width, 6.0)).next_to(logo, DOWN, buff=0.35)
        parts.append(nxt)
    return Group(*parts)


def pyramid(top_text, branches, highlight_color=HIGHLIGHT):
    """A Minto-pyramid roadmap: governing thought on top, (heading, body) branches below."""
    top_box = RoundedRectangle(width=12.2, height=1.4, corner_radius=0.15, color=highlight_color)
    top = VGroup(top_box, T(top_text, 34).move_to(top_box))
    boxes = VGroup()
    width = (12.2 - 0.25 * (len(branches) - 1)) / len(branches)
    for head, body in branches:
        box = RoundedRectangle(width=width, height=1.8, corner_radius=0.15, color=WHITE)
        text = VGroup(T(head, 36, highlight_color), T(body, 30)).arrange(DOWN, buff=0.12)
        text.scale_to_fit_width(min(text.width, width - 0.3)).move_to(box)
        boxes.add(VGroup(box, text))
    boxes.arrange(RIGHT, buff=0.25)
    top.to_edge(UP, buff=1.3)
    boxes.next_to(top, DOWN, buff=0.8)
    links = VGroup(*[Line(top.get_bottom(), b.get_top(), color=GREY_B, stroke_width=2) for b in boxes])
    return VGroup(top, boxes, links)
