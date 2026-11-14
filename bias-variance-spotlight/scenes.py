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
                          T, end_card, load_csv, pyramid)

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
class MoreData(BlogScene):
    def build(self):
        self.slide_title("Is more data always better?")
        cell = 0.34

        def grid(rows, cols):
            return VGroup(*[
                Square(cell, stroke_color=GREY_B, stroke_width=1.5, fill_color=TEST_COLOR, fill_opacity=0.35)
                .move_to([c * cell, -r * cell, 0])
                for r in range(rows) for c in range(cols)
            ])

        data = grid(4, 4).move_to(UP * 0.9 + LEFT * 1.4)
        anchor = data.get_corner(UL)
        rows_lab = T("examples (rows)", 34).rotate(PI / 2).next_to(data, LEFT, buff=0.3, aligned_edge=UP)
        cols_lab = T("parameters (columns)", 34).next_to(data, UP, buff=0.3, aligned_edge=LEFT)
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
            self.play(Transform(data, taller), rows_lab.animate.next_to(taller, LEFT, buff=0.3, aligned_edge=UP), run_time=1.2)
            self.wait_until_bookmark("cols")
            wider = grid(8, 12).move_to(anchor, aligned_edge=UL)
            self.play(Transform(data, wider), cols_lab.animate.next_to(wider, UP, buff=0.3, aligned_edge=LEFT), run_time=1.2)

        claim = T(r"Using \emph{every} parameter is usually not best.", 38, HIGHLIGHT).move_to(DOWN * 2.15)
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


# The look of the analogy, in one place: small cone-shaped lamps; each lamp casts the ball's true
# shadow (Manim has no lighting, so we compute it); a solid dot at the shadow's center is the
# model's estimate, which errors are measured from.
SPHERE_RADIUS = 0.18
OVERHEAD = np.array([SPHERE_CENTER[0], SPHERE_CENTER[1], CEILING])
SHADOW_OPACITY = 0.22
ESTIMATE_RADIUS = 0.07


def lamp(position, target=SPHERE_CENTER, size=0.09):
    """A small yellow cone at `position`, its wide end aimed at `target`."""
    direction = (target - position) / np.linalg.norm(target - position)
    # Manim's Cone has its apex at the origin and its base opposite `direction`, so pointing the
    # apex away from the target leaves the base facing it.
    cone = Cone(base_radius=size, height=size * 2.2, direction=-direction, show_base=True,
                fill_color=YELLOW, fill_opacity=1, stroke_width=0, resolution=(1, 12))
    return cone.shift(position - cone.get_center())


def shadow_outline(light, center=SPHERE_CENTER, radius=SPHERE_RADIUS, n=64):
    """The ball's exact shadow on the floor from a point light: the sphere's silhouette circle
    (as seen from the light), projected through the light onto z = 0. It's an ellipse."""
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
        q = light + light[2] / (light[2] - p[2]) * (p - light)
        pts.append([q[0], q[1], 0.004])  # a hair above the floor to avoid flicker
    return pts


def cast(light, color=SHADOW_COLOR, opacity=SHADOW_OPACITY, show_dot=False):
    """A lamp's shadow of the ball, as VGroup(patch, dot). The dot marks the shadow's center (the
    model's estimate). It's hidden unless show_dot: it only appears when something is measured."""
    patch = Polygon(*shadow_outline(light), stroke_width=0, fill_color=color, fill_opacity=opacity)
    dot = floor_dot(shadow_of(light), color, ESTIMATE_RADIUS)
    if not show_dot:
        dot.set_fill(opacity=0)
    return VGroup(patch, dot)


def show_dots(*casts):
    """Animations that reveal the center dots of the given casts."""
    return [c[1].animate.set_fill(opacity=0.95) for c in casts]


def hide_dots(*casts):
    return [c[1].animate.set_fill(opacity=0) for c in casts]


def best_cast():
    """The shadow straight under the ball: the best model in the class. No dot: the red bias line
    starts at its center."""
    return cast(OVERHEAD, WHITE, 0.45)


class SpotlightBase(BlogScene3D):
    ROTATION_RATE = 0.03  # slow, so labels stay readable

    def setup_world(self):
        self.set_camera_orientation(phi=62 * DEGREES, theta=-55 * DEGREES, zoom=1.05, frame_center=[0.3, 0.3, 1.3])
        floor = floor_grid()
        floor_fill = Rectangle(width=8, height=6, stroke_width=0, fill_color=GREY_E, fill_opacity=0.6)
        sphere = Sphere(center=SPHERE_CENTER, radius=SPHERE_RADIUS, resolution=(18, 18))
        sphere.set_color(TRUTH_COLOR)
        return VGroup(floor_fill, floor), sphere

    def tag(self, text, point, color=WHITE, size=32):
        """A label placed in the 3D scene next to what it names, always facing the camera."""
        label = T(text, size, color)
        label.add_background_rectangle(opacity=0.55, buff=0.06)
        label.move_to(point)
        self.add_fixed_orientation_mobjects(label)
        self.remove(label)  # added again by the FadeIn that shows it
        return label

    def note(self, *lines):
        """Flat text under the title (above the caption-safe zone), for formulas and asides."""
        group = VGroup(*lines).arrange(DOWN, aligned_edge=LEFT, buff=0.15).to_corner(UL, buff=0.4).shift(DOWN * 0.75)
        group.add_to_back(BackgroundRectangle(group, fill_opacity=0.8, buff=0.15))
        self.fix_in_frame(group)
        return group


class Spotlight(SpotlightBase):
    def build(self):
        floor, sphere = self.setup_world()
        title = self.slide_title("Two kinds of error")
        defs = VGroup(
            T(r"\textbf{Bias}: the \emph{best} model with this many parameters\\vs.\ the truth", 34, BIAS_COLOR),
            T(r"\textbf{Sampling variance}: a model fit to \emph{one sample}\\"
              r"vs.\ that best model", 34, SHADOW_COLOR),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.5).next_to(title, DOWN, buff=0.8)
        self.fix_in_frame(defs)
        with self.voiceover(
            "Why does that happen? The classic explanation splits a model's error into two parts. "
            "<bookmark mark='bias'/>Bias: how far even the best possible model, with this many "
            "parameters, is from the truth. And <bookmark mark='var'/>sampling variance: how far a "
            "model fit to one particular sample lands from that best model. Sampling variance is "
            "the harder one to picture, so here's an analogy."
        ):
            self.wait_until_bookmark("bias")
            self.play(FadeIn(defs[0], shift=RIGHT * 0.2))
            self.wait_until_bookmark("var")
            self.play(FadeIn(defs[1], shift=RIGHT * 0.2))
        self.play(FadeOut(defs))

        self.slide_title("A spotlight analogy")
        truth_tag = self.tag("the truth (3D)", SPHERE_CENTER + np.array([1.5, 0, 0.35]), TRUTH_COLOR)
        floor_tag = self.tag("what the model can say (2D)", np.array([-2.0, -2.5, 0]), GREY_A)
        with self.voiceover(
            "Suppose we're trying to locate a <bookmark mark='sphere'/>sphere floating in the air. "
            "Its true location has three dimensions. But our model can only describe positions "
            "<bookmark mark='floor'/>on the floor, in two dimensions. So any model's answer is "
            "just a shadow of the sphere."
        ):
            self.wait_until_bookmark("sphere")
            self.play(FadeIn(sphere), FadeIn(truth_tag))
            self.wait_until_bookmark("floor")
            self.play(Create(floor), FadeIn(floor_tag))
        self.begin_ambient_camera_rotation(rate=self.ROTATION_RATE)

        overhead = np.array([SPHERE_CENTER[0], SPHERE_CENTER[1], CEILING])
        best = shadow_of(overhead)
        top_lamp = lamp(overhead)
        beam = DashedLine(overhead, best, color=YELLOW, stroke_opacity=0.7)
        best_dot = best_cast()
        bias_line = Line(best, SPHERE_CENTER, color=BIAS_COLOR, stroke_width=7)
        best_tag = self.tag("best model", best + np.array([-1.3, -0.8, 0]))
        bias_tag = self.tag("bias", (best + SPHERE_CENTER) / 2 + np.array([0.0, 0, 0.55]) + np.array([0.45, 0.45, 0]),
                            BIAS_COLOR)
        with self.voiceover(
            "The best model in this class is the shadow <bookmark mark='under'/>directly under the "
            "sphere, where a light straight overhead would put it. Even this best shadow is off by "
            "the sphere's <bookmark mark='height'/>height above the floor. That's the bias."
        ):
            self.wait_until_bookmark("under")
            self.play(FadeOut(floor_tag), FadeIn(top_lamp), Create(beam), FadeIn(best_dot), FadeIn(best_tag))
            self.wait_until_bookmark("height")
            self.play(Create(bias_line), FadeIn(bias_tag))
        self.play(FadeOut(beam, truth_tag), top_lamp.animate.set_opacity(0.3))

        spots = lights(12, seed=3)
        lamps = VGroup(*[lamp(L) for L in spots])
        beams = VGroup(*[DashedLine(L, shadow_of(L), color=YELLOW, stroke_opacity=0.35, stroke_width=2) for L in spots])
        shadows = VGroup(*[cast(L) for L in spots])
        radius = np.sqrt(np.mean([np.sum((shadow_of(L)[:2] - best[:2]) ** 2) for L in spots]))
        spread = Circle(radius=radius, color=SHADOW_COLOR, stroke_width=3).move_to(best)
        # Label the spotlight farthest from the overhead one, so its label stands clear of the rest.
        k = int(np.argmax([np.linalg.norm(L[:2] - overhead[:2]) for L in spots]))
        lamp_tag = self.tag("one data sample", spots[k] + np.array([0.0, 0, 0.45]), YELLOW)
        fit_tag = self.tag("its fitted model", shadow_of(spots[k]) + 0.5 * (shadow_of(spots[k]) - best)
                           + np.array([0, -0.3, 0]), SHADOW_COLOR)
        spread_tag = self.tag("spread: sampling variance", best + np.array([radius + 0.2, -radius - 0.35, 0]),
                              SHADOW_COLOR)
        with self.voiceover(
            "But we never get that perfect overhead light. Instead, <bookmark mark='spots'/>every "
            "sample of data is a spotlight mounted somewhere else on the ceiling, and each one casts "
            "its own shadow: <bookmark mark='fit'/>the model we'd fit to that sample. "
            "<bookmark mark='spread'/>Mark each shadow by its center. The spread of those centers "
            "around the best one is the sampling variance."
        ):
            self.wait_until_bookmark("spots")
            self.play(LaggedStart(*[AnimationGroup(FadeIn(l), Create(b), FadeIn(s))
                                    for l, b, s in zip(lamps, beams, shadows)], lag_ratio=0.25), run_time=3.5)
            self.play(FadeIn(lamp_tag))
            self.wait_until_bookmark("fit")
            self.play(FadeIn(fit_tag), Indicate(shadows[k], color=WHITE, scale_factor=2))
            self.wait_until_bookmark("spread")
            self.play(FadeOut(lamp_tag, fit_tag, best_tag), *show_dots(*shadows))
            self.play(Create(spread), FadeIn(spread_tag))

        # Use the shadow farthest from the best one, so the triangle's sides are easy to tell apart.
        j = int(np.argmax([np.linalg.norm(shadow_of(L) - best) for L in spots]))
        one = shadow_of(spots[j])
        away = (one - best) / np.linalg.norm(one - best)
        err_line = Line(one, SPHERE_CENTER, color=WHITE, stroke_width=5)
        var_line = Line(best, one, color=SHADOW_COLOR, stroke_width=7)
        err_tag = self.tag("total error", (one + SPHERE_CENTER) / 2 + 0.8 * away + np.array([0, 0, 0.2]))
        samp_tag = self.tag("sampling error", (best + one) / 2 + np.array([-away[1], away[0], 0]) * 0.5,
                            SHADOW_COLOR)
        lines = self.note(
            MathTex(r"\text{Error}^2 = \text{bias}^2 + (\text{sampling error})^2", font_size=44),
            MathTex(r"\text{average over samples:}\;\; \overline{\text{Error}^2} = \text{bias}^2 + \text{variance}",
                    font_size=40),
            MathTex(r"\text{variance} = (\text{std.\ dev.\ of sampling error})^2", font_size=36, color=SHADOW_COLOR),
        )
        with self.voiceover(
            "Take one fitted model. Its total error is the distance from <bookmark mark='err'/>its "
            "shadow to the sphere: the long side of a right triangle. One short side is the bias, "
            "straight up. The other is <bookmark mark='samp'/>this model's sampling error, along "
            "the floor. By Pythagoras, <bookmark mark='f1'/>error squared equals bias squared plus "
            "sampling error squared. Now average over all the spotlights. "
            "<bookmark mark='f2'/>The typical length of that orange line is its standard deviation, "
            "and variance is just that standard deviation, squared. <bookmark mark='f3'/>So on "
            "average, error squared equals bias squared plus variance. That leaves out noise in the "
            "new data itself, which adds one more term in the usual formula."
        ):
            others = [c for i, c in enumerate(shadows) if i != j]
            self.play(FadeOut(spread_tag), beams.animate.set_opacity(0.12), *hide_dots(*others))
            self.wait_until_bookmark("err")
            self.play(Create(err_line), FadeIn(err_tag))
            self.wait_until_bookmark("samp")
            self.play(Create(var_line), FadeIn(samp_tag))
            self.wait_until_bookmark("f1")
            self.play(FadeIn(lines[0]), Write(lines[1]))
            self.wait_until_bookmark("f2")
            self.play(FadeIn(lines[3]))
            self.wait_until_bookmark("f3")
            self.play(FadeIn(lines[2]))
        self.wait(1)
        self.stop_ambient_camera_rotation()


class Dimensions(SpotlightBase):
    LINE_Y = -1.0  # the 1D model class: positions along this east-west line only
    HOLD = 2.0     # seconds to hold each result so it sinks in

    def readout(self, *parts):
        """A colored summary like 'bias up, spread down', top right, flat on screen."""
        tex = MathTex(*[p for p, _ in parts], font_size=50)
        for i, (_, color) in enumerate(parts):
            tex[i].set_color(color)
        box = VGroup(BackgroundRectangle(tex, fill_opacity=0.8, buff=0.18), tex)
        box.to_corner(UR, buff=0.4).shift(DOWN * 0.8)
        self.fix_in_frame(box)
        return box

    def build(self):
        floor, sphere = self.setup_world()
        spots = lights(12, seed=3)
        centers = [shadow_of(L) for L in spots]
        best = np.array([SPHERE_CENTER[0], SPHERE_CENTER[1], 0])
        best_mark = best_cast()
        bias_line = Line(best, SPHERE_CENTER, color=BIAS_COLOR, stroke_width=7)
        shadows = VGroup(*[cast(L) for L in spots])
        self.add(floor, sphere, best_mark, bias_line, shadows)
        self.begin_ambient_camera_rotation(rate=self.ROTATION_RATE)

        # Hand off from shadows to estimates: keep just each shadow's center.
        self.slide_title("From shadows to estimates")
        dots = VGroup(*[floor_dot(c, SHADOW_COLOR, ESTIMATE_RADIUS) for c in centers])
        r2 = np.sqrt(np.mean([np.sum((c[:2] - best[:2]) ** 2) for c in centers]))
        spread2 = Circle(radius=r2, color=SHADOW_COLOR, stroke_width=3).move_to(best)
        with self.voiceover(
            "To compare models, keep just the center of each shadow: <bookmark mark='dots'/>that "
            "point is the model's estimate. <bookmark mark='circle'/>And this circle shows how far "
            "the estimates typically spread."
        ):
            self.wait_until_bookmark("dots")
            self.play(*[FadeTransform(sh, d) for sh, d in zip(shadows, dots)], run_time=1.5)
            self.wait_until_bookmark("circle")
            self.play(Create(spread2))
        self.wait(0.5)

        # Too few: a one-line model.
        self.slide_title("Too few dimensions")
        rail = Line([-4, self.LINE_Y, 0], [4, self.LINE_Y, 0], color=GREEN, stroke_width=6)
        best1 = np.array([SPHERE_CENTER[0], self.LINE_Y, 0])
        on_line = [np.array([c[0], self.LINE_Y, 0]) for c in centers]
        r1 = np.sqrt(np.mean([(c[0] - best1[0]) ** 2 for c in on_line]))
        spread1 = Circle(radius=r1, color=SHADOW_COLOR, stroke_width=4).move_to(best1)
        old_bias = DashedLine(best, SPHERE_CENTER, color=BIAS_COLOR, stroke_opacity=0.45)
        rail_tag = self.tag("model: one line (east-west only)", np.array([-2.4, self.LINE_Y - 0.55, 0]), GREEN)
        bias_tag = self.tag("bias: larger", (best1 + SPHERE_CENTER) / 2 + np.array([1.1, 0.3, 0.4]), BIAS_COLOR)
        spread_tag = self.tag("spread: smaller", best1 + np.array([r1 + 1.1, 0.35, 0]), SHADOW_COLOR)
        few = self.readout((r"\text{bias}\uparrow", BIAS_COLOR), (r"\qquad", WHITE),
                           (r"\text{spread}\downarrow", SHADOW_COLOR))
        with self.voiceover(
            "Now restrict the model even more: <bookmark mark='line'/>it can only say where along "
            "one line the sphere is, east-west only. The best answer is now the closest point on "
            "the line, <bookmark mark='bias'/>farther from the sphere. So bias goes up. "
            "<bookmark mark='snap'/>And every estimate is forced onto that line, so they can't "
            "scatter as much. <bookmark mark='spread'/>Compare the spread before and after: it "
            "shrinks. <bookmark mark='both'/>More bias, less variance. Is that a better model? It "
            "depends on which effect is bigger."
        ):
            self.wait_until_bookmark("line")
            self.play(Create(rail), FadeIn(rail_tag))
            self.wait_until_bookmark("bias")
            self.add(old_bias)
            self.play(Transform(best_mark, floor_dot(best1, WHITE, 0.09)),
                      Transform(bias_line, Line(best1, SPHERE_CENTER, color=BIAS_COLOR, stroke_width=7)),
                      FadeIn(bias_tag), run_time=1.5)
            self.wait_until_bookmark("snap")
            self.play(*[d.animate.move_to(p) for d, p in zip(dots, on_line)], run_time=1.5)
            self.wait_until_bookmark("spread")
            self.play(spread2.animate.set_stroke(opacity=0.3), Create(spread1), FadeIn(spread_tag), run_time=1.5)
            self.wait_until_bookmark("both")
            self.play(FadeIn(few))
        self.wait(self.HOLD)
        self.play(FadeOut(rail_tag, bias_tag, spread_tag, few))

        # Too many: back to the floor, then let the model estimate height too.
        self.slide_title("Too many dimensions")
        rng = np.random.default_rng(7)
        # A 3D model can put its estimate anywhere, so the best model sits on the sphere itself
        # (no bias), but the estimates scatter in height too, and more widely.
        cloud_pts = [SPHERE_CENTER + d for d in rng.normal(0, 1.0, (12, 3))]
        cloud_pts = [np.array([p[0], p[1], max(p[2], 0.25)]) for p in cloud_pts]
        r3 = np.sqrt(np.mean([np.sum((p - SPHERE_CENTER) ** 2) for p in cloud_pts]))
        shell = Sphere(center=SPHERE_CENTER, radius=r3, resolution=(18, 18))
        shell.set_color(SHADOW_COLOR).set_opacity(0.07)
        cloud = VGroup(*[Dot3D(p, radius=0.07, color=SHADOW_COLOR) for p in cloud_pts])
        model_note = self.note(T("model: three dimensions (it can float)", 32, GREY_A))
        zero_tag = self.tag("bias: zero", SPHERE_CENTER + np.array([0, 0, 0.75]), BIAS_COLOR)
        cloud_tag = self.tag("spread: larger, in every direction", SPHERE_CENTER + np.array([2.1, 0, -1.0]),
                             SHADOW_COLOR)
        many = self.readout((r"\text{bias} = 0", BIAS_COLOR), (r"\qquad", WHITE),
                            (r"\text{spread}\uparrow", SHADOW_COLOR))
        extra = self.note(T(r"4 or 5 dimensions: still no bias,\\but noise casts shadows in the extra ones too",
                            32, GREY_A))
        self.play(FadeOut(rail, spread1, old_bias),
                  Transform(best_mark, floor_dot(best, WHITE, 0.09)),
                  Transform(bias_line, Line(best, SPHERE_CENTER, color=BIAS_COLOR, stroke_width=7)),
                  *[d.animate.move_to(c) for d, c in zip(dots, centers)],
                  spread2.animate.set_stroke(opacity=1), run_time=1.5)
        with self.voiceover(
            "Now go the other way, starting again from the floor. <bookmark mark='up'/>Let the "
            "model estimate height as well. <bookmark mark='zero'/>The best model is now the truth "
            "itself, so the bias shrinks to zero. <bookmark mark='cloud'/>But with three numbers to "
            "estimate from noisy data, the estimates scatter in every direction, including up and "
            "down. <bookmark mark='spread'/>The spread grows. <bookmark mark='both'/>No bias, more "
            "variance. <bookmark mark='more'/>Add a fourth or fifth dimension, and bias stays at "
            "zero, but noise casts shadows in those extra dimensions too, and the variance keeps "
            "growing."
        ):
            self.wait_until_bookmark("up")
            self.play(FadeIn(model_note))
            self.wait_until_bookmark("zero")
            self.play(bias_line.animate.put_start_and_end_on(SPHERE_CENTER + np.array([0, 0, -0.02]), SPHERE_CENTER),
                      best_mark.animate.move_to(SPHERE_CENTER).set_opacity(0), FadeIn(zero_tag), run_time=1.5)
            self.wait_until_bookmark("cloud")
            self.play(*[ReplacementTransform(d, c) for d, c in zip(dots, cloud)], FadeIn(cloud_tag), run_time=2.5)
            self.wait_until_bookmark("spread")
            self.play(spread2.animate.set_stroke(opacity=0.3), FadeIn(shell), run_time=1.5)
            self.wait_until_bookmark("both")
            self.play(FadeIn(many))
            self.wait_until_bookmark("more")
            self.play(FadeOut(model_note), FadeIn(extra))
        self.wait(self.HOLD)
        self.stop_ambient_camera_rotation()


# ---------------------------------------------------------------------------
# 8-9. Summary and the cliffhanger
# ---------------------------------------------------------------------------
INSETS = Path(__file__).parent / "insets"


def inset(name, width=3.4, border=GREY_B):
    """One of the small spotlight pictures (rendered by render_insets.sh), with a thin frame."""
    img = ImageMobject(str(INSETS / f"{name}.png")).set_width(width)
    frame = SurroundingRectangle(img, buff=0, color=border, stroke_width=2)
    return Group(img, frame)


class Summary(BlogScene):
    """The U, split into bias^2 + variance + noise (a known-truth simulation; real data can't be
    split cleanly), with the two spotlight pictures pointing at its two ends."""

    CAP = 30

    def build(self):
        d = load_csv(DATA / "decomposition.csv")
        title = self.slide_title("The bias-variance trade-off")
        quote = T(r"``Samples of data are spotlights on reality,\\"
                  r"and we interpret the shadows on our model parameters.''", 30, GREY_A).next_to(title, DOWN, buff=0.3)
        with self.voiceover(
            "So here's the trade-off. Samples of data are spotlights on reality, and we interpret "
            "their shadows with our model's parameters."
        ):
            self.play(FadeIn(quote))
        self.play(FadeOut(quote))

        plot = self.error_axes(12.8, self.CAP, 1, 10, x_length=5.4, y_length=3.5, y_title="Squared error")
        plot.remove(plot[2])  # no y-axis title: it would sit under the left arrow
        plot.move_to(DOWN * 0.05)
        ax = plot[0]
        note = T(r"simulation with a known truth", 24, GREY_B).next_to(plot, DOWN, buff=0.1)
        params = [int(p) for p in d["params"] if p <= 12]
        bar_w = 0.6 * (ax.c2p(1, 0)[0] - ax.c2p(0, 0)[0])

        def seg(p, lo, hi, color):
            lo, hi = min(lo, self.CAP), min(hi, self.CAP)
            r = Rectangle(width=bar_w, height=max(ax.c2p(0, hi)[1] - ax.c2p(0, lo)[1], 1e-3), stroke_width=0,
                          fill_color=color, fill_opacity=0.9)
            return r.move_to(ax.c2p(p, (lo + hi) / 2))

        noise = VGroup(); bias = VGroup(); var = VGroup()
        for i, p in enumerate(params):
            n, b, v = d["noise"][i], d["bias2"][i], d["variance"][i]
            noise.add(seg(p, 0, n, GREY_C))
            bias.add(seg(p, n, n + b, BIAS_COLOR))
            var.add(seg(p, n + b, n + b + v, SHADOW_COLOR))
        bias_lab = T(r"bias$^2$", 30, BIAS_COLOR).move_to(ax.c2p(3.3, 13))
        var_lab = T(r"variance", 30, SHADOW_COLOR).move_to(ax.c2p(9.2, 20))
        noise_lab = T(r"noise", 26, GREY_B).next_to(noise[-1], RIGHT, buff=0.12).shift(UP * 0.22)
        with self.voiceover(
            "To see both parts at once, here's a simulation where we know the truth, so each model's "
            "test error can be split in pieces. <bookmark mark='b'/>Red is bias squared. "
            "<bookmark mark='v'/>Orange is variance. <bookmark mark='n'/>And grey is noise that no "
            "model can remove. Stacked up, they make the familiar U."
        ):
            self.play(Create(plot), FadeIn(note), run_time=1)
            self.wait_until_bookmark("b")
            self.play(LaggedStart(*[GrowFromEdge(r, DOWN) for r in noise], lag_ratio=0.05),
                      LaggedStart(*[GrowFromEdge(r, DOWN) for r in bias], lag_ratio=0.05), FadeIn(bias_lab), run_time=1.5)
            self.wait_until_bookmark("v")
            self.play(LaggedStart(*[GrowFromEdge(r, DOWN) for r in var], lag_ratio=0.05), FadeIn(var_lab), run_time=1.5)
            self.wait_until_bookmark("n")
            self.play(FadeIn(noise_lab), Indicate(noise, color=WHITE, scale_factor=1.0))

        few = inset("InsetTooFew", width=3.1).to_edge(LEFT, buff=0.25).shift(UP * 0.6)
        many = inset("InsetTooMany", width=3.1).to_edge(RIGHT, buff=0.25).shift(UP * 0.6)
        few_cap = T(r"too few parameters:\\\textbf{high bias}, low variance", 28, BIAS_COLOR).next_to(few, DOWN, buff=0.15)
        many_cap = T(r"too many:\\zero bias, \textbf{high variance}", 28, SHADOW_COLOR).next_to(many, DOWN, buff=0.15)
        few_arrow = Arrow(few.get_right(), bias[0].get_left() + LEFT * 0.05, buff=0.12, color=BIAS_COLOR,
                          stroke_width=4, max_tip_length_to_length_ratio=0.15)
        many_arrow = Arrow(many.get_corner(UL) + DOWN * 0.3, var[-1].get_top() + UP * 0.05, buff=0.12,
                           color=SHADOW_COLOR, stroke_width=4, max_tip_length_to_length_ratio=0.15)
        best = int(np.argmin([d["test_mse"][i] for i in range(len(params))]))
        best_bar = VGroup(noise[best], bias[best], var[best])
        best_box = SurroundingRectangle(best_bar, color=HIGHLIGHT, buff=0.06)
        sweet = T("happy middle", 30, HIGHLIGHT).next_to(best_box, UP, buff=0.15)
        with self.voiceover(
            "With <bookmark mark='l'/>too few parameters, we're the model stuck on the east-west "
            "line. Even the best model, with the best data, is far from reality, so the error is "
            "mostly bias. But its estimates can't wander far: low variance. With "
            "<bookmark mark='r'/>too many, we're the model floating in 3D. It can reach the truth, "
            "so its bias is zero, but its estimates scatter in every direction, and the error is "
            "mostly variance. The best model uses exactly the parameters it needs. Strive for the "
            "<bookmark mark='m'/>happy middle."
        ):
            self.wait_until_bookmark("l")
            self.play(FadeIn(few, shift=RIGHT * 0.2), FadeIn(few_cap), GrowArrow(few_arrow))
            self.wait_until_bookmark("r")
            self.play(FadeIn(many, shift=LEFT * 0.2), FadeIn(many_cap), GrowArrow(many_arrow))
            self.wait_until_bookmark("m")
            self.play(Create(best_box), FadeIn(sweet))
        self.wait(1)


class Beyond(BlogScene):
    def build(self):
        self.slide_title("The mystery")
        many = inset("InsetTooMany", width=6.4).move_to(UP * 0.25)
        cap = MathTex(r"\text{bias} = 0", r"\qquad", r"\text{variance}\uparrow", font_size=44)
        cap[0].set_color(BIAS_COLOR)
        cap[2].set_color(SHADOW_COLOR)
        cap.next_to(many, DOWN, buff=0.2)
        more = T(r"+ a 4th, 5th, \dots, millionth dimension?", 36, HIGHLIGHT).next_to(cap, DOWN, buff=0.2)
        with self.voiceover(
            "But here's the mystery. <bookmark mark='m'/>Once the model has enough dimensions to "
            "reach the truth, its bias is already zero. <bookmark mark='x'/>Every dimension after "
            "that adds nothing to aim at, only more to estimate from noisy data. More sampling "
            "variance, and more ways for the estimates to go wrong."
        ):
            self.wait_until_bookmark("m")
            self.play(FadeIn(many), FadeIn(cap))
            self.wait_until_bookmark("x")
            self.play(FadeIn(more, shift=UP * 0.2))
        self.play(FadeOut(many, cap, more))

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
            "Yet machine-learning models routinely use millions of parameters, far more than their "
            "training examples, and they still predict well. How is that possible? It turns out the "
            "bias-variance trade-off is incomplete. <bookmark mark='far'/>It never looked at what "
            "happens far past the interpolation threshold."
        ):
            self.play(FadeIn(plot), FadeIn(test), Create(line))
            self.play(FadeIn(region), Write(q), FadeIn(far))  # the open question, on screen right away
            self.wait_until_bookmark("far")
            self.play(Indicate(region, color=HIGHLIGHT, scale_factor=1.02), run_time=1.2)
        with self.voiceover("That's the next video."):
            self.play(Indicate(q, color=HIGHLIGHT, scale_factor=1.3))

        self.play(FadeOut(plot, test, line, region, q, far))
        credits = VGroup(
            T(r"Animations made with Manim (\texttt{manim.community})", 34),
            T(r"Data experiments: \texttt{github.com/jeanimal/farewell\_bias\_variance}", 34),
            T(r"Hastie, Tibshirani \& Friedman, \emph{The Elements of Statistical Learning}", 30, GREY_A),
            T(r"Belkin, Hsu, Ma \& Mandal (2019), \emph{Reconciling modern machine learning}\\"
              r"\emph{practice and the bias-variance trade-off}", 30, GREY_A),
        ).arrange(DOWN, buff=0.45)
        with self.voiceover(
            "Code and references are in the description. Thanks for watching."
        ):
            self.slide_title("Try it yourself")
            self.play(FadeIn(credits, lag_ratio=0.3))
        self.wait(1)

        # Series end card. YouTube's end-screen elements (next video, subscribe) go over its empty
        # right half; YouTube allows them in the last 5-20 seconds.
        card = end_card("How millions of parameters can avoid overfitting")
        self.play(FadeOut(credits), FadeOut(self._title), FadeIn(card), run_time=1)
        self.wait(10)


class Title(SpotlightBase):
    """Cold open: the title over a preview of the finished spotlight picture, then the equation it
    explains (the same hook as the Short)."""

    def build(self):
        floor, sphere = self.setup_world()
        spots = lights(12, seed=3)
        best = shadow_of(OVERHEAD)
        radius = np.sqrt(np.mean([np.sum((shadow_of(L)[:2] - best[:2]) ** 2) for L in spots]))
        preview = VGroup(
            *[lamp(L) for L in spots],
            *[DashedLine(L, shadow_of(L), color=YELLOW, stroke_opacity=0.35, stroke_width=2) for L in spots],
            *[cast(L) for L in spots],
            Circle(radius=radius, color=SHADOW_COLOR, stroke_width=4).move_to(best),
            best_cast(), Line(best, SPHERE_CENTER, color=BIAS_COLOR, stroke_width=8),
        )
        title = T(r"\textbf{Spotlight on the bias-variance trade-off}", 54).to_edge(UP, buff=0.35)
        byline = T(r"From the blog post by Jean Czerlinski Whitmore Ortega", 28, GREY_B).next_to(title, DOWN, buff=0.15)
        formula = MathTex(r"\text{Error}^2 = \text{bias}^2 + \text{variance}", font_size=64)
        formula.move_to(DOWN * 2.2)
        formula_box = BackgroundRectangle(formula, fill_opacity=0.85, buff=0.25)
        title_box = BackgroundRectangle(VGroup(title, byline), fill_opacity=0.85, buff=0.15)
        self.fix_in_frame(title_box, title, byline, formula_box, formula)
        # Pull back and lower the scene so the lamps sit below the title.
        self.set_camera_orientation(phi=62 * DEGREES, theta=-55 * DEGREES, zoom=0.88, frame_center=[0.3, 0.3, 2.4])
        self.add(floor, sphere)
        self.begin_ambient_camera_rotation(rate=0.05)
        with self.voiceover(
            "Spotlight on the bias-variance trade-off. <bookmark mark='p'/>At its heart is an "
            "equation that's famous in machine learning, but rarely understood intuitively: "
            "<bookmark mark='eq'/>error squared equals bias squared plus variance. By the end of "
            "this video, this picture of spotlights and shadows will explain it."
        ):
            self.play(FadeIn(title_box), FadeIn(title), FadeIn(byline),
                      LaggedStart(*[FadeIn(m) for m in preview], lag_ratio=0.03), run_time=1.5)
            self.wait_until_bookmark("eq")
            self.play(FadeIn(formula_box), Write(formula), run_time=1.5)
        self.wait(0.8)
        self.play(FadeOut(preview, title_box, title, byline, formula_box, formula, floor, sphere), run_time=0.8)
        self.stop_ambient_camera_rotation()


class Thumbnail(SpotlightBase):
    """YouTube thumbnail (not part of the video): render with -s -qh."""

    def build(self):
        floor, sphere = self.setup_world()
        self.set_camera_orientation(phi=62 * DEGREES, theta=-55 * DEGREES, zoom=1.05, frame_center=[-2.0, 0.4, 1.2])
        spots = lights(12, seed=3)
        best = np.array([SPHERE_CENTER[0], SPHERE_CENTER[1], 0])
        radius = np.sqrt(np.mean([np.sum((shadow_of(L)[:2] - best[:2]) ** 2) for L in spots]))
        self.add(floor, sphere,
                 *[lamp(L) for L in spots],
                 *[DashedLine(L, shadow_of(L), color=YELLOW, stroke_opacity=0.35, stroke_width=2) for L in spots],
                 *[cast(L) for L in spots],
                 Circle(radius=radius, color=SHADOW_COLOR, stroke_width=5).move_to(best),
                 best_cast(), Line(best, SPHERE_CENTER, color=BIAS_COLOR, stroke_width=9))
        title = VGroup(T(r"\textbf{Bias}", 110, BIAS_COLOR), T(r"vs.", 70, GREY_A),
                       T(r"\textbf{Variance}", 110, SHADOW_COLOR)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        title.to_corner(UL, buff=0.6)
        sub = T(r"a spotlight analogy", 54, WHITE).next_to(title, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add_fixed_in_frame_mobjects(title, sub)


class SocialSquare(SpotlightBase):
    """Square social-media image (not part of the video): render with -s -r 1080,1080."""

    def build(self):
        floor, sphere = self.setup_world()
        # Rendered square (-r 1080,1080), Manim keeps the 14.2-unit frame width, so the visible
        # frame is 14.2 units tall: zoom in, and place the title by hand.
        self.set_camera_orientation(phi=60 * DEGREES, theta=-55 * DEGREES, zoom=1.5, frame_center=[0.4, 0.5, 3.0])
        spots = lights(12, seed=3)
        best = np.array([SPHERE_CENTER[0], SPHERE_CENTER[1], 0])
        radius = np.sqrt(np.mean([np.sum((shadow_of(L)[:2] - best[:2]) ** 2) for L in spots]))
        self.add(floor, sphere,
                 *[lamp(L) for L in spots],
                 *[DashedLine(L, shadow_of(L), color=YELLOW, stroke_opacity=0.35, stroke_width=2) for L in spots],
                 *[cast(L) for L in spots],
                 Circle(radius=radius, color=SHADOW_COLOR, stroke_width=5).move_to(best),
                 best_cast(), Line(best, SPHERE_CENTER, color=BIAS_COLOR, stroke_width=9))
        title = VGroup(T(r"\textbf{Bias}", 150, BIAS_COLOR), T(r"vs.", 105, GREY_A),
                       T(r"\textbf{Variance}", 150, SHADOW_COLOR)).arrange(RIGHT, buff=0.4, aligned_edge=DOWN)
        title.move_to(UP * 5.7)
        sub = T(r"a spotlight analogy", 84).next_to(title, DOWN, buff=0.3)
        self.add_fixed_in_frame_mobjects(title, sub)


SCENE_ORDER = [Title, MoreData, Roadmap, Fitting, Predicting, Spotlight, Dimensions, Summary, Beyond]
