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
from manim_voiceover.services.gtts import GTTSService

DATA = Path(__file__).parent / "data"

TEST_COLOR = BLUE
TRAIN_COLOR = ORANGE
OLS_COLOR = ORANGE
RIDGE_COLOR = BLUE
HIGHLIGHT = YELLOW


def load(name):
    with open(DATA / name) as f:
        rows = list(csv.DictReader(f))
    return {k: [float(r[k]) for r in rows] for k in rows[0]}


class DDScene(VoiceoverScene):
    """Base scene: sets up the draft voice and shared helpers."""

    def construct(self):
        self.set_speech_service(GTTSService(lang="en", tld="com"))
        self.build()

    def build(self):
        raise NotImplementedError

    def error_axes(self, x_max, y_max, x_step, y_step, x_length=10.5, y_length=4.8):
        ax = Axes(
            x_range=[0, x_max, x_step],
            y_range=[0, y_max, y_step],
            x_length=x_length,
            y_length=y_length,
            tips=False,
            axis_config={"include_numbers": True, "font_size": 24},
        )
        x_label = Text("Number of sampled columns", font_size=24).next_to(ax.x_axis, DOWN, buff=0.45)
        y_label = (
            Text("Mean absolute error (mpg)", font_size=24)
            .rotate(PI / 2)
            .next_to(ax.y_axis, LEFT, buff=0.45)
        )
        return VGroup(ax, x_label, y_label).center().shift(DOWN * 0.35)

    @staticmethod
    def dots(ax, xs, ys, color, y_cap=None, radius=0.07):
        group = VGroup()
        for x, y in zip(xs, ys):
            shown = min(y, y_cap) if y_cap else y
            group.add(Dot(ax.c2p(x, shown), radius=radius, color=color))
        return group

    @staticmethod
    def legend(*entries):
        rows = VGroup(*[
            VGroup(Dot(color=c, radius=0.08), Text(t, font_size=26)).arrange(RIGHT, buff=0.15)
            for t, c in entries
        ]).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        return rows


def schematic_curve(ax):
    """Smooth cartoon of the double descent curve (like Dar et al. 2021, figure 1)."""
    def f(x):
        if x <= 3:
            return 2.0 + 1.2 * (x - 1.7) ** 2 + 2.6 * np.exp(-((x - 3) ** 2) / 0.12)
        return 1.2 + 5.43 * np.exp(-(x - 3) * 1.6)
    return ax.plot(f, x_range=[0.3, 8, 0.02], color=PURPLE_B, stroke_width=6)


# ---------------------------------------------------------------------------
# 1. Hook
# ---------------------------------------------------------------------------
class Intro(DDScene):
    def build(self):
        title = Text("How double descent breaks the shackles\nof the interpolation threshold",
                     font_size=40, line_spacing=1.1)
        with self.voiceover(
            "How does a neural network with a billion parameters perform well, "
            "instead of just memorizing its training data?"
        ):
            self.play(Write(title), run_time=3)
        self.play(title.animate.scale(0.6).to_edge(UP))

        ax = Axes(x_range=[0, 8.5, 1], y_range=[0, 7, 1], x_length=9, y_length=4.2,
                  tips=True, axis_config={"include_ticks": False}).shift(DOWN * 0.6)
        x_lab = Text("model complexity (number of parameters)", font_size=24).next_to(ax.x_axis, DOWN)
        y_lab = Text("test error", font_size=24).rotate(PI / 2).next_to(ax.y_axis, LEFT)
        curve = schematic_curve(ax)
        threshold = DashedLine(ax.c2p(3, 0), ax.c2p(3, 6.5), color=WHITE)
        th_lab = Text("interpolation threshold", font_size=24).next_to(threshold, UP, buff=0.1)
        under = Text("underparameterized", font_size=24, color=GREY_A).move_to(ax.c2p(1.4, 4.9))
        over = Text("overparameterized", font_size=24, color=RED_B).move_to(ax.c2p(5.8, 4.9))

        with self.voiceover(
            "Part of the answer is double descent. As we add parameters, test error first falls, "
            "then rises, as the classic bias-variance trade-off predicts. "
            "It spikes at the interpolation threshold, "
            "and then, surprisingly, it can descend a second time."
        ) as tracker:
            self.play(Create(ax), FadeIn(x_lab, y_lab), run_time=1.5)
            self.play(Create(curve), run_time=tracker.duration * 0.55)
            self.play(Create(threshold), FadeIn(th_lab))
        with self.voiceover(
            "Double descent is not unique to neural nets. It also happens in plain linear regression, "
            "where we can see exactly why. The key is a fact from high school algebra: "
            "N equations in N unknowns have exactly one solution. "
            "That one solution is a pair of shackles."
        ):
            self.play(FadeIn(under), FadeIn(over))
            self.play(Indicate(threshold, color=HIGHLIGHT, scale_factor=1.05), run_time=2)
        self.wait(0.5)


# ---------------------------------------------------------------------------
# 2. Bias-variance U curve (blog figures 1 and 1b)
# ---------------------------------------------------------------------------
class UCurve(DDScene):
    def build(self):
        d = load("u_curve_15rows.csv")
        plot = self.error_axes(10.5, 6, 1, 1)
        ax = plot[0]
        header = Text("mtcars: predict miles per gallon for 32 cars from 10 columns",
                      font_size=28).to_edge(UP)

        with self.voiceover(
            "Here is the classic mtcars data set: 32 car models, and 10 numeric columns, "
            "like weight and horsepower, to predict fuel efficiency in miles per gallon. "
            "In linear regression each column gets one weight, so the number of columns we sample "
            "controls the number of parameters."
        ):
            self.play(FadeIn(header), Create(plot))

        test = self.dots(ax, d["columns"], d["test"], TEST_COLOR)
        train = self.dots(ax, d["columns"], d["train"], TRAIN_COLOR)
        legend = self.legend(("test", TEST_COLOR), ("train", TRAIN_COLOR)).move_to(ax.c2p(5.5, 5.4))

        with self.voiceover(
            "We train on 15 randomly chosen cars, test on the other 17, and average over a thousand "
            "random resamples. Test error, in blue, first goes down as columns are added, "
            "bottoms out at three or four columns, then climbs back up. "
            "That's the U shape of the bias-variance trade-off."
        ) as tracker:
            self.play(LaggedStart(*[GrowFromCenter(p) for p in test], lag_ratio=0.3),
                      FadeIn(legend[0]), run_time=tracker.duration * 0.7)
        with self.voiceover(
            "Training error, in orange, just keeps going down. More parameters always fit the "
            "training data better, a bit like memorizing the answers to an exam: "
            "the Mazda RX4 gets 21 miles per gallon. Test error measures whether the model "
            "learned the pattern instead, like heavier cars getting fewer miles per gallon."
        ) as tracker:
            self.play(LaggedStart(*[GrowFromCenter(p) for p in train], lag_ratio=0.3),
                      FadeIn(legend[1]), run_time=tracker.duration * 0.5)
        self.wait(0.5)


# ---------------------------------------------------------------------------
# 3. Double descent with noise columns (blog figure 2) + parameterization ratio
# ---------------------------------------------------------------------------
class DoubleDescent(DDScene):
    def build(self):
        d = load("double_descent_7rows.csv")
        recipe = VGroup(
            Text("10 mtcars columns", font_size=30),
            Text("+ 20 columns of random noise", font_size=30, color=GREY_B),
            Text("= 30 columns, train on just 7 cars", font_size=30, color=HIGHLIGHT),
        ).arrange(DOWN, aligned_edge=LEFT)
        with self.voiceover(
            "Now let's make it harder. We add 20 columns of pure random noise, for 30 columns in all, "
            "and train on just 7 cars. A small, noisy data set, with far more columns than rows."
        ):
            self.play(LaggedStart(*[FadeIn(r, shift=RIGHT) for r in recipe], lag_ratio=0.6), run_time=3)
        self.play(FadeOut(recipe))

        plot = self.error_axes(31, 55, 5, 10)
        ax = plot[0]
        test = self.dots(ax, d["columns"], d["test"], TEST_COLOR)
        with self.voiceover(
            "Test error rises at first. Then, at six columns, it explodes. "
            "And after that spike, it falls again, and keeps falling, "
            "well below where it started. That is double descent."
        ) as tracker:
            self.play(Create(plot), run_time=1.5)
            self.play(LaggedStart(*[GrowFromCenter(p) for p in test], lag_ratio=0.15),
                      run_time=tracker.duration * 0.75)
        spike = test[5]
        self.play(Flash(spike, color=RED), spike.animate.set_color(RED))

        train = self.dots(ax, d["columns"], d["train"], TRAIN_COLOR, radius=0.05)
        eq = MathTex(r"6 \text{ columns} + 1 \text{ intercept} = 7 \text{ parameters} = 7 \text{ rows}",
                     font_size=36).to_edge(UP)
        with self.voiceover(
            "Why six? Look at training error, in orange. At six columns it drops to zero: the model "
            "fits all 7 training cars perfectly. Linear regression also fits an intercept, "
            "so six columns plus one intercept is seven parameters, for seven rows. "
            "Seven equations, seven unknowns."
        ) as tracker:
            self.play(LaggedStart(*[GrowFromCenter(p) for p in train], lag_ratio=0.1),
                      run_time=tracker.duration * 0.4)
            self.play(Write(eq))
        self.wait(0.5)
        self.play(FadeOut(plot, test, train, eq))

        ratio = MathTex(r"\text{parameterization ratio} = \frac{p}{N}",
                        r"\quad \frac{\text{parameters}}{\text{training rows}}", font_size=44).to_edge(UP)
        ratio[1].set_color(GREY_B)
        regimes = VGroup(
            MathTex(r"p < N", r"\;\Rightarrow\;", r"\text{underparameterized}"),
            MathTex(r"p = N", r"\;\Rightarrow\;", r"\text{interpolation threshold}"),
            MathTex(r"p > N", r"\;\Rightarrow\;", r"\text{overparameterized}"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.5).next_to(ratio, DOWN, buff=0.8)
        regimes[1][2].set_color(RED)
        regimes[2][2].set_color(HIGHLIGHT)
        with self.voiceover(
            "This suggests the parameterization ratio: parameters, p, divided by training rows, N. "
            "Below one, the model is underparameterized. At exactly one, it can just barely fit "
            "every training point. That's the interpolation threshold. "
            "Above one, it's overparameterized, with many ways to fit the data perfectly."
        ) as tracker:
            self.play(Write(ratio))
            self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.2) for r in regimes], lag_ratio=0.8),
                      run_time=tracker.duration * 0.6)
        self.wait(0.5)


# ---------------------------------------------------------------------------
# 4. Moving the spike by changing the number of rows (blog figure 4)
# ---------------------------------------------------------------------------
class MovingSpike(DDScene):
    def build(self):
        d = load("moving_spike.csv")
        plot = self.error_axes(14.5, 110, 1, 20)
        ax = plot[0]
        cols = d["columns"]

        def frame(rows):
            pts = self.dots(ax, cols, d[f"test_{rows}rows"], TEST_COLOR)
            pts[rows - 2].set_color(RED)
            line = DashedLine(ax.c2p(rows - 1, 0), ax.c2p(rows - 1, 110), color=RED)
            label = MathTex(rf"N = {rows} \text{{ rows}} \;\Rightarrow\; \text{{spike at }} {rows - 1}"
                            r"\text{ columns}", font_size=40).to_edge(UP)
            return VGroup(pts, line, label)

        with self.voiceover(
            "If the spike really comes from N equations in N unknowns, we should be able to move it. "
            "Train on 3 rows, and the spike lands at 2 columns, because 2 columns plus the intercept "
            "makes 3 parameters."
        ) as tracker:
            self.play(Create(plot))
            current = frame(3)
            self.play(FadeIn(current), run_time=tracker.duration * 0.4)
        with self.voiceover(
            "Train on 4 rows: spike at 3. Then 5 rows, 6 rows, 7 rows. "
            "Each extra training row moves the spike one column to the right. "
            "We control the interpolation threshold at will."
        ) as tracker:
            for rows in range(4, 8):
                nxt = frame(rows)
                self.play(Transform(current[:2], nxt[:2]), FadeTransform(current[2], nxt[2]),
                          run_time=tracker.duration / 5)
                current = VGroup(current[0], current[1], nxt[2])
        self.wait(0.5)


# ---------------------------------------------------------------------------
# 5. The shackles: three cases, and N equations in N unknowns
# ---------------------------------------------------------------------------
class ThreeCases(DDScene):
    def build(self):
        title = Text("Why? The shackles", font_size=44).to_edge(UP)
        cases = VGroup(
            VGroup(Text("fewer unknowns than equations", font_size=30), Text("no solution", font_size=30, color=GREY_B)),
            VGroup(Text("as many unknowns as equations", font_size=30), Text("exactly one solution", font_size=30, color=RED)),
            VGroup(Text("more unknowns than equations", font_size=30), Text("infinitely many solutions", font_size=30, color=HIGHLIGHT)),
        )
        for c in cases:
            c.arrange(RIGHT, buff=0.6)
        cases.arrange(DOWN, buff=0.5, aligned_edge=LEFT).next_to(title, DOWN, buff=0.8)
        with self.voiceover(
            "Remember solving systems of linear equations in algebra class? There are three cases. "
            "Fewer unknowns than equations: usually no solution. "
            "The same number of each: exactly one solution. "
            "More unknowns than equations: infinitely many solutions."
        ) as tracker:
            self.play(FadeIn(title))
            for c in cases:
                self.play(FadeIn(c[0]), run_time=0.8)
                self.play(FadeIn(c[1], shift=LEFT * 0.2), run_time=tracker.duration * 0.15)
        with self.voiceover(
            "But real data comes from noisy measurements. Equations become rows of data, "
            "and unknowns become the regression weights. "
            "In two of these cases, the analyst gets to choose which answer to use. "
            "In the middle case, there's no choice at all."
        ):
            self.play(cases[1].animate.scale(1.15), cases[0].animate.set_opacity(0.35),
                      cases[2].animate.set_opacity(0.35), run_time=2)
        self.play(FadeOut(title, cases))

        eq = MathTex(r"10 = 2x", font_size=60).to_edge(UP, buff=1)
        line = NumberLine(x_range=[0, 8, 1], length=10, include_numbers=True, font_size=28).shift(DOWN * 0.5)
        sol = Dot(line.n2p(5), color=RED, radius=0.12)
        sol_lab = MathTex(r"x = 5", color=RED).next_to(sol, UP)
        with self.voiceover(
            "Start with the simplest case: one equation, one unknown. Ten equals two x. "
            "There is exactly one solution: x equals 5. If that 10 came from a noisy measurement, "
            "x equals 5 fits the noise, and there is nothing we can do about it."
        ) as tracker:
            self.play(Write(eq))
            self.play(Create(line))
            self.play(GrowFromCenter(sol), Write(sol_lab))
        self.wait(0.5)


class Underparameterized(DDScene):
    def build(self):
        eqs = MathTex(r"10 &= 2x \\ 10 &= 5x", font_size=50).to_corner(UL).shift(RIGHT * 0.5)
        with self.voiceover(
            "Now add a second equation: ten equals two x, and ten equals five x. "
            "No x satisfies both. But suppose each equation came from a different car: "
            "both get 10 miles per gallon, and x is the effect of some feature. "
            "The question becomes: which x best captures the signal?"
        ) as tracker:
            self.play(Write(eqs))
            nl = NumberLine(x_range=[0, 6, 1], length=8, include_numbers=True, font_size=28).shift(DOWN * 0.5)
            a = Dot(nl.n2p(5), color=BLUE, radius=0.11)
            b = Dot(nl.n2p(2), color=GREEN, radius=0.11)
            a_lab = MathTex(r"10 = 2x \Rightarrow x = 5", color=BLUE, font_size=32).next_to(a, UP)
            b_lab = MathTex(r"10 = 5x \Rightarrow x = 2", color=GREEN, font_size=32).next_to(b, UP)
            q = Text("?", font_size=60, color=HIGHLIGHT).next_to(nl.n2p(3.5), UP, buff=0.4)
            self.play(Create(nl))
            self.play(GrowFromCenter(a), Write(a_lab))
            self.play(GrowFromCenter(b), Write(b_lab))
            self.play(FadeIn(q, scale=1.5))
            self.wait(max(0.1, tracker.duration - 6))
            self.play(FadeOut(nl, a, b, a_lab, b_lab, q))

        ax = Axes(x_range=[0, 5.5, 1], y_range=[0, 250, 50], x_length=7.5, y_length=4.8, tips=False,
                  axis_config={"include_numbers": True, "font_size": 24}).to_edge(RIGHT).shift(DOWN * 0.4)
        x_lab = MathTex("x").next_to(ax.x_axis, RIGHT)
        rss_tex = MathTex(r"\text{RSS}(x) = (2x - 10)^2 + (5x - 10)^2", font_size=36).next_to(ax, UP)

        def rss(x):
            return (2 * x - 10) ** 2 + (5 * x - 10) ** 2

        curve = ax.plot(rss, x_range=[0.6, 5.2], color=HIGHLIGHT)
        xt = ValueTracker(1.0)
        dot = always_redraw(lambda: Dot(ax.c2p(xt.get_value(), rss(xt.get_value())), color=WHITE))
        readout = always_redraw(lambda: MathTex(
            rf"x = {xt.get_value():.2f}, \;\; \text{{RSS}} = {rss(xt.get_value()):.2f}",
            font_size=34).next_to(eqs, DOWN, buff=1, aligned_edge=LEFT))
        with self.voiceover(
            "Ordinary least squares scores every candidate x by the residual sum of squares, or RSS: "
            "square each equation's miss, then add them up."
        ):
            self.play(Create(ax), FadeIn(x_lab), Write(rss_tex))
            self.play(Create(curve), FadeIn(dot), FadeIn(readout))

        x_star = 140 / 58
        with self.voiceover(
            "Slide x along, and the RSS bottoms out at 140 over 58, about 2 point 4 1. "
            "No x is a true solution, but this one gets closest."
        ) as tracker:
            self.play(xt.animate.set_value(4.5), run_time=tracker.duration * 0.35)
            self.play(xt.animate.set_value(x_star), run_time=tracker.duration * 0.45)
        star = Dot(ax.c2p(x_star, rss(x_star)), color=HIGHLIGHT, radius=0.1)
        with self.voiceover(
            "The point is that without an exact solution, the analyst has freedom: "
            "a method for picking the closest fit. Choose a good method, and it can generalize well."
        ):
            self.play(Flash(star, color=HIGHLIGHT), FadeIn(star))
        self.wait(0.5)


class Overparameterized(DDScene):
    UNIT = 1.15

    def build(self):
        eq = MathTex(r"10 = 2x + 4y", font_size=50).to_corner(UL).shift(RIGHT * 0.3)
        plane = NumberPlane(
            x_range=[-1, 5.5, 1], y_range=[-1, 3.5, 1],
            x_length=6.5 * self.UNIT, y_length=4.5 * self.UNIT,
            background_line_style={"stroke_opacity": 0.35},
            axis_config={"include_numbers": True, "font_size": 22},
        ).to_edge(RIGHT, buff=0.8).shift(DOWN * 0.4)
        x_lab = MathTex("x").next_to(plane.x_axis, RIGHT)
        y_lab = MathTex("y").next_to(plane.y_axis, UP)

        def on_line(x):
            return plane.c2p(x, (10 - 2 * x) / 4)

        line = Line(on_line(-0.6), on_line(5.4), color=BLUE)
        with self.voiceover(
            "Now the overparameterized case: one equation, two unknowns. Ten equals two x plus four y. "
            "Every point on this line is an exact solution. Infinitely many of them, "
            "and every one has an RSS of zero."
        ) as tracker:
            self.play(Write(eq))
            self.play(Create(plane), FadeIn(x_lab, y_lab))
            self.play(Create(line), run_time=tracker.duration * 0.3)

        xt = ValueTracker(3.5)
        dot = always_redraw(lambda: Dot(on_line(xt.get_value()), color=WHITE))
        readout = always_redraw(lambda: MathTex(
            rf"(x, y) = ({xt.get_value():.2f},\ {(10 - 2 * xt.get_value()) / 4:.2f})"
            r"\quad \text{RSS} = 0", font_size=32).next_to(eq, DOWN, buff=0.6, aligned_edge=LEFT))
        with self.voiceover(
            "So RSS can't help us choose. But having so many solutions is good news: "
            "it gives the analyst freedom to pick one with some other rule."
        ) as tracker:
            self.play(FadeIn(dot), FadeIn(readout))
            self.play(xt.animate.set_value(0.0), run_time=tracker.duration * 0.6, rate_func=there_and_back)

        r = ValueTracker(0.01)
        origin = plane.c2p(0, 0)
        circle = always_redraw(lambda: Circle(radius=r.get_value() * self.UNIT, color=HIGHLIGHT)
                               .move_to(origin))
        norm = VGroup(
            MathTex(r"\text{pick the solution closest to } (0, 0):", font_size=32),
            MathTex(r"\min\; x^2 + y^2", font_size=40, color=HIGHLIGHT),
        ).arrange(DOWN, aligned_edge=LEFT).next_to(readout, DOWN, buff=0.5, aligned_edge=LEFT)
        with self.voiceover(
            "A common rule: pick the solution closest to the origin, the one with the smallest "
            "squared L2 norm, x squared plus y squared. Grow a circle from the origin "
            "until it just touches the line."
        ) as tracker:
            self.play(Write(norm))
            self.play(Create(circle), run_time=0.5)
            self.play(r.animate.set_value(np.sqrt(5)), xt.animate.set_value(1.0),
                      run_time=tracker.duration * 0.5)
        best = Dot(plane.c2p(1, 2), color=HIGHLIGHT, radius=0.1)
        best_lab = MathTex(r"(1, 2)", color=HIGHLIGHT).next_to(best, UR, buff=0.1)
        with self.voiceover(
            "It touches at x equals 1, y equals 2: the minimum-norm solution. "
            "The Moore-Penrose pseudoinverse finds it directly, and it's what scikit-learn's "
            "linear regression returns when there are more columns than rows. "
            "That choice is what gave us the second descent."
        ):
            self.play(FadeIn(best), Write(best_lab), Flash(best, color=HIGHLIGHT))
        self.wait(0.5)


class Reflection(DDScene):
    def build(self):
        lines = VGroup(
            Text("Algebra class: N equations, N unknowns is the best case.", font_size=32),
            Text("Noisy data: it's the worst case.", font_size=32, color=RED),
            Text("One solution means no wiggle room to avoid fitting the noise.", font_size=32),
        ).arrange(DOWN, buff=0.6)
        with self.voiceover(
            "It's a little ironic. In algebra class, N equations in N unknowns is the nice case, "
            "with one clean answer. Add noise, and it becomes the worst case. "
            "With exactly one solution, there's no wiggle room to avoid fitting the noise. "
            "Those are the shackles. Fewer parameters, or many more, break them."
        ) as tracker:
            for l in lines:
                self.play(FadeIn(l, shift=UP * 0.2), run_time=tracker.duration * 0.25)
        self.wait(0.5)


# ---------------------------------------------------------------------------
# 6. Postlude: regularization
# ---------------------------------------------------------------------------
class Ridge1D(DDScene):
    def build(self):
        title = Text("Escape through regularization", font_size=40).to_edge(UP)
        ridge = MathTex(r"\text{ridge} = \text{RSS} + \alpha \,\lVert w \rVert^2", font_size=44).next_to(title, DOWN)
        with self.voiceover(
            "There's a cheaper way out: regularization. Ridge regression minimizes RSS plus alpha "
            "times the squared L2 norm of the weights. It trades a little training error "
            "for weights closer to the origin. With alpha equal to 1, they get equal weight."
        ):
            self.play(FadeIn(title), Write(ridge))

        ax = Axes(x_range=[0, 7, 1], y_range=[0, 60, 10], x_length=8, y_length=4.3, tips=False,
                  axis_config={"include_numbers": True, "font_size": 24}).shift(DOWN * 1.1)
        x_lab = MathTex("x").next_to(ax.x_axis, RIGHT)
        eq = MathTex(r"10 = 2x", font_size=40).to_corner(UL).shift(DOWN * 1.3)
        rss_c = ax.plot(lambda x: (2 * x - 10) ** 2, x_range=[1.2, 7], color=ORANGE)
        l2_c = ax.plot(lambda x: x ** 2, x_range=[0, 7], color=GREEN)
        sum_c = ax.plot(lambda x: (2 * x - 10) ** 2 + x ** 2, x_range=[1.9, 6.4], color=HIGHLIGHT)
        legend = VGroup(
            MathTex(r"\text{RSS} = (2x-10)^2", color=ORANGE, font_size=30),
            MathTex(r"x^2", color=GREEN, font_size=30),
            MathTex(r"\text{ridge} = \text{RSS} + x^2", color=HIGHLIGHT, font_size=30),
        ).arrange(DOWN, aligned_edge=LEFT).to_corner(DR).shift(UP * 1.6)
        with self.voiceover(
            "Go back to the shackled case: ten equals two x. RSS, in orange, is zero only at x equals 5. "
            "Add the penalty x squared, in green, and the ridge total, in yellow, "
            "has its minimum somewhere else."
        ) as tracker:
            self.play(FadeIn(eq), Create(ax), FadeIn(x_lab))
            self.play(Create(rss_c), FadeIn(legend[0]))
            self.play(Create(l2_c), FadeIn(legend[1]))
            self.play(Create(sum_c), FadeIn(legend[2]))
        old = Dot(ax.c2p(5, 0), color=ORANGE, radius=0.1)
        new = Dot(ax.c2p(4, 20), color=HIGHLIGHT, radius=0.1)
        new_lab = MathTex(r"x = 4", color=HIGHLIGHT).next_to(new, UP)
        old_lab = MathTex(r"x = 5", color=ORANGE, font_size=32).next_to(old, UR, buff=0.1)
        with self.voiceover(
            "The ridge minimum is at x equals 4, not 5. It no longer fits the equation exactly, "
            "and that's the point. Regularization gives us freedom even with N equations "
            "in N unknowns, and it nudges x toward the region we believe generalizes better."
        ):
            self.play(FadeIn(old), Write(old_lab))
            self.play(TransformFromCopy(old, new), Write(new_lab))
        self.wait(0.5)


class Ridge2D(DDScene):
    UNIT = 1.3

    def build(self):
        eq = MathTex(r"10 = 2x + 4y", font_size=46).to_corner(UL)
        plane = NumberPlane(
            x_range=[-0.5, 3, 1], y_range=[-0.5, 3, 1],
            x_length=3.5 * self.UNIT * 1.4, y_length=3.5 * self.UNIT * 1.4,
            background_line_style={"stroke_opacity": 0.35},
            axis_config={"include_numbers": True, "font_size": 22},
        ).to_edge(RIGHT, buff=0.8).shift(DOWN * 0.3)

        def on_line(x):
            return plane.c2p(x, (10 - 2 * x) / 4)

        line = Line(on_line(-0.5), on_line(3), color=BLUE)
        mn = Dot(plane.c2p(1, 2), color=WHITE)
        mn_lab = MathTex(r"(1, 2)", font_size=30).next_to(mn, UR, buff=0.05)
        alpha = ValueTracker(0)

        def ridge_point():
            a = alpha.get_value()
            return (10 / (20 + a)) * np.array([2, 4])

        dot = always_redraw(lambda: Dot(plane.c2p(*ridge_point()), color=HIGHLIGHT, radius=0.09))
        path = Line(plane.c2p(1, 2), plane.c2p(0, 0), color=HIGHLIGHT, stroke_opacity=0.4)
        readout = always_redraw(lambda: MathTex(
            rf"\alpha = {alpha.get_value():.1f}:\;\; (x, y) = ({ridge_point()[0]:.3f},\ {ridge_point()[1]:.3f})",
            font_size=32).next_to(eq, DOWN, buff=0.6, aligned_edge=LEFT))
        with self.voiceover(
            "Ridge works on the overparameterized case too. On our line of solutions, "
            "alpha equal to zero gives back the minimum-norm solution, 1 comma 2. "
            "As alpha grows, the ridge solution slides off the line, toward the origin."
        ) as tracker:
            self.play(Write(eq), Create(plane), Create(line))
            self.play(FadeIn(mn, mn_lab), FadeIn(dot), FadeIn(readout), FadeIn(path))
            self.play(alpha.animate.set_value(20), run_time=tracker.duration * 0.35)
            self.play(alpha.animate.set_value(1), run_time=1.5)

        table = VGroup(
            MathTex(r"(0.95,\ 1.90):\;\; 2x + 4y = 9.5", font_size=30),
            MathTex(r"\text{RSS} = 0.25,\;\; x^2 + y^2 = 4.5125", font_size=30),
            MathTex(r"\text{ridge} = 4.7625 \;<\; 5 = \text{ridge at } (1, 2)", font_size=30),
        ).arrange(DOWN, aligned_edge=LEFT).next_to(readout, DOWN, buff=0.6, aligned_edge=LEFT)
        table[2].set_color(HIGHLIGHT)
        with self.voiceover(
            "With alpha equal to 1, the best point is ten twenty-firsts times 2 comma 4, "
            "about 0 point 9 5 2 and 1 point 9 0 5. Take the nearby round point 0 point 9 5 and 1 point 9. "
            "It predicts 9 point 5 instead of 10, so its RSS is 0 point 2 5. "
            "But it's closer to the origin, so its ridge score, 4 point 7 6, "
            "beats the exact solution's score of 5."
        ) as tracker:
            self.play(LaggedStart(*[Write(t) for t in table], lag_ratio=0.7),
                      run_time=tracker.duration * 0.6)
        self.wait(0.5)


class RidgeData(DDScene):
    def build(self):
        d = load("double_descent_7rows.csv")
        plot = self.error_axes(31, 55, 5, 10)
        ax = plot[0]
        ols = self.dots(ax, d["columns"], d["test"], OLS_COLOR)
        ridge = self.dots(ax, d["columns"], d["test_ridge"], RIDGE_COLOR)
        legend = self.legend(("ordinary least squares", OLS_COLOR),
                             ("ridge, alpha = 1", RIDGE_COLOR)).to_corner(UR).shift(DOWN * 0.9)
        with self.voiceover(
            "Does it help on real data? Here's the 7-row mtcars-plus-noise experiment again. "
            "Ordinary least squares, in orange, spikes at the interpolation threshold."
        ) as tracker:
            self.play(Create(plot))
            self.play(LaggedStart(*[GrowFromCenter(p) for p in ols], lag_ratio=0.1),
                      FadeIn(legend[0]), run_time=tracker.duration * 0.5)
        with self.voiceover(
            "Ridge regression, in blue, has no spike at all. Its error falls steadily as columns are "
            "added. Regularization removed the shackles."
        ) as tracker:
            self.play(LaggedStart(*[GrowFromCenter(p) for p in ridge], lag_ratio=0.1),
                      FadeIn(legend[1]), run_time=tracker.duration * 0.6)

        zplot = self.error_axes(31, 12, 5, 2)
        zax = zplot[0]
        zols = self.dots(zax, d["columns"], d["test"], OLS_COLOR, y_cap=11.6)
        zridge = self.dots(zax, d["columns"], d["test_ridge"], RIDGE_COLOR)
        spike_lab = Text(f"↑ {max(d['test']):.0f}", font_size=24, color=OLS_COLOR).next_to(
            zols[5], RIGHT, buff=0.1)
        with self.voiceover(
            "Zoom in, and ridge is lower than ordinary least squares at every size up to about 20 "
            "columns. After that, both level off near 3.8 miles per gallon, "
            "and the overparameterized least-squares fit catches up with ridge."
        ) as tracker:
            self.play(ReplacementTransform(plot, zplot), ReplacementTransform(ols, zols),
                      ReplacementTransform(ridge, zridge), run_time=2)
            self.play(FadeIn(spike_lab))
        self.wait(0.5)


# ---------------------------------------------------------------------------
# 7. Conclusions
# ---------------------------------------------------------------------------
class Conclusion(DDScene):
    def build(self):
        title = Text("Lessons", font_size=44).to_edge(UP)
        points = VGroup(
            Text("1. Double descent isn't just for neural nets.\n    Linear regression shows it too.", font_size=28),
            Text("2. The spike sits where parameters = training rows,\n    and we can move it.", font_size=28),
            Text("3. N equations, N unknowns: one solution, no freedom.\n    Those are the shackles.", font_size=28),
            Text("4. Regularization is the cheap escape.\n    Double descent is the expensive one.", font_size=28),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.45).next_to(title, DOWN, buff=0.5)
        with self.voiceover(
            "So what did we learn? First, double descent isn't just a neural net phenomenon. "
            "Simple linear regression shows it too. Second, the error spike sits exactly "
            "where the number of parameters equals the number of training rows, "
            "and we can move it at will."
        ) as tracker:
            self.play(FadeIn(title))
            self.play(FadeIn(points[0]), run_time=tracker.duration * 0.4)
            self.play(FadeIn(points[1]))
        with self.voiceover(
            "Third, the reason: N equations in N unknowns have exactly one solution, so there's no "
            "freedom to avoid fitting the noise. With fewer parameters or many more, the analyst "
            "gets to choose, for example with least squares or the minimum-norm solution."
        ):
            self.play(FadeIn(points[2]))
        with self.voiceover(
            "And fourth, regularization is the cheap way to break the shackles, though it takes a "
            "savvy analyst to tune. Double descent is the expensive way. It takes lots of data "
            "and compute, but when it works, as in today's giant neural nets, "
            "more parameters just keep helping."
        ):
            self.play(FadeIn(points[3]))
        self.wait(0.5)

        code = VGroup(
            Text("Code: github.com/jeanimal/double_descent_dar", font_size=30),
            Text("Paper: Dar, Muthukumar & Baraniuk (2021),\nA Farewell to the Bias-Variance Tradeoff?",
                 font_size=26, color=GREY_B),
        ).arrange(DOWN, buff=0.4)
        with self.voiceover(
            "The code for these experiments is on my GitHub, so you can move the spike yourself. "
            "Thanks for watching."
        ):
            self.play(FadeOut(title, points))
            self.play(FadeIn(code))
        self.wait(1)


SCENE_ORDER = [
    Intro, UCurve, DoubleDescent, MovingSpike, ThreeCases, Underparameterized,
    Overparameterized, Reflection, Ridge1D, Ridge2D, RidgeData, Conclusion,
]
