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
# Roles (2026-11-26): algebra green, statistics blue, the threshold / worst case red, our choice yellow (HIGHLIGHT).
ALG_COLOR = GREEN
STAT_COLOR = BLUE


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
                   y_title="Test error (RMSE, mpg)", x_title=None):
        ax = Axes(
            x_range=[0, x_max, x_step],
            y_range=[0, y_max, y_step],
            x_length=x_length,
            y_length=y_length,
            tips=False,
            axis_config={"include_numbers": True, "font_size": 24},
        )
        if x_title is None:   # video 2's axes count parameters; say how the two relate
            x_title = ("Number of sampled columns (parameters = columns + 1)" if x_length >= 9
                       else "Number of sampled columns")
        x_label = T(x_title, 26).next_to(ax.x_axis, DOWN, buff=0.45)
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
            if "sb0" in narration:   # name the predictions one by one
                for i, sub in enumerate(subs):
                    self.wait_until_bookmark(f"sb{i}")
                    self.play(sub.animate.set_opacity(1), sub[0].animate.set_stroke(HIGHLIGHT, width=4), run_time=0.5)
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
    top = VGroup(top_box, T(r"The spike: one exact solution, shackled to the noise.\\"
                            r"Two escapes: many solutions, or a pull toward small weights.", 32).move_to(top_box))
    specs = [("Why the spike?", r"one solution,\\forced to fit noise"),
             ("Escape 1", r"why can more\\parameters help?"),
             ("Escape 2", r"what does\\regularization do?"),
             ("Real data", r"does it agree?\\two predictions")]
    boxes = VGroup()
    for head, body in specs:
        box = RoundedRectangle(width=2.95, height=1.55, corner_radius=0.15, color=WHITE)
        text = VGroup(T(head, 34, HIGHLIGHT), T(body, 28)).arrange(DOWN, buff=0.12).move_to(box)
        boxes.add(VGroup(box, text))
    boxes.arrange(RIGHT, buff=0.25)
    subs = VGroup()
    for label in ["1. spike at rows = parameters; weights blow up", "2. ridge removes the spike"]:
        box = RoundedRectangle(width=6.2, height=0.55, corner_radius=0.1, color=GREY_B)
        subs.add(VGroup(box, T(label, 26).move_to(box)))
    subs.arrange(DOWN, buff=0.12)
    top.to_edge(UP, buff=1.15)
    boxes.next_to(top, DOWN, buff=0.6)
    subs.next_to(boxes[3], DOWN, buff=0.3).align_to(boxes[3], RIGHT)
    links = VGroup(*[Line(top.get_bottom(), b.get_top(), color=GREY_B, stroke_width=2) for b in boxes],
                   Line(boxes[3].get_bottom(), subs.get_top(), color=GREY_B, stroke_width=2))
    return VGroup(top, boxes, subs, links)


ROW_COLORS = [BLUE, TEAL, PURPLE_B]


def row_glyph(color, u1="w_1", u2="w_2", ucolor=WHITE, size=0.2, font=26):
    """One training row as an equation picture: [inputs] times the unknowns = [target]. Colored squares stand
    for this row's numbers, so the picture says 'each row is one equation' without any numbers."""
    def sq():
        return Square(size, stroke_width=0, fill_color=color, fill_opacity=0.9)
    parts = [sq(), MathTex(u1, font_size=font, color=ucolor), MathTex("+", font_size=font), sq(),
             MathTex(u2, font_size=font, color=ucolor), MathTex("=", font_size=font), sq()]
    return VGroup(*parts).arrange(RIGHT, buff=0.06)


def glyph_stack(n, **kw):
    return VGroup(*[row_glyph(ROW_COLORS[k], **kw) for k in range(n)]).arrange(DOWN, buff=0.1)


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


def spike_picture(width=7.0, height=3.0, cap=30, radius=0.07, lock_scale=1.0, open_lock=True):
    """The double-descent result (7 training rows) with an open padlock at the spike."""
    d = load("double_descent_7rows.csv")
    ax = Axes(x_range=[0, 31, 5], y_range=[0, cap, 10], x_length=width, y_length=height, tips=False,
              axis_config={"include_ticks": False, "stroke_width": 3})
    pts = VGroup(*[Dot(ax.c2p(x, min(y, cap)), radius=radius, color=TEST_COLOR)
                   for x, y in zip(d["columns"], d["test"])])
    line = DashedLine(ax.c2p(6, 0), ax.c2p(6, cap), color=RED, stroke_width=3)
    lock = padlock(open_=open_lock, scale=lock_scale).next_to(ax.c2p(6, cap), UP, buff=0.12)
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


class ColdOpenMechanism(DDScene):
    """Preview (2026-11-25): open on the mechanism. Algebra's one solution; noise shackles it; new data
    shows it doesn't generalize; on real data that's the spike, and past it error can go different ways;
    so how do models break free?"""
    X_RANGE = (-1.0, 4.5)
    Y_RANGE = (-0.5, 3.5)
    UNIT = 1.05
    A = (1.0, 2.0, 5.0)             # row 1: x = (1, 2), y = 5
    B = (3.0, 4.0, 11.0)            # row 2: x = (3, 4), y = 11; about 10 degrees from row 1; both fit w = (1, 2)
    TRUE = np.array([1.0, 2.0])
    SIGMA = 0.5

    @staticmethod
    def left_lines(texts, size, color=WHITE, buff=0.08):
        """Several lines of text, flush left (Tex centers multi-line text)."""
        return VGroup(*[T(x, size, color) for x in texts]).arrange(DOWN, aligned_edge=LEFT, buff=buff)

    def build(self):
        plane = NumberPlane(x_range=[*self.X_RANGE, 1], y_range=[*self.Y_RANGE, 1],
                            x_length=(self.X_RANGE[1] - self.X_RANGE[0]) * self.UNIT,
                            y_length=(self.Y_RANGE[1] - self.Y_RANGE[0]) * self.UNIT,
                            background_line_style={"stroke_opacity": 0.25}, axis_config={"stroke_opacity": 0.6}
                            ).move_to(LEFT * 2.6 + DOWN * 0.25)
        labs = VGroup(MathTex("w_1", font_size=30).next_to(plane.c2p(self.X_RANGE[1], 0), DOWN, buff=0.08),
                      MathTex("w_2", font_size=30).next_to(plane.c2p(0, self.Y_RANGE[1] - 0.4), LEFT, buff=0.08))
        t = ValueTracker(0)

        def noisy(eq, k):
            a, b, c = eq
            n = np.sin(1.3 * t.get_value() + 1.7 * k) * (1 if k == 0 else -1) + 0.5 * np.sin(2.9 * t.get_value() + k)
            return a, b, c + self.SIGMA * n / 1.5

        def eqs():
            return [noisy(self.A, 0), noisy(self.B, 1)]

        def crossing():
            M = np.array([[a, b] for a, b, _ in eqs()])
            return np.linalg.solve(M, np.array([c for _, _, c in eqs()]))

        colors = [BLUE, TEAL]
        lines = always_redraw(lambda: VGroup(*[
            clipped_line(plane, *eq, colors[k], self.X_RANGE, self.Y_RANGE, stroke_width=4)
            for k, eq in enumerate(eqs())]))
        dot = always_redraw(lambda: Dot(plane.c2p(*crossing()), radius=0.11, color=FORCED_COLOR))
        lock_op = ValueTracker(0)
        lock = always_redraw(lambda: padlock(open_=False, scale=0.55).next_to(dot, UR, buff=0.05)
                             .set_opacity(lock_op.get_value()))
        trail = TracedPath(dot.get_center, stroke_color=FORCED_COLOR, stroke_width=2, stroke_opacity=0.55)

        col = RIGHT * 3.9
        model = MathTex(r"\text{model: } \hat y = w_1 x_1 + w_2 x_2", font_size=34)
        eq_rows = VGroup(MathTex(r"\text{row 1: } 1\,w_1 + 2\,w_2 = 5", font_size=34, color=BLUE),
                         MathTex(r"\text{row 2: } 3\,w_1 + 4\,w_2 = 11", font_size=34, color=TEAL))
        eq_block = VGroup(model, eq_rows).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        eq_rows.arrange(DOWN, aligned_edge=LEFT, buff=0.15).next_to(model, DOWN, buff=0.3, aligned_edge=LEFT)
        eq_block.move_to(col + UP * 2.0)
        one = T(r"one answer", 34, FORCED_COLOR).next_to(eq_block, DOWN, buff=0.45).align_to(eq_block, LEFT)
        shackled = T(r"shackled to the noise", 34, FORCED_COLOR).move_to(one, aligned_edge=LEFT)
        misses = self.left_lines([r"misses new data:", r"the fit doesn't generalize"], 34, GOLD)
        misses.next_to(one, DOWN, buff=0.4).align_to(one, LEFT)
        foot_note = self.left_lines([r"Gap to a row's line $\propto$", r"prediction error on that row.",
                                     r"Derivation: link in the description."], 22, GREY_B, buff=0.05)
        foot_note.next_to(misses, DOWN, buff=0.4, aligned_edge=LEFT)

        # New data: new rows, each with its own noise, in assorted directions (they don't meet at one point).
        test_specs = [(25, 0.35), (70, -0.3), (110, 0.2), (150, -0.4)]   # (normal angle in degrees, own noise)
        test_eqs = []
        for ang, off in test_specs:
            nrm = np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang))]) * np.sqrt(5)
            test_eqs.append((nrm[0], nrm[1], nrm @ self.TRUE + off * np.sqrt(5)))

        def dashed(eq):
            ln = clipped_line(plane, *eq, GREY_B, self.X_RANGE, self.Y_RANGE, stroke_width=2.5)
            return DashedLine(ln.get_start(), ln.get_end(), color=GREY_B, stroke_width=2.5, dash_length=0.12)
        test_lines = VGroup(*[dashed(eq) for eq in test_eqs])
        new_lab = T("new data", 26, GREY_B).next_to(plane, UP, buff=0.05).align_to(plane, RIGHT)

        def gap(eq):
            a, b, c = eq
            w = crossing()
            nrm = np.array([a, b])
            foot = w - (nrm @ w - c) / (nrm @ nrm) * nrm
            return Line(plane.c2p(*w), plane.c2p(*foot), color=GOLD, stroke_width=4)
        gaps = always_redraw(lambda: VGroup(*[gap(eq) for eq in test_eqs]))

        # Algebra-class picture first (unknowns x, y on the axes), then relabel: in regression, the
        # unknowns are the weights, so that familiar graph is weight space.
        alg = VGroup(MathTex(r"x + 2y = 5", font_size=34, color=BLUE),
                     MathTex(r"3x + 4y = 11", font_size=34, color=TEAL))
        for e, target in zip(alg, eq_rows):
            e.move_to(target, aligned_edge=LEFT)
        labs_xy = VGroup(MathTex("x", font_size=30).move_to(labs[0]), MathTex("y", font_size=30).move_to(labs[1]))
        what = T(r"each line: every pair of weights that fits one row exactly", 24, GREY_B)
        what.next_to(plane, DOWN, buff=0.15)
        static = VGroup(*[clipped_line(plane, *eq, colors[k], self.X_RANGE, self.Y_RANGE, stroke_width=4)
                          for k, eq in enumerate((self.A, self.B))])

        self.slide_title("An irony")
        irony = VGroup(T(r"algebra's best case", 44, GREEN), T(r"$=$", 44),
                       T(r"the worst case for a model learning from noisy data", 36, RED)
                       ).arrange(DOWN, buff=0.3).move_to(DOWN * 0.2)
        with self.voiceover(
            "Here's an irony: <bookmark mark='best'/>the best case in high school algebra <bookmark mark='worst'/>is "
            "the worst case for a model that learns from noisy data, from statistics to deep neural nets."
        ):
            self.wait_until_bookmark("best")
            self.play(FadeIn(irony[0], shift=UP * 0.1))
            self.wait_until_bookmark("worst")
            self.play(FadeIn(irony[1]), FadeIn(irony[2], shift=UP * 0.1))
        self.wait(0.4)
        self.play(FadeOut(irony), run_time=0.5)
        with self.voiceover(
            "<bookmark mark='two'/>Two equations, two unknowns. <bookmark mark='gr'/>You graphed them with the "
            "unknowns on the axes: each equation is a line, and they cross at <bookmark mark='one'/>exactly "
            "one point. One answer: algebra's best case."
        ):
            self.wait_until_bookmark("two")
            self.slide_title("Two equations, two unknowns")
            self.play(LaggedStart(*[FadeIn(e, shift=RIGHT * 0.1) for e in alg], lag_ratio=0.4), run_time=1.0)
            self.wait_until_bookmark("gr")
            self.play(Create(plane), FadeIn(labs_xy), run_time=1)
            self.play(Create(static), run_time=1.2)
            self.wait_until_bookmark("one")
            self.play(GrowFromCenter(dot), FadeIn(one))
        with self.voiceover(
            "<bookmark mark='rl'/>In regression, the unknowns are the model's weights, and each equation is "
            "one training row. <bookmark mark='ln'/>Each line holds every pair of weights that fits that row "
            "exactly."
        ):
            self.wait_until_bookmark("rl")
            self.slide_title("Two equations, two unknown weights")
            self.play(FadeIn(model, shift=DOWN * 0.1),
                      *[ReplacementTransform(a_, e_) for a_, e_ in zip(alg, eq_rows)],
                      *[ReplacementTransform(a_, b_) for a_, b_ in zip(labs_xy, labs)], run_time=1.4)
            self.remove(*static)
            self.add(lines)
            self.bring_to_front(dot)
            self.wait_until_bookmark("ln")
            self.play(FadeIn(what))
        self.wait(0.3)
        with self.voiceover(
            "But in algebra, the numbers are exact. <bookmark mark='st'/>In statistics, they're noisy. "
            "The one answer must follow every wobble. <bookmark mark='sh'/>It's shackled to the noise: the "
            "worst case for a model."
        ):
            self.wait_until_bookmark("st")
            self.add(trail)
            t.add_updater(lambda m, dt: m.increment_value(dt))
            self.add(t)
            self.wait_until_bookmark("sh")
            self.add(lock)
            self.play(lock_op.animate.set_value(1), FadeOut(one), FadeIn(shackled), run_time=0.8)
        self.wait(0.6)
        with self.voiceover(
            "<bookmark mark='new'/>New data bring new lines, with noise of their own. "
            "<bookmark mark='gap'/>The shackled answer keeps missing them: <bookmark mark='gen'/>it doesn't "
            "generalize."
        ):
            self.wait_until_bookmark("new")
            self.play(LaggedStart(*[Create(l) for l in test_lines], lag_ratio=0.3), FadeIn(new_lab), run_time=1.4)
            self.wait_until_bookmark("gap")
            self.add(gaps)
            self.wait_until_bookmark("gen")
            self.play(FadeIn(misses, shift=UP * 0.1), FadeIn(foot_note))
        self.wait(1.0)
        t.clear_updaters()

        # The same thing on real data: the spike; past it, error can go different ways.
        everything = VGroup(plane, labs, lines, what, dot, trail, gaps, test_lines, new_lab, shackled, misses,
                            foot_note, eq_block)
        self.remove(lock)
        self.play(FadeOut(everything), run_time=0.6)
        self.slide_title("Linear regression on real data")
        d = load("double_descent_7rows.csv")
        plot = self.error_axes(31, 70, 5, 10)
        ax = plot[0]
        test = self.dots(ax, d["columns"], d["test"], TEST_COLOR)
        spike = test[5]
        th = DashedLine(ax.c2p(6, 0), ax.c2p(6, 70), color=RED, stroke_width=3)
        th_lab = self.left_lines([r"training rows $=$ parameters", r"(as many equations as unknowns)"], 26, RED)
        th_lab.next_to(ax.c2p(6, 50), RIGHT, buff=0.25)
        spike_lock = padlock(open_=False, scale=0.6).next_to(spike, RIGHT, buff=0.12)

        def sketch(plateau):
            """Sketched path past the spike that levels off high (on other data sets)."""
            curve = ax.plot(lambda x: plateau + (d["test"][5] - plateau) * np.exp(-(x - 6) / 1.3),
                            x_range=[6, 30, 0.05], color=GREY_B, stroke_width=3)
            return DashedVMobject(curve, num_dashes=60)
        highs = VGroup(sketch(30), sketch(17))
        high_lab = T(r"other data sets: error stays high (sketch)", 24, GREY_B).next_to(ax.c2p(18, 30), UP, buff=0.12)
        start_line = DashedLine(ax.c2p(0.5, d["test"][0]), ax.c2p(30.5, d["test"][0]), color=GREY_C, stroke_width=2,
                                dash_length=0.08)
        start_lab = T("where it started", 22, GREY_C).next_to(ax.c2p(0.7, d["test"][0]), DOWN, buff=0.1).align_to(ax.c2p(0.7, 0), LEFT)
        dd = T("double descent", 40, HIGHLIGHT).move_to(ax.c2p(20, 9.5)).shift(UP * 0.35)
        with self.voiceover(
            "Now fit a linear regression to real data, <bookmark mark='more'/>giving it more and more "
            "columns. <bookmark mark='sp'/>Test error spikes exactly where <bookmark mark='eq'/>the number of "
            "training rows equals the number of parameters."
        ):
            self.play(Create(plot), run_time=1.2)
            self.wait_until_bookmark("more")
            self.play(LaggedStart(*[GrowFromCenter(p) for p in test[:5]], lag_ratio=0.25), run_time=1.5)
            self.wait_until_bookmark("sp")
            self.play(GrowFromCenter(spike), FadeIn(spike_lock, scale=1.3))
            self.wait_until_bookmark("eq")
            self.play(Create(th), FadeIn(th_lab))
        with self.voiceover(
            "Past it, it depends on the data. <bookmark mark='hi'/>On some data sets, error stays high. "
            "<bookmark mark='p2'/>But under the right conditions, <bookmark mark='fall'/>it falls below "
            "<bookmark mark='st'/>where it started: <bookmark mark='dd'/>double descent."
        ):
            self.play(FadeOut(th_lab), run_time=0.4)
            self.wait_until_bookmark("hi")
            self.play(Create(highs), FadeIn(high_lab), run_time=1.4)
            self.wait_until_bookmark("p2")
            self.play(highs.animate.set_stroke(opacity=0.35), high_lab.animate.set_opacity(0.5), run_time=0.4)
            self.wait_until_bookmark("fall")
            self.play(LaggedStart(*[GrowFromCenter(p) for p in test[6:]], lag_ratio=0.06), run_time=1.6)
            self.wait_until_bookmark("st")
            self.play(Create(start_line), FadeIn(start_lab), run_time=0.6)
            self.wait_until_bookmark("dd")
            self.play(Write(dd))
        q = T(r"So how do models break free?", 44, HIGHLIGHT).move_to(ax.c2p(19, 50))
        with self.voiceover("So how do models break free?"):
            self.play(FadeIn(q, shift=UP * 0.1), Indicate(spike_lock, color=HIGHLIGHT, scale_factor=1.4))
        self.wait(0.8)


class ColdOpenIrony(DDScene):
    """Intro (storyboard v3, 2026-11-26): the irony; the three cases as equations (algebra vs statistics names);
    mapped onto the test-error curve, where the threshold is the spike."""

    def build(self):
        self.slide_title("An irony")
        irony = VGroup(T(r"algebra's best case", 44, ALG_COLOR), T(r"$=$", 44),
                       VGroup(T(r"the worst case", 38, RED), T(r"for a model learning from noisy data", 38, STAT_COLOR)
                              ).arrange(RIGHT, buff=0.18)
                       ).arrange(DOWN, buff=0.28).move_to(UP * 1.0)
        mini_spike = spike_picture(width=5.0, height=1.6, radius=0.05, lock_scale=0.55, open_lock=False).move_to(DOWN * 1.45)
        spike_lab = T(r"the spike", 26, RED).next_to(mini_spike[3], RIGHT, buff=0.15)
        with self.voiceover(
            "Here's an irony: <bookmark mark='best'/>the best case in high school algebra <bookmark mark='worst'/>is "
            "the worst case for a model that learns from noisy data, from statistics to deep neural nets. "
            "<bookmark mark='sp'/>And that irony explains the worst test error in double descent: the spike."
        ):
            self.wait_until_bookmark("best")
            self.play(FadeIn(irony[0], shift=UP * 0.1))
            self.wait_until_bookmark("worst")
            self.play(FadeIn(irony[1]), FadeIn(irony[2], shift=UP * 0.1))
            self.wait_until_bookmark("sp")
            self.play(FadeIn(mini_spike[:3]), run_time=0.8)
            self.play(FadeIn(mini_spike[3], scale=1.3), FadeIn(spike_lab), Flash(mini_spike[2][5], color=RED, flash_radius=0.3))
        self.wait(0.3)
        self.play(FadeOut(irony, mini_spike, spike_lab), run_time=0.5)

        # The three cases as a grid: a picture of the rows on top (one glyph per row), then algebra's names
        # (unknowns x, y) and statistics' names (the unknowns become weights w1, w2): opposite words.
        xs = (-2.0, 1.7, 5.2)
        stacks = VGroup(*[glyph_stack(n, u1="x", u2="y", ucolor=ALG_COLOR).move_to([x, 0, 0]) for n, x in zip((3, 2, 1), xs)])
        for st in stacks:
            st.set_y(2.55 - st.height / 2)
        w_stacks = VGroup(*[glyph_stack(n, ucolor=STAT_COLOR).move_to(st, aligned_edge=UP) for n, st in zip((3, 2, 1), stacks)])

        MARK = {"ok": (r"\checkmark", GREEN), "bad": (r"\times", RED), "open": (r"?", HIGHLIGHT)}

        def verdict(kind, phrase):
            sym, col = MARK[kind]
            return VGroup(MathTex(sym, font_size=40, color=col), T(phrase, 22, col)).arrange(RIGHT, buff=0.12)

        def cell(head, term, kind, phrase, head_color, term_color, top):
            g = VGroup(T(head, 24, head_color), T(term, 28, term_color), verdict(kind, phrase)).arrange(DOWN, buff=0.06)
            return g.move_to([0, top - g.height / 2, 0])
        # The marks flip between the rows (x, check, ? above; check, x, ? below): the irony, without words.
        alg_cells = VGroup(*[cell(h, t, k, ph, ALG_COLOR, ALG_COLOR, 1.1).set_x(x) for h, t, k, ph, x in zip(
            (r"3 equations, 2 unknowns", r"2 equations, 2 unknowns", r"1 equation, 2 unknowns"),
            (r"overdetermined", r"exactly determined", r"underdetermined"),
            ("bad", "ok", "open"), (r"no exact answer", r"one answer: the best case", r"infinitely many answers"), xs)])
        stat_cells = VGroup(*[cell(h, t, k, ph, STAT_COLOR, tc, -0.55).set_x(x) for h, t, k, ph, tc, x in zip(
            (r"3 training rows, 2 parameters", r"2 training rows, 2 parameters", r"1 training row, 2 parameters"),
            (r"underparameterized", r"the threshold", r"overparameterized"),
            ("ok", "bad", "open"), (r"fine: averages out noise", r"the worst: follows the noise", r"better than the threshold"),
            (STAT_COLOR, RED, STAT_COLOR), xs)])
        sep = DashedLine([-6.6, -0.32, 0], [6.6, -0.32, 0], color=GREY_D, stroke_width=1.5)
        alg_lab = VGroup(T(r"Algebra", 28, ALG_COLOR), MathTex(r"x,\ y", font_size=30, color=ALG_COLOR)
                         ).arrange(DOWN, buff=0.08).move_to([-5.6, 0.55, 0])
        stat_lab = VGroup(T(r"Statistics", 28, STAT_COLOR), MathTex(r"w_1,\ w_2", font_size=30, color=STAT_COLOR)
                          ).arrange(DOWN, buff=0.08).move_to([-5.6, -1.1, 0])
        worst_box = SurroundingRectangle(VGroup(stacks[1], alg_cells[1], stat_cells[1]), color=RED, buff=0.12)
        self.slide_title("Algebra vs. statistics: three cases")
        with self.voiceover(
            "To see the irony, look at how <bookmark mark='al'/>algebra and <bookmark mark='sl'/>statistics judge the "
            "same three situations. <bookmark mark='c1'/>Three equations, two unknowns: in algebra, overdetermined, with no exact answer. "
            "<bookmark mark='c2'/>Two equations, two unknowns: exactly determined, algebra's best case. "
            "<bookmark mark='c3'/>One equation, two unknowns: underdetermined, with infinitely many answers."
        ):
            self.wait_until_bookmark("al")
            self.play(FadeIn(alg_lab), run_time=0.5)
            self.wait_until_bookmark("sl")
            self.play(FadeIn(stat_lab), Create(sep), run_time=0.5)
            for i, mark in enumerate(("c1", "c2", "c3")):
                self.wait_until_bookmark(mark)
                self.play(LaggedStart(*[FadeIn(g, shift=RIGHT * 0.1) for g in stacks[i]], lag_ratio=0.25),
                          FadeIn(alg_cells[i]), run_time=0.9)
        with self.voiceover(
            "<bookmark mark='st'/>In statistics, each equation is a training row, the unknowns are a model's "
            "weights, and the same three cases get opposite names. <bookmark mark='s1'/>Underparameterized: fine, "
            "because least squares averages out the noise. <bookmark mark='s2'/>The interpolation threshold: the "
            "worst case. <bookmark mark='s3'/>And overparameterized, long considered a problem, but, as we'll see, "
            "better than the threshold."
        ):
            self.wait_until_bookmark("st")
            self.play(*[ReplacementTransform(stacks[i], w_stacks[i]) for i in range(3)], Indicate(stat_lab, color=STAT_COLOR),
                      run_time=1.4)
            for i, mark in enumerate(("s1", "s2", "s3")):
                self.wait_until_bookmark(mark)
                self.play(FadeIn(stat_cells[i], shift=DOWN * 0.1), *([Create(worst_box)] if i == 1 else []), run_time=0.7)
        heads = w_stacks
        cols = VGroup(*[VGroup(heads[i], alg_cells[i], stat_cells[i]) for i in range(3)])
        self.play(FadeOut(VGroup(sep, alg_lab, stat_lab, worst_box)), run_time=0.4)

        # Map them onto test error vs. parameters: the threshold is the spike.
        d = load("double_descent_7rows.csv")
        cap = 30
        ax = Axes(x_range=[0, 31, 5], y_range=[0, cap, 10], x_length=10.5, y_length=3.0, tips=False,
                  axis_config={"include_ticks": False, "stroke_width": 3}).move_to(UP * 1.0)
        x_lab = T("number of parameters", 24).next_to(ax.x_axis, DOWN, buff=0.12).align_to(ax.x_axis, RIGHT)
        y_lab = T("test error", 24).rotate(PI / 2).next_to(ax.y_axis, LEFT, buff=0.15)
        dots = VGroup(*[Dot(ax.c2p(x, min(y, cap)), radius=0.07, color=TEST_COLOR) for x, y in zip(d["columns"], d["test"])])
        spike = dots[5]
        up = self.off_chart(spike, TEST_COLOR)
        th = DashedLine(ax.c2p(6, 0), ax.c2p(6, cap), color=RED, stroke_width=3)
        lock = padlock(open_=False, scale=0.6).next_to(up, RIGHT, buff=0.1)
        th_lab = T(r"the threshold: worst test error", 26, RED).next_to(lock, RIGHT, buff=0.2)
        compact = VGroup(
            VGroup(T(r"more rows than parameters", 22), T(r"underparameterized", 22, STAT_COLOR)).arrange(DOWN, buff=0.05),
            VGroup(T(r"rows $=$ parameters", 22), T(r"the threshold", 22, RED)).arrange(DOWN, buff=0.05),
            VGroup(T(r"fewer rows than parameters", 22), T(r"overparameterized", 22, STAT_COLOR)).arrange(DOWN, buff=0.05),
        )
        for c, xpos in zip(compact, (-4.6, -1.2, 3.6)):
            c.move_to([xpos, -1.75, 0])
        targets = [ax.c2p(3, 0), ax.c2p(6, 0), ax.c2p(18, 0)]
        arrows = VGroup(*[Arrow(c.get_top(), tg + DOWN * 0.05, buff=0.1, color=col, stroke_width=3,
                                max_tip_length_to_length_ratio=0.12)
                          for c, tg, col in zip(compact, targets, (STAT_COLOR, RED, STAT_COLOR))])
        self.slide_title("Three cases, one curve")
        with self.voiceover(
            "<bookmark mark='m'/>Now map them onto test error, as a model gets more parameters. "
            "<bookmark mark='l'/>Underparameterized, on the left. <bookmark mark='r'/>Overparameterized, on the "
            "right. <bookmark mark='s'/>And right between them, at the threshold: the spike, the worst test error. "
            "<bookmark mark='qq'/>So why does the spike sit exactly there? <bookmark mark='q2'/>And how can a model avoid it?"
        ):
            self.wait_until_bookmark("m")
            self.play(*[ReplacementTransform(cols[i], compact[i]) for i in range(3)],
                      Create(ax), FadeIn(x_lab, y_lab), run_time=1.4)
            self.wait_until_bookmark("l")
            self.play(LaggedStart(*[GrowFromCenter(p) for p in dots[:5]], lag_ratio=0.15), GrowArrow(arrows[0]),
                      run_time=1.0)
            self.wait_until_bookmark("r")
            self.play(LaggedStart(*[GrowFromCenter(p) for p in dots[6:]], lag_ratio=0.04), GrowArrow(arrows[2]),
                      run_time=1.2)
            self.wait_until_bookmark("s")
            self.play(GrowFromCenter(spike), GrowArrow(up), Create(th), GrowArrow(arrows[1]), run_time=0.8)
            self.play(FadeIn(lock, scale=1.3), FadeIn(th_lab), Flash(spike, color=RED, flash_radius=0.4))
            qs = VGroup(T(r"Why does the spike sit exactly there?", 30, HIGHLIGHT),
                        T(r"How can a model avoid it?", 30, HIGHLIGHT)).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
            qs.move_to(ax.c2p(20, 18))
            self.wait_until_bookmark("qq")
            self.play(FadeIn(qs[0], shift=UP * 0.1))
            self.wait_until_bookmark("q2")
            self.play(FadeIn(qs[1], shift=UP * 0.1))
        self.wait(1.2)


class Roadmap(DDScene):
    def build(self):
        self.slide_title("The plan")
        top, boxes, subs, links = rm = roadmap()
        with self.voiceover(
            "Here's the plan. <bookmark mark='top'/>The spike comes from one exact solution, shackled to the "
            "noise. There are two escapes: many solutions, or a pull toward small weights."
        ):
            self.wait_until_bookmark("top")
            self.play(Create(top[0]), Write(top[1]), run_time=2)
        with self.voiceover(
            "<bookmark mark='b0'/>First, why the spike. Then the two escapes: <bookmark mark='b1'/>more "
            "parameters, <bookmark mark='b2'/>and regularization. <bookmark mark='b3'/>Then, does real data "
            "agree? <bookmark mark='subs'/>We'll check two predictions."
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
        self.show_roadmap(3, "That's the explanation. If it's right, real data should show two things: "
                             "<bookmark mark='sb0'/>the spike lands where rows equal parameters, with the weights "
                             "blowing up there, <bookmark mark='sb1'/>and ridge removes the spike. Let's check.")
        title = self.slide_title("The experiment")
        # The data as a table: rows 1-4, a vertical ellipsis, and row 32 (the table is truncated).
        all_cars = list(csv.DictReader(open(DATA / "mt_cars.csv")))
        shown = ["mpg", "cyl", "disp", "hp", "wt"]
        body = [[str(i + 1), r["model"]] + [r[c] for c in shown] + [r"\dots"] for i, r in enumerate(all_cars[:4])]
        body += [[r"$\vdots$"] * (len(shown) + 3)]
        body += [[str(len(all_cars)), all_cars[-1]["model"]] + [all_cars[-1][c] for c in shown] + [r"\dots"]]
        table = Table(body, col_labels=[T(c, 30) for c in [r"\#", "car"] + shown + [r"+5 more"]],
                      element_to_mobject=lambda x: T(x, 28), include_outer_lines=False, h_buff=0.5, v_buff=0.22,
                      ).scale_to_fit_width(12.4).center().shift(UP * 0.35)
        car_box = SurroundingRectangle(table.get_columns()[1], color=WHITE, buff=0.1)
        mpg_box = SurroundingRectangle(table.get_columns()[2], color=HIGHLIGHT, buff=0.1)
        feat_box = SurroundingRectangle(VGroup(*table.get_columns()[3:]), color=TEST_COLOR, buff=0.1)
        mpg_lab = T("predict this", 30, HIGHLIGHT).next_to(mpg_box, DOWN)
        feat_lab = T("from 10 columns: one weight each", 30, TEST_COLOR).next_to(feat_box, DOWN)
        mpg_lab.next_to(mpg_box, DOWN, buff=0.08)
        with self.voiceover(
            "The data: the classic M T cars data set, <bookmark mark='cars'/>32 car models, <bookmark mark='cols'/>with "
            "ten numeric columns, like <bookmark mark='wh'/>weight and horsepower, used to <bookmark mark='mpg'/>predict fuel efficiency in miles "
            "per gallon. In a linear regression, <bookmark mark='feat'/>each column gets one weight, "
            "so the number of columns sets the number of parameters."
        ):
            self.play(FadeIn(table), run_time=1.2)
            self.wait_until_bookmark("cars")
            self.play(Create(car_box))
            self.wait_until_bookmark("cols")
            self.play(FadeOut(car_box), run_time=0.4)
            wh_boxes = VGroup(*[SurroundingRectangle(table.get_columns()[k], color=WHITE, buff=0.08) for k in (6, 5)])
            self.wait_until_bookmark("wh")
            self.play(Create(wh_boxes), run_time=0.6)
            self.wait_until_bookmark("mpg")
            self.play(FadeOut(wh_boxes), Create(mpg_box), FadeIn(mpg_lab))
            self.wait_until_bookmark("feat")
            self.play(Create(feat_box), FadeIn(feat_lab))

        built = T(r"built for \emph{explaining}: a few columns, measured because they might matter", 28, GREY_A)
        built.next_to(table, UP, buff=0.2)
        with self.voiceover(
            "M T cars was built for explaining: its columns were measured and published in Motor Trend magazine "
            "in 1974, then collected for teaching regression, because they might matter for fuel efficiency."
        ):
            self.play(FadeIn(built))
        self.wait(0.4)
        self.play(FadeOut(table, mpg_box, mpg_lab, feat_box, feat_lab, built))

        # The data as a grid: 32 cars by 10 real + 20 noise columns; 7 rows train.
        real = data_matrix(10, TEST_COLOR)
        noise = data_matrix(20, GREY_D)
        cols = VGroup(*real, *noise).arrange(RIGHT, buff=CELL_W * 0.2).shift(LEFT * 1.6 + DOWN * 0.3)
        real_lab = T("10 mtcars columns", 28, TEST_COLOR).next_to(real, UP)
        noise_lab = T("+ 20 columns of random noise", 28, GREY_B).next_to(noise, UP).align_to(real_lab, DOWN)
        cars_lab = T("32 cars", 28).rotate(PI / 2).next_to(cols, LEFT, buff=0.25)
        motive = T(r"Modified to go far past the threshold: 30 columns, 7 training rows", 30, HIGHLIGHT).move_to(UP * 2.6)
        companion_note = T(r"which kinds of data reward this: the companion video", 24, GREY_B).next_to(motive, DOWN, buff=0.1)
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
            "With only ten columns, plain M T cars can't get far past the threshold. <bookmark mark='build'/>So we "
            "modify it, on purpose. <bookmark mark='noise'/>We add 20 columns of pure random noise. They have no real effect on "
            "mileage: their true coefficients are zero. But they give the minimum-norm fit room to spread its "
            "weights thin, which is part of why error can fall again. Just don't read meaning into their "
            "coefficients. We <bookmark mark='rows'/>train on just 7 cars, testing on the other 25. Each round, "
            "the model also gets <bookmark mark='cols'/>a random subset of the columns. That's how "
            "we dial the number of parameters up and down. Then we <bookmark mark='again'/>repeat "
            "it a thousand times and average. <bookmark mark='cmp'/>Which kinds of data reward going far past the "
            "threshold is the topic of the companion video."
        ):
            self.play(FadeIn(real, lag_ratio=0.1), FadeIn(real_lab), FadeIn(cars_lab))
            self.wait_until_bookmark("build")
            self.play(FadeIn(motive, shift=DOWN * 0.15))
            self.wait_until_bookmark("noise")
            self.play(FadeIn(noise, lag_ratio=0.05), FadeIn(noise_lab))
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
            self.wait_until_bookmark("cmp")
            self.play(FadeIn(companion_note))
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
        n_note = T(r"$N = 7$ training rows, chosen at random (1,000 times)", 26, GREY_A).move_to(ax.c2p(19, 63))
        self.slide_title("Double descent")
        with self.voiceover(
            "Prediction one: the spike should sit where parameters equal training rows. Here's the "
            "result, the curve from the start. Test error rises at first. Then, at "
            "<bookmark mark='six'/>six columns, it explodes, and after the spike it falls, "
            "and keeps falling."
        ):
            self.play(Create(plot), run_time=1.5)
            self.play(FadeIn(n_note), run_time=0.6)
            self.play(LaggedStart(*[GrowFromCenter(p) for p in test[:5]], lag_ratio=0.3), run_time=1.5)
            self.wait_until_bookmark("six")
            self.play(GrowFromCenter(test[5]), run_time=0.4)
            self.play(Flash(test[5], color=RED, flash_radius=0.4),
                      LaggedStart(*[GrowFromCenter(p) for p in test[6:]], lag_ratio=0.1), run_time=2.5)

        train = self.dots(ax, d["columns"], d["train"], TRAIN_COLOR, radius=0.05)
        eq = VGroup(
            MathTex(r"6 \text{ columns} + 1 \text{ intercept}", font_size=38),
            MathTex(r"= 7 \text{ parameters} = 7 \text{ rows}", font_size=38),
            T(r"7 equations, 7 unknowns: exactly determined", 34, ALG_COLOR),
        ).arrange(DOWN, aligned_edge=LEFT).move_to(ax.c2p(19, 35))
        threshold = DashedLine(ax.c2p(6, 0), ax.c2p(6, 70), color=RED)
        th_lab = T("interpolation threshold", 28, RED).next_to(ax.c2p(6, 55), RIGHT, buff=0.15)
        self.slide_title("Why six columns?")
        with self.voiceover(
            "Why six? Look at training error, in orange. At six columns it "
            "<bookmark mark='zero'/>drops to zero: the model fits all 7 training cars perfectly. "
            "Linear regression also fits an intercept, so <bookmark mark='eq'/>six columns plus one "
            "intercept is seven parameters, for seven rows. <bookmark mark='sev'/>Seven equations, seven "
            "unknowns: <bookmark mark='thr'/>exactly the threshold, as predicted."
        ):
            self.play(LaggedStart(*[GrowFromCenter(p) for p in train[:6]], lag_ratio=0.3), run_time=2)
            self.wait_until_bookmark("zero")
            self.play(Indicate(train[5], color=HIGHLIGHT, scale_factor=2),
                      LaggedStart(*[GrowFromCenter(p) for p in train[6:]], lag_ratio=0.05))
            self.wait_until_bookmark("eq")
            self.play(Write(eq[:2]))
            self.wait_until_bookmark("sev")
            self.play(FadeIn(eq[2], shift=UP * 0.1), Circumscribe(eq[2], color=ALG_COLOR))
            self.wait_until_bookmark("thr")
            self.play(Create(threshold), FadeIn(th_lab), run_time=0.8)

        under = T("under-\\\\parameterized", 28, GREY_A).move_to(ax.c2p(3, 32))
        over = T("overparameterized", 28, STAT_COLOR).move_to(ax.c2p(18, 25))
        under.set_color(STAT_COLOR)
        # Silent: the terms are already defined (intro grid, panel headers); just label the chart.
        self.play(FadeOut(eq, n_note), run_time=0.5)
        self.play(FadeIn(under), FadeIn(over), run_time=0.8)
        self.wait(1.5)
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
        def data_row():
            """One training row as an equation, with no fixed number of columns: [inputs ...] = [target]."""
            def sq():
                return Square(0.2, stroke_width=0, fill_color=HIGHLIGHT, fill_opacity=0.85)
            return VGroup(sq(), sq(), MathTex(r"\cdots", font_size=26), sq(), MathTex("=", font_size=26), sq()
                          ).arrange(RIGHT, buff=0.07)
        row_rects = VGroup(*[data_row() for _ in range(7)]).arrange(DOWN, buff=0.09).next_to(header, DOWN, buff=0.4)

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

        with self.voiceover(
            "Add a row: <bookmark mark='r4'/>four training rows, spike at three columns, because three columns plus "
            "the intercept make four parameters, for four rows. <bookmark mark='r7'/>And so on, up to seven rows, spike at six. Each "
            "extra training row pushes the spike one column to the right."
        ):
            prev = 3
            for rows in (4, 7):
                self.wait_until_bookmark(f"r{rows}")
                nxt = curve(rows)
                self.play(
                    *[GrowFromEdge(row_rects[k], LEFT) for k in range(prev, rows)],
                    count.animate.set_value(rows),
                    Transform(current[0], nxt[0]), Transform(current[1], nxt[1]),
                    FadeTransform(current[2], nxt[2]), FadeTransform(current[3], nxt[3]),
                    run_time=0.8,
                )
                current = VGroup(current[0], current[1], nxt[2], nxt[3])
                prev = rows
                self.play(Indicate(count, color=HIGHLIGHT, scale_factor=1.3), run_time=0.6)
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
    UNIT = 0.68
    SIGMA = 0.7
    STILL = False   # True: a static still for the blog (no narration, no noise)
    ESCAPE = False  # True: Escape 1 (case 3 resolved by the circle; all three cases with noise)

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
        if not self.STILL and not self.ESCAPE:
            self.weight_space_intro()   # (no roadmap flash: the plan was just on screen)
        title = T(r"Three cases: too many, exactly enough, too few equations", TITLE_SIZE).to_edge(UP, buff=0.3)
        if self.STILL:
            self.add(title)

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

        planes = VGroup(make_plane(), make_plane(), make_plane()).arrange(RIGHT, buff=0.7).move_to(DOWN * 0.45)
        # Headers: where each panel sits, in p and N.
        headers = VGroup(*[VGroup(MathTex(rf"N = {n},\ p = 2", font_size=30), T(lab, 26, col),
                                  T(alg, 22, ALG_COLOR)).arrange(DOWN, buff=0.05)
                           .next_to(pl, UP, buff=0.1)
                           for n, lab, col, alg, pl in zip((3, 2, 1),
                                                     (r"$p/N < 1$: underparameterized", r"$p/N = 1$: the threshold",
                                                      r"$p/N > 1$: overparameterized"),
                                                     (STAT_COLOR, RED, STAT_COLOR),
                                                     (r"algebra: overdetermined", r"algebra: exactly determined",
                                                      r"algebra: underdetermined"), planes)])
        # Row-stack icons above the headers: one bar per training row, colored like the line it gives.
        line_colors = [BLUE, TEAL, PURPLE_B]

        def row_icon(n):
            # The intro's row glyphs (one per training row), small: each one becomes its line.
            return glyph_stack(n, size=0.13, font=20).scale(0.95)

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
            Q = P + 1.2 * np.sin(0.9 * slide.get_value() + 0.6) * along   # stays clear of the w2 label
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

        # Case 3, left open: the dot slides along the line, dropping faint candidate dots; a "?" rides on it.
        cand_trail = VGroup()
        last_drop = [None]

        def drop_candidates(m, dt):
            P = planes[2].c2p(*right_dot_pos())
            if last_drop[0] is None or np.linalg.norm(P - last_drop[0]) > 0.22:
                m.add(Dot(P, radius=0.045, color=GREY_B).set_opacity(0.55))
                last_drop[0] = P
        qmark = always_redraw(lambda: T("?", 40, HIGHLIGHT).next_to(points[2], UR, buff=0.04))
        open_cap = T("which one? (Escape 1)", 26, HIGHLIGHT).move_to(captions[2][2])

        def start_sliding():
            slide.add_updater(lambda m, dt: m.increment_value(0.6 * dt))
            self.add(slide)
            cand_trail.add_updater(drop_candidates)
            self.add(cand_trail)
            self.bring_to_front(points[2])

        def stop_sliding():
            slide.clear_updaters()
            cand_trail.clear_updaters()

        def rows_become_lines(i, bars):
            """Each bar of the row icon turns into its line in panel i."""
            snapshot = lines_for(i)
            self.play(*[ReplacementTransform(bar.copy(), ln) for bar, ln in zip(bars, snapshot)], run_time=1.1)
            self.remove(*snapshot, snapshot)   # the transform added the individual lines
            self.add(lines[i])

        P0_now = chosen_point(0)   # where the springs will settle (the lines carry their t = 0 offset)

        # New data and test error. New rows come from each panel's "true" weights, with noise of their own, so
        # they are new lines that don't meet at one point. A row's prediction error is proportional to the gap
        # from the model to its line (springs-derivation.md), so test error = the gaps, averaged over new rows.
        clean0 = np.linalg.lstsq(np.array([e[:2] for e in (self.L1, self.L2, self.L3)]),
                                 np.array([e[2] for e in (self.L1, self.L2, self.L3)]), rcond=None)[0]
        truths = [clean0, np.array([2.0, 1.5]), np.array([1.25, 1.875])]   # case 3: on its line, a little off min-norm
        specs = [[(25, 0.15), (80, -0.12), (125, 0.1), (165, -0.15)], [(20, 0.12), (75, -0.1), (115, 0.08), (160, -0.15)],
                 [(15, 0.12), (70, -0.1), (110, 0.08), (155, -0.12)]]
        test_eqs = []
        for tr, sp in zip(truths, specs):
            eqs_i = []
            for ang, off in sp:
                nrm = np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang))]) * np.sqrt(5)
                eqs_i.append((nrm[0], nrm[1], nrm @ tr + off * np.sqrt(5)))
            test_eqs.append(eqs_i)

        def dashed(i, eq):
            ln = clipped_line(planes[i], *eq, GREY_B, self.X_RANGE, self.Y_RANGE, stroke_width=2)
            return DashedLine(ln.get_start(), ln.get_end(), color=GREY_B, stroke_width=2, dash_length=0.1)
        test_lines = [VGroup(*[dashed(i, eq) for eq in test_eqs[i]]) for i in range(3)]

        def gap_segments(i):
            w = dot_pos(i)
            group = VGroup()
            for a, b, c in test_eqs[i]:
                nrm = np.array([a, b])
                foot = w - (nrm @ w - c) / (nrm @ nrm) * nrm
                group.add(Line(planes[i].c2p(*w), planes[i].c2p(*foot), color=GOLD, stroke_width=3.5))
            return group

        def rms_gap(i):
            w = dot_pos(i)
            return float(np.sqrt(np.mean([((a * w[0] + b * w[1] - c) / np.hypot(a, b)) ** 2 for a, b, c in test_eqs[i]])))
        gaps = [always_redraw(lambda i=i: gap_segments(i)) for i in range(3)]

        # A faint double-descent curve across the top, its threshold above the middle panel; one live marker per
        # case, at its panel's x, whose height is that panel's average gap.
        dd = load("double_descent_7rows.csv")
        xl, xm, xr_ = planes[0].get_center()[0] - 1.0, planes[1].get_center()[0], planes[2].get_center()[0] + 1.3
        base, top = 1.35, 2.95

        def col_x(c):
            return xl + (xm - xl) * (c - 1) / 5 if c <= 6 else xm + (xr_ - xm) * (c - 6) / 24

        def err_y(e, scale=0.055):
            return min(base + scale * e, top)
        curve_dots = VGroup(*[Dot([col_x(c), err_y(e), 0], radius=0.035, color=TEST_COLOR).set_opacity(0.45)
                              for c, e in zip(dd["columns"], dd["test"])])
        curve_base = Line([xl - 0.2, base, 0], [xr_ + 0.2, base, 0], color=GREY_D, stroke_width=2)
        curve_lab = T(r"test error $=$ average gap to new data", 22, GOLD).next_to(curve_base, DOWN, buff=0.05).align_to(curve_base, LEFT)
        curve_yax = Line([xl - 0.2, base, 0], [xl - 0.2, top + 0.05, 0], color=GREY_D, stroke_width=2)
        curve_ylab = T("test error", 20, GREY_B).rotate(PI / 2).next_to(curve_yax, LEFT, buff=0.08)
        mini = VGroup(curve_base, curve_yax, curve_ylab, curve_dots, curve_lab)
        marker_x = [planes[i].get_center()[0] for i in range(3)]
        markers = [always_redraw(lambda i=i: Dot([marker_x[i], err_y(rms_gap(i), 1.4), 0], radius=0.11, color=GOLD))
                   for i in range(3)]
        mark_q = T("?", 34, HIGHLIGHT).move_to([marker_x[2], base + 0.45, 0])
        gap_note = T(r"Gap to a line $\propto$ that row's prediction error (derivation: see description)", 20, GREY_B)
        if self.ESCAPE:
            self.escape_one(locals())
            return
        with self.voiceover(
            "<bookmark mark='p2'/>Now, to build intuition, let's picture the three cases from the start in weight space. Case one: three training rows, but only two "
            "weights. With N rows and p weights, that's N equations in p unknowns: here, three in two. "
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
            "fewer equations than parameters: overparameterized. "
            "<bookmark mark='ln3'/>Every point on the line fits the data perfectly: infinitely many "
            "solutions. <bookmark mark='q'/>Which one should the model pick? Hold that question: it's the "
            "first escape."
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
            start_sliding()
            self.wait_until_bookmark("q")
            self.add(qmark)
            self.play(FadeIn(open_cap), run_time=0.6)
        self.wait(1.0)
        stop_sliding()
        shown_icons = VGroup(icon0, icon1, icon2)
        follow_noise[0] = True

        traces = VGroup(*[
            TracedPath(points[i].get_center, stroke_color=point_colors[i], stroke_width=2.5,
                       stroke_opacity=0.8)
            for i in range(2)
        ])
        self.add(traces)
        new_lab = T("new data", 22, GREY_B).move_to(planes[1].c2p(3.6, 3.15))
        miss_cap = T("misses new data", 26, GOLD).move_to(captions[1][2])
        self.play(FadeOut(veils[0], veils[1]), FadeIn(veils[2]), run_time=0.6)
        self.slide_title("Add noise")
        with self.voiceover(
            "Now add noise. Real measurements wobble, so each line wobbles a little. "
            "Watch the chosen points. <bookmark mark='n0'/>With extra equations, the springs stretch "
            "and relax, but the least-squares point barely moves: it averages the noise out. "
            "<bookmark mark='n1'/>But at the threshold, the <bookmark mark='nc'/>one solution has no choice: it sits "
            "wherever the lines cross. When the lines are nearly parallel, as they often are right "
            "at the threshold, a tiny wobble sends it flying. <bookmark mark='nd'/>Now bring in new data: new rows, "
            "so new lines, with noise of their own. <bookmark mark='gp'/>Test error is exactly this: the gaps to new "
            "data, averaged over many new rows. <bookmark mark='mk'/>With extra rows, the gaps stay small. At the "
            "threshold, the solution keeps flying away from the new lines: big gaps, <bookmark mark='sp'/>and that's "
            "the spike. <bookmark mark='sh'/>Those are the shackles: one exact solution, bound to follow the noise."
        ) as tracker:
            rate = 14 / tracker.duration
            t.add_updater(lambda m, dt: m.increment_value(rate * dt))
            self.add(t)
            par_note = T(r"In 2D we chose nearly parallel lines; with many weights, square systems are typically this badly conditioned.",
                         20, GREY_B)
            par_note.next_to(self._title, DOWN, buff=0.08)
            # Spotlight each case in turn while it's discussed; the others dim (but keep moving).
            self.wait_until_bookmark("n0")
            self.play(FadeIn(veils[1]), run_time=0.5)
            self.wait_until_bookmark("n1")
            self.play(FadeOut(veils[1]), FadeIn(veils[0]), FadeIn(par_note), run_time=0.5)
            self.wait_until_bookmark("nc")
            self.add(lock)
            self.play(lock_op.animate.set_value(1), FadeIn(captions[1][2]), captions[1][1].animate.set_color(RED),
                      run_time=0.8)
            self.wait_until_bookmark("nd")
            par_note_pos = par_note.get_center()
            self.play(FadeOut(veils[0]), LaggedStart(*[Create(l) for l in (*test_lines[0], *test_lines[1])], lag_ratio=0.12),
                      FadeIn(new_lab), FadeOut(par_note), run_time=1.2)
            self.wait_until_bookmark("gp")
            self.add(gaps[0], gaps[1])
            self.play(FadeIn(gap_note.move_to(par_note_pos)), ReplacementTransform(captions[1][2], miss_cap), run_time=0.6)
            self.wait_until_bookmark("mk")
            self.play(FadeOut(gap_note), shown_icons.animate.set_opacity(0), FadeOut(headers), FadeIn(mini), run_time=0.8)
            self.add(markers[0], markers[1])
            self.play(FadeIn(mark_q), run_time=0.4)
            self.wait_until_bookmark("sp")
            spike_lab = T("the spike", 26, RED).next_to(curve_dots[5], RIGHT, buff=0.15)
            self.play(FadeIn(spike_lab), Flash(markers[1], color=RED, flash_radius=0.35))
            self.wait_until_bookmark("sh")
            payoff.move_to(self._title)
            self.play(FadeOut(self._title), FadeIn(payoff), veils[0].animate.set_fill(opacity=0), run_time=0.6)
            self.wait(max(0.1, tracker.get_remaining_duration()))
            t.clear_updaters()
        self.wait(2)


    def weight_space_intro(self):
        """The algebra-class graph (unknowns x, y on the axes), relabeled: in regression the unknowns are the
        weights, so that familiar graph is weight space."""
        xr, yr, unit = (-1.0, 4.5), (-0.5, 3.5), 0.95
        A, B = (1.0, 2.0, 5.0), (3.0, 4.0, 11.0)
        plane = NumberPlane(x_range=[*xr, 1], y_range=[*yr, 1], x_length=(xr[1] - xr[0]) * unit,
                            y_length=(yr[1] - yr[0]) * unit, background_line_style={"stroke_opacity": 0.25},
                            axis_config={"stroke_opacity": 0.6}).move_to(LEFT * 2.8 + DOWN * 0.3)
        lab_xy = VGroup(MathTex("x", font_size=32, color=ALG_COLOR).next_to(plane.c2p(xr[1], 0), DOWN, buff=0.08),
                        MathTex("y", font_size=32, color=ALG_COLOR).next_to(plane.c2p(0, yr[1] - 0.4), LEFT, buff=0.08))
        lab_w = VGroup(MathTex("w_1", font_size=32, color=STAT_COLOR).move_to(lab_xy[0]),
                       MathTex("w_2", font_size=32, color=STAT_COLOR).move_to(lab_xy[1]))
        lines = VGroup(clipped_line(plane, *A, BLUE, xr, yr, stroke_width=4),
                       clipped_line(plane, *B, TEAL, xr, yr, stroke_width=4))
        dot = Dot(plane.c2p(1, 2), radius=0.1, color=FORCED_COLOR)
        alg = VGroup(MathTex(r"x + 2y = 5", font_size=36, color=BLUE), MathTex(r"3x + 4y = 11", font_size=36, color=TEAL))
        model = MathTex(r"\text{model: } \hat y = w_1 x_1 + w_2 x_2", font_size=34)
        rows = VGroup(MathTex(r"\text{row 1: } 1\,w_1 + 2\,w_2 = 5", font_size=34, color=BLUE),
                      MathTex(r"\text{row 2: } 3\,w_1 + 4\,w_2 = 11", font_size=34, color=TEAL)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        right = VGroup(model, rows).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to(RIGHT * 3.3 + UP * 1.2)
        for a_, r_ in zip(alg, rows):
            a_.move_to(r_, aligned_edge=LEFT)
        cap = VGroup(T(r"\textbf{Each line}: every pair of weights", 28, GREY_A), T(r"that fits one row exactly", 28, GREY_A),
                     T(r"\textbf{Each point}: one whole model", 28, GREY_A)).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        cap[2].shift(DOWN * 0.15)
        cap.next_to(right, DOWN, buff=0.6).align_to(right, LEFT)
        self.slide_title("Back to algebra class")
        with self.voiceover(
            "<bookmark mark='e'/>Back to algebra class: two equations, two unknowns. <bookmark mark='g'/>You graphed "
            "them with the unknowns on the axes: each equation is a line, and they cross at "
            "<bookmark mark='o'/>one point."
        ):
            self.wait_until_bookmark("e")
            self.play(LaggedStart(*[FadeIn(a_, shift=RIGHT * 0.1) for a_ in alg], lag_ratio=0.4), run_time=1.0)
            self.wait_until_bookmark("g")
            self.play(Create(plane), FadeIn(lab_xy), run_time=0.9)
            self.play(Create(lines), run_time=1.0)
            self.wait_until_bookmark("o")
            self.play(GrowFromCenter(dot))
        with self.voiceover(
            "<bookmark mark='rl'/>In regression, the unknowns are the model's weights, and each equation is one "
            "training row. So this graph is weight space: <bookmark mark='c'/>each line holds every pair of weights "
            "that fits that row exactly, <bookmark mark='pt'/>and each point is one whole model."
        ):
            self.wait_until_bookmark("rl")
            self.slide_title("Weight space")
            self.play(FadeIn(model, shift=DOWN * 0.1), *[ReplacementTransform(a_, r_) for a_, r_ in zip(alg, rows)],
                      *[ReplacementTransform(a_, b_) for a_, b_ in zip(lab_xy, lab_w)], run_time=1.4)
            self.wait_until_bookmark("c")
            self.play(FadeIn(cap[:2]))
            self.wait_until_bookmark("pt")
            self.play(FadeIn(cap[2]), Indicate(dot, color=FORCED_COLOR))
        self.wait(0.6)
        self.play(FadeOut(VGroup(plane, lab_w, lines, dot, right, cap)), run_time=0.6)

    def escape_one(self, v):
        """Escape 1: the open case 3 gets its rule (the circle; gradient descent from zero), then all three
        cases under the same noise, then the caveat (bias depends on the data), then the point."""
        planes, axis_labs, headers, icon_final, captions = v["planes"], v["axis_labs"], v["headers"], v["icon_final"], v["captions"]
        lines, points, spring_group, lock, lock_op = v["lines"], v["points"], v["spring_group"], v["lock"], v["lock_op"]
        settle, settle_r, circle, circle_r, follow_noise = v["settle"], v["settle_r"], v["circle"], v["circle_r"], v["follow_noise"]
        veils, t, eqs_now, qmark, cand_trail = v["veils"], v["t"], v["eqs_now"], v["qmark"], v["cand_trail"]
        test_lines, gaps, markers, mini = v["test_lines"], v["gaps"], v["markers"], v["mini"]
        start_sliding, stop_sliding, open_cap, point_colors = v["start_sliding"], v["stop_sliding"], v["open_cap"], v["point_colors"]

        self.show_roadmap(1, "Escape one: why can more parameters help?")
        self.slide_title("Escape 1: more parameters than rows")
        settle.set_value(1)
        lock_op.set_value(1)
        captions[1][1].set_color(RED)
        static = VGroup(planes, axis_labs, headers, *icon_final, captions[0], captions[1], captions[2][0], captions[2][1],
                        open_cap)
        self.play(FadeIn(static), run_time=0.8)
        self.add(*lines, spring_group, *points, lock, veils[0], veils[1])
        start_sliding()
        self.add(qmark)
        with self.voiceover(
            "Back to case three: <bookmark mark='c'/>many perfect fits. Which one should the model pick?"
        ):
            self.wait_until_bookmark("c")
            self.play(Indicate(captions[2][1], color=HIGHLIGHT), run_time=1)
        with self.voiceover(
            "A natural choice is the fit with the smallest weights: <bookmark mark='grow'/>grow a circle from "
            "the origin until it touches the line."
        ):
            self.wait_until_bookmark("grow")
            stop_sliding()
            self.remove(qmark)
            self.add(circle)
            a_, b_, c_ = eqs_now(2)[0]
            self.play(circle_r.animate.set_value(abs(c_) / np.hypot(a_, b_)), cand_trail.animate.set_opacity(0.25),
                      run_time=2)
            self.play(settle_r.animate.set_value(1), ReplacementTransform(open_cap, captions[2][2]), run_time=1.2,
                      rate_func=rate_functions.ease_out_back)
        follow_noise[0] = True
        traces = VGroup(*[TracedPath(points[i].get_center, stroke_color=point_colors[i], stroke_width=2.5,
                                     stroke_opacity=0.8) for i in range(3)])
        self.add(traces)
        self.play(FadeOut(veils[0], veils[1], cand_trail, headers), VGroup(*icon_final).animate.set_opacity(0),
                  FadeIn(mini), *[Create(l) for i in range(3) for l in test_lines[i]], run_time=1.0)
        self.add(*gaps, *markers)
        self.slide_title("The same noise, all three cases")
        payoff = T(r"More parameters tamed the sampling variance.", 34, HIGHLIGHT).move_to(self._title)

        def flash(i, color):
            box = SurroundingRectangle(VGroup(planes[i], captions[i]), color=color, buff=0.12)
            return Succession(Create(box), FadeOut(box), run_time=1.6)
        thumb = ImageMobject(str(Path(__file__).parent.parent / "millions-of-parameters-misspecified-features" /
                                 "youtube" / "thumbnail.jpg")).set_width(1.5)
        companion = Group(Group(thumb, SurroundingRectangle(thumb, buff=0, color=GREY_B, stroke_width=2)),
                          T(r"companion video", 18, GREY_B)).arrange(RIGHT, buff=0.12, aligned_edge=DOWN)
        caveat = VGroup(T(r"below the best small model?", 26, HIGHLIGHT), T(r"depends on the data", 26, GREY_A)
                        ).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        with self.voiceover(
            "Now add the same noise to all three, and bring in new data. <bookmark mark='n0'/>Least squares: small "
            "gaps. <bookmark mark='n1'/>The shackled solution: big gaps, the spike. <bookmark mark='n2'/>And the "
            "minimum-norm solution barely moves: with many fits to choose from, it isn't forced to follow the noise. "
            "Small, steady gaps, so the error comes back down. <bookmark mark='tv'/>More parameters tamed the "
            "sampling variance. <bookmark mark='cv'/>Whether it also lands below the best small model depends on the "
            "data: that's the companion video."
        ) as tracker:
            rate = 12 / tracker.duration
            t.add_updater(lambda m, dt: m.increment_value(rate * dt))
            self.add(t)
            for i, (mark, col) in enumerate(zip(("n0", "n1", "n2"), (HIGHLIGHT, RED, HIGHLIGHT))):
                self.wait_until_bookmark(mark)
                self.play(flash(i, col))
            self.wait_until_bookmark("tv")
            self.play(FadeOut(self._title), FadeIn(payoff), run_time=0.6)
            self._title = payoff
            self.wait_until_bookmark("cv")
            caveat.arrange(RIGHT, buff=0.25)
            Group(caveat, companion).arrange(RIGHT, buff=0.5).move_to(DOWN * 2.25)
            self.play(FadeOut(VGroup(*captions)), FadeIn(caveat), FadeIn(companion, shift=UP * 0.1), run_time=0.8)
            self.wait(max(0.1, tracker.get_remaining_duration()))
        t.clear_updaters()
        self.wait(1.0)
        self.play(FadeOut(Group(static, captions[2][2], payoff, traces, circle, *lines, spring_group, *points, lock,
                                mini, *test_lines, *gaps, *markers, caveat, companion)), run_time=0.6)
        self.remove(*lines, spring_group, *points, lock, circle, *gaps, *markers)
        self._title = None

        # A note for statisticians: explain or predict? Everything about "who picks this point" on one screen.
        self.slide_title("Explain or predict?")
        def items(head, sub, names, color):
            h = VGroup(T(head, 32, color), T(sub, 24, GREY_A)).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
            rows = VGroup(*[T(r"$\bullet$ " + n, 26) for n in names]).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
            return VGroup(h, rows).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        pred = items(r"To \textbf{predict}: minimum norm", r"different routes, same point:",
                     [r"scikit-learn \texttt{LinearRegression}", r"numpy, scipy \texttt{lstsq}",
                      r"statsmodels \texttt{OLS}, R \texttt{MASS::ginv}", r"gradient descent from 0"], GREEN)
        expl = items(r"To \textbf{explain}: drop extra columns", r"coefficients not identifiable:",
                     [r"R \texttt{lm()} (coefficients \texttt{NA})", r"SAS \texttt{PROC REG}, Stata \texttt{regress}"],
                     TEST_COLOR)

        def mini(mode):
            """A small weight plane with one line (1 equation, 2 unknowns): the circle's point, or w2 dropped."""
            xr, yr = (-0.5, 5.5), (-0.5, 3.0)
            pl = NumberPlane(x_range=[*xr, 1], y_range=[*yr, 1], x_length=(xr[1] - xr[0]) * 0.42,
                             y_length=(yr[1] - yr[0]) * 0.42, background_line_style={"stroke_opacity": 0.2},
                             axis_config={"stroke_opacity": 0.6})
            ln = clipped_line(pl, 2.0, 4.0, 10.0, BLUE, xr, yr, stroke_width=3)
            labs = VGroup(MathTex("w_1", font_size=22).next_to(pl.c2p(xr[1], 0), DOWN, buff=0.05),
                          MathTex("w_2", font_size=22).next_to(pl.c2p(0, yr[1] - 0.3), LEFT, buff=0.05))
            if mode == "predict":
                r = np.sqrt(5)
                arc = Arc(radius=r * 0.42, start_angle=-np.arcsin(0.5 / r), angle=np.arccos(-0.5 / r) + np.arcsin(0.5 / r),
                          arc_center=pl.c2p(0, 0), color=HIGHLIGHT, stroke_width=2.5)
                pt = Dot(pl.c2p(1, 2), radius=0.08, color=HIGHLIGHT)
                path = Arrow(pl.c2p(0, 0), pl.c2p(1, 2), buff=0.05, color=GREEN, stroke_width=3,
                             max_tip_length_to_length_ratio=0.2)
                return VGroup(pl, labs, ln, arc, pt), path
            return VGroup(pl, labs, ln), None
        pviz, gd_path = mini("predict")
        eviz, _ = mini("explain")
        pred_col = VGroup(pred, pviz).arrange(DOWN, buff=0.3)
        expl_col = VGroup(expl, eviz).arrange(DOWN, buff=0.3)
        VGroup(pred_col, expl_col).arrange(RIGHT, aligned_edge=UP, buff=1.1).move_to(DOWN * 0.15 + LEFT * 0.6)
        pviz.align_to(pred, LEFT)
        eviz.align_to(expl, LEFT)
        gd_path.put_start_and_end_on(pviz[0].c2p(0, 0), pviz[0].c2p(1, 2))
        gd_box = SurroundingRectangle(pred[1][3], color=GREEN, buff=0.06)
        used = SurroundingRectangle(pred[1][0], color=HIGHLIGHT, buff=0.06)
        used_lab = T(r"used here", 22, HIGHLIGHT).next_to(used, UP, buff=0.04).align_to(used, RIGHT)
        no_dd = VGroup(T(r"parameters never", 24, HIGHLIGHT), T(r"outnumber rows:", 24, HIGHLIGHT),
                       T(r"no double descent", 24, HIGHLIGHT)).arrange(DOWN, aligned_edge=LEFT, buff=0.05)
        no_dd.next_to(eviz[0], RIGHT, buff=0.3).shift(UP * 0.2)
        no_arrow = Arrow(no_dd.get_top(), expl[1].get_bottom() + RIGHT * 0.8, buff=0.1, color=HIGHLIGHT,
                         stroke_width=4, max_tip_length_to_length_ratio=0.2)
        # Dropping w2 flattens the plane onto the w1 axis; the line becomes one point there (w1 = 5).
        e_pl, e_labs, e_ln = eviz
        flat = NumberLine(x_range=[-0.5, 5.5, 1], length=e_pl.x_axis.get_length(), include_tip=False,
                          stroke_width=3).move_to(e_pl.x_axis)
        flat_pt = Dot(flat.n2p(5), radius=0.09, color=TEST_COLOR)
        flat_note = T(r"$w_2$ dropped: 1 equation, 1 unknown", 20, TEST_COLOR).next_to(flat, DOWN, buff=0.35).align_to(flat, LEFT)
        with self.voiceover(
            "Who picks the circle's point? You don't have to add that rule yourself: <bookmark mark='pr'/>standard "
            "prediction libraries return exactly this point, <bookmark mark='gd'/>and so does gradient descent "
            "started from zero, with no regularization at all. <bookmark mark='ex'/>Statisticians might object. If "
            "your goal is to explain, to know what each coefficient is, more columns than rows is a dead end: the "
            "data can't pin them down. That's why statistical modeling tools tend to drop extra columns by default. "
            "<bookmark mark='tr'/>They truncate to N equations in N unknowns, which puts them right back at the "
            "threshold. <bookmark mark='nd'/>So these tools can't show double descent: they never let the parameters "
            "outnumber the rows. <bookmark mark='pr2'/>But if your goal is to predict, you won't interpret the coefficients, "
            "so take the fit with the smallest weights. That's what the library we use here returns: "
            "<bookmark mark='sk'/>scikit-learn's LinearRegression."
        ):
            self.wait_until_bookmark("pr")
            self.play(FadeIn(pred, lag_ratio=0.1), FadeIn(pviz), run_time=1.2)
            self.wait_until_bookmark("gd")
            self.play(Create(gd_box), GrowArrow(gd_path), run_time=0.8)
            self.wait_until_bookmark("ex")
            self.play(FadeOut(gd_box), FadeIn(expl, lag_ratio=0.1), FadeIn(eviz), run_time=1.2)
            self.wait_until_bookmark("tr")
            self.play(ReplacementTransform(e_pl, flat), FadeOut(e_labs[1]), ReplacementTransform(e_ln, flat_pt),
                      e_labs[0].animate.next_to(flat.n2p(5.5), DOWN, buff=0.08), run_time=1.4)
            self.play(FadeIn(flat_note))
            self.wait_until_bookmark("nd")
            self.play(FadeIn(no_dd, shift=UP * 0.1), GrowArrow(no_arrow))
            self.wait_until_bookmark("pr2")
            self.play(Indicate(pred[0][0], color=GREEN, scale_factor=1.05))
            self.wait_until_bookmark("sk")
            self.play(Create(used), FadeIn(used_lab))
        self.wait(1.2)
        self.play(FadeOut(VGroup(pred, expl, pviz, flat, flat_pt, flat_note, e_labs[0], gd_path, used, used_lab, no_dd,
                                 no_arrow)), run_time=0.6)

        # The point.
        self.slide_title("Escape 1: more parameters than rows")
        point = T(r"More parameters \emph{can} help,\\even for linear regression.", 46, HIGHLIGHT).move_to(UP * 1.95)
        nets = MobjectTable(
            [[T(m, 26), T(pp, 26), T(nn, 26), T(r, 26, HIGHLIGHT)] for m, pp, nn, r in (
                (r"AlexNet (2012)", r"60 million", r"1.2 million (ImageNet)", r"$\approx 50$"),
                (r"VGG-16 (2014)", r"138 million", r"1.3 million (ImageNet)", r"$\approx 106$"),
                (r"Wide ResNet 28-10 (2016)", r"36.5 million", r"50,000 (CIFAR-10)", r"$\approx 730$"))],
            col_labels=[T(c, 24, GREY_A) for c in (r"image model", r"parameters $p$", r"training images $N$", r"$p/N$")],
            include_outer_lines=False, h_buff=0.45, v_buff=0.18, line_config={"stroke_width": 1, "stroke_color": GREY_D})
        nets.scale_to_fit_width(11.0).next_to(point, DOWN, buff=0.4)
        punch = VGroup(padlock(open_=True, scale=0.8), T(r"\textbf{Double descent breaks the shackles.}", 38, HIGHLIGHT)
                       ).arrange(RIGHT, buff=0.3).next_to(nets, DOWN, buff=0.45)
        with self.voiceover(
            "<bookmark mark='p'/>So more parameters can help, even in plain linear regression. It's not a "
            "deep-learning mystery. <bookmark mark='nn'/>Deep learning takes it to the extreme: image models with "
            "dozens to hundreds of times more parameters than training images. Countless weight settings fit "
            "the data, and gradient descent chooses one. <bookmark mark='sh'/>That's how double descent breaks the "
            "shackles."
        ):
            self.wait_until_bookmark("p")
            self.play(FadeIn(point, shift=UP * 0.1))
            self.wait_until_bookmark("nn")
            self.play(FadeIn(nets))
            self.wait_until_bookmark("sh")
            self.play(FadeIn(punch[0], scale=1.3), Write(punch[1]), run_time=1.2)
        self.wait(1.0)


class EscapeMoreParams(ThreeCases):
    """Escape 1 (storyboard v2): case 3's open question answered; all three cases under noise."""
    ESCAPE = True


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
        header = T("Prediction 1, continued: the weights", TITLE_SIZE).to_edge(UP, buff=0.3)
        with self.voiceover(
            "And the weights do what the shackles predict. On the left, test error; on the right, the size of "
            "the fitted weights."
        ) as tracker:
            self.play(FadeIn(header), Create(left), FadeIn(test), FadeIn(arrow))
            self.play(Create(right))
            self.play(LaggedStart(*[GrowFromCenter(p) for p in norms], lag_ratio=0.1),
                      run_time=tracker.get_remaining_duration())

        peak = norms[5]
        with self.voiceover(
            "At <bookmark mark='peak'/>six columns, the one forced solution needs huge weights to thread "
            "through seven noisy points, and huge weights make wild predictions on new cars. "
            "<bookmark mark='past'/>Past the threshold, the minimum-norm choice, the circle from escape one, keeps "
            "them small, and smaller as columns are added."
        ):
            self.wait_until_bookmark("peak")
            self.play(Indicate(peak, color=RED, scale_factor=2.5), Indicate(test[5], color=RED, scale_factor=2.5))
            self.wait_until_bookmark("past")
            self.play(Indicate(norms[10:], color=WHITE, scale_factor=1.6),
                      Indicate(test[10:], color=WHITE, scale_factor=1.6), run_time=2)
        self._title = header
        self.confirm(r"Prediction 1 confirmed: spike at rows $=$ parameters; weights blow up",
                     "Prediction one, that the spike sits where parameters equal training rows, with the weights "
                     "blowing up there, is confirmed on our data.")
        self.wait(0.3)


# ---------------------------------------------------------------------------
# 6. Postlude: regularization
# ---------------------------------------------------------------------------
class EscapeMoreParamsV1(DDScene):
    """Escape 1: far past the threshold there are many perfect fits, so the model can ignore the noise."""
    X_RANGE = (-0.5, 4.5)
    Y_RANGE = (-0.5, 3.5)
    UNIT = 0.95
    A = (2.0, 4.0, 10.0)

    def build(self):
        self.show_roadmap(1, "Escape one: why can more parameters help?")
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


class PredictionEscape1(DDScene):
    """Draft (2026-11-25): the Escape 1 prediction. Far past the threshold, on the right data, plain
    minimum-norm least squares brings test error back below the best small model."""
    CAP = 14

    def panel(self, x_max, x_step, x_length, ys, xs, color, edge):
        plot = self.error_axes(x_max, self.CAP, x_step, 2, x_length=x_length, y_length=3.6)
        plot.to_edge(edge, buff=0.45).shift(DOWN * 0.15)   # position first: dots are placed from the axes
        ax = plot[0]
        dots = self.dots(ax, xs, ys, color, y_cap=self.CAP, radius=0.06)
        arrows = VGroup(*[self.off_chart(dots[i], color) for i, v in enumerate(ys) if v > self.CAP])
        return plot, ax, dots, arrows

    def build(self):
        self.slide_title("Prediction 3: far past the threshold")
        d = load("double_descent_7rows.csv")
        plain = load("plain_7rows.csv")
        lplot, lax, ldots, larrows = self.panel(31, 5, 6.2, d["test"], d["columns"], TEST_COLOR, LEFT)
        rplot, rax, rdots, rarrows = self.panel(11, 2, 3.2, plain["test"], plain["columns"], GREY_B, RIGHT)
        lname = T(r"cars $+$ 20 noise columns", 28, TEST_COLOR).next_to(lax, UP, buff=0.6)
        rname = T(r"plain mtcars (10 columns)", 28, GREY_B).next_to(rax, UP, buff=0.6)

        best_l = min(d["test"][:5])
        best_r = min(plain["test"][:5])
        def best_line(ax, x_max, y, color):
            return DashedLine(ax.c2p(0.3, y), ax.c2p(x_max - 0.5, y), color=color, stroke_width=2.5, dash_length=0.1)
        lbest = best_line(lax, 31, best_l, HIGHLIGHT)
        lbest_lab = T(rf"best small model: {best_l:.1f}", 24, HIGHLIGHT).next_to(lax.c2p(16, best_l), UP, buff=0.5)
        rbest = best_line(rax, 11, best_r, HIGHLIGHT)
        rbest_lab = T(rf"best small: {best_r:.1f}", 22, HIGHLIGHT).next_to(rax.c2p(6.5, best_r), DOWN, buff=0.12)
        end_l = d["test"][-1]
        far = VGroup(*ldots[20:])
        far_box = SurroundingRectangle(far, color=GREEN, buff=0.1)
        far_lab = T(rf"far past: {end_l:.1f}, below it", 24, GREEN).next_to(far_box, DOWN, buff=0.12)
        end_r = plain["test"][-1]
        r_lab = T(rf"out of columns: {end_r:.1f}", 22, RED).next_to(rdots[-2], LEFT, buff=0.2)

        with self.voiceover(
            "Prediction three tests escape one. Far past the threshold, plain least squares, picking the "
            "minimum-norm fit, should bring test error back down, below the best small model. But only on "
            "the right data."
        ):
            self.play(Create(lplot), FadeIn(lname), run_time=1.2)
            self.play(LaggedStart(*[GrowFromCenter(p) for p in ldots], lag_ratio=0.04), FadeIn(larrows), run_time=2)
        with self.voiceover(
            "On our cars-plus-noise data, <bookmark mark='best'/>the best small model has an error of about "
            f"{best_l:.1f} miles per gallon. <bookmark mark='far'/>Far past the threshold, plain least squares, "
            f"with no regularization, falls below it, to about {end_l:.1f}."
        ):
            self.wait_until_bookmark("best")
            self.play(Create(lbest), FadeIn(lbest_lab))
            self.wait_until_bookmark("far")
            self.play(Create(far_box), FadeIn(far_lab))
        with self.voiceover(
            "<bookmark mark='plain'/>Plain M T cars, without the noise columns, runs out of columns at ten, "
            "just past the threshold. <bookmark mark='stuck'/>There, error is still far above its best small "
            "model."
        ):
            self.wait_until_bookmark("plain")
            self.play(Create(rplot), FadeIn(rname), LaggedStart(*[GrowFromCenter(p) for p in rdots], lag_ratio=0.1),
                      FadeIn(rarrows), run_time=1.6)
            self.play(Create(rbest), FadeIn(rbest_lab))
            self.wait_until_bookmark("stuck")
            self.play(FadeIn(r_lab), Indicate(VGroup(*rdots[-3:]), color=RED, scale_factor=1.5))
        self.confirm(r"Prediction 3 confirmed: far past the threshold, error falls again",
                     "Prediction three, that far past the threshold error can fall again, on the right data, "
                     "is confirmed.")
        self.wait(0.5)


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
            "Prediction two: ridge should remove the spike. Here's the seven-row cars-plus-noise "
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

        self.confirm(r"Prediction 2 confirmed: ridge removes the spike",
                     "And prediction two, that ridge removes the spike, is confirmed. Both predictions, confirmed.")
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
            T(r"1. Linear regression shows double descent\\(fit with minimum norm), with the spike\\where rows = parameters", 28),
            T(r"2. One exact solution follows the noise.\\Many solutions: minimum norm tames it", 28),
            T(r"3. Ridge: the cheap, reliable escape.\\Double descent: needs the right data", 28),
        ]
        cells = VGroup(*[VGroup(p, c).arrange(DOWN, buff=0.25) for p, c in zip([p1, p3, p4], captions)])
        cells.arrange(RIGHT, buff=0.6, aligned_edge=UP).scale_to_fit_width(13.2).move_to(DOWN * 0.1)
        self.slide_title("What we learned")

        with self.voiceover(
            "So what did we learn? <bookmark mark='one'/>First, plain linear regression shows double descent too, at "
            "least when it's fit the way prediction libraries do, with the minimum-norm solution. And the spike sits "
            "exactly where the number of parameters equals the number of training rows."
        ):
            self.wait_until_bookmark("one")
            self.play(FadeIn(cells[0], shift=UP * 0.2))
        with self.voiceover(
            "Second, the reason: one exact solution must follow the noise. With many solutions, the minimum-norm "
            "choice tames it, and whether that beats the best small model depends on the data."
        ):
            self.play(FadeIn(cells[1], shift=UP * 0.2))
        with self.voiceover(
            "And third, regularization is the cheap, reliable escape: choose one number, alpha, and it tames the "
            "spike on any data set. Double descent needs the right data and much more computing, but when it "
            "works, as in today's giant neural nets, more parameters can keep helping."
        ):
            self.play(FadeIn(cells[2], shift=UP * 0.2))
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
    Title, ColdOpenIrony, Roadmap, ThreeCases, EscapeMoreParams, Ridge1D, RidgeShackles,
    Setup, DoubleDescent, MovingSpike, Weights, RidgeData, Conclusion,
]
