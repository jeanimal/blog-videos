"""Video: How double descent breaks the shackles of the interpolation threshold.

Render one scene:   ../.venv/bin/manim -ql scenes.py UCurve
Render everything:  ./render.sh [ql|qm|qh]
Data comes from simulate.py (data/*.csv). See VIDEO_PLAN.md for the outline and
blog-errata.md for mistakes in the post that the narration deliberately avoids.
"""
import csv
from pathlib import Path

import numpy as np
from manim import *
from manim_voiceover import VoiceoverScene

from common.voice import EdgeTTSService
from common.style import end_card

DATA = Path(__file__).parent / "data"

# Narration voice. Samples of alternatives are in media/voice_samples/.
VOICE = "en-US-AvaMultilingualNeural"

TEST_COLOR = BLUE
TRAIN_COLOR = ORANGE
OLS_COLOR = TEST_COLOR   # ordinary least squares test error: blue, as everywhere else
RIDGE_COLOR = GREEN
HIGHLIGHT = YELLOW
FORCED_COLOR = RED
PENALTY_COLOR = PURPLE_B


def load(name):
    with open(DATA / name) as f:
        rows = list(csv.DictReader(f))
    return {k: [float(r[k]) for r in rows] for k in rows[0]}


def T(text, size=28, color=WHITE):
    """Plain text set in LaTeX, so it matches the math fonts."""
    return Tex(text, font_size=size, color=color)


class DDScene(VoiceoverScene):
    """Base scene: sets up the voice and shared helpers."""

    def construct(self):
        self.set_speech_service(EdgeTTSService(voice=VOICE))
        self.build()

    def build(self):
        raise NotImplementedError

    def error_axes(self, x_max, y_max, x_step, y_step, x_length=10.5, y_length=4.8,
                   y_title="Test error (RMSE, mpg)"):
        ax = Axes(
            x_range=[0, x_max, x_step],
            y_range=[0, y_max, y_step],
            x_length=x_length,
            y_length=y_length,
            tips=False,
            axis_config={"include_numbers": True, "font_size": 24},
        )
        x_label = T("Number of sampled columns", 26).next_to(ax.x_axis, DOWN, buff=0.45)
        y_label = T(y_title, 26).rotate(PI / 2).next_to(ax.y_axis, LEFT, buff=0.45)
        return VGroup(ax, x_label, y_label).center().shift(DOWN * 0.35)

    @staticmethod
    def dots(ax, xs, ys, color, y_cap=None, radius=0.07):
        group = VGroup()
        for x, y in zip(xs, ys):
            shown = min(y, y_cap) if y_cap else y
            group.add(Dot(ax.c2p(x, shown), radius=radius, color=color))
        return group

    @staticmethod
    def off_chart(dot, color):
        """Small upward arrow marking a point clipped at the top of the axes."""
        return Arrow(dot.get_center(), dot.get_center() + UP * 0.45, buff=0.1, color=color,
                     stroke_width=4, max_tip_length_to_length_ratio=0.4)

    @staticmethod
    def legend(*entries):
        return VGroup(*[
            VGroup(Dot(color=c, radius=0.08), T(t, 28)).arrange(RIGHT, buff=0.15)
            for t, c in entries
        ]).arrange(DOWN, aligned_edge=LEFT, buff=0.15)

    def slide_title(self, text):
        """Show the slide title at the top, replacing the previous one. Returns it for layout."""
        new = T(text, TITLE_SIZE).to_edge(UP, buff=0.3)
        old = getattr(self, "_title", None)
        if old is None:
            self.play(FadeIn(new, shift=DOWN * 0.2), run_time=0.6)
        else:
            self.play(FadeOut(old, shift=UP * 0.2), FadeIn(new, shift=UP * 0.2), run_time=0.6)
        self._title = new
        return new

    def confirm(self, text, narration):
        """Replace the slide title with a green 'Prediction n confirmed: ...' banner, while it's said."""
        banner = VGroup(MathTex(r"\checkmark", color=GREEN, font_size=50), T(text, 36, GREEN)
                        ).arrange(RIGHT, buff=0.2).to_edge(UP, buff=0.3)
        old = getattr(self, "_title", None)
        with self.voiceover(narration):
            self.play(*([FadeOut(old, shift=UP * 0.2)] if old else []), FadeIn(banner, shift=UP * 0.2), run_time=0.8)
        self._title = banner
        self.wait(1.2)

    def show_roadmap(self, idx, narration):
        """Flash the story pyramid with one branch highlighted."""
        rm = roadmap()
        top, boxes, subs, links = rm
        self.play(FadeIn(rm), run_time=0.8)
        others = [b for i, b in enumerate(boxes) if i != idx]
        with self.voiceover(narration):
            self.play(*[b.animate.fade(0.7) for b in others], top.animate.fade(0.5),
                      subs.animate.fade(0.7), links.animate.fade(0.7),
                      boxes[idx][0].animate.set_stroke(HIGHLIGHT, width=6))
        self.play(FadeOut(rm), run_time=0.6)


TITLE_SIZE = 44
CELL_W, CELL_H = 0.32, 0.12


def data_matrix(n_cols, color, n_rows=32):
    """The data set as a grid of column bars: one bar per column, 32 cars tall."""
    return VGroup(*[
        Rectangle(width=CELL_W * 0.8, height=n_rows * CELL_H, stroke_width=0,
                  fill_color=color, fill_opacity=0.8)
        for _ in range(n_cols)
    ]).arrange(RIGHT, buff=CELL_W * 0.2)


def row_stripes(cols, rows, color=HIGHLIGHT):
    """Highlight stripes across `cols` for the given row indices (0 = top car)."""
    top, x = cols.get_top()[1], cols.get_center()[0]
    h = cols.height / 32
    return VGroup(*[
        Rectangle(width=cols.width + 0.1, height=h * 0.85, stroke_width=0,
                  fill_color=color, fill_opacity=0.75).move_to([x, top - (r + 0.5) * h, 0])
        for r in rows
    ])


def roadmap():
    """The story as a Minto pyramid: governing thought; why, the escape, then a test of three predictions."""
    top_box = RoundedRectangle(width=12, height=1.3, corner_radius=0.15, color=HIGHLIGHT)
    top = VGroup(top_box, T(r"The spike sits where parameters $=$ training rows:\\"
                            r"exactly one solution, so the model must fit the noise.", 32).move_to(top_box))
    specs = [("Why the spike?", r"one solution,\\forced to fit noise"),
             ("Escape 1", r"why do more\\parameters help?"),
             ("Escape 2", r"what does\\regularization do?"),
             ("Real data", r"does it agree?\\three predictions")]
    boxes = VGroup()
    for head, body in specs:
        box = RoundedRectangle(width=2.95, height=1.55, corner_radius=0.15, color=WHITE)
        text = VGroup(T(head, 34, HIGHLIGHT), T(body, 28)).arrange(DOWN, buff=0.12).move_to(box)
        boxes.add(VGroup(box, text))
    boxes.arrange(RIGHT, buff=0.25)
    subs = VGroup()
    for label in ["1. spike where rows = parameters", "2. weights blow up there", "3. ridge removes it"]:
        box = RoundedRectangle(width=4.4, height=0.55, corner_radius=0.1, color=GREY_B)
        subs.add(VGroup(box, T(label, 26).move_to(box)))
    subs.arrange(DOWN, buff=0.12)
    top.to_edge(UP, buff=1.15)
    boxes.next_to(top, DOWN, buff=0.6)
    subs.next_to(boxes[3], DOWN, buff=0.3).align_to(boxes[3], RIGHT)
    links = VGroup(*[Line(top.get_bottom(), b.get_top(), color=GREY_B, stroke_width=2) for b in boxes],
                   Line(boxes[3].get_bottom(), subs.get_top(), color=GREY_B, stroke_width=2))
    return VGroup(top, boxes, subs, links)


def clipped_line(plane, a, b, c, color, x_range, y_range, **kwargs):
    """Segment of the line a*x + b*y = c inside the plane's visible box."""
    (x0, x1), (y0, y1) = x_range, y_range
    pts = []
    if abs(b) > 1e-9:
        for x in (x0, x1):
            y = (c - a * x) / b
            if y0 - 1e-9 <= y <= y1 + 1e-9:
                pts.append((x, y))
    if abs(a) > 1e-9:
        for y in (y0, y1):
            x = (c - b * y) / a
            if x0 - 1e-9 <= x <= x1 + 1e-9:
                pts.append((x, y))
    pts = sorted(set((round(p[0], 9), round(p[1], 9)) for p in pts))
    if len(pts) < 2:
        return VMobject()
    return Line(plane.c2p(*pts[0]), plane.c2p(*pts[-1]), color=color, **kwargs)


# ---------------------------------------------------------------------------
# 1. Title, cold open on the real spike, and the roadmap
# ---------------------------------------------------------------------------
def padlock(color=RED, open_=True, scale=1.0):
    """A padlock icon; open_ lifts and swings the shackle (the shackles broken)."""
    body = RoundedRectangle(width=0.56, height=0.46, corner_radius=0.07, stroke_width=0,
                            fill_color=color, fill_opacity=1)
    hole = VGroup(Dot(radius=0.05, color=BLACK), Rectangle(width=0.04, height=0.12, stroke_width=0,
                  fill_color=BLACK, fill_opacity=1).shift(DOWN * 0.06)).move_to(body).shift(DOWN * 0.02)
    shackle = Arc(radius=0.18, start_angle=0, angle=PI, color=color, stroke_width=7)
    legs = VGroup(Line(shackle.get_start(), shackle.get_start() + DOWN * 0.12, color=color, stroke_width=7),
                  Line(shackle.get_end(), shackle.get_end() + DOWN * 0.12, color=color, stroke_width=7))
    hoop = VGroup(shackle, legs).next_to(body, UP, buff=-0.04)
    if open_:
        hoop.rotate(0.45, about_point=hoop.get_corner(DL)).shift(UP * 0.12)
    return VGroup(hoop, body, hole).scale(scale)


def spike_picture(width=7.0, height=3.0, cap=30, radius=0.07, lock_scale=1.0):
    """The double-descent result (7 training rows) with an open padlock at the spike."""
    d = load("double_descent_7rows.csv")
    ax = Axes(x_range=[0, 31, 5], y_range=[0, cap, 10], x_length=width, y_length=height, tips=False,
              axis_config={"include_ticks": False, "stroke_width": 3})
    pts = VGroup(*[Dot(ax.c2p(x, min(y, cap)), radius=radius, color=TEST_COLOR)
                   for x, y in zip(d["columns"], d["test"])])
    line = DashedLine(ax.c2p(6, 0), ax.c2p(6, cap), color=RED, stroke_width=3)
    lock = padlock(scale=lock_scale).next_to(ax.c2p(6, cap), UP, buff=0.12)
    return VGroup(ax, line, pts, lock)


class Title(DDScene):
    def build(self):
        title = VGroup(
            T(r"How double descent breaks the shackles", 56),
            T(r"of the interpolation threshold", 56),
        ).arrange(DOWN, buff=0.25).move_to(UP * 2.35)
        pic = spike_picture().move_to(DOWN * 1.0)
        with self.voiceover("How double descent breaks the shackles of the interpolation threshold."):
            self.play(Write(title), FadeIn(pic[:3]), run_time=2.5)
            self.play(FadeIn(pic[3], shift=DOWN * 0.2, scale=1.3))
        self.wait(1)


class ColdOpen(DDScene):
    """A short recap of the series' lead-in (video 2), then this video's own question."""

    def classical(self):
        """Beat 1: the classical picture, as a schematic U (no data: the real mtcars U comes later)."""
        self.slide_title("The classical picture")
        TH, XM, YM = 6.0, 12.0, 10.0
        ax = Axes(x_range=[0, XM, 1], y_range=[0, YM, 1], x_length=10, y_length=3.9, tips=False,
                  axis_config={"include_ticks": False, "stroke_width": 3}).move_to(RIGHT * 0.3 + DOWN * 0.05)
        x_lab = T("Number of parameters", 26).next_to(ax.x_axis, DOWN, buff=0.2)
        y_lab = T("Test error", 26).rotate(PI / 2).next_to(ax.y_axis, LEFT, buff=0.2)

        def f(x):
            return 2.6 + 0.3 * (x - 2.2) ** 2 + 0.22 / (TH - x)   # a gentle U, then an explosion
        xs = np.linspace(0.4, TH - 0.01, 4000)
        x_end = xs[np.argmax(np.array([f(x) for x in xs]) > YM - 0.3)]
        lo = xs[xs < 4]
        x_min = lo[np.argmin([f(x) for x in lo])]
        fall = ax.plot(f, x_range=[0.4, x_min, 0.01], color=TEST_COLOR, stroke_width=6)
        climb = ax.plot(f, x_range=[x_min, 5.6, 0.01], color=TEST_COLOR, stroke_width=6)
        boom = ax.plot(f, x_range=[5.6, x_end, 0.002], color=TEST_COLOR, stroke_width=6)
        up = Arrow(ax.c2p(x_end, YM - 0.3), ax.c2p(x_end, YM - 0.3) + UP * 0.45, buff=0, color=RED,
                   stroke_width=5, max_tip_length_to_length_ratio=0.4)
        line = DashedLine(ax.c2p(TH, 0), ax.c2p(TH, YM), color=RED, stroke_width=3)
        line_lab = T(r"interpolation threshold\\(parameters $=$ training examples)", 24, RED)
        line_lab.next_to(ax.c2p(TH, 1.2), RIGHT, buff=0.15)
        past = T(r"far past the threshold:\\expected disaster", 32, RED).move_to(ax.c2p(9.3, 6.5))
        with self.voiceover(
            "For decades, statisticians taught the bias-variance trade-off. As a model gets more "
            "parameters, its test error <bookmark mark='f'/>first falls, <bookmark mark='c'/>then "
            "climbs, and <bookmark mark='t'/>explodes at the interpolation threshold, where the model "
            "can fit every training point, noise and all. <bookmark mark='d'/>Far past the threshold, "
            "by this picture: disaster."
        ):
            self.play(Create(ax), FadeIn(x_lab, y_lab), run_time=1)
            self.wait_until_bookmark("f")
            self.play(Create(fall), run_time=0.8)
            self.wait_until_bookmark("c")
            self.play(Create(climb), run_time=0.8)
            self.wait_until_bookmark("t")
            self.play(Create(line), FadeIn(line_lab), Create(boom), run_time=0.8)
            self.play(GrowArrow(up), run_time=0.3)
            self.wait_until_bookmark("d")
            self.play(FadeIn(past, shift=UP * 0.15))
        self.wait(0.3)
        self.play(FadeOut(VGroup(ax, x_lab, y_lab, fall, climb, boom, up, line, line_lab, past)), run_time=0.6)

    def alexnet(self):
        """Beat 2: AlexNet to scale (as in the companion video): 50 times wider than tall."""
        self.slide_title("Then deep learning went far past it")
        strip_w = 12.5
        strip_h = strip_w * 1.2 / 60
        strip = Rectangle(width=strip_w, height=strip_h, stroke_width=0, fill_color=HIGHLIGHT, fill_opacity=0.85)
        strip.move_to(UP * 0.35)
        square = Square(strip_h, stroke_color=RED, stroke_width=4, fill_color=HIGHLIGHT, fill_opacity=0.85)
        square.align_to(strip, LEFT).align_to(strip, UP)
        sq_lab = T(r"parameters $=$ examples", 26, RED).next_to(square, UP, buff=0.6).align_to(square, LEFT)
        sq_arrow = Arrow(sq_lab.get_bottom() + LEFT * 0.4, square.get_top(), buff=0.05, color=RED, stroke_width=3,
                         max_tip_length_to_length_ratio=0.25)
        height_lab = T(r"$\approx$ 1.2 million training images (the strip's height)", 26, GREEN)
        height_lab.next_to(strip, UP, buff=0.25).align_to(strip, RIGHT)
        brace = Brace(strip, DOWN, buff=0.08, color=HIGHLIGHT)
        width_lab = T(r"$\approx$ 60 million parameters: 50 times more than examples", 30, HIGHLIGHT)
        width_lab.next_to(brace, DOWN, buff=0.08)
        who = T(r"\textbf{AlexNet} (Krizhevsky, Sutskever \& Hinton, 2012)", 30).to_edge(UP, buff=1.15)
        result = VGroup(T(r"believed: doomed to overfit.", 30, TEST_COLOR),
                        T(r"result: \textbf{won by a wide margin}", 30, TEST_COLOR)
                        ).arrange(RIGHT, buff=0.4).move_to(DOWN * 1.45)
        footnote = T(r"AlexNet also used dropout and data augmentation; nets trained without them\\"
                     r"still generalized nearly as well (Zhang et al., 2017).",
                     22, GREY_B).next_to(result, DOWN, buff=0.25)
        with self.voiceover(
            "Then deep learning went far past it. <bookmark mark='a'/>In 2012, AlexNet was trained on "
            "<bookmark mark='i'/>1.2 million images, <bookmark mark='m'/>with sixty million parameters, "
            "fifty times more parameters than examples."
        ):
            self.wait_until_bookmark("a")
            self.play(FadeIn(who))
            self.wait_until_bookmark("i")
            self.play(FadeIn(square), FadeIn(height_lab), FadeIn(sq_lab), GrowArrow(sq_arrow))
            self.wait_until_bookmark("m")
            self.play(ReplacementTransform(square.copy().set_stroke(width=0), strip), GrowFromEdge(brace, LEFT),
                      FadeIn(width_lab), run_time=2)
            self.bring_to_front(square)
        with self.voiceover(
            "Researchers believed such nets were doomed to overfit. <bookmark mark='w'/>Instead, "
            "AlexNet won a major contest by a wide margin."
        ):
            self.play(FadeIn(result[0], shift=UP * 0.15))
            self.wait_until_bookmark("w")
            self.play(FadeIn(result[1], shift=UP * 0.15), FadeIn(footnote))
        self.wait(1.5)   # time to read the footnote
        self.play(FadeOut(VGroup(who, strip, square, sq_lab, sq_arrow, height_lab, brace, width_lab, result,
                                 footnote)), run_time=0.6)

    def build(self):
        self.classical()
        self.alexnet()
        # Beat 3: the same shape in plain linear regression, on real data.
        self.slide_title("A puzzle: more columns, less error?")
        d = load("double_descent_7rows.csv")
        plot = self.error_axes(31, 70, 5, 10)
        ax = plot[0]
        test = self.dots(ax, d["columns"], d["test"], TEST_COLOR)
        spike = test[5]
        with self.voiceover(
            "And the same shape turns up in plain linear regression. Here's one predicting the fuel "
            "efficiency of cars. <bookmark mark='more'/>As we give it more and more columns of data, its "
            "test error creeps up, then <bookmark mark='boom'/>explodes, and then, strangely, "
            "<bookmark mark='fall'/>it falls again, ending up lower than where it started."
        ) as tracker:
            self.play(Create(plot), run_time=1.2)
            self.wait_until_bookmark("more")
            for p in test[:5]:
                self.play(GrowFromCenter(p), run_time=0.45)
            self.wait_until_bookmark("boom")
            self.play(GrowFromCenter(spike), run_time=0.4)
            self.play(Flash(spike, color=RED, flash_radius=0.4))
            self.wait_until_bookmark("fall")
            self.play(LaggedStart(*[GrowFromCenter(p) for p in test[6:]], lag_ratio=0.25),
                      run_time=max(1.5, tracker.get_remaining_duration() - 0.3))
        self.wait(0.4)
        # Beat 4: this video's focus, distinct from the companion video's.
        label = T("double descent", 40, HIGHLIGHT).move_to(ax.c2p(19, 34))
        prev_note = T(r"companion video: \emph{which} data sets let more\\parameters bring test error back down", 26, GREY_B).move_to(ax.c2p(19, 24))
        this_note = T(r"this video: \emph{why} the spike is exactly here, and how to escape it", 28, WHITE)
        this_note.move_to(ax.c2p(19, 58))
        this_arrow = Arrow(this_note.get_left() + DOWN * 0.15, spike.get_center(), buff=0.15, color=WHITE,
                           stroke_width=3, max_tip_length_to_length_ratio=0.15)
        with self.voiceover(
            "This is <bookmark mark='dd'/>double descent. <bookmark mark='prev'/>The companion video shows "
            "which data sets let more parameters bring test error back down. <bookmark mark='this'/>This one asks why the spike sits "
            "exactly where it does, and how models escape it."
        ):
            self.wait_until_bookmark("dd")
            self.play(Write(label))
            self.wait_until_bookmark("prev")
            self.play(FadeIn(prev_note))
            self.wait_until_bookmark("this")
            self.play(FadeIn(this_note), GrowArrow(this_arrow))
        self.wait(0.8)


class Roadmap(DDScene):
    def build(self):
        self.slide_title("The plan")
        top, boxes, subs, links = rm = roadmap()
        with self.voiceover(
            "Here's the plan, starting with the punchline. <bookmark mark='top'/>The spike sits "
            "exactly where the number of parameters equals the number of training rows, because "
            "there the equations have exactly one solution, and it has to fit the noise."
        ):
            self.wait_until_bookmark("top")
            self.play(Create(top[0]), Write(top[1]), run_time=2)
        with self.voiceover(
            "First, <bookmark mark='b0'/>why the spike? Then two escapes: <bookmark mark='b1'/>why more "
            "parameters help, and <bookmark mark='b2'/>what regularization does. And finally, "
            "<bookmark mark='b3'/>does real data agree? The explanation makes <bookmark mark='subs'/>three "
            "predictions, and we'll check each one."
        ):
            for i in range(4):
                self.wait_until_bookmark(f"b{i}")
                self.play(Create(links[i]), FadeIn(boxes[i], shift=DOWN * 0.2), run_time=0.8)
                if i == 3:
                    self.wait_until_bookmark("subs")
                    self.play(Create(links[4]), LaggedStart(*[FadeIn(b) for b in subs], lag_ratio=0.4))
        self.wait(1)


# ---------------------------------------------------------------------------
# 2. The experiment, set up in one pass (data, noise columns, resampling)
# ---------------------------------------------------------------------------
class Setup(DDScene):
    def build(self):
        self.show_roadmap(3, "That's the explanation. If it's right, real data should show three things: "
                             "the spike lands where rows equal parameters, the weights blow up there, "
                             "and ridge removes the spike. Let's check.")
        title = self.slide_title("The experiment")
        with open(DATA / "mt_cars.csv") as f:
            cars = list(csv.DictReader(f))[:4]
        shown = ["mpg", "cyl", "disp", "hp", "wt"]
        table = Table(
            [[r["model"]] + [r[c] for c in shown] + [r"\dots"] for r in cars],
            col_labels=[T(c, 30) for c in ["car"] + shown + [r"+5 more"]],
            element_to_mobject=lambda s: T(s, 28),
            include_outer_lines=False,
            h_buff=0.6, v_buff=0.3,
        ).scale(1.15).center().shift(UP * 0.2)
        mpg_box = SurroundingRectangle(table.get_columns()[1], color=HIGHLIGHT, buff=0.12)
        mpg_lab = T("predict this", 30, HIGHLIGHT).next_to(mpg_box, DOWN)
        feat_box = SurroundingRectangle(VGroup(*table.get_columns()[2:]), color=TEST_COLOR, buff=0.12)
        feat_lab = T("from 10 columns: one weight each", 30, TEST_COLOR).next_to(feat_box, DOWN)
        with self.voiceover(
            "The data: the classic M T cars data set, 32 car models with ten numeric columns, like "
            "weight and horsepower, used to <bookmark mark='mpg'/>predict fuel efficiency in miles "
            "per gallon. In a linear regression, <bookmark mark='feat'/>each column gets one weight, "
            "so the number of columns sets the number of parameters."
        ):
            self.play(FadeIn(table), run_time=1.2)
            self.wait_until_bookmark("mpg")
            self.play(Create(mpg_box), FadeIn(mpg_lab))
            self.wait_until_bookmark("feat")
            self.play(Create(feat_box), FadeIn(feat_lab))

        # Before modifying it: plain mtcars is well-specified, and shows the classic U.
        u = load("u_curve_15rows.csv")
        uplot = self.error_axes(10.5, 8, 1, 2, x_length=6.5, y_length=3.6).move_to(DOWN * 0.25)
        uax = uplot[0]
        udots = self.dots(uax, u["columns"], u["test"], TEST_COLOR)
        ulab = T("plain mtcars, 15 training rows", 28, TEST_COLOR).next_to(uax.c2p(5.5, 8), DOWN, buff=0.1)
        with self.voiceover(
            "On its own, M T cars is <bookmark mark='ws'/>well-specified: its columns, like "
            "<bookmark mark='eh'/>engine size and horsepower, were measured and published in Motor Trend "
            "magazine in 1974, then collected for teaching regression, because they might matter for fuel "
            "efficiency. With fifteen training rows, "
            "<bookmark mark='u'/>test error traces the classic bias-variance U. "
            "<bookmark mark='ns'/>No spike here."
        ) as tracker:
            self.wait_until_bookmark("eh")   # light up displacement (engine size) and horsepower as they're named
            eh_box = SurroundingRectangle(VGroup(table.get_columns()[3], table.get_columns()[4]), color=HIGHLIGHT, buff=0.08)
            self.play(Create(eh_box))
            self.wait_until_bookmark("u")
            self.play(FadeOut(eh_box), run_time=0.3)
            self.play(FadeOut(table, mpg_box, mpg_lab, feat_box, feat_lab), FadeIn(uplot), FadeIn(ulab), run_time=0.8)
            for dot in udots:
                self.play(GrowFromCenter(dot), run_time=0.3)
            self.wait_until_bookmark("ns")
            self.play(Indicate(udots, color=WHITE, scale_factor=1.3), run_time=0.8)
        self.wait(1.2)   # let the U register
        self.play(FadeOut(uplot, udots, ulab))

        # The data as a grid: 32 cars by 10 real + 20 noise columns; 7 rows train.
        real = data_matrix(10, TEST_COLOR)
        noise = data_matrix(20, GREY_D)
        cols = VGroup(*real, *noise).arrange(RIGHT, buff=CELL_W * 0.2).shift(LEFT * 1.6 + DOWN * 0.3)
        real_lab = T("10 mtcars columns", 28, TEST_COLOR).next_to(real, UP)
        noise_lab = T("+ 20 columns of random noise", 28, GREY_B).next_to(noise, UP).align_to(real_lab, DOWN)
        cars_lab = T("32 cars", 28).rotate(PI / 2).next_to(cols, LEFT, buff=0.25)
        motive = T(r"Modified to fit the conditions for double descent:\\a little signal, many noisy features, few training rows",
                   30, HIGHLIGHT).move_to(UP * 2.6)
        # Dar et al.'s conditions, as a checklist that builds while they are spoken.
        checklist = VGroup(T(r"$\bullet$ a little real signal", 30, TEST_COLOR),
                           T(r"$\bullet$ hidden among many noisy features", 30, GREY_A),
                           T(r"$\bullet$ more parameters than training rows", 30, HIGHLIGHT),
                           T(r"Dar, Muthukumar \& Baraniuk (2021), Sec.~3.1.3", 22, GREY_B)
                           ).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        rng = np.random.default_rng(4)

        def pick_rows():
            return sorted(rng.choice(32, 7, replace=False))

        def column_pick(k):
            chosen = set(rng.choice(30, k, replace=False))
            return [c.animate.set_fill(opacity=0.85 if i in chosen else 0.12) for i, c in enumerate(cols)]

        stripes = row_stripes(cols, pick_rows())
        side = VGroup(T("train: 7 random cars", 28, HIGHLIGHT), T("test: the other 25", 28),
                      T("columns: a random subset", 28, TEST_COLOR)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        side.next_to(cols, RIGHT, buff=0.45)
        counter = Integer(1).set_color(GREY_B)
        counter_lab = VGroup(T(r"resample \#", 28, GREY_B), counter).arrange(RIGHT, buff=0.1).next_to(side, DOWN, buff=0.4,
                                                                                                     aligned_edge=LEFT)
        with self.voiceover(
            "To get double descent, we need the right conditions. Dar and colleagues' theory says "
            "it's most likely with <bookmark mark='c1'/>a little real signal, <bookmark mark='c2'/>hidden "
            "among many noisy features, and <bookmark mark='c3'/>more parameters than training rows. "
            "So we <bookmark mark='build'/>modify M T cars, on purpose, to fit those conditions. "
            "<bookmark mark='noise'/>We add 20 columns of pure random noise, and "
            "<bookmark mark='rows'/>train on just 7 cars, testing on the other 25. Each round, "
            "the model also gets <bookmark mark='cols'/>a random subset of the columns. That's how "
            "we dial the number of parameters up and down. Then we <bookmark mark='again'/>repeat "
            "it a thousand times and average."
        ):
            self.play(FadeIn(real, lag_ratio=0.1), FadeIn(real_lab), FadeIn(cars_lab))
            checklist.move_to(noise.get_center())
            q = T("?", 120, HIGHLIGHT).move_to(noise.get_center())
            self.play(FadeIn(q, scale=1.4))
            self.wait_until_bookmark("c1")
            self.play(FadeOut(q), FadeIn(checklist[0], shift=RIGHT * 0.2), Indicate(real, color=WHITE, scale_factor=1.03))
            self.wait_until_bookmark("c2")
            self.play(FadeIn(checklist[1], shift=RIGHT * 0.2))
            self.wait_until_bookmark("c3")
            self.play(FadeIn(checklist[2], shift=RIGHT * 0.2), FadeIn(checklist[3]))
            self.wait_until_bookmark("build")
            self.play(FadeIn(motive, shift=DOWN * 0.15))
            self.wait_until_bookmark("noise")
            self.play(FadeOut(checklist), FadeIn(noise, lag_ratio=0.05), FadeIn(noise_lab))
            self.wait_until_bookmark("rows")
            self.play(FadeIn(stripes, lag_ratio=0.2), FadeIn(side[0]), FadeIn(side[1]))
            self.wait_until_bookmark("cols")
            self.play(*column_pick(6), FadeIn(side[2]))
            self.wait_until_bookmark("again")
            self.play(FadeIn(counter_lab))
            for n in range(2, 7):
                self.play(Transform(stripes, row_stripes(cols, pick_rows())), *column_pick(int(rng.integers(2, 25))),
                          counter.animate.set_value(n), run_time=0.45)
            self.play(counter.animate.set_value(1000), run_time=0.8)
        self.wait(0.5)


# ---------------------------------------------------------------------------
# 3. Double descent with noise columns (blog figure 2) + parameterization ratio
# ---------------------------------------------------------------------------
class DoubleDescent(DDScene):
    def build(self):
        d = load("double_descent_7rows.csv")
        plot = self.error_axes(31, 70, 5, 10)
        ax = plot[0]
        test = self.dots(ax, d["columns"], d["test"], TEST_COLOR)
        self.slide_title("Double descent")
        with self.voiceover(
            "Prediction one: the spike should sit where parameters equal training rows. Here's the "
            "result, the curve from the start. Test error rises at first. Then, at "
            "<bookmark mark='six'/>six columns, it explodes, and after the spike it falls, "
            "and keeps falling."
        ):
            self.play(Create(plot), run_time=1.5)
            self.play(LaggedStart(*[GrowFromCenter(p) for p in test[:5]], lag_ratio=0.3), run_time=1.5)
            self.wait_until_bookmark("six")
            self.play(GrowFromCenter(test[5]), run_time=0.4)
            self.play(Flash(test[5], color=RED, flash_radius=0.4),
                      LaggedStart(*[GrowFromCenter(p) for p in test[6:]], lag_ratio=0.1), run_time=2.5)

        train = self.dots(ax, d["columns"], d["train"], TRAIN_COLOR, radius=0.05)
        eq = VGroup(
            MathTex(r"6 \text{ columns} + 1 \text{ intercept}", font_size=38),
            MathTex(r"= 7 \text{ parameters} = 7 \text{ rows}", font_size=38),
        ).arrange(DOWN, aligned_edge=LEFT).move_to(ax.c2p(19, 35))
        self.slide_title("Why six columns?")
        with self.voiceover(
            "Why six? Look at training error, in orange. At six columns it "
            "<bookmark mark='zero'/>drops to zero: the model fits all 7 training cars perfectly. "
            "Linear regression also fits an intercept, so <bookmark mark='eq'/>six columns plus one "
            "intercept is seven parameters, for seven rows. Seven equations, seven unknowns: exactly the "
            "threshold, as predicted."
        ):
            self.play(LaggedStart(*[GrowFromCenter(p) for p in train[:6]], lag_ratio=0.3), run_time=2)
            self.wait_until_bookmark("zero")
            self.play(Indicate(train[5], color=HIGHLIGHT, scale_factor=2),
                      LaggedStart(*[GrowFromCenter(p) for p in train[6:]], lag_ratio=0.05))
            self.wait_until_bookmark("eq")
            self.play(Write(eq))

        threshold = DashedLine(ax.c2p(6, 0), ax.c2p(6, 70), color=RED)
        th_lab = T("interpolation threshold", 28, RED).next_to(ax.c2p(6, 55), RIGHT, buff=0.15)
        under = T("under-\\\\parameterized", 28, GREY_A).move_to(ax.c2p(3, 32))
        over = T("overparameterized", 28, HIGHLIGHT).move_to(ax.c2p(18, 25))
        with self.voiceover(
            "That point is the <bookmark mark='th'/>interpolation threshold, with the "
            "<bookmark mark='under'/>underparameterized side to its left, and the "
            "<bookmark mark='over'/>overparameterized side to its right."
        ):
            self.play(FadeOut(eq))
            self.wait_until_bookmark("th")
            self.slide_title("The interpolation threshold")
            self.play(Create(threshold), FadeIn(th_lab))
            self.wait_until_bookmark("under")
            self.play(FadeIn(under))
            self.wait_until_bookmark("over")
            self.play(FadeIn(over))
        self.play(FadeOut(plot, test, train, threshold, th_lab, under, over))



# ---------------------------------------------------------------------------
# 4. Moving the spike by changing the number of rows (blog figure 4)
# ---------------------------------------------------------------------------
class MovingSpike(DDScene):
    Y_CAP = 30

    def build(self):
        d = load("moving_spike.csv")
        title = self.slide_title("Moving the threshold: change the training rows")
        plot = self.error_axes(14.5, self.Y_CAP, 1, 5, x_length=9, y_length=4.4).to_edge(RIGHT, buff=0.4)
        ax = plot[0]
        cols = d["columns"]

        # Left panel: a stack of training rows that grows, with a big row count.
        count_lab = T("training rows", 30)
        count = Integer(3, font_size=110, color=HIGHLIGHT)
        header = VGroup(count, count_lab).arrange(DOWN, buff=0.15).next_to(title, DOWN, buff=0.4).to_edge(LEFT, buff=0.7)
        row_rects = VGroup(*[
            RoundedRectangle(width=1.6, height=0.26, corner_radius=0.06, stroke_width=0,
                             fill_color=HIGHLIGHT, fill_opacity=0.8)
            for _ in range(7)
        ]).arrange(DOWN, buff=0.08).next_to(header, DOWN, buff=0.4)

        def curve(rows):
            pts = self.dots(ax, cols, d[f"test_{rows}rows"], TEST_COLOR, y_cap=self.Y_CAP)
            spike = pts[rows - 2]   # stays blue, like every test-error point; the red line marks it
            arrow = self.off_chart(spike, TEST_COLOR) if d[f"test_{rows}rows"][rows - 2] > self.Y_CAP else VMobject()
            line = DashedLine(ax.c2p(rows - 1, 0), ax.c2p(rows - 1, self.Y_CAP), color=RED)
            label = MathTex(rf"\text{{spike at }} {rows - 1} \text{{ columns}}", font_size=34,
                            color=RED).next_to(ax.c2p(rows - 1, self.Y_CAP * 0.82), RIGHT, buff=0.15)
            return VGroup(pts, line, arrow, label)

        with self.voiceover(
            "If the spike really comes from N equations in N unknowns, we should be able to move it. "
            "Train on just <bookmark mark='r3'/>three rows, and the spike lands at two columns: "
            "two columns plus the intercept make three parameters."
        ):
            self.play(Create(plot), run_time=1.5)
            self.wait_until_bookmark("r3")
            self.play(FadeIn(header), LaggedStart(*[GrowFromEdge(r, LEFT) for r in row_rects[:3]],
                                                  lag_ratio=0.3))
            current = curve(3)
            self.play(FadeIn(current))

        # Pause and predict.
        predict = VGroup(T("4 training rows:", 34, HIGHLIGHT), T("spike at ? columns", 34, RED)
                         ).arrange(DOWN, buff=0.1).move_to(VGroup(*row_rects[3:]))  # where rows 4-7 will grow
        with self.voiceover("Now add a row. With four training rows, where will the spike land?"):
            self.play(FadeIn(predict, shift=UP * 0.15))
        self.wait(1.8)
        self.play(FadeOut(predict))
        with self.voiceover(
            "<bookmark mark='r4'/>Three columns, because three columns plus the intercept make four "
            "parameters, for four rows. "
            "<bookmark mark='r5'/>Five rows: spike at four. <bookmark mark='r6'/>Six rows, spike at five. "
            "<bookmark mark='r7'/>Seven rows, spike at six. Each extra training row pushes the spike "
            "one column to the right. We control the interpolation threshold at will."
        ):
            for rows in range(4, 8):
                self.wait_until_bookmark(f"r{rows}")
                nxt = curve(rows)
                self.play(
                    GrowFromEdge(row_rects[rows - 1], LEFT),
                    count.animate.set_value(rows),
                    Transform(current[0], nxt[0]), Transform(current[1], nxt[1]),
                    FadeTransform(current[2], nxt[2]), FadeTransform(current[3], nxt[3]),
                    run_time=0.8,
                )
                current = VGroup(current[0], current[1], nxt[2], nxt[3])
                self.play(Indicate(count, color=HIGHLIGHT, scale_factor=1.3), run_time=0.6)
        self.confirm(r"Prediction 1 confirmed: the spike sits where parameters $=$ training rows",
                     "Prediction one, that the spike sits where parameters equal training rows, is confirmed "
                     "on our data.")
        self.wait(0.3)


# ---------------------------------------------------------------------------
# 5. The shackles: lines in the plane, then noise
# ---------------------------------------------------------------------------
def spring(p, q, color, coils=6, amp=0.06):
    """A zigzag spring drawn from screen point p to screen point q."""
    p, q = np.array(p), np.array(q)
    d = q - p
    length = np.linalg.norm(d)
    if length < 0.05:
        return VMobject()
    u = d / length
    n = np.array([-u[1], u[0], 0])
    lead = 0.15 * length
    pts = [p, p + u * lead]
    k = 2 * coils
    for j in range(1, k):
        pts.append(p + u * (lead + (length - 2 * lead) * j / k) + n * amp * (1 if j % 2 else -1))
    pts += [q - u * lead, q]
    return VMobject(color=color, stroke_width=2.5).set_points_as_corners(pts)


class ThreeCases(DDScene):
    X_RANGE = (-0.5, 4.5)
    Y_RANGE = (-0.5, 3.5)
    UNIT = 0.72
    SIGMA = 0.7
    STILL = False   # True: a static still for the blog (no narration, no noise)

    # Each equation a*w1 + b*w2 = c.
    # Left panel: three lines forming an even triangle around (2, 1.5), each 0.8 away from it, so the
    # least-squares point sits in the middle and all three springs are long enough to see.
    L1 = (1.0, -2.0, 1.0)    # row 1: x = (1, -2), y = 1
    L2 = (1.0, 2.0, 7.0)     # row 2: x = (1,  2), y = 7
    L3 = (2.0, 1.0, 4.0)     # row 3: x = (2,  1), y = 4  (all rows have length sqrt(5): equal springs = least squares)
    # Middle panel: two nearly parallel lines (about 6 degrees apart), so the crossing swings.
    A = (2.0, 4.0, 10.0)
    B = (2.5, 4.0, 11.0)

    def build(self):
        if not self.STILL:
            self.show_roadmap(0, "First, why does the spike happen?")
        title = T(r"Three cases: too many, exactly enough, too few equations", TITLE_SIZE).to_edge(UP, buff=0.3)
        if self.STILL:
            self.add(title)
        else:
            title = self.slide_title(r"The setup: each row is an equation")
        # The setup, built up: data -> model -> one equation per row -> N and p -> numbers -> lines.
        rowcol = [BLUE, TEAL, PURPLE_B]
        nums = [(1, -2, 1), (1, 2, 7), (2, 1, 4)]
        table = MathTable([[f"x_{{{k}1}}", f"x_{{{k}2}}", f"y_{k}"] for k in (1, 2, 3)],
                          col_labels=[MathTex("x_1"), MathTex("x_2"), MathTex("y")],
                          include_outer_lines=False, h_buff=0.9, v_buff=0.45).scale(0.8).move_to(LEFT * 4.9 + DOWN * 0.1)
        data_lab = T("data: 3 rows", 28, GREY_A).next_to(table, UP, buff=0.25)
        model = MathTex(r"\hat y", "=", "w_1", "x_1", "+", "w_2", "x_2", font_size=48).move_to(RIGHT * 2.9 + UP * 1.9)
        model[2].set_color(HIGHLIGHT); model[5].set_color(HIGHLIGHT)
        model_lab = T("model: two weights", 28, GREY_A).next_to(model, UP, buff=0.2)

        def eq_sym(k):
            return MathTex(f"x_{{{k}1}}", r"\,", "w_1", "+", f"x_{{{k}2}}", r"\,", "w_2", "=", f"y_{k}", font_size=42)

        def eq_num(k):
            a1, a2, yy = nums[k - 1]
            def c(v):
                return str(v)
            return MathTex(c(a1), r"\,", "w_1", "+" if a2 >= 0 else "-", c(abs(a2)), r"\,", "w_2", "=", c(yy),
                           font_size=42, color=rowcol[k - 1])

        eqs = VGroup(*[eq_sym(k) for k in (1, 2, 3)]).arrange(DOWN, buff=0.4).move_to(RIGHT * 2.9 + DOWN * 0.35)
        for e in eqs:
            e[2].set_color(HIGHLIGHT); e[6].set_color(HIGHLIGHT)
        row_tags = VGroup(*[T(f"row {k}", 28, GREY_B).next_to(e, LEFT, buff=0.4) for k, e in zip((1, 2, 3), eqs)])
        n_brace = Brace(VGroup(eqs, row_tags), LEFT, color=GREY_B)
        n_lab = T(r"$N = 3$ rows:\\3 equations", 28, GREY_A).next_to(n_brace, LEFT, buff=0.15)
        w_boxes = VGroup(*[SurroundingRectangle(e[i], color=HIGHLIGHT, buff=0.05, stroke_width=2) for e in eqs for i in (2, 6)])
        p_lab = T(r"$p = 2$ weights: 2 unknowns", 28, HIGHLIGHT).next_to(eqs, DOWN, buff=0.35)

        # The weight plane, for the real-number equations.
        wplane = NumberPlane(x_range=[*self.X_RANGE, 1], y_range=[*self.Y_RANGE, 1],
                             x_length=(self.X_RANGE[1] - self.X_RANGE[0]) * 0.92,
                             y_length=(self.Y_RANGE[1] - self.Y_RANGE[0]) * 0.92,
                             background_line_style={"stroke_opacity": 0.25}, axis_config={"stroke_opacity": 0.6}
                             ).move_to(RIGHT * 3.6 + DOWN * 0.3)
        wlabs = VGroup(MathTex("w_1", font_size=32).next_to(wplane.c2p(self.X_RANGE[1], 0), DOWN, buff=0.1),
                       MathTex("w_2", font_size=32).next_to(wplane.c2p(0, self.Y_RANGE[1] - 0.4), LEFT, buff=0.1))
        wlines = VGroup(*[clipped_line(wplane, *eq, rowcol[k], self.X_RANGE, self.Y_RANGE, stroke_width=4)
                          for k, eq in enumerate((self.L1, self.L2, self.L3))])
        plane_lab = T("axes: the two weights", 26, GREY_B).next_to(wplane, UP, buff=0.15)

        if not self.STILL:
            with self.voiceover(
                "<bookmark mark='data'/>Start with data: <bookmark mark='xin'/>two inputs "
                "<bookmark mark='tgt'/>and a target in each row. "
                "<bookmark mark='model'/>The model is linear: weight each input, and add them up."
            ):
                self.wait_until_bookmark("data")
                self.play(FadeIn(table), FadeIn(data_lab), run_time=0.7)
                cols = table.get_columns()
                xbox = SurroundingRectangle(VGroup(cols[0], cols[1]), color=TEST_COLOR, buff=0.08)
                ybox = SurroundingRectangle(cols[2], color=HIGHLIGHT, buff=0.08)
                self.wait_until_bookmark("xin")
                self.play(Create(xbox), run_time=0.5)
                self.wait_until_bookmark("tgt")
                self.play(ReplacementTransform(xbox, ybox), run_time=0.5)
                self.wait_until_bookmark("model")
                self.play(FadeIn(model, shift=DOWN * 0.15), FadeIn(model_lab), FadeOut(ybox))
            with self.voiceover(
                "<bookmark mark='eq'/>Ask the model to fit each row, and each row becomes an equation "
                "in the two unknown weights. <bookmark mark='lab'/>So N rows means N equations, "
                "<bookmark mark='p'/>and p weights means p unknowns. Here, N is three and p is two."
            ):
                self.wait_until_bookmark("eq")
                rows = table.get_rows()[1:]
                for k in range(3):
                    self.play(TransformFromCopy(VGroup(rows[k], model[2], model[5]), eqs[k]), run_time=0.5)
                self.wait_until_bookmark("lab")
                self.play(FadeIn(row_tags, lag_ratio=0.3), GrowFromCenter(n_brace), FadeIn(n_lab))
                self.wait_until_bookmark("p")
                self.play(Create(w_boxes), FadeIn(p_lab))
            num_eqs = VGroup(*[eq_num(k) for k in (1, 2, 3)]).arrange(DOWN, buff=0.4, aligned_edge=LEFT).move_to(LEFT * 3.4 + DOWN * 0.3)
            for e in num_eqs:
                e[2].set_color(HIGHLIGHT); e[6].set_color(HIGHLIGHT)
            num_tags = VGroup(*[T(f"row {k}", 28, GREY_B).next_to(e, LEFT, buff=0.4) for k, e in zip((1, 2, 3), num_eqs)])
            with self.voiceover(
                "<bookmark mark='num'/>Now put in real numbers. <bookmark mark='pl'/>Picture a plane whose "
                "axes are the two weights. This is weight space: every point here is a whole model, not a "
                "data point. Each equation, that is, each row, one training example, "
                "becomes a line in that plane: <bookmark mark='l1'/>row one, <bookmark mark='l2'/>row "
                "two, <bookmark mark='l3'/>and row three."
            ):
                self.wait_until_bookmark("num")
                self.play(FadeOut(table, data_lab, model, model_lab, n_brace, n_lab, w_boxes, p_lab),
                          ReplacementTransform(eqs, num_eqs), ReplacementTransform(row_tags, num_tags), run_time=1.2)
                self.wait_until_bookmark("pl")
                self.play(Create(wplane), FadeIn(wlabs), FadeIn(plane_lab), run_time=1)
                line_tags = VGroup(*[T(f"row {k + 1}", 26, rowcol[k]).next_to(wlines[k].get_end(), RIGHT, buff=0.08)
                                     for k in range(2)],
                                   T("row 3", 26, rowcol[2]).next_to(wplane.c2p(0.5, 2.4), RIGHT, buff=0.1))
                one_ex = T("one line = one row = one training example", 26, GREY_A).next_to(wplane, DOWN, buff=0.2)
                for k, mark in enumerate(("l1", "l2", "l3")):
                    self.wait_until_bookmark(mark)
                    self.play(Indicate(num_eqs[k], color=rowcol[k], scale_factor=1.15),
                              Create(wlines[k]), FadeIn(line_tags[k]), *([FadeIn(one_ex)] if k == 0 else []),
                              run_time=0.8)
            self.wait(1.4)   # a moment to look at the three lines
            cand = np.array([3.0, 0.8])
            cdot = Dot(wplane.c2p(*cand), color=HIGHLIGHT, radius=0.1)
            ceq = MathTex(r"\hat y", "=", "3.00", "x_1", "+", "0.80", "x_2", font_size=42)
            ceq[2].set_color(HIGHLIGHT); ceq[5].set_color(HIGHLIGHT)
            ceq_lab = T("one possible model:", 26, GREY_A)
            cgroup = VGroup(ceq_lab, ceq).arrange(DOWN, buff=0.15).next_to(num_eqs, DOWN, buff=0.6)
            with self.voiceover(
                "<bookmark mark='pt'/>Each point in this plane is one choice of the two weights: one "
                "possible fitted model. Which point should we choose?"
            ):
                self.wait_until_bookmark("pt")
                self.play(GrowFromCenter(cdot), FadeIn(cgroup), run_time=0.8)
            self.play(FadeOut(num_eqs, num_tags, wplane, wlabs, wlines, plane_lab, line_tags, one_ex, cdot, cgroup), run_time=0.6)

        t = ValueTracker(0)
        phases = [(1.3, 0.0, 2.9, 1.0), (1.1, 2.0, 2.3, 0.4), (1.7, 4.0, 3.1, 2.5)]

        center = np.array([2.0, 1.5])

        def noisy(eq, k, sigma=None, tilt=0.0):
            """The line shifted by noise and tilted a little about its point nearest the panel's middle."""
            w1, p1, w2, p2 = phases[k]
            v = t.get_value()
            n = (np.sin(w1 * v + p1) + 0.6 * np.sin(w2 * v + p2)) / 1.6
            a, b, c = eq[0], eq[1], eq[2] + (self.SIGMA if sigma is None else sigma) * n
            if tilt:
                theta = tilt * (1 if k % 2 else -1) * np.sin(0.9 * w2 * v)   # 0 at the start: lines begin untilted
                nrm = np.array([a, b])
                x0 = center - (nrm @ center - c) / (nrm @ nrm) * nrm
                ct, st = np.cos(theta), np.sin(theta)
                a, b = ct * a - st * b, st * a + ct * b
                c = a * x0[0] + b * x0[1]
            return a, b, c

        def make_plane():
            plane = NumberPlane(
                x_range=[*self.X_RANGE, 1], y_range=[*self.Y_RANGE, 1],
                x_length=(self.X_RANGE[1] - self.X_RANGE[0]) * self.UNIT,
                y_length=(self.Y_RANGE[1] - self.Y_RANGE[0]) * self.UNIT,
                background_line_style={"stroke_opacity": 0.25},
                axis_config={"stroke_opacity": 0.6},
            )
            return plane

        planes = VGroup(make_plane(), make_plane(), make_plane()).arrange(RIGHT, buff=0.7).move_to(DOWN * 0.2)
        # Headers: where each panel sits, in p and N.
        headers = VGroup(*[VGroup(MathTex(rf"N = {n},\ p = 2", font_size=30), T(lab, 26, col)).arrange(DOWN, buff=0.06)
                           .next_to(pl, UP, buff=0.12)
                           for n, lab, col, pl in zip((3, 2, 1),
                                                     (r"$p/N < 1$: underparameterized", r"$p/N = 1$: the threshold",
                                                      r"$p/N > 1$: overparameterized"),
                                                     (GREY_A, RED, HIGHLIGHT), planes)])
        # Row-stack icons above the headers: one bar per training row, colored like the line it gives.
        line_colors = [BLUE, TEAL, PURPLE_B]

        def row_icon(n):
            return VGroup(*[RoundedRectangle(width=1.1, height=0.14, corner_radius=0.04, stroke_width=0,
                                             fill_color=line_colors[k], fill_opacity=0.9) for k in range(n)]
                          ).arrange(DOWN, buff=0.06)

        icons = VGroup(*[row_icon(3).next_to(h, UP, buff=0.12) for h in headers])   # where each icon sits
        icon_final = [row_icon(n).move_to(icons[i]).align_to(icons[i], UP) for i, n in enumerate((3, 2, 1))]
        axis_labs = VGroup(*[VGroup(MathTex("w_1", font_size=26).next_to(pl.c2p(self.X_RANGE[1], 0), DOWN, buff=0.08),
                                    MathTex("w_2", font_size=26).next_to(pl.c2p(0, self.Y_RANGE[1] - 0.45), LEFT, buff=0.08))
                             for pl in planes])
        equations = [[self.L1, self.L2, self.L3], [self.A, self.B], [self.A]]
        sigmas = [0.25, self.SIGMA, self.SIGMA]
        tilts = [0.09, 0.02, 0.06]   # radians; smallest where the lines are nearly parallel
        colors = [BLUE, TEAL, PURPLE_B]
        captions = VGroup(
            VGroup(T("3 equations, 2 unknowns", 26), T("no exact solution", 26, GREY_B),
                   T("least squares: the springs balance", 26, HIGHLIGHT)),
            VGroup(T("2 equations, 2 unknowns", 26), T("exactly one solution!", 26, WHITE),
                   T("forced to fit the noise", 26, RED)),
            VGroup(T("1 equation, 2 unknowns", 26), T("infinitely many solutions", 26, GREY_B),
                   T("pick the closest to (0, 0)", 26, HIGHLIGHT)),
        )
        for cap, plane in zip(captions, planes):
            cap.arrange(DOWN, buff=0.06).next_to(plane, DOWN, buff=0.15)

        def eqs_now(i):
            return [noisy(eq, k, sigmas[i], tilts[i]) for k, eq in enumerate(equations[i])]

        def lines_for(i):
            return VGroup(*[
                clipped_line(planes[i], *eq, colors[k], self.X_RANGE, self.Y_RANGE, stroke_width=3)
                for k, eq in enumerate(eqs_now(i))
            ])

        def chosen_point(i):
            eqs = eqs_now(i)
            M = np.array([[a, b] for a, b, _ in eqs])
            rhs = np.array([c for _, _, c in eqs])
            if i == 1:
                return np.linalg.solve(M, rhs)
            return np.linalg.lstsq(M, rhs, rcond=None)[0]  # least squares or minimum norm

        wander = ValueTracker(0)
        settle = ValueTracker(0)   # 0: wandering, unsure; 1: held by the springs at the balance point

        # Before the springs: the dot bounces around inside the triangle like a billiard ball.
        # Precompute its path against the lines exactly as drawn at the start (they already carry
        # their starting noise offset), bouncing when the ball's edge touches a line.
        tri = [np.array(eq, dtype=float) for eq in eqs_now(0)]
        inside = [np.sign(a * center[0] + b * center[1] - c) for a, b, c in tri]
        margin, dt_b, speed = 0.09 / self.UNIT, 0.002, 1.2   # margin = the dot's radius, in plot units
        pos, vel = center + np.array([0.35, -0.25]), np.array([0.8, 0.6]) * speed
        path = []
        for _ in range(int(40 / dt_b)):
            path.append(pos.copy())
            nxt = pos + vel * dt_b
            for (a, b, c), sgn in zip(tri, inside):
                n = np.array([a, b]) / np.hypot(a, b)
                if sgn * (a * nxt[0] + b * nxt[1] - c) / np.hypot(a, b) < margin and sgn * (n @ vel) < 0:
                    vel = vel - 2 * (n @ vel) * n   # reflect off this side
            pos = pos + vel * dt_b
        path = np.array(path)

        slide = ValueTracker(0)
        settle_r = ValueTracker(0)   # 0: sliding along the line, unsure; 1: settled where the circle touches
        a_, b_, _ = self.A
        along = np.array([b_, -a_]) / np.hypot(a_, b_)

        def right_dot_pos():
            P = chosen_point(2)
            Q = P + 1.5 * np.sin(0.9 * slide.get_value() + 0.6) * along
            s_ = settle_r.get_value()
            return s_ * P + (1 - s_) * Q

        def left_dot_pos():
            P = chosen_point(0)
            k = min(int(wander.get_value() / dt_b), len(path) - 1)
            s_ = settle.get_value()
            return s_ * P + (1 - s_) * path[k]

        def springs():
            # From the (left) dot to the nearest point on each line.
            P = left_dot_pos()
            group = VGroup()
            for k, (a, b, c) in enumerate(eqs_now(0)):
                foot = P - (a * P[0] + b * P[1] - c) / (a * a + b * b) * np.array([a, b])
                group.add(spring(planes[0].c2p(*P), planes[0].c2p(*foot), colors[k]))
            return group

        point_colors = [HIGHLIGHT, RED, HIGHLIGHT]
        lines = [always_redraw(lambda i=i: lines_for(i)) for i in range(3)]
        def dot_pos(i):
            return left_dot_pos() if i == 0 else right_dot_pos() if i == 2 else chosen_point(i)

        points = [always_redraw(lambda i=i: Dot(planes[i].c2p(*dot_pos(i)), color=point_colors[i], radius=0.09))
                  for i in range(3)]
        # Middle panel: a closed padlock chained to the one exact solution.
        # Fade in by opacity, not FadeIn: FadeIn of an always_redraw copy freezes it, then it jumps to the moving point.
        lock_op = ValueTracker(0)
        lock = always_redraw(lambda: padlock(open_=False, scale=0.55).next_to(points[1], UR, buff=0.05)
                             .set_opacity(lock_op.get_value()))
        spring_group = always_redraw(springs)
        # Third panel: a circle grows from the origin until it touches the line; the touching
        # point is the minimum-norm solution. Later the circle follows the wobbling line.
        circle_r = ValueTracker(0.01)
        follow_noise = [False]
        a_norm = np.hypot(self.A[0], self.A[1])

        def min_norm_circle():
            if follow_noise[0]:
                a_, b_, c_ = eqs_now(2)[0]
                r = abs(c_) / np.hypot(a_, b_)
            else:
                r = circle_r.get_value()
            center = planes[2].c2p(0, 0)
            if r < 0.5:
                return Circle(radius=r * self.UNIT, color=HIGHLIGHT, stroke_width=2.5).move_to(center)
            # Clip to the panel: the box edges w1 = -0.5 and w2 = -0.5 cut the circle.
            a0, a1 = -np.arcsin(0.5 / r), np.arccos(-0.5 / r)
            return Arc(radius=r * self.UNIT, start_angle=a0, angle=a1 - a0, arc_center=center,
                       color=HIGHLIGHT, stroke_width=2.5)

        circle = always_redraw(min_norm_circle)
        payoff = T(r"Those are the shackles: one exact solution, \emph{bound to follow the noise}.", 32, RED).move_to(UP * 2.6)

        if self.STILL:
            settle.set_value(1)
            settle_r.set_value(1)
            circle_r.set_value(abs(self.A[2]) / a_norm)
            circle.update()
            lock_op.set_value(1)
            for m in (*points, spring_group, lock):
                m.update()
            self.add(planes, axis_labs, *lines, spring_group, *points, circle, captions, lock, headers, *icon_final)
            return

        def overlay(i):
            region = VGroup(icons[i], headers[i], planes[i], captions[i])
            return Rectangle(width=region.width + 0.3, height=region.height + 0.3, stroke_width=0,
                             fill_color=BLACK, fill_opacity=0.75).move_to(region)

        veils = [overlay(i) for i in range(3)]
        chosen0_txt = T("our chosen weights", 24, HIGHLIGHT).move_to(planes[0].c2p(3.2, 3.05))
        chosen0 = VGroup(chosen0_txt, Arrow(chosen0_txt.get_bottom(), planes[0].c2p(*np.linalg.lstsq(
            np.array([eq[:2] for eq in (self.L1, self.L2, self.L3)]), np.array([eq[2] for eq in (self.L1, self.L2, self.L3)]),
            rcond=None)[0]), buff=0.12, color=HIGHLIGHT, stroke_width=2.5, max_tip_length_to_length_ratio=0.2))
        chosen2 = always_redraw(lambda: T("our chosen weights", 24, HIGHLIGHT).next_to(points[2], UR, buff=0.08))
        anchor = VGroup(planes[1], planes[2]).get_center()
        lw1 = DecimalNumber(0, num_decimal_places=2, font_size=44, color=HIGHLIGHT)
        lw2 = DecimalNumber(0, num_decimal_places=2, font_size=44, color=HIGHLIGHT)
        plug = VGroup(MathTex(r"\hat y =", font_size=44), lw1, MathTex(r"x_1 +", font_size=44), lw2,
                      MathTex(r"x_2", font_size=44))

        def follow_dot(m):
            P = left_dot_pos()
            lw1.set_value(P[0]); lw2.set_value(P[1])
            m.arrange(RIGHT, buff=0.12).move_to(anchor)

        plug.add_updater(follow_dot)
        plug_lab = T("the model, with the dot's weights", 26, GREY_A).next_to(anchor, UP, buff=0.55)
        plug_box = VGroup(plug_lab, plug)

        def rows_become_lines(i, bars):
            """Each bar of the row icon turns into its line in panel i."""
            snapshot = lines_for(i)
            self.play(*[ReplacementTransform(bar.copy(), ln) for bar, ln in zip(bars, snapshot)], run_time=1.1)
            self.remove(*snapshot, snapshot)   # the transform added the individual lines
            self.add(lines[i])

        P0_now = chosen_point(0)   # where the springs will settle (the lines carry their t = 0 offset)
        with self.voiceover(
            "<bookmark mark='p2'/>Now, the three cases. Case one: three rows, so more equations than "
            "parameters: the underparameterized, classic regime. "
            "<bookmark mark='ln1'/>Each row becomes a line, and the lines don't all meet, so we can't "
            "solve exactly. The dot, our candidate weights, could be anywhere. We need a method to "
            "choose among the inexact solutions. Least squares is the most common: it picks the weights "
            "whose predictions have the smallest sum of squared errors, where each error is how far a "
            "prediction is from the actual y. <bookmark mark='sp'/>Here, it's as if springs pulled the dot toward "
            f"each line. <bookmark mark='dot'/>Our chosen weights: w-one about {P0_now[0]:.2f}, w-two "
            f"about {P0_now[1]:.2f}. <bookmark mark='fn'/>The springs are exact here because our rows "
            "are the same size, but the lesson holds for all data. "
            "<bookmark mark='p1'/>Case two: <bookmark mark='rm1'/>take away a row. To see the trouble clearly, "
            "we'll take two rows that are nearly redundant: their lines are almost parallel. Now there are as many "
            "equations as parameters: the interpolation threshold, where the "
            "model can fit the training data exactly. <bookmark mark='ln2'/>Two lines cross at "
            "exactly one point: the classic case from high school algebra. One solution! "
            "<bookmark mark='p0'/>Case three: <bookmark mark='rm2'/>take away another row. Now there are "
            "fewer equations than parameters: the overparameterized regime. "
            "<bookmark mark='ln3'/>Every point on the line "
            "is a solution, so the point could be anywhere along it, and we're free to pick one. "
            "A natural choice, and what standard least-squares software returns by default, is the "
            "one <bookmark mark='grow'/>closest to the origin, called the minimum-norm solution: grow "
            "a circle from the origin until it just touches the line: <bookmark mark='ch3'/>our chosen "
            "weights. <bookmark mark='nn'/>For linear regression, gradient descent started from zero lands on "
            "exactly this point too."
        ):
            # Case 1: three rows.
            self.wait_until_bookmark("p2")
            self.slide_title("Case 1: more rows than weights")
            icon0 = icon_final[0]
            self.play(Create(planes[0]), FadeIn(axis_labs[0]), FadeIn(headers[0]),
                      LaggedStart(*[GrowFromEdge(b, LEFT) for b in icon0], lag_ratio=0.25), run_time=1.2)
            self.wait_until_bookmark("ln1")
            rows_become_lines(0, icon0)
            self.play(FadeIn(points[0], scale=2), FadeIn(captions[0][0]), FadeIn(captions[0][1]),
                      FadeIn(plug_box), run_time=0.8)
            wander.add_updater(lambda m, dt: m.increment_value(dt))
            self.add(wander)
            self.wait_until_bookmark("sp")
            self.add(spring_group)   # the springs appear already attached to the ball
            self.play(FadeIn(captions[0][2]), run_time=0.4)
            self.play(settle.animate.set_value(1), run_time=1.6, rate_func=rate_functions.ease_out_back)
            wander.clear_updaters()
            self.wait_until_bookmark("dot")
            plug.clear_updaters()
            final_lab = T("our fitted model", 26, HIGHLIGHT).move_to(plug_lab)
            hl = SurroundingRectangle(plug, color=HIGHLIGHT, buff=0.15)
            self.play(FadeIn(chosen0), Create(hl), ReplacementTransform(plug_lab, final_lab))
            spring_note = T(r"Spring strength grows with the length\\of the row's input vector (all equal here).", 22, GREY_B)
            spring_note.next_to(hl, DOWN, buff=0.5)
            self.wait_until_bookmark("fn")
            self.play(FadeIn(spring_note))
            plug_box = VGroup(final_lab, plug, hl)

            # Case 2: take away a row.
            self.wait_until_bookmark("p1")
            self.play(FadeOut(plug_box, chosen0, spring_note), FadeIn(veils[0]), run_time=0.6)
            self.slide_title("Case 2: as many rows as weights")
            moving = icon0.copy()
            self.play(Create(planes[1]), FadeIn(axis_labs[1]), FadeIn(headers[1]),
                      moving.animate.move_to(icons[1]).align_to(icons[1], UP), run_time=1.1)
            self.wait_until_bookmark("rm1")
            self.play(FadeOut(moving[2], shift=DOWN * 0.4), run_time=0.7)
            icon1 = VGroup(moving[0], moving[1])
            self.wait_until_bookmark("ln2")
            rows_become_lines(1, icon1)
            self.play(FadeIn(points[1], scale=2), FadeIn(captions[1][0]), FadeIn(captions[1][1]), run_time=0.8)

            # Case 3: take away another row.
            self.wait_until_bookmark("p0")
            self.play(FadeIn(veils[1]), run_time=0.5)
            self.slide_title("Case 3: fewer rows than weights")
            moving2 = icon1.copy()
            self.play(Create(planes[2]), FadeIn(axis_labs[2]), FadeIn(headers[2]),
                      moving2.animate.move_to(icons[2]).align_to(icons[2], UP), run_time=1.1)
            self.wait_until_bookmark("rm2")
            self.play(FadeOut(moving2[1], shift=DOWN * 0.4), run_time=0.7)
            icon2 = VGroup(moving2[0])
            self.wait_until_bookmark("ln3")
            rows_become_lines(2, icon2)
            self.play(FadeIn(points[2], scale=2), FadeIn(captions[2][0]), FadeIn(captions[2][1]), run_time=0.8)
            slide.add_updater(lambda m, dt: m.increment_value(dt))
            self.add(slide)
            self.wait_until_bookmark("grow")
            self.add(circle)
            r_touch = abs(eqs_now(2)[0][2]) / np.hypot(*eqs_now(2)[0][:2])
            self.play(circle_r.animate.set_value(r_touch), run_time=2)
            self.play(settle_r.animate.set_value(1), FadeIn(captions[2][2]), run_time=1.2,
                      rate_func=rate_functions.ease_out_back)
            slide.clear_updaters()
            self.wait_until_bookmark("ch3")
            chosen2 = T("our chosen weights", 24, HIGHLIGHT).next_to(points[2], UR, buff=0.08)
            self.play(FadeIn(chosen2), run_time=0.5)
            self.wait_until_bookmark("nn")
        shown_icons = VGroup(icon0, icon1, icon2)
        follow_noise[0] = True

        traces = VGroup(*[
            TracedPath(points[i].get_center, stroke_color=point_colors[i], stroke_width=2.5,
                       stroke_opacity=0.8)
            for i in range(3)
        ])
        self.add(traces)
        self.play(FadeOut(chosen2, veils[0], veils[1]), run_time=0.6)
        self.slide_title("Three cases, with noise")
        with self.voiceover(
            "Now add noise. Real measurements wobble, so each line wobbles a little. "
            "Watch the chosen points. <bookmark mark='n0'/>With extra equations, the springs stretch "
            "and relax, but the least-squares point barely moves: it averages the noise out. "
            "<bookmark mark='n1'/>But at the threshold, the <bookmark mark='nc'/>one solution has no choice: it sits "
            "wherever the lines cross. When the lines are nearly parallel, as they often are right "
            "at the threshold, a tiny wobble sends it flying. The so-called best case from algebra "
            "is the worst when it comes to noise, because our solution has to follow it. "
            "<bookmark mark='sh'/>Those are the shackles: one exact solution, bound to follow the noise."
        ) as tracker:
            rate = 14 / tracker.duration
            t.add_updater(lambda m, dt: m.increment_value(rate * dt))
            self.add(t)
            par_note = T(r"In 2D we chose nearly parallel lines; with many weights, square systems are typically this badly conditioned.",
                         20, GREY_B)
            par_note.next_to(self._title, DOWN, buff=0.08)
            # Spotlight each case in turn while it's discussed; the others dim (but keep moving).
            self.wait_until_bookmark("n0")
            self.play(FadeIn(veils[1]), FadeIn(veils[2]), run_time=0.5)
            self.wait_until_bookmark("n1")
            self.play(FadeOut(veils[1]), FadeIn(veils[0]), FadeIn(par_note), run_time=0.5)
            self.wait_until_bookmark("nc")
            self.add(lock)
            self.play(lock_op.animate.set_value(1), FadeIn(captions[1][2]), captions[1][1].animate.set_color(RED),
                      run_time=0.8)
            self.wait_until_bookmark("sh")
            self.play(veils[0].animate.set_fill(opacity=0.93), veils[2].animate.set_fill(opacity=0.93),
                      shown_icons.animate.set_opacity(0), FadeOut(par_note), FadeIn(payoff), run_time=0.6)
            self.wait(max(0.1, tracker.get_remaining_duration()))
            t.clear_updaters()
        self.wait(2)


class ThreeCasesStill(ThreeCases):
    """Blog image: the three cases with springs and the circle, no noise. Render with -s -qh."""
    STILL = True


class Underparameterized(DDScene):
    def build(self):
        self.slide_title("Underparameterized: least squares chooses")
        eqs = MathTex(r"10 &= 2w \\ 10 &= 5w", font_size=50).to_corner(UL).shift(RIGHT * 0.5 + DOWN * 0.9)
        nl = NumberLine(x_range=[0, 6, 1], length=8, include_numbers=True, font_size=28).shift(DOWN * 0.5)
        a = Dot(nl.n2p(5), color=BLUE, radius=0.11)
        b = Dot(nl.n2p(2), color=TEAL, radius=0.11)
        a_lab = MathTex(r"10 = 2w \Rightarrow w = 5", color=BLUE, font_size=32).next_to(a, UP)
        b_lab = MathTex(r"10 = 5w \Rightarrow w = 2", color=TEAL, font_size=32).next_to(b, UP)
        q = T("?", 60, HIGHLIGHT).next_to(nl.n2p(3.5), UP, buff=0.4)
        with self.voiceover(
            "Let's look at each case up close, with just one unknown, a single weight w. First, the "
            "underparameterized case: two equations, ten equals two w, and ten equals five w. The <bookmark mark='a'/>first says w is 5, the "
            "<bookmark mark='b'/>second says w is 2. No w satisfies both. So which w best captures "
            "the signal?"
        ):
            self.play(Write(eqs), Create(nl))
            self.wait_until_bookmark("a")
            self.play(GrowFromCenter(a), Write(a_lab))
            self.wait_until_bookmark("b")
            self.play(GrowFromCenter(b), Write(b_lab))
            self.play(FadeIn(q, scale=1.5))
        self.play(FadeOut(nl, a, b, a_lab, b_lab, q))

        ax = Axes(x_range=[0, 5.5, 1], y_range=[0, 250, 50], x_length=7.5, y_length=3.9, tips=False,
                  axis_config={"include_numbers": True, "font_size": 24}).to_edge(RIGHT).shift(DOWN * 0.35)
        x_lab = MathTex("w").next_to(ax.x_axis, RIGHT)
        rss_tex = MathTex(r"\text{RSS}(w) = (2w - 10)^2 + (5w - 10)^2", font_size=36).next_to(ax, UP)

        def rss(x):
            return (2 * x - 10) ** 2 + (5 * x - 10) ** 2

        curve = ax.plot(rss, x_range=[0.6, 5.2], color=HIGHLIGHT)
        xt = ValueTracker(1.0)
        dot = always_redraw(lambda: Dot(ax.c2p(xt.get_value(), rss(xt.get_value())), color=WHITE))
        readout = always_redraw(lambda: MathTex(
            rf"w = {xt.get_value():.2f}, \;\; \text{{RSS}} = {rss(xt.get_value()):.2f}",
            font_size=34).next_to(eqs, DOWN, buff=1, aligned_edge=LEFT))
        with self.voiceover(
            "Ordinary least squares scores every candidate w by its residual sum of squares: "
            "square each equation's miss, and add them up."
        ):
            self.play(Create(ax), FadeIn(x_lab), Write(rss_tex))
            self.play(Create(curve), FadeIn(dot), FadeIn(readout))

        x_star = 140 / 58
        star = Dot(ax.c2p(x_star, rss(x_star)), color=HIGHLIGHT, radius=0.1)
        with self.voiceover(
            "Slide w along, and the RSS bottoms out at 140 over 58, about 2.41. "
            "No w is a true solution, but this one gets closest. Without an exact solution, "
            "the analyst has freedom to choose a method, and a good method can generalize well."
        ) as tracker:
            self.play(xt.animate.set_value(4.5), run_time=tracker.duration * 0.25)
            self.play(xt.animate.set_value(x_star), run_time=tracker.duration * 0.3)
            self.play(Flash(star, color=HIGHLIGHT), FadeIn(star))
        self.wait(0.5)


class Overparameterized(DDScene):
    UNIT = 0.76

    def build(self):
        self.slide_title("Overparameterized: pick the smallest weights")
        eq = MathTex(r"10 = 2w_1 + 4w_2", font_size=50).to_corner(UL).shift(RIGHT * 0.3 + DOWN * 0.9)
        plane = NumberPlane(
            x_range=[-1, 5.5, 1], y_range=[-2.5, 3.5, 1],
            x_length=6.5 * self.UNIT, y_length=6 * self.UNIT,
            background_line_style={"stroke_opacity": 0.35},
            axis_config={"include_numbers": True, "font_size": 22},
        ).to_edge(RIGHT, buff=0.8).shift(DOWN * 0.3)
        x_lab = MathTex("w_1").next_to(plane.x_axis, RIGHT)
        y_lab = MathTex("w_2").next_to(plane.y_axis, UP)

        def on_line(x):
            return plane.c2p(x, (10 - 2 * x) / 4)

        line = Line(on_line(-0.6), on_line(5.4), color=PURPLE_B)
        with self.voiceover(
            "Now the overparameterized case: one equation, two unknowns, the weights w-one and w-two. "
            "Ten equals two w-one plus four w-two. Every point on this line is an exact solution: infinitely many of them, "
            "and every one has an RSS of zero."
        ) as tracker:
            self.play(Write(eq))
            self.play(Create(plane), FadeIn(x_lab, y_lab))
            self.play(Create(line), run_time=tracker.duration * 0.3)

        xt = ValueTracker(3.5)
        dot = always_redraw(lambda: Dot(on_line(xt.get_value()), color=WHITE))
        readout = always_redraw(lambda: MathTex(
            rf"(w_1, w_2) = ({xt.get_value():.2f},\ {(10 - 2 * xt.get_value()) / 4:.2f})"
            r"\quad \text{RSS} = 0", font_size=32).next_to(eq, DOWN, buff=0.6, aligned_edge=LEFT))
        with self.voiceover(
            "So RSS can't help us choose. But having so many solutions is good news: "
            "it gives us the freedom to pick one with some other rule."
        ) as tracker:
            self.play(FadeIn(dot), FadeIn(readout))
            self.play(xt.animate.set_value(0.0), run_time=tracker.duration * 0.6, rate_func=there_and_back)

        r = ValueTracker(0.01)
        origin = plane.c2p(0, 0)
        circle = always_redraw(lambda: Circle(radius=r.get_value() * self.UNIT, color=HIGHLIGHT)
                               .move_to(origin))
        norm = VGroup(
            T("pick the solution closest to (0, 0):", 32),
            MathTex(r"\min\; w_1^2 + w_2^2", font_size=40, color=HIGHLIGHT),
        ).arrange(DOWN, aligned_edge=LEFT).next_to(readout, DOWN, buff=0.5, aligned_edge=LEFT)
        with self.voiceover(
            "A common rule: pick the solution closest to the origin, the one with the smallest "
            "weights, measured by w-one squared plus w-two squared. Grow a circle from the origin "
            "until it just touches the line."
        ) as tracker:
            self.play(Write(norm))
            self.play(Create(circle), run_time=0.5)
            self.play(r.animate.set_value(np.sqrt(5)), xt.animate.set_value(1.0),
                      run_time=tracker.duration * 0.5)
        best = Dot(plane.c2p(1, 2), color=HIGHLIGHT, radius=0.1)
        best_lab = MathTex(r"(1, 2)", color=HIGHLIGHT).next_to(best, UR, buff=0.1)
        with self.voiceover(
            "It touches at w-one equals 1, w-two equals 2: the minimum-norm solution. "
            "The Moore-Penrose pseudoinverse finds it directly, and it's what scikit-learn's "
            "linear regression returns when there are more columns than rows. "
            "Small weights. Remember that."
        ):
            self.play(FadeIn(best), Write(best_lab), Flash(best, color=HIGHLIGHT))
        self.wait(0.5)


class Weights(DDScene):
    def build(self):
        d = load("double_descent_7rows.csv")
        left = self.error_axes(31, 14, 5, 2, x_length=5.0, y_length=3.3,
                               y_title="Test error (RMSE, mpg)").to_edge(LEFT, buff=0.5).shift(UP * 0.2)
        right = self.error_axes(31, 16, 5, 4, x_length=5.0, y_length=3.3,
                                y_title=r"Size of weights, $\lVert w \rVert$").to_edge(RIGHT, buff=0.5).shift(UP * 0.2)
        lax, rax = left[0], right[0]
        test = self.dots(lax, d["columns"], d["test"], TEST_COLOR, y_cap=14, radius=0.05)
        arrow = self.off_chart(test[5], TEST_COLOR)
        clip_note = T("clipped: it peaks at 63", 22, GREY_B).next_to(arrow, RIGHT, buff=0.1)
        arrow = VGroup(arrow, clip_note)
        norms = self.dots(rax, d["columns"], d["weight_norm"], HIGHLIGHT, radius=0.05)
        header = T("At the threshold, the weights blow up", TITLE_SIZE).to_edge(UP, buff=0.3)
        with self.voiceover(
            "Prediction two: at the threshold, the weights should blow up. On the left is the test "
            "error from before. On the right is the size "
            "of the fitted weights, as we add columns, still training on seven rows."
        ) as tracker:
            self.play(FadeIn(header), Create(left), FadeIn(test), FadeIn(arrow))
            self.play(Create(right))
            self.play(LaggedStart(*[GrowFromCenter(p) for p in norms], lag_ratio=0.1),
                      run_time=tracker.get_remaining_duration())

        peak = norms[5]
        with self.voiceover(
            "Same shape. Below the threshold, the weights grow as least squares chases the data. "
            "At <bookmark mark='peak'/>six columns, the one forced solution needs the biggest weights to "
            "thread exactly through seven noisy points, and big weights make wild predictions "
            "on new cars. <bookmark mark='past'/>Past the threshold, there are infinitely many "
            "exact fits, and the minimum-norm rule picks the one with the smallest weights, "
            "smaller and smaller as columns are added."
        ):
            self.wait_until_bookmark("peak")
            self.play(Indicate(peak, color=RED, scale_factor=2.5), Indicate(test[5], color=RED, scale_factor=2.5))
            self.wait_until_bookmark("past")
            self.play(Indicate(norms[10:], color=WHITE, scale_factor=1.6),
                      Indicate(test[10:], color=WHITE, scale_factor=1.6), run_time=2)
        self._title = header
        self.confirm(r"Prediction 2 confirmed: the weights blow up at the threshold",
                     "Prediction two, that the weights blow up at the threshold, is confirmed too.")
        self.wait(0.3)


# ---------------------------------------------------------------------------
# 6. Postlude: regularization
# ---------------------------------------------------------------------------
class EscapeMoreParams(DDScene):
    """Escape 1: far past the threshold there are many perfect fits, so the model can ignore the noise."""
    X_RANGE = (-0.5, 4.5)
    Y_RANGE = (-0.5, 3.5)
    UNIT = 0.95
    A = (2.0, 4.0, 10.0)

    def build(self):
        self.show_roadmap(1, "Escape one: why do more parameters help?")
        self.slide_title("Escape 1: far past the threshold")
        plane = NumberPlane(x_range=[*self.X_RANGE, 1], y_range=[*self.Y_RANGE, 1],
                            x_length=(self.X_RANGE[1] - self.X_RANGE[0]) * self.UNIT,
                            y_length=(self.Y_RANGE[1] - self.Y_RANGE[0]) * self.UNIT,
                            background_line_style={"stroke_opacity": 0.25}, axis_config={"stroke_opacity": 0.6}
                            ).move_to(LEFT * 3.6 + DOWN * 0.2)
        labs = VGroup(MathTex("w_1", font_size=30).next_to(plane.c2p(self.X_RANGE[1], 0), DOWN, buff=0.08),
                      MathTex("w_2", font_size=30).next_to(plane.c2p(0, self.Y_RANGE[1] - 0.4), LEFT, buff=0.08))
        line = clipped_line(plane, *self.A, BLUE, self.X_RANGE, self.Y_RANGE, stroke_width=4)
        cands = VGroup(*[Dot(plane.c2p(x, (10 - 2 * x) / 4), radius=0.08, color=GREY_B) for x in (0.0, 0.7, 1.9, 2.7, 3.5, 4.2)])
        r = np.sqrt(5)
        a0, a1 = -np.arcsin(0.5 / r), np.arccos(-0.5 / r)
        arc = Arc(radius=r * self.UNIT, start_angle=a0, angle=a1 - a0, arc_center=plane.c2p(0, 0), color=HIGHLIGHT, stroke_width=3)
        best = Dot(plane.c2p(1, 2), color=HIGHLIGHT, radius=0.11)
        header = VGroup(MathTex(r"N = 1,\ p = 2", font_size=32), T(r"$p/N > 1$: overparameterized", 28, HIGHLIGHT)
                        ).arrange(DOWN, buff=0.06).next_to(plane, UP, buff=0.15)
        main = T(r"\textbf{Not forced to fit the noise}", 36, HIGHLIGHT)
        def item(first, second=None, color=WHITE):
            """A numbered point; a second line hangs under the text, not the number."""
            top = T(first, 30, color)
            if second is None:
                return VGroup(top)
            bottom = T(second, 30, color).next_to(top, DOWN, buff=0.1, aligned_edge=LEFT).shift(RIGHT * 0.36)
            return VGroup(top, bottom)

        bullets = VGroup(
            item(r"1. many perfect fits"),
            item(r"2. pick a calm one: closest to $(0, 0)$,", r"small weights"),
            item(r"3. regression: that rule alone is enough", r"(on the right data)"),
            item(r"4. AlexNet: same idea; gradient descent", r"does the picking", TEST_COLOR),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        VGroup(main, bullets).arrange(DOWN, aligned_edge=LEFT, buff=0.45).move_to(RIGHT * 3.3 + UP * 0.6)
        punch = T(r"\textbf{Double descent breaks the shackles.}", 34, HIGHLIGHT).next_to(bullets, DOWN, buff=0.5)
        with self.voiceover(
            "Back to case three: more weights than rows. <bookmark mark='main'/>Far past the threshold, the "
            "model is no longer forced to fit the noise. <bookmark mark='c'/>There are many perfect fits, "
            "<bookmark mark='cir'/>so it can pick a calm one, with small weights. For regression, the rule "
            "is simple: pick the fit closest to the origin. <bookmark mark='reg'/>That rule alone, with no "
            "mysterious machinery, is enough to produce double descent, on the right data, the subject of "
            "the companion video. <bookmark mark='nn'/>Neural nets are harder to see inside, but the same "
            "idea helps explain AlexNet: sixty million parameters, and gradient descent picks among the "
            "many perfect fits. <bookmark mark='sh'/>That's how double descent breaks the shackles."
        ):
            self.play(Create(plane), FadeIn(labs), FadeIn(header), Create(line), run_time=1.2)
            self.wait_until_bookmark("main")
            self.play(FadeIn(main, shift=UP * 0.1))
            self.wait_until_bookmark("c")
            self.play(LaggedStart(*[GrowFromCenter(d) for d in cands], lag_ratio=0.15), FadeIn(bullets[0]), run_time=1.2)
            self.wait_until_bookmark("cir")
            self.play(Create(arc), run_time=1.2)
            self.play(FadeOut(cands), GrowFromCenter(best), FadeIn(bullets[1]), run_time=0.8)
            self.wait_until_bookmark("reg")
            self.play(FadeIn(bullets[2]), Flash(best, color=HIGHLIGHT))
            self.wait_until_bookmark("nn")
            self.play(FadeIn(bullets[3]))
            self.wait_until_bookmark("sh")
            self.play(Write(punch), run_time=1.2)
        self.wait(1.0)


class Ridge1D(DDScene):
    """The escape, in one formula: charge a price for big weights."""

    def build(self):
        self.show_roadmap(2, "Escape two: what does regularization do?")
        self.slide_title("Escape 2: regularization")
        definition = T(r"\textbf{Regularization:} add a preference for simpler models (here, smaller weights)\\"
                       r"to the fitting rule, so the model doesn't have to fit every point exactly.", 30, GREY_A).move_to(UP * 2.3)
        ridge = MathTex(r"\text{ridge} =", r"\text{RSS}", "+", r"\alpha \,\lVert w \rVert^2", font_size=60).move_to(UP * 0.1)
        ridge[3].set_color(HIGHLIGHT)
        rss_brace = Brace(ridge[1], DOWN, color=GREY_B)
        rss_lab = T(r"sum of squared errors\\on the training data", 28, GREY_A).next_to(rss_brace, DOWN, buff=0.1).shift(LEFT * 1.0)
        pen_brace = Brace(ridge[3], DOWN, color=HIGHLIGHT)
        pen_lab = T(r"a price for big weights\\($\alpha$ sets how much)", 28, HIGHLIGHT).next_to(pen_brace, DOWN, buff=0.1).shift(RIGHT * 0.9)
        with self.voiceover(
            "<bookmark mark='def'/>The second escape is regularization: adding a preference for simpler "
            "models, here smaller weights, to the fitting rule, so the model doesn't have to fit every "
            "point exactly. Ridge regression is the classic "
            "example: <bookmark mark='r'/>it charges a price for big weights. It "
            "minimizes <bookmark mark='rss'/>the residual sum of squares, RSS: the sum of squared errors on "
            "the training data, <bookmark mark='pen'/>plus alpha times the squared size of the weights. "
            "We'll use alpha equals one."
        ):
            self.wait_until_bookmark("def")
            self.play(FadeIn(definition), run_time=0.8)
            self.wait_until_bookmark("r")
            self.play(Write(ridge), run_time=1.2)
            self.wait_until_bookmark("rss")
            self.play(GrowFromCenter(rss_brace), FadeIn(rss_lab))
            self.wait_until_bookmark("pen")
            self.play(GrowFromCenter(pen_brace), FadeIn(pen_lab))
        self.wait(0.5)


class RidgeShackles(DDScene):
    """Ridge in the shackled case: one more spring, to the origin, turns the shackles into springs."""
    X_RANGE = (-0.5, 4.5)
    Y_RANGE = (-0.5, 3.5)
    UNIT = 0.95
    SIGMA = 0.7
    ALPHA = 1.0
    A = (2.0, 4.0, 10.0)
    B = (2.5, 3.708, 10.562)   # same length as A (sqrt 20), nearly parallel, crossing near (2, 1.5)

    def build(self):
        self.slide_title("Ridge turns the shackles into springs")
        t = ValueTracker(0)
        phases = [(1.3, 0.0, 2.9, 1.0), (1.1, 2.0, 2.3, 0.4)]
        center = np.array([2.0, 1.5])

        def noisy(eq, k):   # same noise as the three cases: a shift plus a small tilt
            w1, p1, w2, p2 = phases[k]
            v = t.get_value()
            n = (np.sin(w1 * v + p1) + 0.6 * np.sin(w2 * v + p2)) / 1.6
            a, b, c = eq[0], eq[1], eq[2] + self.SIGMA * n
            theta = 0.02 * (1 if k % 2 else -1) * np.sin(0.9 * w2 * v)
            nrm = np.array([a, b])
            x0 = center - (nrm @ center - c) / (nrm @ nrm) * nrm
            a, b = np.cos(theta) * a - np.sin(theta) * b, np.sin(theta) * a + np.cos(theta) * b
            return a, b, a * x0[0] + b * x0[1]

        def eqs():
            return [noisy(self.A, 0), noisy(self.B, 1)]

        def make_plane():
            return NumberPlane(x_range=[*self.X_RANGE, 1], y_range=[*self.Y_RANGE, 1],
                               x_length=(self.X_RANGE[1] - self.X_RANGE[0]) * self.UNIT,
                               y_length=(self.Y_RANGE[1] - self.Y_RANGE[0]) * self.UNIT,
                               background_line_style={"stroke_opacity": 0.25}, axis_config={"stroke_opacity": 0.6})

        planes = VGroup(make_plane(), make_plane()).arrange(RIGHT, buff=1.0).move_to(UP * 0.25)
        labs = VGroup(*[VGroup(MathTex("w_1", font_size=26).next_to(pl.c2p(self.X_RANGE[1], 0), DOWN, buff=0.08),
                               MathTex("w_2", font_size=26).next_to(pl.c2p(0, self.Y_RANGE[1]), LEFT, buff=0.08))
                        for pl in planes])
        caps = VGroup(
            VGroup(T("exact solution", 28, RED), T("shackled to the crossing", 28, GREY_B)),
            VGroup(T(r"ridge, $\alpha = 1$", 28, HIGHLIGHT), T("one more spring, to the origin", 28, GREY_B),
                   T("red ring: where the lines cross", 26, RED)),
        )
        for cap, pl in zip(caps, planes):
            cap.arrange(DOWN, buff=0.06).next_to(pl, DOWN, buff=0.15)
        colors = [BLUE, TEAL]

        def lines(i):
            return VGroup(*[clipped_line(planes[i], *eq, colors[k], self.X_RANGE, self.Y_RANGE, stroke_width=3)
                            for k, eq in enumerate(eqs())])

        def exact():
            M = np.array([[a, b] for a, b, _ in eqs()])
            return np.linalg.solve(M, np.array([c for *_, c in eqs()]))

        def ridge():
            M = np.array([[a, b] for a, b, _ in eqs()])
            r = np.array([c for *_, c in eqs()])
            return np.linalg.solve(M.T @ M + self.ALPHA * np.eye(2), M.T @ r)

        def ridge_springs():
            P = ridge()
            g = VGroup()
            for k, (a, b, c) in enumerate(eqs()):
                foot = P - (a * P[0] + b * P[1] - c) / (a * a + b * b) * np.array([a, b])
                g.add(spring(planes[1].c2p(*P), planes[1].c2p(*foot), colors[k], coils=4, amp=0.05))
            g.add(spring(planes[1].c2p(*P), planes[1].c2p(0, 0), HIGHLIGHT, coils=9, amp=0.06))
            return g

        lines_l = always_redraw(lambda: lines(0))
        lines_r = always_redraw(lambda: lines(1))
        red = always_redraw(lambda: Dot(planes[0].c2p(*exact()), color=RED, radius=0.09))
        lock = always_redraw(lambda: padlock(open_=False, scale=0.55).next_to(red, UR, buff=0.05))
        yellow = always_redraw(lambda: Dot(planes[1].c2p(*ridge()), color=HIGHLIGHT, radius=0.09))
        springs_r = always_redraw(ridge_springs)
        # Mark where the two lines cross in the ridge panel, so it's clear the ridge point leaves it.
        crossing = always_redraw(lambda: Circle(radius=0.11, color=RED, stroke_width=3).move_to(planes[1].c2p(*exact())))
        origin = Dot(planes[1].c2p(0, 0), color=HIGHLIGHT, radius=0.06)
        with self.voiceover(
            "Back to the shackled case: two equations, two unknown weights. On the left, the exact "
            "solution, locked to the crossing. <bookmark mark='r'/>On the right, ridge. The penalty "
            "acts like one more spring, pulling the weights toward the origin. Now the point "
            "doesn't have to sit exactly on the crossing, marked by the red ring: it balances all "
            "the pulls. The lines are nearly parallel, so sliding along them barely stretches their "
            "springs, and the origin's spring pulls the point toward the origin."
        ):
            self.play(Create(planes[0]), FadeIn(labs[0]), FadeIn(lines_l), FadeIn(red), FadeIn(lock), FadeIn(caps[0]))
            self.wait_until_bookmark("r")
            self.play(Create(planes[1]), FadeIn(labs[1]), FadeIn(lines_r), FadeIn(origin), FadeIn(caps[1]),
                      FadeIn(crossing))
            self.add(springs_r)
            self.play(FadeIn(yellow, scale=2))
        traces = VGroup(TracedPath(red.get_center, stroke_color=RED, stroke_width=2.5, stroke_opacity=0.8),
                        TracedPath(yellow.get_center, stroke_color=HIGHLIGHT, stroke_width=2.5, stroke_opacity=0.8))
        self.add(traces)
        payoff = T("The noise still wobbles the lines, but the weights stay put.", 32, HIGHLIGHT).move_to(UP * 2.6)
        with self.voiceover(
            "Now add the same noise. The exact solution swings far along the nearly parallel lines. "
            "The ridge solution barely moves. <bookmark mark='p'/>The shackles have become springs."
        ) as tracker:
            self.play(t.animate.set_value(14), run_time=tracker.duration, rate_func=linear)
        self.play(FadeIn(payoff))
        self.wait(1.5)


class RidgeData(DDScene):
    def build(self):
        d = load("double_descent_7rows.csv")
        plot = self.error_axes(31, 70, 5, 10)
        ax = plot[0]
        ols = self.dots(ax, d["columns"], d["test"], OLS_COLOR)
        ridge = self.dots(ax, d["columns"], d["test_ridge"], RIDGE_COLOR)
        self.slide_title("Ridge on the car data")
        # Direct labels (redrawn for the zoomed chart below).
        def labels(axes, ols_dots, ridge_dots):
            return VGroup(T("ordinary least squares", 28, OLS_COLOR).next_to(ols_dots[6], RIGHT, buff=0.2),
                          T(r"ridge, $\alpha = 1$", 28, RIDGE_COLOR).next_to(ridge_dots[20], UP, buff=0.4))
        legend = labels(ax, ols, ridge)
        with self.voiceover(
            "Prediction three: ridge should remove the spike. Here's the seven-row cars-plus-noise "
            "experiment again. "
            "Ordinary least squares, in blue, spikes at the interpolation threshold."
        ) as tracker:
            self.play(Create(plot))
            self.play(LaggedStart(*[GrowFromCenter(p) for p in ols], lag_ratio=0.1),
                      FadeIn(legend[0]), run_time=tracker.get_remaining_duration())
        with self.voiceover(
            "Ridge regression, in green, has no spike at all. Its error falls steadily as columns "
            "are added. Regularization removed the shackles."
        ) as tracker:
            self.play(LaggedStart(*[GrowFromCenter(p) for p in ridge], lag_ratio=0.1),
                      FadeIn(legend[1]), run_time=tracker.duration * 0.6)

        zplot = self.error_axes(31, 14, 5, 2)
        zax = zplot[0]
        zols = self.dots(zax, d["columns"], d["test"], OLS_COLOR, y_cap=14)
        zridge = self.dots(zax, d["columns"], d["test_ridge"], RIDGE_COLOR)
        arrow = self.off_chart(zols[5], OLS_COLOR)
        with self.voiceover(
            "Zoom in, and ridge is lower than ordinary least squares at nearly every size up to "
            "about twenty-five columns. After that, both level off near 4.9 miles per gallon. "
            "Far past the threshold, plain least squares, with its minimum-norm solutions, "
            "has caught up with ridge."
        ):
            self.play(FadeOut(plot), FadeIn(zplot), ReplacementTransform(ols, zols),
                      ReplacementTransform(ridge, zridge), ReplacementTransform(legend, labels(zax, zols, zridge)),
                      run_time=2)
            self.play(GrowArrow(arrow))
        self.confirm(r"Prediction 3 confirmed: ridge removes the spike",
                     "And prediction three, that ridge removes the spike, is confirmed. Three predictions, "
                     "all confirmed.")
        self.wait(0.3)


# ---------------------------------------------------------------------------
# 7. Conclusions, as a visual recap
# ---------------------------------------------------------------------------
class Conclusion(DDScene):
    def mini_axes(self, y_max):
        return Axes(x_range=[0, 31, 10], y_range=[0, y_max, y_max], x_length=4.2, y_length=1.9,
                    tips=False, axis_config={"stroke_width": 2})

    def build(self):
        d = load("double_descent_7rows.csv")
        cols = d["columns"]

        ax1 = self.mini_axes(70)
        p1 = VGroup(ax1, self.dots(ax1, cols, d["test"], TEST_COLOR, radius=0.035))

        m = load("moving_spike.csv")
        ax2 = Axes(x_range=[0, 14.5, 1], y_range=[0, 30, 30], x_length=4.2, y_length=1.9,
                   tips=False, axis_config={"stroke_width": 2})
        p2 = VGroup(ax2)
        for rows, op in zip(range(3, 8), [0.25, 0.4, 0.55, 0.7, 1]):
            p2.add(DashedLine(ax2.c2p(rows - 1, 0), ax2.c2p(rows - 1, 30), color=RED, stroke_opacity=op))
        p2.add(self.dots(ax2, m["columns"], m["test_7rows"], TEST_COLOR, y_cap=30, radius=0.035))

        plane = NumberPlane(x_range=[-0.5, 4.5, 1], y_range=[-0.5, 3.5, 1], x_length=3.0, y_length=2.4,
                            background_line_style={"stroke_opacity": 0.2})
        l1 = clipped_line(plane, 2, 4, 10, BLUE, (-0.5, 4.5), (-0.5, 3.5))
        l2 = clipped_line(plane, 2.5, 4, 11, TEAL, (-0.5, 4.5), (-0.5, 3.5))
        x_dot = Dot(plane.c2p(2, 1.5), color=RED, radius=0.07)
        p3 = VGroup(plane, l1, l2, x_dot, padlock(open_=False, scale=0.45).next_to(x_dot, UR, buff=0.04))

        ax4 = self.mini_axes(14)
        p4 = VGroup(ax4, self.dots(ax4, cols, d["test"], OLS_COLOR, y_cap=14, radius=0.035),
                    self.dots(ax4, cols, d["test_ridge"], RIDGE_COLOR, radius=0.035))

        captions = [
            T(r"1. Linear regression shows\\double descent too", 28),
            T(r"2. The spike sits where\\parameters = training rows", 28),
            T(r"3. $N$ equations, $N$ unknowns: one\\solution, bound to follow the noise", 28),
            T(r"4. Ridge: the cheap, reliable escape.\\Double descent: expensive, and only on the right data", 28),
        ]
        cells = VGroup(*[VGroup(p, c).arrange(DOWN, buff=0.25) for p, c in zip([p1, p2, p3, p4], captions)])
        cells.arrange_in_grid(rows=2, cols=2, buff=(1.2, 0.5)).scale_to_fit_height(5.5).move_to(DOWN * 0.15)
        self.slide_title("What we learned")

        with self.voiceover(
            "So what did we learn? <bookmark mark='one'/>First, double descent isn't just a neural "
            "net phenomenon. Plain linear regression shows it too. <bookmark mark='two'/>Second, the "
            "error spike sits where the number of parameters equals the number of training rows, "
            "and we can move it at will."
        ):
            self.wait_until_bookmark("one")
            self.play(FadeIn(cells[0], shift=UP * 0.2))
            self.wait_until_bookmark("two")
            self.play(FadeIn(cells[1], shift=UP * 0.2))
        with self.voiceover(
            "Third, the reason: N equations in N unknowns have exactly one solution, so there's no "
            "freedom to avoid fitting the noise. With fewer parameters, there's no exact solution, "
            "and least squares gets as close as it can, averaging out the noise. With many more, "
            "there are infinitely many, and the minimum-norm solution keeps the weights small."
        ):
            self.play(FadeIn(cells[2], shift=UP * 0.2))
        with self.voiceover(
            "And fourth, regularization is the cheap way to break the shackles: choose one number, "
            "alpha, and it tames the spike on any data set. Double descent is the expensive way: it "
            "needs much more data and computing, and it only pays off on certain data sets, like "
            "those with many weak features. But when it works, as in today's giant neural nets, "
            "more parameters can keep helping."
        ):
            self.play(FadeIn(cells[3], shift=UP * 0.2))
        self.wait(0.5)

        end = VGroup(
            T(r"Code: \texttt{github.com/jeanimal/double\_descent\_dar}", 36),
            T(r"Inspired by: Dar, Muthukumar \& Baraniuk (2021),\\"
              r"\emph{A Farewell to the Bias-Variance Tradeoff?}", 32),
        ).arrange(DOWN, buff=0.6)
        with self.voiceover(
            "The code for these experiments is on the author's GitHub, linked in the description, so you can move the spike yourself. "
            "It's inspired by the paper by Dar, Muthukumar, and Baraniuk, "
            "A Farewell to the Bias-Variance Tradeoff? Thanks for watching."
        ):
            self.play(FadeOut(cells))
            self.slide_title("Try it yourself")
            self.play(FadeIn(end))
        self.wait(1)
        card = end_card()
        self.play(FadeOut(end), FadeOut(self._title), FadeIn(card), run_time=1)
        self.wait(10)


class Thumbnail(DDScene):
    """YouTube thumbnail (not part of the video): -s -qh; also -s -r 1200,675 for X/Bluesky."""
    SQUARE = False

    def construct(self):   # a still: no voice needed
        if self.SQUARE:
            pic = spike_picture(width=10.5, height=4.6, radius=0.13, lock_scale=2.0).move_to(DOWN * 2.6)
            title = VGroup(T(r"\textbf{Why the spike?}", 120, HIGHLIGHT),
                           T(r"one solution, bound to follow the noise", 54, GREY_A)).arrange(DOWN, buff=0.35)
            title.move_to(UP * 3.6)
        else:
            pic = spike_picture(width=7.2, height=4.4, radius=0.13, lock_scale=1.8).to_corner(DL, buff=0.5)
            title = VGroup(T(r"\textbf{Why the}", 120, HIGHLIGHT), T(r"\textbf{spike?}", 120, HIGHLIGHT),
                           T(r"double descent,", 50, GREY_A), T(r"shackles and all", 50, GREY_A)
                           ).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
            title[2].shift(DOWN * 0.25)
            title[3].shift(DOWN * 0.25)
            title.to_corner(UR, buff=0.5)
        self.add(pic, title)


class SocialSquare(Thumbnail):
    """Square social image: -s -r 1080,1080."""
    SQUARE = True


SCENE_ORDER = [
    Title, ColdOpen, Roadmap, ThreeCases, EscapeMoreParams, Ridge1D, RidgeShackles,
    Setup, DoubleDescent, MovingSpike, Weights, RidgeData, Conclusion,
]
