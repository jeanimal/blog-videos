"""Video: Spotlight on the bias-variance trade-off.

Render one scene:   PYTHONPATH=.. ../.venv/bin/manim -ql scenes.py Spotlight
Render everything:  ./render.sh [ql|qm|qh]
See STORYBOARD.md for the plan and blog-errata.md for issues found in the post.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
from manim import *

from common.style import (BlogScene, BlogScene3D, HIGHLIGHT, TEST_COLOR, TITLE_SIZE, TRAIN_COLOR,
                          T, load_csv, pyramid)

DATA = Path(__file__).parent / "data"
Y_CAP = 16          # test error axis cap (mpg); the threshold point goes off the chart
THRESHOLD = 10      # 10 training cars -> interpolation at 10 parameters

TRUTH_COLOR = BLUE
BIAS_COLOR = RED
SHADOW_COLOR = ORANGE


def error_plot(scene, y_max=Y_CAP, x_max=10.8):
    plot = scene.error_axes(x_max, y_max, 1, 4, y_title="Error (mpg)")
    return plot, plot[0]


# ---------------------------------------------------------------------------
# 1-3. Title, the question, and the roadmap
# ---------------------------------------------------------------------------
class Title(BlogScene):
    def build(self):
        title = T(r"Spotlight on the bias-variance trade-off", 60).shift(UP * 0.8)
        subtitle = T(r"Why more data is not always better", 40, GREY_A).next_to(title, DOWN, buff=0.4)
        byline = T(r"From the blog post by Jean Czerlinski Whitmore Ortega", 32, GREY_B).next_to(
            subtitle, DOWN, buff=0.9)
        with self.voiceover("Spotlight on the bias-variance trade-off. Why more data is not always better."):
            self.play(Write(title), run_time=2)
            self.play(FadeIn(subtitle), FadeIn(byline))
        self.wait(1)


class MoreData(BlogScene):
    def build(self):
        self.slide_title("Is more data always better?")
        cell = 0.42

        def grid(rows, cols):
            return VGroup(*[
                Square(cell, stroke_color=GREY_B, stroke_width=1.5, fill_color=TEST_COLOR, fill_opacity=0.35)
                .move_to([c * cell, -r * cell, 0])
                for r in range(rows) for c in range(cols)
            ])

        data = grid(4, 4).move_to(DOWN * 0.3)
        anchor = data.get_corner(UL)
        rows_lab = T("examples (rows)", 34).rotate(PI / 2).next_to(data, LEFT, buff=0.3)
        cols_lab = T("parameters (columns)", 34).next_to(data, UP, buff=0.3)
        with self.voiceover(
            "It seems obvious that more data is better. A model trained on more data should "
            "predict better, right? But <bookmark mark='two'/>more data can mean two different "
            "things. <bookmark mark='rows'/>More examples: more rows. Or "
            "<bookmark mark='cols'/>more parameters: more columns."
        ):
            self.play(FadeIn(data, lag_ratio=0.02))
            self.wait_until_bookmark("two")
            self.play(FadeIn(rows_lab), FadeIn(cols_lab))
            self.wait_until_bookmark("rows")
            taller = grid(8, 4).move_to(anchor, aligned_edge=UL)
            self.play(Transform(data, taller), rows_lab.animate.next_to(taller, LEFT, buff=0.3), run_time=1.2)
            self.wait_until_bookmark("cols")
            wider = grid(8, 12).move_to(anchor, aligned_edge=UL)
            self.play(Transform(data, wider), cols_lab.animate.next_to(wider, UP, buff=0.3), run_time=1.2)

        claim = T(r"Using \emph{every} parameter is usually not best.", 38, HIGHLIGHT).to_edge(DOWN, buff=0.5)
        with self.voiceover(
            "And for decades, we've known that using every parameter you can get is usually not "
            "the best choice. There's a sweet spot somewhere in the middle. And it isn't just an "
            "empirical observation: there's a theory that explains why."
        ):
            self.play(Write(claim))
        self.wait(0.5)


class Roadmap(BlogScene):
    def build(self):
        self.slide_title("The plan")
        top, boxes, links = pyramid(
            r"To predict new data, use only the parameters you need:\\"
            r"too few $\to$ bias, too many $\to$ sampling variance.",
            [("Fit vs. predict", r"more parameters\\always fit better"),
             ("Two errors", r"bias and\\sampling variance"),
             ("Spotlight", r"a picture\\of both"),
             ("Beyond", r"big models\\break the rule")])
        with self.voiceover(
            "Here's the punchline first. <bookmark mark='top'/>To predict new data, a model should "
            "use only the parameters it needs. Too few, and it's biased. Too many, and it chases "
            "the quirks of its particular sample. That's sampling variance."
        ):
            self.wait_until_bookmark("top")
            self.play(Create(top[0]), Write(top[1]), run_time=2)
        with self.voiceover(
            "We'll get there in four steps. <bookmark mark='b0'/>Fitting versus predicting. "
            "<bookmark mark='b1'/>The two kinds of error. <bookmark mark='b2'/>A spotlight that "
            "shows both. And <bookmark mark='b3'/>the puzzle that comes next."
        ):
            for i in range(4):
                self.wait_until_bookmark(f"b{i}")
                self.play(Create(links[i]), FadeIn(boxes[i], shift=DOWN * 0.2), run_time=0.7)
        self.wait(1)


# ---------------------------------------------------------------------------
# 4-5. Fitting vs predicting, on real data
# ---------------------------------------------------------------------------
def pixel_photo(n, size=3.6):
    """An n-by-n pixel 'photo' of a shaded sphere."""
    px = size / n
    squares = VGroup()
    for i in range(n):
        for j in range(n):
            x = -1.25 + 2.5 * (j + 0.5) / n
            y = 1.25 - 2.5 * (i + 0.5) / n
            r2 = x * x + y * y
            shade = np.sqrt(max(0.0, 1 - r2)) * (0.55 + 0.45 * (-0.5 * x + 0.6 * y + 0.6)) if r2 < 1 else 0.06
            color = interpolate_color(BLACK, BLUE_B, min(1.0, max(0.0, shade)))
            squares.add(Square(px, stroke_width=0, fill_color=color, fill_opacity=1)
                        .move_to([(j + 0.5) * px - size / 2, size / 2 - (i + 0.5) * px, 0]))
    return squares


class Fitting(BlogScene):
    def build(self):
        self.slide_title("Fitting: more parameters always help")
        photo = pixel_photo(2).shift(DOWN * 0.4)
        label = T(r"2 $\times$ 2 pixels", 36).next_to(photo, DOWN)
        with self.voiceover(
            "First, fitting. More parameters always fit a data set better, just like more pixels "
            "always make a photo more realistic. <bookmark mark='p4'/>Four by four. "
            "<bookmark mark='p8'/>Eight by eight. <bookmark mark='p32'/>Thirty-two by thirty-two."
        ):
            self.play(FadeIn(photo), FadeIn(label))
            for n, mark in [(4, "p4"), (8, "p8"), (32, "p32")]:
                self.wait_until_bookmark(mark)
                self.play(Transform(photo, pixel_photo(n).move_to(photo)),
                          Transform(label, T(f"{n} $\\times$ {n} pixels", 36).move_to(label)), run_time=0.8)
        self.play(FadeOut(photo, label))

        d = load_csv(DATA / "u_curve.csv")
        plot, ax = error_plot(self)
        setup = T(r"mtcars: train on 10 cars, test on the other 22,\\average over 1000 random samples",
                  32, GREY_A).move_to(ax.c2p(6.5, 13))
        train = self.dots(ax, d["params"], d["train"], TRAIN_COLOR)
        legend = self.legend(("training error", TRAIN_COLOR)).move_to(ax.c2p(8.5, 9))
        with self.voiceover(
            "Here's the same thing with real data: predicting cars' fuel efficiency from the classic "
            "mtcars data set, using 10 cars to train. As we give the model more parameters, "
            "<bookmark mark='dots'/>its error on those 10 training cars keeps falling."
        ) as tracker:
            self.play(Create(plot), FadeIn(setup))
            self.wait_until_bookmark("dots")
            self.play(LaggedStart(*[GrowFromCenter(p) for p in train], lag_ratio=0.3), FadeIn(legend),
                      run_time=max(1, tracker.get_remaining_duration()))

        line = DashedLine(ax.c2p(THRESHOLD, 0), ax.c2p(THRESHOLD, Y_CAP), color=RED)
        th_lab = T(r"parameters $=$ training cars", 32, RED).next_to(ax.c2p(THRESHOLD, Y_CAP), LEFT, buff=0.2)
        with self.voiceover(
            "At <bookmark mark='ten'/>10 parameters, it hits zero. With as many parameters as "
            "training examples, the model can pass exactly through every one of them. That's "
            "called the interpolation threshold. Add more parameters, and there's nothing left to "
            "improve: the error is already zero."
        ):
            self.wait_until_bookmark("ten")
            self.play(Indicate(train[-1], color=HIGHLIGHT, scale_factor=2.5))
            self.slide_title("The interpolation threshold")
            self.play(FadeOut(setup), Create(line), FadeIn(th_lab))
        self.wait(0.5)


class Predicting(BlogScene):
    def build(self):
        d = load_csv(DATA / "u_curve.csv")
        s = load_csv(DATA / "u_curve_samples.csv")
        self.slide_title("Predicting: the U-shaped curve")
        plot, ax = error_plot(self)
        train = self.dots(ax, d["params"], d["train"], TRAIN_COLOR).set_opacity(0.5)
        line = DashedLine(ax.c2p(THRESHOLD, 0), ax.c2p(THRESHOLD, Y_CAP), color=RED, stroke_opacity=0.6)
        test = self.dots(ax, d["params"], d["test"], TEST_COLOR, y_cap=Y_CAP)
        arrow = self.off_chart(test[-1], TEST_COLOR)
        legend = self.legend(("training error", TRAIN_COLOR), ("test error", TEST_COLOR)).move_to(ax.c2p(3.3, 13))
        self.add(plot, train, line, legend[0])
        with self.voiceover(
            "But we don't build models to fit cars we already know. We want to predict new ones. "
            "So test each model on the other 22 cars. <bookmark mark='test'/>Test error falls at "
            "first, then turns around and climbs, faster and faster as we approach the "
            "interpolation threshold."
        ) as tracker:
            self.wait_until_bookmark("test")
            self.play(FadeIn(legend[1]), LaggedStart(*[GrowFromCenter(p) for p in test], lag_ratio=0.35),
                      run_time=max(1, tracker.get_remaining_duration() - 0.5))
            self.play(GrowArrow(arrow), run_time=0.5)

        sweet = Arrow(ax.c2p(4, 9), ax.c2p(4, 4.6), buff=0.1, color=HIGHLIGHT, stroke_width=6)
        sweet_lab = T("sweet spot", 36, HIGHLIGHT).next_to(sweet, UP, buff=0.1)
        with self.voiceover(
            "The best prediction is at four parameters, the <bookmark mark='sweet'/>sweet spot, "
            "well short of using everything. That's the U-shaped curve of the bias-variance trade-off."
        ):
            self.wait_until_bookmark("sweet")
            self.play(GrowArrow(sweet), FadeIn(sweet_lab))

        spread = VGroup(*[
            Dot(ax.c2p(p + np.random.default_rng(int(i)).uniform(-0.18, 0.18), min(e, Y_CAP)),
                radius=0.045, color=TEST_COLOR).set_opacity(0.45)
            for i, (p, e) in enumerate(zip(s["params"], s["test"]))
        ])
        with self.voiceover(
            "Where does the climb come from? Each test-error dot is an average over a thousand "
            "random samples of 10 training cars. <bookmark mark='spread'/>Here are forty of those "
            "samples at each size. With a few parameters, it hardly matters which cars we drew. "
            "Near the threshold, it matters enormously: the same model, fit to a different sample, "
            "makes wildly different predictions. That spread has a name: sampling variance."
        ):
            self.wait_until_bookmark("spread")
            self.slide_title("Same model size, different samples")
            self.play(FadeOut(sweet, sweet_lab), test.animate.set_opacity(0.3),
                      LaggedStart(*[FadeIn(p) for p in spread], lag_ratio=0.004), run_time=3)
        self.wait(0.5)


# ---------------------------------------------------------------------------
# 6-7. The spotlight analogy, in 3D
# ---------------------------------------------------------------------------
SPHERE_CENTER = np.array([0.4, 0.5, 2.2])
CEILING = 4.2


def shadow_of(light, center=SPHERE_CENTER):
    """Where the sphere's center projects onto the floor (z = 0) from a point light."""
    t = light[2] / (light[2] - center[2])
    return light + t * (center - light)


def lights(n, seed, spread=1.6):
    rng = np.random.default_rng(seed)
    xy = SPHERE_CENTER[:2] + rng.normal(0, spread / 2, (n, 2))
    return [np.array([x, y, CEILING]) for x, y in xy]


def floor_grid():
    return NumberPlane(x_range=[-4, 4, 1], y_range=[-3, 3, 1], x_length=8, y_length=6,
                       background_line_style={"stroke_color": GREY_C, "stroke_opacity": 0.5},
                       axis_config={"stroke_opacity": 0})


def floor_dot(point, color, radius=0.13):
    return Circle(radius=radius, color=color, fill_color=color, fill_opacity=0.9, stroke_width=0).move_to(point)


class SpotlightBase(BlogScene3D):
    def setup_world(self):
        self.set_camera_orientation(phi=62 * DEGREES, theta=-55 * DEGREES, zoom=1.05, frame_center=[0.3, 0.3, 1.3])
        floor = floor_grid()
        floor_fill = Rectangle(width=8, height=6, stroke_width=0, fill_color=GREY_E, fill_opacity=0.6)
        sphere = Sphere(center=SPHERE_CENTER, radius=0.32, resolution=(18, 18))
        sphere.set_color(TRUTH_COLOR)
        return VGroup(floor_fill, floor), sphere

    def caption(self, *lines, corner=DL):
        group = VGroup(*lines).arrange(DOWN, aligned_edge=LEFT, buff=0.15).to_corner(corner, buff=0.45)
        self.fix_in_frame(group)
        return group


class Spotlight(SpotlightBase):
    def build(self):
        floor, sphere = self.setup_world()
        title = self.slide_title("Two kinds of error")
        defs = VGroup(
            T(r"\textbf{Bias}: the \emph{best} model of this size vs.\ the truth", 34, BIAS_COLOR),
            T(r"\textbf{Sampling variance}: a model fit to \emph{one sample}\\"
              r"vs.\ that best model", 34, SHADOW_COLOR),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.5).next_to(title, DOWN, buff=0.8)
        self.fix_in_frame(defs)
        with self.voiceover(
            "Why does that happen? The classic explanation splits a model's error into two parts. "
            "<bookmark mark='bias'/>Bias: how far even the best possible model of this size is "
            "from the truth. And <bookmark mark='var'/>sampling variance: how far a model fit to "
            "one particular sample lands from that best model. Sampling variance is the harder one "
            "to picture, so here's an analogy."
        ):
            self.wait_until_bookmark("bias")
            self.play(FadeIn(defs[0], shift=RIGHT * 0.2))
            self.wait_until_bookmark("var")
            self.play(FadeIn(defs[1], shift=RIGHT * 0.2))
        self.play(FadeOut(defs))

        self.slide_title("A spotlight analogy")
        truth_cap = self.caption(T("sphere: the truth (3D)", 32, TRUTH_COLOR),
                                 T("floor: what the model can say (2D)", 32, GREY_A))
        with self.voiceover(
            "Suppose we're trying to locate a <bookmark mark='sphere'/>sphere floating in the air. "
            "Its true location has three dimensions. But our model can only describe positions "
            "<bookmark mark='floor'/>on the floor, in two dimensions. So any model's answer is "
            "just a shadow of the sphere."
        ):
            self.wait_until_bookmark("sphere")
            self.play(FadeIn(sphere), FadeIn(truth_cap[0]))
            self.wait_until_bookmark("floor")
            self.play(Create(floor), FadeIn(truth_cap[1]))
        self.begin_ambient_camera_rotation(rate=0.06)

        overhead = np.array([SPHERE_CENTER[0], SPHERE_CENTER[1], CEILING])
        best = shadow_of(overhead)
        lamp = Dot3D(overhead, radius=0.1, color=YELLOW)
        beam = DashedLine(overhead, best, color=YELLOW, stroke_opacity=0.7)
        best_dot = floor_dot(best, WHITE, 0.15)
        bias_line = Line(best, SPHERE_CENTER, color=BIAS_COLOR, stroke_width=7)
        best_cap = self.caption(T("white: the best shadow (best model)", 32),
                                T("red: its height = bias", 32, BIAS_COLOR), corner=DR)
        with self.voiceover(
            "The best model in this class is the shadow <bookmark mark='under'/>directly under the "
            "sphere, where a light straight overhead would put it. Even this best shadow is off by "
            "the sphere's <bookmark mark='height'/>height above the floor. That's the bias."
        ):
            self.wait_until_bookmark("under")
            self.play(FadeIn(lamp), Create(beam), FadeIn(best_dot), FadeIn(best_cap[0]))
            self.wait_until_bookmark("height")
            self.play(Create(bias_line), FadeIn(best_cap[1]))
        self.play(FadeOut(beam), lamp.animate.set_opacity(0.3))

        spots = lights(12, seed=3)
        lamps = VGroup(*[Dot3D(L, radius=0.07, color=YELLOW) for L in spots])
        beams = VGroup(*[DashedLine(L, shadow_of(L), color=YELLOW, stroke_opacity=0.35, stroke_width=2) for L in spots])
        shadows = VGroup(*[floor_dot(shadow_of(L), SHADOW_COLOR, 0.1) for L in spots])
        spread = Circle(radius=np.sqrt(np.mean([np.sum((shadow_of(L)[:2] - best[:2]) ** 2) for L in spots])),
                        color=SHADOW_COLOR, stroke_width=3).move_to(best)
        var_cap = self.caption(T("yellow: one sample of data = one spotlight", 32, YELLOW),
                               T("orange: their shadows = fitted models", 32, SHADOW_COLOR))
        with self.voiceover(
            "But we never get that perfect overhead light. Instead, <bookmark mark='spots'/>every "
            "sample of data is a spotlight mounted somewhere else on the ceiling, and each one casts "
            "its own shadow: the model we'd fit to that sample. <bookmark mark='spread'/>The "
            "spread of those shadows around the best one is the sampling variance."
        ):
            self.play(FadeOut(truth_cap))
            self.wait_until_bookmark("spots")
            self.play(FadeIn(var_cap))
            self.play(LaggedStart(*[AnimationGroup(FadeIn(l), Create(b), FadeIn(s))
                                    for l, b, s in zip(lamps, beams, shadows)], lag_ratio=0.25), run_time=4)
            self.wait_until_bookmark("spread")
            self.play(Create(spread))

        one = shadow_of(spots[2])
        err_line = Line(one, SPHERE_CENTER, color=WHITE, stroke_width=5)
        var_line = Line(best, one, color=SHADOW_COLOR, stroke_width=7)
        formula = MathTex(r"\text{Error}^2 = \text{bias}^2 + \text{variance}", font_size=52).to_edge(DOWN, buff=0.5)
        self.fix_in_frame(formula)
        with self.voiceover(
            "Take one fitted model. Its total error is the distance from <bookmark mark='err'/>its "
            "shadow to the sphere. That's the hypotenuse of a right triangle: the bias straight up, "
            "and the <bookmark mark='var'/>sampling error along the floor. So, by Pythagoras, "
            "<bookmark mark='f'/>error squared equals bias squared plus variance. That ignores "
            "noise in the new data itself, which adds one more term in the usual formula."
        ):
            self.play(FadeOut(var_cap, best_cap), beams.animate.set_opacity(0.12))
            self.wait_until_bookmark("err")
            self.play(Create(err_line))
            self.wait_until_bookmark("var")
            self.play(Create(var_line))
            self.wait_until_bookmark("f")
            self.play(Write(formula))
        self.wait(1)
        self.stop_ambient_camera_rotation()


class Dimensions(SpotlightBase):
    LINE_Y = -1.0  # the 1D model class: positions along this east-west line only

    def build(self):
        floor, sphere = self.setup_world()
        spots = lights(12, seed=3)
        shadows2d = [shadow_of(L) for L in spots]
        best = np.array([SPHERE_CENTER[0], SPHERE_CENTER[1], 0])
        best_dot = floor_dot(best, WHITE, 0.15)
        bias_line = Line(best, SPHERE_CENTER, color=BIAS_COLOR, stroke_width=7)
        shadow_dots = VGroup(*[floor_dot(p, SHADOW_COLOR, 0.1) for p in shadows2d])
        self.add(floor, sphere, best_dot, bias_line, shadow_dots)
        self.begin_ambient_camera_rotation(rate=0.05)

        self.slide_title("Too few dimensions")
        rail = Line([-4, self.LINE_Y, 0], [4, self.LINE_Y, 0], color=GREEN, stroke_width=6)
        best1 = np.array([SPHERE_CENTER[0], self.LINE_Y, 0])
        on_line = VGroup(*[floor_dot([p[0], self.LINE_Y, 0], SHADOW_COLOR, 0.1) for p in shadows2d])
        bias1 = Line(best1, SPHERE_CENTER, color=BIAS_COLOR, stroke_width=7)
        cap = self.caption(T("model: one dimension (a line)", 32, GREEN),
                           T("bias: larger", 32, BIAS_COLOR), T("spread: smaller", 32, SHADOW_COLOR))
        with self.voiceover(
            "Now restrict the model even more: <bookmark mark='line'/>it can only say where along "
            "one line the sphere is, east-west only. The best answer is now the closest point on "
            "the line, <bookmark mark='bias'/>farther from the sphere, so bias goes up. But "
            "<bookmark mark='snap'/>every shadow is forced onto the same line, so they can't scatter "
            "as much, and sampling variance goes down. Is that a better model? It depends on which "
            "effect is bigger."
        ):
            self.wait_until_bookmark("line")
            self.play(Create(rail), FadeIn(cap[0]))
            self.wait_until_bookmark("bias")
            self.play(Transform(best_dot, floor_dot(best1, WHITE, 0.15)), Transform(bias_line, bias1), FadeIn(cap[1]))
            self.wait_until_bookmark("snap")
            self.play(Transform(shadow_dots, on_line), FadeIn(cap[2]), run_time=1.5)
        self.play(FadeOut(cap))

        self.slide_title("Too many dimensions")
        rng = np.random.default_rng(7)
        # A 3D model can put its estimate anywhere, so the best model sits on the sphere itself
        # (no bias), but the estimates scatter in height too, and more widely.
        cloud = VGroup(*[
            Dot3D(SPHERE_CENTER + rng.normal(0, [0.75, 0.75, 0.75]), radius=0.07, color=SHADOW_COLOR)
            for _ in range(24)
        ])
        cap = self.caption(T("model: three dimensions", 32),
                           T("bias: zero", 32, BIAS_COLOR), T("spread: larger", 32, SHADOW_COLOR))
        extra = T(r"4 or 5 dimensions: still no bias,\\but noise casts shadows in the extra ones too",
                  32, GREY_A).to_corner(DR, buff=0.45)
        self.fix_in_frame(extra)
        with self.voiceover(
            "Go the other way. <bookmark mark='up'/>Let the model estimate height as well. Now the "
            "best model sits right on the sphere: <bookmark mark='zero'/>zero bias. But with three "
            "numbers to estimate from noisy data, <bookmark mark='cloud'/>the estimates scatter in "
            "every direction, including up and down. More variance. "
            "<bookmark mark='more'/>Add a fourth or fifth dimension, and bias stays at zero, but "
            "noisy data casts shadows in those extra dimensions too, and the variance keeps growing."
        ):
            self.play(FadeOut(rail), FadeOut(shadow_dots))
            self.wait_until_bookmark("up")
            self.play(FadeIn(cap[0]))
            self.wait_until_bookmark("zero")
            self.play(FadeOut(bias_line), best_dot.animate.move_to(SPHERE_CENTER).set_opacity(0), FadeIn(cap[1]))
            self.wait_until_bookmark("cloud")
            self.play(LaggedStart(*[FadeIn(c, scale=0.5) for c in cloud], lag_ratio=0.08), FadeIn(cap[2]),
                      run_time=2.5)
            self.wait_until_bookmark("more")
            self.play(FadeIn(extra))
        self.wait(1)
        self.stop_ambient_camera_rotation()


# ---------------------------------------------------------------------------
# 8-9. Summary and the cliffhanger
# ---------------------------------------------------------------------------
class Summary(BlogScene):
    def build(self):
        d = load_csv(DATA / "u_curve.csv")
        self.slide_title("The bias-variance trade-off")
        plot, ax = error_plot(self)
        test = self.dots(ax, d["params"], d["test"], TEST_COLOR, y_cap=Y_CAP)
        train = self.dots(ax, d["params"], d["train"], TRAIN_COLOR)
        left = T(r"too few parameters:\\bias", 34, BIAS_COLOR).move_to(ax.c2p(2.6, 11))
        right = T(r"too many:\\sampling variance", 34, SHADOW_COLOR).move_to(ax.c2p(7.6, 11))
        sweet = T("happy middle", 34, HIGHLIGHT).next_to(test[2], DOWN, buff=0.3)
        quote = T(r"``Samples of data are spotlights on reality,\\"
                  r"and we interpret the shadows on our model parameters.''", 32, GREY_A).to_edge(DOWN, buff=0.15)
        self.play(FadeIn(plot), FadeIn(test), FadeIn(train))
        with self.voiceover(
            "So here's the trade-off. Samples of data are spotlights on reality, and we interpret "
            "their shadows with our model's parameters. With <bookmark mark='l'/>too few parameters, "
            "even the best model with the best data is far from reality: bias. With "
            "<bookmark mark='r'/>too many, the many-sided shadows from different spotlights just "
            "confuse us: sampling variance. The best model uses exactly the parameters it needs. "
            "Strive for the <bookmark mark='m'/>happy middle."
        ):
            self.play(plot.animate.shift(UP * 0.4), test.animate.shift(UP * 0.4), train.animate.shift(UP * 0.4))
            for m in (left, right, sweet):
                m.shift(UP * 0.4)
            self.play(FadeIn(quote))
            self.wait_until_bookmark("l")
            self.play(FadeIn(left))
            self.wait_until_bookmark("r")
            self.play(FadeIn(right))
            self.wait_until_bookmark("m")
            self.play(FadeIn(sweet), Indicate(test[2], color=HIGHLIGHT, scale_factor=2))
        self.wait(0.5)


class Beyond(BlogScene):
    def build(self):
        d = load_csv(DATA / "u_curve.csv")
        self.slide_title("But\\dots")
        plot = self.error_axes(31, Y_CAP, 5, 4, y_title="Error (mpg)")
        ax = plot[0]
        test = self.dots(ax, d["params"], d["test"], TEST_COLOR, y_cap=Y_CAP, radius=0.07)
        line = DashedLine(ax.c2p(THRESHOLD, 0), ax.c2p(THRESHOLD, Y_CAP), color=RED)
        region = Rectangle(width=ax.c2p(30.5, 0)[0] - ax.c2p(THRESHOLD, 0)[0], height=ax.y_length,
                           stroke_width=0, fill_color=HIGHLIGHT, fill_opacity=0.08)
        region.move_to(ax.c2p((THRESHOLD + 30.5) / 2, Y_CAP / 2))
        q = T("?", 120, HIGHLIGHT).move_to(region)
        far = T(r"millions of parameters\\$\longrightarrow$", 34, HIGHLIGHT).next_to(q, DOWN, buff=0.2)
        with self.voiceover(
            "But here's the puzzle. Deep learning models have millions of parameters, far more "
            "than their training examples, and yet they predict well. How is that possible? "
            "It turns out the bias-variance trade-off is incomplete. <bookmark mark='far'/>It never "
            "looked at what happens far past the interpolation threshold."
        ):
            self.play(FadeIn(plot), FadeIn(test), Create(line))
            self.wait_until_bookmark("far")
            self.play(FadeIn(region), Write(q), FadeIn(far))
        with self.voiceover("That's the next video."):
            self.play(Indicate(q, color=HIGHLIGHT, scale_factor=1.3))

        self.play(FadeOut(plot, test, line, region, q, far))
        credits = VGroup(
            T(r"Spotlight code: \texttt{jsfiddle.net/jeanimal/8b7txh40}", 34),
            T(r"Data experiments: \texttt{github.com/jeanimal/farewell\_bias\_variance}", 34),
            T(r"Hastie, Tibshirani \& Friedman, \emph{The Elements of Statistical Learning}", 30, GREY_A),
            T(r"Belkin, Hsu, Ma \& Mandal (2019), \emph{Reconciling modern machine learning}\\"
              r"\emph{practice and the bias-variance trade-off}", 30, GREY_A),
        ).arrange(DOWN, buff=0.45)
        with self.voiceover(
            "The spotlight code and the data experiments are on my GitHub. The ideas come from "
            "Hastie, Tibshirani, and Friedman's Elements of Statistical Learning, and from Belkin "
            "and colleagues. Thanks for watching."
        ):
            self.slide_title("Try it yourself")
            self.play(FadeIn(credits, lag_ratio=0.3))
        self.wait(1)


SCENE_ORDER = [Title, MoreData, Roadmap, Fitting, Predicting, Spotlight, Dimensions, Summary, Beyond]
