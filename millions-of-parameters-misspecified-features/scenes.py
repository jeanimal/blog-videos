"""Video: How millions of parameters can avoid overfitting.

Render one scene:   PYTHONPATH=.. ../.venv/bin/manim -ql scenes.py Results
Render everything:  ./render.sh [ql|qm|qh]
See STORYBOARD.md for the plan and blog-errata.md for issues found in the post and its code.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
from manim import *

from common.style import (BlogScene, BlogScene3D, end_card, HIGHLIGHT, TEST_COLOR, TITLE_SIZE, TRAIN_COLOR, T, load_csv,
                          pyramid)

DATA = Path(__file__).parent / "data"
BV_DATA = Path(__file__).parent.parent / "bias-variance-spotlight" / "data"
WELL_COLOR = BLUE
MIS_COLOR = RED
THRESHOLD = 10


def schematic_dd(ax, color=PURPLE_B):
    """Cartoon double-descent curve (after Dar et al. 2021, Fig. 1)."""
    def f(x):
        if x <= 3:
            return 2.0 + 1.2 * (x - 1.7) ** 2 + 2.6 * np.exp(-((x - 3) ** 2) / 0.12)
        return 1.2 + 5.43 * np.exp(-(x - 3) * 1.6)
    return ax.plot(f, x_range=[0.3, 8, 0.02], color=color, stroke_width=6)


# ---------------------------------------------------------------------------
# 1-7. Title, the problem (felt twice), the surprise, the twist
# ---------------------------------------------------------------------------
BV_INSETS = Path(__file__).parent.parent / "bias-variance-spotlight" / "insets"


class Title(BlogScene):
    def build(self):
        title = T(r"How millions of parameters\\can avoid overfitting", 64).shift(UP * 0.6)
        byline = T(r"From the blog post by Jean Czerlinski Whitmore Ortega", 32, GREY_B).next_to(title, DOWN, buff=0.8)
        with self.voiceover("How millions of parameters can avoid overfitting."):
            self.play(Write(title), run_time=2)
            self.play(FadeIn(byline))
        self.wait(1.5)


class Mystery(BlogScene):
    """Cold open from video 1's ending."""

    def build(self):
        self.slide_title("Last time: a mystery")
        img = ImageMobject(str(BV_INSETS / "InsetTooMany.png")).set_width(6.4).move_to(UP * 0.35)
        frame = SurroundingRectangle(img, buff=0, color=GREY_B, stroke_width=2)
        cap = MathTex(r"\text{bias} = 0", r"\qquad", r"\text{variance}\uparrow", font_size=44)
        cap[0].set_color(RED)
        cap[2].set_color(ORANGE)
        cap.next_to(img, DOWN, buff=0.2)
        with self.voiceover(
            "Last time, we ended on a mystery. Once a model has enough parameters to reach the "
            "truth, its bias is zero. <bookmark mark='v'/>Every parameter after that only adds "
            "sampling variance: more ways to chase the noise in its particular sample of data. "
            "So a model with millions of parameters should be hopeless. Let's feel that problem "
            "first."
        ):
            self.play(FadeIn(img), Create(frame))
            self.wait_until_bookmark("v")
            self.play(FadeIn(cap))
        self.wait(0.5)


class Overfit(BlogScene):
    """Overfitting as fitting noise: a curve threading every noisy point misses new ones."""

    def build(self):
        rng = np.random.default_rng(6)
        x = np.linspace(0.3, 9.7, 9)
        y = 2 + 0.35 * x + rng.normal(0, 0.9, 9)
        wiggly = np.polyfit(x, y, 8)
        line = np.polyfit(x, y, 1)
        x_new = np.linspace(0.8, 9.2, 6)
        y_new = 2 + 0.35 * x_new + rng.normal(0, 0.9, 6)

        self.slide_title("Overfitting means fitting the noise")
        ax = Axes(x_range=[0, 10, 1], y_range=[-1, 10, 1], x_length=10, y_length=4.4, tips=False,
                  axis_config={"include_ticks": False}).move_to(DOWN * 0.15)
        train = VGroup(*[Dot(ax.c2p(a, b), radius=0.09, color=TRAIN_COLOR) for a, b in zip(x, y)])
        train_lab = T("9 training points (true trend + noise)", 30, TRAIN_COLOR).next_to(ax, UP, buff=0.05).to_edge(LEFT, buff=0.8)
        curve = ax.plot(lambda t: np.clip(np.polyval(wiggly, t), -0.9, 9.9), x_range=[0.3, 9.7, 0.01],
                        color=PURPLE_B, stroke_width=5)
        straight = ax.plot(lambda t: np.polyval(line, t), x_range=[0.3, 9.7], color=TEST_COLOR, stroke_width=5)
        curve_lab = T(r"9 parameters: passes through every point", 30, PURPLE_B).next_to(train_lab, DOWN, aligned_edge=LEFT, buff=0.1)
        new = VGroup(*[Dot(ax.c2p(a, b), radius=0.09, color=WHITE) for a, b in zip(x_new, y_new)])
        misses = VGroup(*[DashedLine(ax.c2p(a, b), ax.c2p(a, np.clip(np.polyval(wiggly, a), -0.9, 9.9)),
                                     color=RED, stroke_width=3) for a, b in zip(x_new, y_new)])
        straight_lab = T(r"2 parameters: a straight line", 30, TEST_COLOR).next_to(curve_lab, DOWN, aligned_edge=LEFT, buff=0.1)
        with self.voiceover(
            "Here are <bookmark mark='pts'/>nine training points: a simple upward trend, plus "
            "noise. Give a model <bookmark mark='fit'/>nine parameters, and it can pass exactly "
            "through every one of them. Training error: zero. But to do that, it has to "
            "<bookmark mark='w'/>bend and twist to fit every bit of noise. Now bring in "
            "<bookmark mark='new'/>new data from the same source. <bookmark mark='miss'/>The "
            "wiggly model misses badly. <bookmark mark='line'/>A plain straight line, with just "
            "two parameters, does far better. That's overfitting: memorizing the noise instead "
            "of learning the trend."
        ):
            self.play(Create(ax))
            self.wait_until_bookmark("pts")
            self.play(LaggedStart(*[GrowFromCenter(d) for d in train], lag_ratio=0.15), FadeIn(train_lab))
            self.wait_until_bookmark("fit")
            self.play(Create(curve), FadeIn(curve_lab), run_time=2)
            self.wait_until_bookmark("w")
            self.play(Indicate(curve, color=WHITE, scale_factor=1.02), run_time=1.2)
            self.wait_until_bookmark("new")
            self.play(LaggedStart(*[GrowFromCenter(d) for d in new], lag_ratio=0.15))
            self.wait_until_bookmark("miss")
            self.play(LaggedStart(*[Create(m) for m in misses], lag_ratio=0.1))
            self.wait_until_bookmark("line")
            self.play(Create(straight), FadeIn(straight_lab), curve.animate.set_stroke(opacity=0.35))
        self.wait(1)


class VarianceBlowup(BlogScene3D):
    """The same problem in the spotlight picture: more dimensions, wider scatter."""

    def build(self):
        self.set_camera_orientation(phi=62 * DEGREES, theta=-55 * DEGREES, zoom=1.0, frame_center=[0.3, 0.3, 1.6])
        floor = NumberPlane(x_range=[-4, 4, 1], y_range=[-3, 3, 1], x_length=8, y_length=6,
                            background_line_style={"stroke_color": GREY_C, "stroke_opacity": 0.5},
                            axis_config={"stroke_opacity": 0})
        fill = Rectangle(width=8, height=6, stroke_width=0, fill_color=GREY_E, fill_opacity=0.6)
        center = np.array([0.4, 0.5, 2.2])
        ball = Sphere(center=center, radius=0.18, resolution=(18, 18)).set_color(BLUE)
        rng = np.random.default_rng(7)
        dirs = rng.normal(0, 1.0, (16, 3))
        title = self.slide_title("In the spotlight picture")

        def cloud(scale):
            pts = [center + scale * d for d in dirs]
            pts = [np.array([p[0], p[1], max(p[2], 0.15)]) for p in pts]
            return VGroup(*[Dot3D(p, radius=0.08, color=ORANGE) for p in pts])

        def shell(scale):
            r = scale * np.sqrt(np.mean(np.sum(dirs ** 2, axis=1)))
            return Sphere(center=center, radius=r, resolution=(18, 18)).set_color(ORANGE).set_opacity(0.07)

        dims = Integer(3, font_size=56, color=HIGHLIGHT)
        dims_lab = VGroup(T("dimensions:", 36), dims).arrange(RIGHT, buff=0.2).to_corner(UL, buff=0.45).shift(DOWN * 0.8)
        self.fix_in_frame(dims_lab)
        many = T(r"$\dots$ a million", 40, HIGHLIGHT).next_to(dims_lab, DOWN, aligned_edge=LEFT)
        self.fix_in_frame(many)
        self.add(fill, floor, ball)
        current, current_shell = cloud(0.7), shell(0.7)
        self.begin_ambient_camera_rotation(rate=0.04)
        with self.voiceover(
            "Here's the same problem in the spotlight picture. The truth is the blue ball, and each "
            "orange dot is a model fit to one sample of data. With <bookmark mark='d3'/>three "
            "dimensions, the estimates already scatter. <bookmark mark='d10'/>Give the model more "
            "dimensions to estimate, and each one adds its own noise, <bookmark mark='d100'/>so "
            "the cloud of estimates spreads wider and wider. <bookmark mark='dm'/>With a million "
            "dimensions, the estimates should be all over the place."
        ):
            self.wait_until_bookmark("d3")
            self.play(FadeIn(dims_lab), LaggedStart(*[FadeIn(c) for c in current], lag_ratio=0.05), FadeIn(current_shell))
            for mark, n, scale in (("d10", 10, 1.15), ("d100", 100, 1.7)):
                self.wait_until_bookmark(mark)
                self.play(Transform(current, cloud(scale)), Transform(current_shell, shell(scale)),
                          dims.animate.set_value(n), run_time=1.5)
            self.wait_until_bookmark("dm")
            self.play(Transform(current, cloud(2.6)), Transform(current_shell, shell(2.6)), FadeIn(many), run_time=2)
        self.wait(1)
        self.stop_ambient_camera_rotation()


def headline(title, who, year, venue=""):
    """A paper title as a 'clipping': title in quotes, authors and year below."""
    t = T(r"``" + title + r"''", 32)
    meta = T(who + f" ({year})" + (f", \\emph{{{venue}}}" if venue else ""), 24, GREY_B)
    group = VGroup(t, meta).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
    box = SurroundingRectangle(group, buff=0.2, color=GREY_B, stroke_width=2, fill_color=GREY_E, fill_opacity=0.6)
    return VGroup(box, group)


class Surprise(BlogScene):
    def build(self):
        self.slide_title("Then deep learning happened")
        bars_ax = Axes(x_range=[0, 2, 1], y_range=[0, 10, 10], x_length=3.0, y_length=3.4, tips=False,
                       axis_config={"include_ticks": False}).to_edge(LEFT, buff=1.0).shift(DOWN * 0.1)
        examples = Rectangle(width=0.8, height=bars_ax.y_length * 0.22, stroke_width=0, fill_color=GREEN,
                             fill_opacity=0.85).move_to(bars_ax.c2p(0.55, 0), aligned_edge=DOWN)
        params = Rectangle(width=0.8, height=bars_ax.y_length, stroke_width=0, fill_color=HIGHLIGHT,
                           fill_opacity=0.85).move_to(bars_ax.c2p(1.45, 0), aligned_edge=DOWN)
        ex_lab = T(r"training\\examples", 28, GREEN).next_to(examples, DOWN)
        par_lab = T(r"parameters", 28, HIGHLIGHT).next_to(params, DOWN).align_to(ex_lab, UP)
        stats = VGroup(
            T(r"training error: $\approx 0$ (noise included)", 32, TRAIN_COLOR),
            T(r"test error: \textbf{low}", 32, TEST_COLOR),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).next_to(bars_ax, RIGHT, buff=1.0).shift(UP * 0.6)
        with self.voiceover(
            "Then deep learning happened. Neural networks with <bookmark mark='p'/>far more "
            "parameters than training examples. They <bookmark mark='tr'/>fit their training data "
            "perfectly, noise and all. By everything we just saw, they should be the wiggly "
            "curve. <bookmark mark='te'/>Instead, they predicted new data remarkably well."
        ):
            self.play(Create(bars_ax.x_axis), GrowFromEdge(examples, DOWN), FadeIn(ex_lab))
            self.wait_until_bookmark("p")
            self.play(GrowFromEdge(params, DOWN), FadeIn(par_lab), run_time=1.5)
            self.wait_until_bookmark("tr")
            self.play(FadeIn(stats[0], shift=RIGHT * 0.2))
            self.wait_until_bookmark("te")
            self.play(FadeIn(stats[1], shift=RIGHT * 0.2))
        self.play(FadeOut(bars_ax.x_axis, examples, params, ex_lab, par_lab, stats))

        self.slide_title("Researchers were surprised")
        clips = VGroup(
            headline(r"Understanding deep learning requires\\rethinking generalization",
                     "Zhang, Bengio, Hardt, Recht \\& Vinyals", 2017, "ICLR"),
            headline(r"The unreasonable effectiveness of deep learning\\in artificial intelligence",
                     "Sejnowski", 2020, "PNAS"),
            headline(r"Reconciling modern machine learning practice\\and the bias-variance trade-off",
                     "Belkin, Hsu, Ma \\& Mandal", 2019, "PNAS"),
        )
        clips[0].move_to(UP * 1.2 + LEFT * 2.2)
        clips[1].move_to(DOWN * 0.15 + RIGHT * 2.0)
        clips[2].move_to(DOWN * 1.5 + LEFT * 1.6)
        with self.voiceover(
            "Researchers were surprised. One famous study showed that these networks can "
            "<bookmark mark='z'/>memorize even randomly scrambled labels, so their capacity alone "
            "can't explain why they work. <bookmark mark='s'/>Others called the results "
            "unreasonably effective. <bookmark mark='b'/>And the bias-variance trade-off itself "
            "needed reconciling with practice."
        ):
            for mark, c in zip("zsb", clips):
                self.wait_until_bookmark(mark)
                self.play(FadeIn(c, shift=UP * 0.2, scale=0.95), run_time=0.8)
        self.wait(1)


class SpecialNets(BlogScene):
    def build(self):
        self.slide_title("Something special about neural nets?")
        # A small neural-net diagram: layers of nodes, fully connected.
        layers = [3, 5, 5, 2]
        cols = VGroup()
        for i, n in enumerate(layers):
            col = VGroup(*[Circle(radius=0.16, color=TEST_COLOR, fill_opacity=0.3) for _ in range(n)]).arrange(DOWN, buff=0.25)
            cols.add(col)
        cols.arrange(RIGHT, buff=1.1).move_to(LEFT * 3.2 + DOWN * 0.1)
        edges = VGroup(*[Line(a.get_center(), b.get_center(), stroke_width=1.2, color=GREY_B, stroke_opacity=0.6)
                         for c1, c2 in zip(cols[:-1], cols[1:]) for a in c1 for b in c2])
        guesses = VGroup(
            T(r"their layered architecture?", 34),
            T(r"the way they're trained?", 34),
            T(r"regularization? \emph{no:} it worked without it", 34, GREY_A),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.35).next_to(cols, RIGHT, buff=1.0)
        with self.voiceover(
            "So was it something special about neural networks? Many people thought so: "
            "<bookmark mark='a'/>something about their layered architecture, <bookmark mark='t'/>or "
            "about the way they're trained. <bookmark mark='r'/>And it wasn't the classic fix for "
            "overfitting, regularization: these models did well even without it."
        ):
            self.play(Create(edges), LaggedStart(*[FadeIn(c) for c in cols], lag_ratio=0.2), run_time=1.5)
            for mark, g in zip("atr", guesses):
                self.wait_until_bookmark(mark)
                self.play(FadeIn(g, shift=RIGHT * 0.2))
        self.wait(0.5)


class Twist(BlogScene):
    def build(self):
        self.slide_title("The twist: even linear regression")
        clip = headline(r"Surprises in high-dimensional\\ridgeless least squares interpolation",
                        "Hastie, Montanari, Rosset \\& Tibshirani", 2019).move_to(UP * 0.9)
        note = T(r"``ridgeless'' $=$ no regularization", 32, GREY_A).next_to(clip, DOWN, buff=0.35)
        punch = T(r"Simple enough to see \emph{how}.", 44, HIGHLIGHT).next_to(note, DOWN, buff=0.6)
        with self.voiceover(
            "Then came an even bigger surprise. <bookmark mark='c'/>The same thing happens in plain "
            "linear regression, with no regularization at all. <bookmark mark='r'/>Ridgeless, as "
            "the statisticians put it. So it isn't magic in neural networks. <bookmark mark='p'/>And "
            "linear regression is simple enough that we can see exactly how it works. Let's find out."
        ):
            self.wait_until_bookmark("c")
            self.play(FadeIn(clip, shift=UP * 0.2))
            self.wait_until_bookmark("r")
            self.play(FadeIn(note))
            self.wait_until_bookmark("p")
            self.play(Write(punch))
        self.wait(1)


class Roadmap(BlogScene):
    def build(self):
        self.slide_title("The plan")
        top, boxes, links = pyramid(
            r"More parameters can help when the features are \emph{mis-specified}:\\"
            r"many weak, partial signals. But well-specified data still wins.",
            [("Double descent", r"error can fall\\a second time"),
             ("Two kinds of data", r"curated vs.\\grab bag"),
             ("The experiment", r"well- vs.\\mis-specified"),
             ("Why, and what to do", r"misspecification\\shrinks")])
        with self.voiceover(
            "Here's the punchline first. <bookmark mark='top'/>Piling on parameters can beat a "
            "small model when the features are mis-specified: lots of weak, partial signals. But "
            "a small model on well-specified data still wins."
        ):
            self.wait_until_bookmark("top")
            self.play(Create(top[0]), Write(top[1]), run_time=2)
        with self.voiceover(
            "We'll build up to it in four steps: <bookmark mark='b0'/>double descent, "
            "<bookmark mark='b1'/>two kinds of data, <bookmark mark='b2'/>an experiment with real "
            "data, and <bookmark mark='b3'/>why it works, and what to do about it."
        ):
            for i in range(4):
                self.wait_until_bookmark(f"b{i}")
                self.play(Create(links[i]), FadeIn(boxes[i], shift=DOWN * 0.2), run_time=0.7)
        self.wait(1)


# ---------------------------------------------------------------------------
# 4. Regularization, then double descent
# ---------------------------------------------------------------------------
class DoubleDescent(BlogScene):
    def build(self):
        self.slide_title("Double descent")
        ax = Axes(x_range=[0, 8.5, 1], y_range=[0, 7, 1], x_length=10, y_length=4.6, tips=True,
                  axis_config={"include_ticks": False}).shift(DOWN * 0.5)
        x_lab = T("number of parameters", 32).next_to(ax.x_axis, DOWN, buff=0.3)
        y_lab = T("test error", 32).rotate(PI / 2).next_to(ax.y_axis, LEFT, buff=0.3)
        curve = schematic_dd(ax)
        threshold = DashedLine(ax.c2p(3, 0), ax.c2p(3, 6.6), color=WHITE)
        th_lab = T("interpolation threshold", 30).next_to(threshold, UP, buff=0.1)
        under = T("underparameterized", 32, GREY_A).move_to(ax.c2p(1.4, 4.9))
        over = T("overparameterized", 32, RED_B).move_to(ax.c2p(5.8, 4.9))
        source = T(r"schematic after Dar, Muthukumar \& Baraniuk (2021), Fig.~1", 26, GREY_B).to_corner(UR, buff=0.3).shift(DOWN * 0.75)
        with self.voiceover(
            "In 2018, Belkin and colleagues proposed a curve that reconciles theory and practice. "
            "<bookmark mark='u'/>To the left of the interpolation threshold, the familiar "
            "bias-variance U: the first descent. Then a spike. And then, "
            "<bookmark mark='over'/>in the overparameterized regime, test error can fall again: "
            "a second descent. They called it double descent."
        ) as tracker:
            self.play(Create(ax), FadeIn(x_lab, y_lab, source))
            self.wait_until_bookmark("u")
            self.play(Create(curve), run_time=tracker.get_remaining_duration() * 0.5)
            self.play(Create(threshold), FadeIn(th_lab), FadeIn(under))
            self.wait_until_bookmark("over")
            self.play(FadeIn(over))
            self.play(Indicate(over, color=RED_B))
        with self.voiceover(
            "Note the word can. Sometimes the second descent never beats the first. "
            "So the real question is: when does it?"
        ):
            self.play(Circumscribe(curve, color=HIGHLIGHT, time_width=0.5), run_time=2)
        self.wait(0.5)


# ---------------------------------------------------------------------------
# 5-7. Two kinds of data, many weak signals, misspecification
# ---------------------------------------------------------------------------
def signal_bars(values, width, height, color, gap=0.02):
    bar_w = width / len(values) - gap
    bars = VGroup(*[
        Rectangle(width=bar_w, height=max(0.02, v * height), stroke_width=0, fill_color=color, fill_opacity=0.9)
        for v in values
    ]).arrange(RIGHT, buff=gap, aligned_edge=DOWN)
    return bars


class TwoDatasets(BlogScene):
    def build(self):
        title = self.slide_title("Two kinds of data")
        question = T(r"Goal: predict a student's university entrance exam score", 34, GREY_A).next_to(
            title, DOWN, buff=0.35)
        exam_vals = np.array([0.4, 0.3, 0.2, 0.1])
        rng = np.random.default_rng(5)
        social_vals = rng.exponential(1.0, 120)
        social_vals = social_vals / social_vals.sum()
        exam = signal_bars(exam_vals / exam_vals.max(), 3.0, 2.4, GREEN, gap=0.25)
        social = signal_bars(0.22 * social_vals / social_vals.max(), 5.2, 2.4, MIS_COLOR, gap=0.008)
        exam_box = VGroup(T(r"``Exam scores''", 36, GREEN),
                          T(r"math, science, reasoning, language", 30, GREY_A), exam).arrange(DOWN, buff=0.25)
        social_box = VGroup(T(r"``Social media logs''", 36, MIS_COLOR),
                            T(r"posts, likes, follows, chat rooms\dots", 30, GREY_A), social).arrange(DOWN, buff=0.25)
        panels = VGroup(exam_box, social_box).arrange(RIGHT, buff=1.4, aligned_edge=DOWN).shift(DOWN * 0.6)
        axis_note = T(r"bar height $=$ how much each feature tells us (illustration)", 28, GREY_B).move_to(DOWN * 2.45)
        with self.voiceover(
            "Here's an example from the post. Suppose we want to predict a student's university "
            "entrance exam score, and we have one of two data sets. <bookmark mark='exam'/>The "
            "exam-scores data set has scores from earlier tests in math, science, reasoning and "
            "language: a few features, each carrying a lot of signal. <bookmark mark='social'/>The "
            "social-media data set has each student's activity logs: hundreds of features, each "
            "carrying just a little signal."
        ):
            self.play(FadeIn(question))
            self.wait_until_bookmark("exam")
            self.play(FadeIn(exam_box[:2]), LaggedStart(*[GrowFromEdge(b, DOWN) for b in exam], lag_ratio=0.2),
                      FadeIn(axis_note))
            self.wait_until_bookmark("social")
            self.play(FadeIn(social_box[:2]), LaggedStart(*[GrowFromEdge(b, DOWN) for b in social], lag_ratio=0.01),
                      run_time=2.5)

        self.play(FadeOut(panels, axis_note, question))
        ax = Axes(x_range=[0, 121, 20], y_range=[0, 1.05, 0.25], x_length=10, y_length=4.3, tips=False,
                  axis_config={"include_numbers": True, "font_size": 28}).shift(DOWN * 0.45)
        x_lab = T("number of features used", 32).next_to(ax.x_axis, DOWN, buff=0.45)
        y_lab = T("signal captured", 32).rotate(PI / 2).next_to(ax.y_axis, LEFT, buff=0.55)
        exam_cum = np.cumsum(exam_vals)
        exam_curve = ax.plot_line_graph([0, 1, 2, 3, 4, 120], [0, *exam_cum, 1.0], line_color=GREEN,
                                        add_vertex_dots=False, stroke_width=6)
        social_cum = np.concatenate([[0], np.cumsum(rng.permutation(social_vals))])
        social_curve = ax.plot_line_graph(list(range(121)), list(social_cum), line_color=MIS_COLOR,
                                          add_vertex_dots=False, stroke_width=6)
        legend = self.legend(("exam scores", GREEN), ("social media", MIS_COLOR)).move_to(ax.c2p(95, 0.35))
        self.slide_title("Few strong features vs. many weak ones")
        with self.voiceover(
            "Now add features one at a time. With exam scores, <bookmark mark='exam'/>four "
            "features capture everything there is to get; more parameters can only add variance. "
            "With social media, <bookmark mark='social'/>each feature adds a little, so a few "
            "parameters can't do well, and the model keeps improving as it gets more. Maybe one "
            "of them is a homework-help chat room."
        ):
            self.play(Create(ax), FadeIn(x_lab, y_lab, legend))
            self.wait_until_bookmark("exam")
            self.play(Create(exam_curve), run_time=1.2)
            self.wait_until_bookmark("social")
            self.play(Create(social_curve), run_time=3)
        self.wait(0.5)


class PhoneLocation(BlogScene):
    def build(self):
        self.slide_title("Many weak signals")
        rng = np.random.default_rng(11)
        truth = np.array([0.6, -0.4, 0])
        phone = VGroup(RoundedRectangle(width=0.28, height=0.48, corner_radius=0.06, color=WHITE,
                                        fill_color=GREY_D, fill_opacity=1, stroke_width=3),
                       Dot(radius=0.03, color=WHITE).shift(DOWN * 0.17)).move_to(truth)
        grid = NumberPlane(x_range=[-6, 6, 1], y_range=[-3.2, 2.6, 1],
                           background_line_style={"stroke_opacity": 0.18}, axis_config={"stroke_opacity": 0})
        caveat = T(r"In theory, if authorization were granted:\\cell towers, wifi, bluetooth, check-ins, cameras\dots",
                   30, GREY_A).to_corner(UL, buff=0.35).shift(DOWN * 0.8)
        names = ["tower", "wifi", "bluetooth"]
        guesses = [truth + np.append(rng.normal(0, 0.9, 2), 0) for _ in range(100)]

        def source_mark(g, label=None, opacity=1.0):
            ring = DashedVMobject(Circle(radius=1.1, color=TEST_COLOR, stroke_width=2), num_dashes=24)
            mark = VGroup(ring.move_to(g), Dot(g, radius=0.05, color=TEST_COLOR))
            if label:
                mark.add(T(label, 28, TEST_COLOR).next_to(ring, UP, buff=0.05))
            return mark.set_opacity(opacity)

        def estimate(n):
            center = np.mean(guesses[:n], axis=0)
            radius = 0.9 * 1.6 / np.sqrt(n)
            return VGroup(Circle(radius=radius, color=HIGHLIGHT, stroke_width=5).move_to(center),
                          Dot(center, radius=0.07, color=HIGHLIGHT))

        counter = VGroup(T("sources:", 34), Integer(3, font_size=40)).arrange(RIGHT, buff=0.15).to_corner(UR, buff=0.4).shift(DOWN * 0.8)
        with self.voiceover(
            "The post has another example. Suppose we're trying to locate a cell phone. In "
            "theory, if authorization were granted, we could use logs from cell towers, nearby wifi "
            "hotspots, bluetooth, social media check-ins, even security cameras. "
            "<bookmark mark='three'/>None of these is the phone's position directly. Each is a weak, "
            "fuzzy hint."
        ):
            self.play(FadeIn(grid), FadeIn(phone), FadeIn(caveat))
            self.wait_until_bookmark("three")
            marks = VGroup(*[source_mark(g, n) for g, n in zip(guesses[:3], names)])
            self.play(LaggedStart(*[FadeIn(m) for m in marks], lag_ratio=0.4))

        est = estimate(3)
        with self.voiceover(
            "Combine three, and <bookmark mark='est'/>the estimate is still rough. But add more "
            "and more weak sources, <bookmark mark='more'/>a hundred instead of three, and the "
            "estimate tightens around the phone. Each feature is weak and none is the phone's "
            "x, y, and z directly. In the language of the paper, they're mis-specified. But "
            "together, they work."
        ):
            self.wait_until_bookmark("est")
            self.play(FadeIn(est), FadeIn(counter))
            self.wait_until_bookmark("more")
            faint = VGroup(*[source_mark(g, opacity=0.18) for g in guesses[3:]])
            self.play(marks.animate.set_opacity(0.18),
                      LaggedStart(*[FadeIn(m) for m in faint], lag_ratio=0.03),
                      Transform(est, estimate(100)), counter[1].animate.set_value(100), run_time=4)
        self.wait(0.5)


class Misspecified(BlogScene):
    def build(self):
        title = self.slide_title("What ``mis-specified'' means")
        truth_lab = T("what actually drives the outcome", 34, GREEN)
        truth = VGroup(*[Circle(radius=0.35, color=GREEN, fill_opacity=0.3) for _ in range(3)]).arrange(RIGHT, buff=0.5)
        model_lab = T("the features the model gets to use", 34, MIS_COLOR)
        rng = np.random.default_rng(3)
        model = VGroup(*[Square(0.32, color=MIS_COLOR, fill_opacity=0.25) for _ in range(14)]).arrange(RIGHT, buff=0.18)
        top = VGroup(truth_lab, truth).arrange(DOWN, buff=0.3)
        bottom = VGroup(model, model_lab).arrange(DOWN, buff=0.3)
        VGroup(top, bottom).arrange(DOWN, buff=1.2).next_to(title, DOWN, buff=0.6)
        links = VGroup(*[
            Line(truth[i].get_bottom(), model[j].get_top(), stroke_width=1.5, color=GREY_B, stroke_opacity=0.6)
            for j in range(14) for i in rng.choice(3, 1)
        ])
        with self.voiceover(
            "That's what mis-specified means. The <bookmark mark='t'/>things that really drive the "
            "outcome aren't among the model's features. <bookmark mark='m'/>Instead, each feature "
            "carries a partial, indirect slice of the signal. A small model built from such "
            "features is badly mis-specified, so adding more of them keeps helping."
        ):
            self.wait_until_bookmark("t")
            self.play(FadeIn(top))
            self.wait_until_bookmark("m")
            self.play(FadeIn(bottom), LaggedStart(*[Create(l) for l in links], lag_ratio=0.05), run_time=2)

        takeaway = T(r"When the features are poorly chosen,\\overparameterization helps \\emph{even more},\\"
                     r"because the small models are so badly mis-specified.", 40, HIGHLIGHT)
        cite = T(r"after Dar, Muthukumar \& Baraniuk (2021)", 26, GREY_B)
        card = VGroup(takeaway, cite).arrange(DOWN, buff=0.2)
        card.add_to_back(SurroundingRectangle(card, buff=0.3, color=HIGHLIGHT, stroke_width=3,
                                              fill_color=BLACK, fill_opacity=0.9))
        card.move_to(DOWN * 0.3)
        with self.voiceover(
            "As Dar and colleagues put it: <bookmark mark='k'/>when the features are poorly chosen, "
            "overparameterization helps even more, because the small models are so badly "
            "mis-specified."
        ):
            self.play(top.animate.set_opacity(0.25), bottom.animate.set_opacity(0.25), links.animate.set_opacity(0.15))
            self.wait_until_bookmark("k")
            self.play(FadeIn(card, scale=0.95))
        self.wait(2)



# ---------------------------------------------------------------------------
# 8-9. The experiment on real data
# ---------------------------------------------------------------------------
class GrabBag(BlogScene):
    def build(self):
        self.slide_title("The experiment: a grab bag of columns")
        real = VGroup(*[Rectangle(width=0.26, height=3.2, stroke_width=0, fill_color=WELL_COLOR, fill_opacity=0.85)
                        for _ in range(10)])
        noise = VGroup(*[Rectangle(width=0.26, height=3.2, stroke_width=0, fill_color=GREY_D, fill_opacity=0.95)
                         for _ in range(20)])
        cols = VGroup(*real, *noise).arrange(RIGHT, buff=0.07).shift(DOWN * 0.2)
        real_lab = T("10 mtcars columns", 32, WELL_COLOR).next_to(real, UP)
        noise_lab = T("+ 20 columns of pure noise", 32, GREY_B).next_to(noise, UP).align_to(real_lab, DOWN)
        well = T(r"well-specified: just the mtcars columns", 32, WELL_COLOR)
        mis = T(r"mis-specified: draw columns at random from all 30", 32, MIS_COLOR)
        VGroup(well, mis).arrange(DOWN, aligned_edge=LEFT, buff=0.2).next_to(cols, DOWN, buff=0.4)
        with self.voiceover(
            "To test this, the post builds two data sets from the classic mtcars data, predicting "
            "cars' fuel efficiency. <bookmark mark='well'/>The well-specified one is just the ten "
            "mtcars columns, like the exam scores. For the <bookmark mark='mis'/>mis-specified one, "
            "add twenty columns of pure random noise, and have each model draw its columns at "
            "random from all thirty. It's a grab bag, like the social media logs. Belkin and "
            "colleagues studied exactly this kind of weak-features model."
        ):
            self.play(FadeIn(real, lag_ratio=0.1), FadeIn(real_lab))
            self.wait_until_bookmark("well")
            self.play(FadeIn(well))
            self.wait_until_bookmark("mis")
            self.play(FadeIn(noise, lag_ratio=0.05), FadeIn(noise_lab), FadeIn(mis))

        rng = np.random.default_rng(11)  # draws give 1, 3, 7, 10 real columns, as narrated
        counter = VGroup(T("columns drawn:", 34), Integer(3, font_size=40),
                         T("real ones:", 34, WELL_COLOR), Integer(0, font_size=40, color=WELL_COLOR)
                         )
        VGroup(counter[0], counter[1]).arrange(RIGHT, buff=0.18)
        VGroup(counter[2], counter[3]).arrange(RIGHT, buff=0.18)
        VGroup(VGroup(counter[0], counter[1]), VGroup(counter[2], counter[3])).arrange(RIGHT, buff=1.2).move_to(DOWN * 2.45)

        def draw(k):
            chosen = set(rng.choice(30, k, replace=False))
            anims = [c.animate.set_fill(opacity=0.95 if i in chosen else 0.12) for i, c in enumerate(cols)]
            return anims, sum(1 for i in chosen if i < 10)

        with self.voiceover(
            "A model with only <bookmark mark='k3'/>three columns usually misses most of the real "
            "ones. With <bookmark mark='k10'/>ten, it gets about three. With "
            "<bookmark mark='k20'/>twenty, about seven. With <bookmark mark='k30'/>all thirty, all "
            "ten. More parameters means more chances to hit the real signal."
        ):
            self.play(FadeOut(well, mis), FadeIn(counter))
            for k in (3, 10, 20, 30):
                self.wait_until_bookmark(f"k{k}")
                anims, hits = draw(k)
                self.play(*anims, counter[1].animate.set_value(k), counter[3].animate.set_value(hits), run_time=0.7)
        self.wait(0.5)


class Results(BlogScene):
    Y_CAP = 14

    def build(self):
        d = load_csv(DATA / "well_vs_mis.csv")
        self.slide_title("Well-specified vs. mis-specified")
        plot = self.error_axes(32, self.Y_CAP, 5, 2, y_title="Test error (RMSE, mpg)")
        ax = plot[0]
        setup = T(r"10 training cars, test on the other 22, 1000 resamples", 30, GREY_A).to_corner(UR, buff=0.35).shift(DOWN * 0.75)
        well = self.dots(ax, d["params"], d["test_well"], WELL_COLOR, y_cap=self.Y_CAP)
        mis = self.dots(ax, d["params"], d["test_mis"], MIS_COLOR, y_cap=self.Y_CAP)
        line = DashedLine(ax.c2p(THRESHOLD, 0), ax.c2p(THRESHOLD, self.Y_CAP), color=WHITE, stroke_opacity=0.7)
        th_lab = T(r"threshold:\\10 parameters", 28).next_to(ax.c2p(THRESHOLD, 1.6), RIGHT, buff=0.15)
        legend = self.legend(("well-specified", WELL_COLOR), ("mis-specified", MIS_COLOR)).move_to(ax.c2p(24, 11.5))
        well_peaks = VGroup(*[self.off_chart(well[i], WELL_COLOR) for i, v in enumerate(
            [v for v in d["test_well"] if v is not None]) if v > self.Y_CAP])
        mis_peaks = VGroup(*[self.off_chart(mis[i], MIS_COLOR) for i, v in enumerate(d["test_mis"]) if v > self.Y_CAP])
        with self.voiceover(
            "Here are the results. Train on ten cars, test on the other twenty-two, and average "
            "over a thousand random samples. <bookmark mark='well'/>The well-specified data gives "
            "the classic U, best at four parameters, and blows up at the interpolation threshold, "
            "ten parameters for ten training cars."
        ) as tracker:
            self.play(Create(plot), FadeIn(setup), Create(line), FadeIn(th_lab))
            self.wait_until_bookmark("well")
            self.play(FadeIn(legend[0]), LaggedStart(*[GrowFromCenter(p) for p in well], lag_ratio=0.3),
                      FadeIn(well_peaks), run_time=max(1, tracker.get_remaining_duration()))
        with self.voiceover(
            "The <bookmark mark='mis'/>mis-specified data starts worse, also blows up at the "
            "threshold, and then keeps going. Its error falls, and falls, all the way out to "
            "thirty-one parameters. That's a second descent."
        ) as tracker:
            self.wait_until_bookmark("mis")
            self.play(FadeIn(legend[1]), LaggedStart(*[GrowFromCenter(p) for p in mis], lag_ratio=0.12),
                      FadeIn(mis_peaks), run_time=max(1, tracker.get_remaining_duration()))

        def tag(dot, text, color, direction):
            return VGroup(T(text, 32, color).next_to(dot, direction, buff=0.35))

        best_well = tag(well[2], "4.06", WELL_COLOR, DOWN)
        best_mis_small = tag(mis[2], "5.96", MIS_COLOR, UP)
        best_mis_big = tag(mis[-1], "4.97", MIS_COLOR, UP)
        with self.voiceover(
            "Compare the bests. The mis-specified data's biggest model, at "
            "<bookmark mark='big'/>4.97, beats its own best small model, at "
            "<bookmark mark='small'/>5.96. More parameters really did help. But it still loses to "
            "the <bookmark mark='well'/>well-specified sweet spot, at 4.06."
        ):
            self.play(FadeOut(setup))
            self.wait_until_bookmark("big")
            self.play(FadeIn(best_mis_big), Indicate(mis[-1], color=HIGHLIGHT, scale_factor=2))
            self.wait_until_bookmark("small")
            self.play(FadeIn(best_mis_small), Indicate(mis[2], color=HIGHLIGHT, scale_factor=2))
            self.wait_until_bookmark("well")
            self.play(FadeIn(best_well), Indicate(well[2], color=HIGHLIGHT, scale_factor=2))
        self.wait(0.5)


# ---------------------------------------------------------------------------
# 10-12. Why, what to do, credits
# ---------------------------------------------------------------------------
class Why(BlogScene):
    def build(self):
        self.slide_title("Why it works")
        ax = Axes(x_range=[0, 31, 5], y_range=[0, 6, 1], x_length=10, y_length=4.2, tips=False,
                  axis_config={"include_ticks": False}).shift(DOWN * 0.6)
        x_lab = T("number of parameters", 32).next_to(ax.x_axis, DOWN, buff=0.25)
        y_lab = T("error", 32).rotate(PI / 2).next_to(ax.y_axis, LEFT, buff=0.3)

        def missp(x):
            return 0.5 + 3.5 * np.exp(-x / 7)

        def variance(x):
            return min(5.5, 0.35 + 1.2 / (abs(x - THRESHOLD) + 0.25) * (1 if x < THRESHOLD else 0.8))

        miss_c = ax.plot(missp, x_range=[1, 31], color=GREEN, stroke_width=5)
        var_c = ax.plot(variance, x_range=[1, 31, 0.05], color=PURPLE_B, stroke_width=5)
        total_c = ax.plot(lambda x: min(5.9, missp(x) + variance(x)), x_range=[1, 31, 0.05], color=WHITE, stroke_width=7)
        legend = VGroup(
            T("misspecification error: falls as more real signal gets in", 30, GREEN),
            T("variance: peaks at the threshold (poor conditioning)", 30, PURPLE_B),
            T("total test error: double descent", 30),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to(ax.c2p(21, 3.7))
        source = T(r"schematic, after Dar et al.\ (2021), Fig.~4", 26, GREY_B).to_corner(DR, buff=0.3)
        with self.voiceover(
            "Dar and colleagues explain it by splitting the error further. A "
            "<bookmark mark='m'/>misspecification error falls as the model gets more parameters, "
            "because more of the real signal gets in. A <bookmark mark='v'/>variance term peaks at "
            "the interpolation threshold, where the fit is poorly conditioned. "
            "<bookmark mark='t'/>Add them up, and you get double descent. In their words, poor "
            "conditioning creates the interpolation peak, and decreasing misspecification can make "
            "the second descent beneficial."
        ):
            self.play(Create(ax), FadeIn(x_lab, y_lab, source))
            self.wait_until_bookmark("m")
            self.play(Create(miss_c), FadeIn(legend[0]))
            self.wait_until_bookmark("v")
            self.play(Create(var_c), FadeIn(legend[1]))
            self.wait_until_bookmark("t")
            self.play(Create(total_c), FadeIn(legend[2]), run_time=1.5)

        self.play(FadeOut(ax, x_lab, y_lab, miss_c, var_c, total_c, legend, source))
        self.slide_title("When is a huge model harmless?")
        conds = VGroup(
            T(r"1. the signal lives in a few strong directions of the data", 36),
            T(r"2. the data has low effective dimension", 36),
            T(r"3. plus lots of weak (but not zero) directions to spread the noise over", 36),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.45).shift(UP * 0.2)
        note = T(r"Dar et al.\ (2021), Section 3.1.3. Misspecification adds a further push.", 30, GREY_B).move_to(DOWN * 2.45)
        with self.voiceover(
            "The paper also spells out when fitting a huge model exactly is harmless. Roughly: the "
            "signal lives in a few strong directions of the data, the data has a low effective "
            "dimension, and there are lots of weak, but not zero, directions for the noise to "
            "spread out over. Misspecification then gives the second descent an extra push."
        ) as tracker:
            self.play(LaggedStart(*[FadeIn(c, shift=RIGHT * 0.2) for c in conds], lag_ratio=0.6),
                      run_time=tracker.duration * 0.7)
            self.play(FadeIn(note))
        self.wait(0.5)


class WhatToDo(BlogScene):
    def build(self):
        self.slide_title("So what should you do?")
        cards = VGroup()
        for head, body, color in [
            ("Well-specified features", r"Find the few that work.\\A small model will do;\\more features won't help.", WELL_COLOR),
            ("Lots of low-signal features", r"Use as many as you can.\\Go deep into the\\overparameterized regime.", MIS_COLOR),
            ("Don't know which?", r"Experiment.", HIGHLIGHT),
        ]:
            box = RoundedRectangle(width=4.0, height=3.2, corner_radius=0.2, color=color)
            text = VGroup(T(head, 32, color), T(body, 32)).arrange(DOWN, buff=0.35)
            text.scale_to_fit_width(min(text.width, box.width - 0.3)).move_to(box)
            cards.add(VGroup(box, text))
        cards.arrange(RIGHT, buff=0.35).shift(DOWN * 0.2)
        with self.voiceover(
            "So what should you do? <bookmark mark='a'/>If your features are well chosen, find "
            "the few that work, and stay in the classical regime. More features won't help. "
            "<bookmark mark='b'/>If you have a huge pile of low-signal features, use as many as "
            "you can, and go deep into the overparameterized regime. And <bookmark mark='c'/>if "
            "you don't know which kind of data you have, experiment."
        ):
            for i, mark in enumerate("abc"):
                self.wait_until_bookmark(mark)
                self.play(FadeIn(cards[i], shift=UP * 0.2))
        why_now = T(r"Why now? Our digital world produces a flood of low-signal data,\\"
                    r"and only a trickle of carefully curated data.", 34, HIGHLIGHT).move_to(DOWN * 2.2)
        with self.voiceover(
            "That may also be why we're noticing all this now. Our digital world produces a flood "
            "of massive, low-signal data sets, and only a trickle of carefully curated ones."
        ):
            self.play(cards.animate.shift(UP * 0.4))
            self.play(Write(why_now))
        self.wait(0.5)


class Credits(BlogScene):
    def build(self):
        self.slide_title("Try it yourself")
        lines = VGroup(
            T(r"Code: \texttt{github.com/jeanimal/farewell\_bias\_variance} (R)", 34),
            T(r"\texttt{github.com/jeanimal/double\_descent\_dar} (Python)", 34),
            T(r"Dar, Muthukumar \& Baraniuk (2021), \emph{A Farewell to the Bias-Variance Tradeoff?}", 30, GREY_A),
            T(r"Belkin, Hsu, Ma \& Mandal (2019), \emph{Reconciling modern machine learning}\\"
              r"\emph{practice and the bias-variance trade-off}", 30, GREY_A),
            T(r"Hastie, Montanari, Rosset \& Tibshirani (2019), \emph{Surprises in}\\"
              r"\emph{high-dimensional ridgeless least squares interpolation}", 30, GREY_A),
        ).arrange(DOWN, buff=0.35).shift(DOWN * 0.1)
        nxt = T(r"Next: \emph{why} the spike happens, and how to escape it", 36, HIGHLIGHT).next_to(lines, DOWN, buff=0.5)
        with self.voiceover(
            "The code for these experiments is on the author's GitHub, linked in the description. The ideas come from Dar, "
            "Muthukumar, and Baraniuk, from Belkin and colleagues, and from Hastie and colleagues. "
            "<bookmark mark='next'/>In the next video: why that spike at the threshold happens, and "
            "how to escape it. Thanks for watching."
        ):
            self.play(FadeIn(lines, lag_ratio=0.25))
            self.wait_until_bookmark("next")
            self.play(Write(nxt))
        self.wait(1)

        card = end_card("How double descent breaks the shackles of the interpolation threshold")
        self.play(FadeOut(lines, nxt), FadeOut(self._title), FadeIn(card), run_time=1)
        self.wait(10)


SCENE_ORDER = [Title, Mystery, Overfit, VarianceBlowup, Surprise, SpecialNets, Twist, Roadmap, DoubleDescent,
               TwoDatasets, PhoneLocation, Misspecified, GrabBag, Results, Why, WhatToDo, Credits]
