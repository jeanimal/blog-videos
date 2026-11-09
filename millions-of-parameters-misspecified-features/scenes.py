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

from common.style import (BlogScene, HIGHLIGHT, TEST_COLOR, TITLE_SIZE, TRAIN_COLOR, T, load_csv,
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
# 1-3. Title, the puzzle, the roadmap
# ---------------------------------------------------------------------------
class Title(BlogScene):
    def build(self):
        title = T(r"How millions of parameters\\can avoid overfitting", 60).shift(UP * 1.0)
        subtitle = T(r"Both linear regression and deep learning can leverage\\"
                     r"a massive number of mis-specified features", 36, GREY_A).next_to(title, DOWN, buff=0.4)
        byline = T(r"From the blog post by Jean Czerlinski Whitmore Ortega", 32, GREY_B).next_to(
            subtitle, DOWN, buff=0.8)
        with self.voiceover("How millions of parameters can avoid overfitting."):
            self.play(Write(title), run_time=2)
            self.play(FadeIn(subtitle), FadeIn(byline))
        self.wait(1)


class Puzzle(BlogScene):
    def build(self):
        self.slide_title("An ``impossible'' result")
        d = load_csv(BV_DATA / "u_curve.csv")
        plot = self.error_axes(10.8, 16, 1, 4, x_length=6.2, y_length=3.8, y_title="Error (mpg)")
        plot.to_edge(LEFT, buff=0.6).shift(UP * 0.35)
        ax = plot[0]
        test = self.dots(ax, d["params"], d["test"], TEST_COLOR, y_cap=16, radius=0.07)
        recap = T(r"Last time: the bias-variance U", 32, GREY_A).next_to(plot, UP, buff=0.1)
        with self.voiceover(
            "Last time, we saw the bias-variance trade-off: as a model gets more parameters, its "
            "error on new data falls, then climbs, so the best model sits somewhere in the middle."
        ):
            self.play(FadeIn(plot), FadeIn(recap), LaggedStart(*[GrowFromCenter(p) for p in test], lag_ratio=0.2))

        bars_ax = Axes(x_range=[0, 2, 1], y_range=[0, 10, 10], x_length=3.4, y_length=3.8, tips=False,
                       axis_config={"include_ticks": False}).to_edge(RIGHT, buff=1.4).shift(UP * 0.15)
        examples = Rectangle(width=0.9, height=bars_ax.y_length * 0.25, stroke_width=0, fill_color=GREEN,
                             fill_opacity=0.85).move_to(bars_ax.c2p(0.55, 0), aligned_edge=DOWN)
        params = Rectangle(width=0.9, height=bars_ax.y_length, stroke_width=0, fill_color=HIGHLIGHT,
                           fill_opacity=0.85).move_to(bars_ax.c2p(1.45, 0), aligned_edge=DOWN)
        ex_lab = T(r"training\\examples", 30, GREEN).next_to(examples, DOWN)
        par_lab = T(r"parameters", 30, HIGHLIGHT).next_to(params, DOWN).align_to(ex_lab, UP)
        net_lab = T("a deep neural net", 32, GREY_A).next_to(bars_ax, UP, buff=0.1)
        with self.voiceover(
            "But deep neural networks are trained on millions of examples with "
            "<bookmark mark='more'/>far more parameters than that. By the bias-variance trade-off, "
            "they should be like a student who memorized the answers to last year's exam and "
            "flunks when the questions change. Classical theory says results like theirs shouldn't "
            "be possible."
        ):
            self.play(Create(bars_ax.x_axis), FadeIn(net_lab), GrowFromEdge(examples, DOWN), FadeIn(ex_lab))
            self.wait_until_bookmark("more")
            self.play(GrowFromEdge(params, DOWN), FadeIn(par_lab), run_time=1.5)

        where = T(r"Seen in deep nets, wide nets, kernel methods\dots\\"
                  r"\textbf{and even linear regression}", 36, HIGHLIGHT).to_edge(DOWN, buff=0.12)
        with self.voiceover(
            "And yet they work. Stranger still, the same thing shows up in much simpler models: "
            "wide neural networks, kernel methods, and even plain linear regression. Linear "
            "regression is simple enough that we can actually understand why."
        ):
            self.play(Write(where))
        self.wait(0.5)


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
        title = self.slide_title("The old workaround: regularization")
        loss = MathTex(r"\text{loss}", r"=", r"\text{error}", r"+", r"\text{penalty for big or many weights}",
                       font_size=48).next_to(title, DOWN, buff=1.0)
        loss[2].set_color(TEST_COLOR)
        loss[4].set_color(HIGHLIGHT)
        examples = T(r"$\ell_1$ penalty: lasso \qquad $\ell_2$ penalty: ridge", 36, GREY_A).next_to(loss, DOWN, buff=0.6)
        point = T(r"Keeps variance in check, so it fits the bias-variance story.\\"
                  r"The surprise: big models do well \emph{without} it.", 36).next_to(examples, DOWN, buff=0.8)
        with self.voiceover(
            "There was one known workaround. Instead of minimizing error alone, add a "
            "<bookmark mark='pen'/>penalty for exploring too much of the parameter space. An "
            "<bookmark mark='ex'/>l-one penalty gives lasso regression, and an l-two penalty gives "
            "ridge. Regularization keeps the variance from exploding, which fits the bias-variance "
            "story. <bookmark mark='surprise'/>The surprise is that huge models can do well even "
            "without it."
        ):
            self.play(Write(loss[:3]))
            self.wait_until_bookmark("pen")
            self.play(Write(loss[3:]))
            self.wait_until_bookmark("ex")
            self.play(FadeIn(examples))
            self.wait_until_bookmark("surprise")
            self.play(FadeIn(point))
        self.play(FadeOut(loss, examples, point))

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
            "In 2018, Belkin and colleagues proposed a curve that reconciles the two. "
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
        axis_note = T(r"bar height $=$ how much each feature tells us (illustration)", 28, GREY_B).to_edge(DOWN, buff=0.3)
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
                   30, GREY_A).to_corner(DL, buff=0.35)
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

        quote = T(r"``The amplified misspecification due to a poor selection of feature space\\"
                  r"actually promotes increased benefits from overparameterization\\"
                  r"(compared to underparameterized solutions, which are extremely misspecified).''",
                  32, HIGHLIGHT).to_edge(DOWN, buff=0.8)
        cite = T(r"--- Dar, Muthukumar \& Baraniuk (2021), Section 2.4", 28, GREY_B).next_to(quote, DOWN, buff=0.15)
        with self.voiceover(
            "As Dar, Muthukumar, and Baraniuk put it: the amplified misspecification due to a poor "
            "selection of feature space actually promotes increased benefits from "
            "overparameterization, compared to underparameterized solutions, which are extremely "
            "misspecified."
        ):
            self.play(top.animate.shift(UP * 0.2), bottom.animate.shift(UP * 0.5), links.animate.shift(UP * 0.35))
            self.play(FadeIn(quote), FadeIn(cite))
        self.wait(0.5)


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
        VGroup(VGroup(counter[0], counter[1]), VGroup(counter[2], counter[3])).arrange(RIGHT, buff=1.2).to_edge(DOWN, buff=0.3)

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
        setup = T(r"10 training cars, test on the other 22, 1000 resamples", 30, GREY_A).to_edge(DOWN, buff=0.1)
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
        note = T(r"Dar et al.\ (2021), Section 3.1.3. Misspecification adds a further push.", 30, GREY_B).to_edge(DOWN, buff=0.5)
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
                    r"and only a trickle of carefully curated data.", 34, HIGHLIGHT).to_edge(DOWN, buff=0.35)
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
        nxt = T(r"Next: \emph{why} the spike happens, and how to escape it", 36, HIGHLIGHT).to_edge(DOWN, buff=0.3)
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


SCENE_ORDER = [Title, Puzzle, Roadmap, DoubleDescent, TwoDatasets, PhoneLocation, Misspecified, GrabBag,
               Results, Why, WhatToDo, Credits]
