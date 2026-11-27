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
# 1-6. Title, the classical picture, deep nets, "why?", a second descent, the twist
# ---------------------------------------------------------------------------
BV_INSETS = Path(__file__).parent.parent / "bias-variance-spotlight" / "insets"
U_CAP = 16  # test-error axis cap (mpg) for the classical-picture chart
WIDE_CAP = 36  # after zooming out (second-descent slide), so every simulated point fits as a dot


def headline(title, who, year, venue=""):
    """A paper title as a 'clipping': title in quotes, authors and year below."""
    t = T(r"``" + title + r"''", 32)
    meta = T(who + f" ({year})" + (f", \\emph{{{venue}}}" if venue else ""), 24, GREY_B)
    group = VGroup(t, meta).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
    box = SurroundingRectangle(group, buff=0.2, color=GREY_B, stroke_width=2, fill_color=GREY_E, fill_opacity=0.6)
    return VGroup(box, group)


class Title(BlogScene):
    def build(self):
        title = T(r"How millions of parameters\\can avoid overfitting", 64).move_to(UP * 2.0)
        u = load_csv(BV_DATA / "u_curve.csv")
        t_ax = Axes(x_range=[0, 20, 1], y_range=[0, U_CAP, 4], x_length=6.0, y_length=2.6, tips=False,
                    axis_config={"include_ticks": False, "stroke_width": 3}).move_to(DOWN * 1.1)
        t_dots = VGroup(*[Dot(t_ax.c2p(x, min(y, U_CAP)), radius=0.07, color=TEST_COLOR) for x, y in zip(u["params"], u["test"])])
        t_up = self.off_chart(t_dots[-1], TEST_COLOR)
        t_line = DashedLine(t_ax.c2p(THRESHOLD, 0), t_ax.c2p(THRESHOLD, U_CAP), color=RED, stroke_width=3)
        t_q = T("?", 110, HIGHLIGHT).move_to(t_ax.c2p(15, U_CAP * 0.5))
        title_img = VGroup(t_ax, t_line, t_dots, t_up, t_q)
        with self.voiceover("How millions of parameters can avoid overfitting."):
            self.play(Write(title), FadeIn(VGroup(t_ax, t_line, t_dots, t_up)), run_time=2)
            self.play(FadeIn(t_q, scale=1.3))
        self.wait(0.6)

        # Hook: piling on parameters, statistics vs. deep learning; a researchers' headline; the promise.
        wig_ax = Axes(x_range=[0, 7, 1], y_range=[0, 7, 1], x_length=2.6, y_length=1.5, tips=False,
                      axis_config={"include_ticks": False, "stroke_width": 2})
        px = np.arange(1, 7)
        py = np.array([2.0, 3.3, 2.6, 4.6, 4.0, 5.6])
        coef = np.polyfit(px, py, len(px) - 1)   # degree 5 through 6 points: fits every one, wiggles between
        wiggle = wig_ax.plot(lambda x: float(np.clip(np.polyval(coef, x), 0.1, 6.9)), x_range=[0.7, 6.3, 0.02],
                             color=RED, stroke_width=3)
        wig_pts = VGroup(*[Dot(wig_ax.c2p(x, y), radius=0.05, color=TEST_COLOR) for x, y in zip(px, py)])
        # The truth is a straight line (dashed); new points near it show how badly the wiggle generalizes.
        lin = np.polyfit(px, py, 1)
        truth = DashedLine(wig_ax.c2p(0.4, np.polyval(lin, 0.4)), wig_ax.c2p(6.6, np.polyval(lin, 6.6)),
                           color=GREY_B, stroke_width=2, dash_length=0.06)
        truth_lab = T("truth", 22, GREY_B).move_to(wig_ax.c2p(2.75, 4.5))
        new_xy = [(0.85, 2.05), (1.45, 2.35), (5.45, 4.95)]
        new_pts = VGroup(*[Circle(radius=0.07, color=HIGHLIGHT, stroke_width=3).move_to(wig_ax.c2p(x, y)) for x, y in new_xy])
        misses = VGroup(*[DashedLine(wig_ax.c2p(x, y), wig_ax.c2p(x, float(np.clip(np.polyval(coef, x), 0.1, 6.9))),
                                     color=RED, stroke_width=3, dash_length=0.05) for x, y in new_xy])
        wig = VGroup(wig_ax, truth, truth_lab, wiggle, wig_pts, new_pts, misses)
        deep_net = layered_net(3)[0]
        deep_net.scale(min(2.0 / deep_net.width, 1.15 / deep_net.height))
        pic_x, text_x = -4.85, -3.25
        stats_txt = VGroup(T(r"\textbf{Statistics:} pile on too many parameters, and the model overfits\dots", 32),
                           T(r"\dots and generalizes poorly to new data.", 32)).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        dl_q = VGroup(T(r"\textbf{Deep learning:} ignored the warning, and piled on", 32, TEST_COLOR),
                      T(r"far more parameters than training examples\dots", 32, TEST_COLOR)).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        dl_gen = T(r"\dots and it \textbf{still generalized!}", 32, HIGHLIGHT)
        wig.move_to([pic_x, 2.2, 0])
        stats_txt.next_to([text_x, 2.2, 0], RIGHT, buff=0)
        deep_net.move_to([pic_x, 0.55, 0])
        dl_q.next_to([text_x, 0.85, 0], RIGHT, buff=0)
        dl_gen.next_to(dl_q, DOWN, buff=0.2, aligned_edge=LEFT)
        zhang = headline(r"Understanding deep learning requires\\rethinking generalization",
                         "Zhang, Bengio, Hardt, Recht \\& Vinyals", 2017, "ICLR").move_to(DOWN * 1.35)
        why = T(r"This video builds intuition for \emph{why}.", 44, HIGHLIGHT)
        promise = T(r"By the end, you'll know when piling on parameters\\\emph{helps}, and when it \emph{hurts}.", 40)
        VGroup(why, promise).arrange(DOWN, buff=0.6).move_to(UP * 0.3)
        self.play(FadeOut(title, title_img))
        with self.voiceover("Statistics says: pile on too many parameters, and the model overfits."):
            self.play(FadeIn(stats_txt[0]), Create(wig_ax), Create(truth), FadeIn(truth_lab),
                      LaggedStart(*[GrowFromCenter(d) for d in wig_pts], lag_ratio=0.1))
            self.play(Create(wiggle), run_time=1.5)
        self.wait(0.5)
        with self.voiceover("It generalizes poorly to new data."):
            self.play(FadeIn(stats_txt[1]), LaggedStart(*[GrowFromCenter(c) for c in new_pts], lag_ratio=0.25), run_time=1)
            self.play(LaggedStart(*[Create(m) for m in misses], lag_ratio=0.25), run_time=0.8)
        self.wait(0.4)
        with self.voiceover(
            "Deep learning ignored the warning. It piled on far more parameters than training examples, "
            "<bookmark mark='g'/>and it still generalized!"
        ):
            self.play(FadeIn(deep_net), FadeIn(dl_q))
            self.wait_until_bookmark("g")
            self.play(FadeIn(dl_gen, shift=UP * 0.1))
        self.wait(0.4)
        with self.voiceover("Researchers said the success of deep learning required rethinking generalization itself."):
            self.play(FadeIn(zhang, shift=UP * 0.15))
        self.wait(0.8)
        self.play(FadeOut(wig, stats_txt, deep_net, dl_q, dl_gen, zhang))
        with self.voiceover(
            "This video builds intuition for why. <bookmark mark='p'/>By the end, you'll know when "
            "piling on parameters helps, and when it hurts."
        ):
            self.play(FadeIn(why, shift=UP * 0.15))
            self.wait_until_bookmark("p")
            self.play(FadeIn(promise, shift=UP * 0.15))
        self.wait(0.8)


def classical_chart(scene, short=False):
    """mtcars test error vs number of parameters (10 training cars). The short version stops just past
    the threshold and sits on the left (so it doesn't hint at what lies beyond); the long one has room
    past the threshold."""
    d = load_csv(BV_DATA / "u_curve.csv")
    if short:
        plot = scene.error_axes(11, U_CAP, 5, 4, x_length=5.6, y_title="Test error (RMSE, mpg)",
                                x_tick=1, y_tick=1).to_edge(LEFT, buff=0.5)
    else:
        plot = scene.error_axes(31, WIDE_CAP, 5, 8, y_title="Test error (RMSE, mpg)", x_tick=1, y_tick=2)
    cap = U_CAP if short else WIDE_CAP
    ax = plot[0]
    dots = scene.dots(ax, d["params"], d["test"], TEST_COLOR, y_cap=cap)
    line = DashedLine(ax.c2p(THRESHOLD, 0), ax.c2p(THRESHOLD, cap), color=RED)
    line_lab = T(r"interpolation\\threshold", 26, RED).next_to(ax.c2p(THRESHOLD, cap * 0.15), RIGHT, buff=0.12)
    return d, plot, ax, dots, line, line_lab


class ClassicalPicture(BlogScene):
    def build(self):
        self.slide_title("The classical bias-variance trade-off")
        d, plot, ax, dots, line, line_lab = classical_chart(self, short=True)
        fall = Arrow(ax.c2p(1.6, 8.5), ax.c2p(3.8, 6.4), buff=0, color=GREEN, stroke_width=5,
                     max_tip_length_to_length_ratio=0.2)
        climb = Arrow(ax.c2p(4.6, 7.4), ax.c2p(7.4, 15.2), buff=0, color=RED, stroke_width=5,
                      max_tip_length_to_length_ratio=0.15)
        up = self.off_chart(dots[-1], TEST_COLOR)
        expect = T(r"more parameters than the threshold:\\expected to overfit, as sampling variance grows",
                   28, RED).move_to(RIGHT * 3.7 + UP * 2.2)
        img = ImageMobject(str(BV_INSETS / "InsetTooMany.png")).set_width(4.4).move_to(RIGHT * 3.7 + DOWN * 0.15)
        clip = Group(img, SurroundingRectangle(img, buff=0, color=GREY_B, stroke_width=2))
        nod = T(r"Visualized in the previous video:\\\emph{Spotlight on the bias-variance trade-off}", 26, GREY_B)
        nod.next_to(clip, DOWN, buff=0.12)
        data_note = T(r"Data: the classic mtcars set, predicting fuel efficiency (mpg)\\"
                      r"from 10 training cars. Details in the description.", 24, GREY_B).move_to(RIGHT * 3.7 + DOWN * 1.9)
        # The question first, alone on screen; then the chart; then one dot per model size, with a counter.
        opening = T(r"Why did statisticians think\\piling on parameters was risky?", 48, HIGHLIGHT).move_to(UP * 0.3)
        params = [int(v) for v in d["params"]]
        counter = VGroup(T("parameters:", 34), Integer(params[0], font_size=48, color=HIGHLIGHT)
                         ).arrange(RIGHT, buff=0.2).move_to(RIGHT * 3.7 + UP * 0.6)

        def show_dot(i, run_time):
            self.play(GrowFromCenter(dots[i]), counter[1].animate.set_value(params[i]), run_time=run_time)

        with self.voiceover("Why did statisticians think piling on parameters was risky?"):
            self.play(FadeIn(opening, shift=UP * 0.15))
        self.wait(0.3)
        with self.voiceover("There's a theory with the math, but for intuition, let's simulate it on real data."):
            self.play(FadeOut(opening))
        # The data, introduced once (as in Part 3): four cars, mpg to predict, ten measured columns.
        import csv as _csv
        # The data as a table: rows 1-4, a vertical ellipsis, and row 32 (the table is truncated).
        all_cars = list(_csv.DictReader(open(DATA / "mt_cars.csv")))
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
        feat_lab = T("from 10 measured columns", 30, TEST_COLOR).next_to(feat_box, DOWN)
        mpg_lab.next_to(mpg_box, DOWN, buff=0.08)
        with self.voiceover(
            "The data: the classic M T cars data set, <bookmark mark='cars'/>32 cars from Motor Trend magazine in 1974. "
            "<bookmark mark='mpg'/>We predict fuel efficiency, in miles per gallon, <bookmark mark='feat'/>from "
            "ten measurements, like weight and horsepower."
        ):
            self.play(FadeIn(table), run_time=1.0)
            self.wait_until_bookmark("cars")
            self.play(Create(car_box))
            self.wait_until_bookmark("mpg")
            self.play(FadeOut(car_box), Create(mpg_box), FadeIn(mpg_lab))
            self.wait_until_bookmark("feat")
            self.play(Create(feat_box), FadeIn(feat_lab))
        self.wait(0.4)
        self.play(FadeOut(table, mpg_box, mpg_lab, feat_box, feat_lab), run_time=0.5)
        self.play(Create(plot), FadeIn(data_note), run_time=1)
        with self.voiceover(
            "As a model gets more parameters, its test error <bookmark mark='f'/>first falls, "
            "<bookmark mark='c'/>then climbs, and <bookmark mark='t'/>explodes at the interpolation "
            "threshold, where the model can fit every training point, noise and all."
        ):
            self.play(FadeIn(counter), run_time=0.3)
            for i in range(3):                  # 2, 3, 4 parameters: error falls
                show_dot(i, 0.5)
            self.wait_until_bookmark("f")
            self.play(GrowArrow(fall), run_time=0.6)
            self.wait_until_bookmark("c")
            for i in range(3, 8):               # 5 to 9 parameters: error climbs
                show_dot(i, 0.35)
            self.play(GrowArrow(climb), run_time=0.5)
            self.wait_until_bookmark("t")
            self.play(GrowFromCenter(dots[8]), counter[1].animate.set_value(params[8]), GrowArrow(up),
                      Create(line), FadeIn(line_lab))
        with self.voiceover(
            "Adding more parameters than the interpolation threshold should lead to overfitting, due "
            "to increasing sampling variance. <bookmark mark='h'/>The previous video visualizes why."
        ):
            self.play(FadeIn(expect, shift=UP * 0.15), FadeOut(data_note, counter))
            self.wait_until_bookmark("h")
            self.play(FadeIn(clip, shift=UP * 0.2), FadeIn(nod))
        # The question (Minto: situation -> question), asked in the empty space past the threshold.
        question = T(r"What happens \emph{far} past\\the threshold?", 44, HIGHLIGHT).move_to(RIGHT * 3.7 + UP * 0.6)
        q_arrow = Arrow(ax.c2p(10.4, 11), ax.c2p(10.4, 11) + RIGHT * 1.6, buff=0, color=HIGHLIGHT, stroke_width=5,
                        max_tip_length_to_length_ratio=0.25)
        with self.voiceover(
            "So what happens far past the threshold, with many times more parameters than examples? "
            "<bookmark mark='d'/>By this picture: disaster."
        ):
            self.play(FadeOut(clip, nod, expect), FadeIn(question), GrowArrow(q_arrow))
            self.wait_until_bookmark("d")
            self.play(Indicate(up, color=RED, scale_factor=1.6))
        self.wait(0.6)


def layered_net(hidden_layers, width=4, n_in=3):
    """A network diagram: n_in inputs, `hidden_layers` hidden layers of `width` units, one output.
    Returns (diagram, parameter count: all weights and biases)."""
    def col(n, color):
        return VGroup(*[Circle(radius=0.11, color=color, fill_opacity=0.35, stroke_width=2) for _ in range(n)]
                      ).arrange(DOWN, buff=0.11)
    layers = [col(n_in, GREY_B)] + [col(width, TEST_COLOR) for _ in range(hidden_layers)] + [col(1, GREY_B)]
    VGroup(*layers).arrange(RIGHT, buff=0.7)
    edges = VGroup(*[Line(a.get_center(), b.get_center(), stroke_width=1, color=GREY_B, stroke_opacity=0.5)
                     for l1, l2 in zip(layers[:-1], layers[1:]) for a in l1 for b in l2])
    sizes = [n_in] + [width] * hidden_layers + [1]
    params = sum(a * b + b for a, b in zip(sizes[:-1], sizes[1:]))
    return VGroup(edges, *layers), params


class DeepNets(BlogScene):
    ROWS = 10      # training examples (rows of the data grid)
    CELL = 0.095

    def grid(self, n_cols):
        cells = VGroup(*[
            Square(self.CELL, stroke_width=0.6, stroke_color=GREY_B, fill_color=HIGHLIGHT, fill_opacity=0.55)
            .move_to([c * self.CELL, -r * self.CELL, 0])
            for r in range(self.ROWS) for c in range(n_cols)
        ])
        return cells.move_to(RIGHT * 0.6 + UP * 0.35, aligned_edge=LEFT)

    def net_at(self, k):
        net, n = layered_net(k)
        return net.scale(0.9).move_to(LEFT * 4.2 + UP * 0.35), n

    def build(self):
        self.slide_title("From simple neural nets to AlexNet")
        net, n = self.net_at(0)
        grid = self.grid(n)
        rows_lab = T("training examples", 24, GREEN).rotate(PI / 2).next_to(grid, LEFT, buff=0.25)
        cols_lab = T("parameters", 28, HIGHLIGHT).next_to(grid, UP, buff=0.15, aligned_edge=LEFT)
        count = VGroup(T("parameters:", 28), Integer(n, font_size=36, color=HIGHLIGHT)).arrange(RIGHT, buff=0.15)
        count.next_to(net, DOWN, buff=0.4)
        thresh_x = grid.get_left()[0] + self.ROWS * self.CELL
        thresh = DashedLine([thresh_x, grid.get_top()[1] + 0.1, 0], [thresh_x, grid.get_bottom()[1] - 0.1, 0],
                            color=RED, stroke_width=3)
        thresh_lab = T(r"parameters $=$ examples", 24, RED).next_to(thresh, DOWN, buff=0.1)
        thresh_lab.align_to(thresh, LEFT).shift(RIGHT * 0.08)  # clear of the vertical "training examples" label

        # AlexNet to scale: 1.2 million images (rows) by 60 million parameters (columns), 50 times wider than tall.
        strip_w = 13.0
        strip_h = strip_w * 1.2 / 60
        strip = Rectangle(width=strip_w, height=strip_h, stroke_width=0, fill_color=HIGHLIGHT, fill_opacity=0.85)
        strip.move_to(UP * 0.1)
        square = Square(strip_h, stroke_color=RED, stroke_width=4, fill_opacity=0).align_to(strip, LEFT).align_to(strip, UP)
        width_brace = Brace(strip, DOWN, buff=0.08, color=HIGHLIGHT)
        width_lab = T(r"$\approx$ 60 million parameters", 30, HIGHLIGHT).next_to(width_brace, DOWN, buff=0.08)
        height_lab = T(r"$\approx$ 1.2 million training images (the strip's height)", 26, GREEN).next_to(strip, UP, buff=0.25).align_to(strip, RIGHT)
        square_lab = T(r"parameters $=$ examples", 26, RED).next_to(square, UP, buff=0.6).align_to(square, LEFT)
        square_arrow = Arrow(square_lab.get_left() + LEFT * 0.05, square.get_top(), buff=0.05, color=RED, stroke_width=3,
                             max_tip_length_to_length_ratio=0.25)
        alex = VGroup(
            T(r"\textbf{AlexNet} (Krizhevsky, Sutskever \& Hinton, 2012)", 30),
            T(r"$\approx$ \textbf{60 million} parameters, $\approx$ 1.2 million training images", 30, HIGHLIGHT),
            VGroup(T(r"believed: doomed to overfit.", 30, TEST_COLOR),
                   T(r"result: \textbf{won by a wide margin}", 30, TEST_COLOR)).arrange(RIGHT, buff=0.4),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        alex[0].to_edge(UP, buff=1.15)
        alex[2].move_to(DOWN * 1.3)
        footnote = T(r"AlexNet used dropout and data augmentation. Networks trained later\\"
                     r"without such techniques still generalized nearly as well (Zhang et al., 2017).", 24, GREY_B
                     ).next_to(alex[2], DOWN, buff=0.3)
        with self.voiceover(
            "Deep learning ran that experiment. Researchers moved from simple neural nets, with one "
            "layer and a few neurons, <bookmark mark='g'/>to deep nets with many layers, "
            "<bookmark mark='a'/>and in 2012, to AlexNet: trained on <bookmark mark='i'/>1.2 million "
            "images, with <bookmark mark='m'/>sixty million parameters, fifty times more parameters "
            "than examples."
        ):
            self.play(FadeIn(net), FadeIn(grid), FadeIn(rows_lab), FadeIn(cols_lab), FadeIn(count), FadeIn(thresh),
                      FadeIn(thresh_lab))
            self.wait_until_bookmark("g")
            for k in (1, 2, 3):
                new_net, n = self.net_at(k)
                self.play(Transform(net, new_net), Transform(grid, self.grid(n)), count[1].animate.set_value(n),
                          run_time=0.6)
            # One continuous picture: the toy grid (rows = examples, columns = parameters) becomes AlexNet's.
            self.wait_until_bookmark("a")
            toy = Rectangle(width=strip_h * n / self.ROWS, height=strip_h, stroke_width=0, fill_color=HIGHLIGHT,
                            fill_opacity=0.85).align_to(strip, LEFT).align_to(strip, UP)
            pic = VGroup(grid, rows_lab, cols_lab, thresh, thresh_lab)
            shift = RIGHT * (strip.get_left()[0] + rows_lab.width + 0.3 - grid.get_left()[0]) + UP * (strip.get_y() - grid.get_y())
            self.play(FadeOut(net, count), FadeIn(alex[0]), pic.animate.shift(shift), run_time=1.2)
            self.wait_until_bookmark("i")
            self.play(ReplacementTransform(grid, toy), ReplacementTransform(thresh, square),
                      ReplacementTransform(rows_lab, height_lab), FadeOut(thresh_lab),
                      cols_lab.animate.next_to(toy, DOWN, buff=0.15).align_to(toy, LEFT), run_time=1.5)
            self.wait_until_bookmark("m")
            self.play(Transform(toy, strip), GrowFromEdge(width_brace, LEFT), ReplacementTransform(cols_lab, width_lab),
                      run_time=2)
            self.play(FadeIn(square_lab), GrowArrow(square_arrow))
        self.wait(1.2)  # let the to-scale strip sink in
        with self.voiceover(
            "Researchers believed such deep nets were doomed to overfit. "
            "<bookmark mark='w'/>Instead, AlexNet won a major contest by a wide margin."
        ):
            self.play(FadeIn(alex[2][0], shift=UP * 0.15))
            self.wait_until_bookmark("w")
            self.play(FadeIn(alex[2][1], shift=UP * 0.15))
        self.play(FadeIn(footnote))   # silent footnote, with a moment to read it
        self.wait(2.5)
        self.wait(0.5)


class WhyHeadlines(BlogScene):
    def build(self):
        self.slide_title("Researchers asked: why?")
        clips = VGroup(
            headline(r"Understanding deep learning requires\\rethinking generalization",
                     "Zhang, Bengio, Hardt, Recht \\& Vinyals", 2017, "ICLR"),
            headline(r"Reconciling modern machine learning practice\\and the bias-variance trade-off",
                     "Belkin, Hsu, Ma \\& Mandal", 2019, "PNAS"),
            headline(r"The unreasonable effectiveness of deep learning\\in artificial intelligence",
                     "Sejnowski", 2020, "PNAS"),
        )
        clips[0].move_to(UP * 1.5 + LEFT * 2.2)
        clips[1].move_to(UP * 0.0 + RIGHT * 2.0)
        clips[2].move_to(DOWN * 1.5 + LEFT * 1.6)
        with self.voiceover(
            "Researchers asked why. <bookmark mark='z'/>In 2017, one "
            "paper put it plainly: understanding deep learning requires rethinking generalization. "
            "<bookmark mark='b'/>Many <bookmark mark='s'/>others grappled with the same mystery."
        ):
            for mark, c in zip("zbs", clips):
                self.wait_until_bookmark(mark)
                self.play(FadeIn(c, shift=UP * 0.2, scale=0.95), run_time=0.7)
        self.wait(0.5)


class SecondDescent(BlogScene):
    """Back to the chart: past the threshold, error can come back down (sometimes)."""

    def build(self):
        self.slide_title("Far past the threshold")
        d, plot, ax, dots, line, line_lab = classical_chart(self)
        # Real simulated points past the threshold (simulate.py): mtcars plus 20 noise columns, and the
        # same with the noise columns 10 times louder.
        sim = load_csv(DATA / "well_vs_mis.csv")

        def past(key, color):
            return VGroup(*[Dot(ax.c2p(x, y), radius=0.08, color=color)
                            for x, y in zip(sim["params"], sim[key]) if x > THRESHOLD and y is not None])

        second = past("test_mis", PURPLE_B)
        stuck = past("test_loud_noise", GREY_B)
        second_lab = T(r"sometimes: a second descent", 30, PURPLE_B).next_to(ax.c2p(21, 4.6), DOWN, buff=0.15)
        stuck_lab = T(r"other times: stays high", 30, GREY_B).move_to(ax.c2p(25, 21.5))
        conditions = T(r"it depends on the data", 28, HIGHLIGHT).move_to(ax.c2p(24, 31))
        illus = T(r"simulations: mtcars plus extra columns\\(grey: the same columns, but louder)", 22, GREY_B)
        illus.next_to(conditions, DOWN, buff=0.15)
        _, s_plot, _, s_dots, s_line, s_lab = classical_chart(self, short=True)
        s_up, up = self.off_chart(s_dots[-1], TEST_COLOR), self.off_chart(dots[-1], TEST_COLOR)
        self.add(s_plot, s_dots, s_up, s_line, s_lab)
        with self.voiceover(
            "One part of the answer: past the threshold, test error can <bookmark mark='d'/>come "
            "back down, a second descent. That's called double descent. <bookmark mark='n'/>But not always. Sometimes it stays "
            "high. <bookmark mark='c'/>It depends on the data."
        ):
            # Zoom out: the axis extends past the threshold.
            self.play(Transform(s_plot, plot), Transform(s_dots, dots), Transform(s_up, up),
                      Transform(s_line, line), Transform(s_lab, line_lab), run_time=1.5)
            self.wait_until_bookmark("d")
            self.play(LaggedStart(*[GrowFromCenter(p) for p in second], lag_ratio=0.08), FadeIn(second_lab), FadeIn(illus), run_time=2)
            self.wait_until_bookmark("n")
            self.play(LaggedStart(*[GrowFromCenter(p) for p in stuck], lag_ratio=0.08), FadeIn(stuck_lab), run_time=1.5)
            self.wait_until_bookmark("c")
            self.play(FadeIn(conditions))
        self.wait(0.8)


class Twist(BlogScene):
    def build(self):
        self.slide_title("Is double descent special to neural nets?")
        net = layered_net(3)[0].scale(1.1).move_to(UP * 0.6)
        # Small contrast pictures: the deep net (left) vs. a plain regression line (right).
        small_net = layered_net(3)[0].scale(0.62).move_to(LEFT * 2.6 + UP * 1.75)
        reg_ax = Axes(x_range=[0, 10, 1], y_range=[0, 10, 1], x_length=2.3, y_length=1.25, tips=False,
                      axis_config={"include_ticks": False, "stroke_width": 2}).move_to(RIGHT * 2.6 + UP * 1.75)
        rng = np.random.default_rng(4)
        xs = np.linspace(1, 9, 9)
        pts = VGroup(*[Dot(reg_ax.c2p(x, 1.2 + 0.8 * x + rng.normal(0, 0.8)), radius=0.05, color=TEST_COLOR) for x in xs])
        fit = Line(reg_ax.c2p(0.3, 1.4), reg_ax.c2p(9.7, 9.0), color=HIGHLIGHT, stroke_width=4)
        reg = VGroup(reg_ax, pts, fit)
        net_lab = T("neural net", 28, GREY_A).next_to(small_net, DOWN, buff=0.15)
        reg_lab = T("linear regression", 28, GREY_A).next_to(reg, DOWN, buff=0.15)
        net_lab.align_to(reg_lab, DOWN)
        clip = headline(r"Surprises in high-dimensional\\ridgeless least squares interpolation",
                        "Hastie, Montanari, Rosset \\& Tibshirani", 2019).move_to(DOWN * 0.35)
        note = T(r"``ridgeless'' $=$ no regularization", 30, GREY_A).next_to(clip, DOWN, buff=0.25)
        punch = T(r"This video: double descent on real data,\\with plain linear regression.", 36, HIGHLIGHT).next_to(note, DOWN, buff=0.3)
        with self.voiceover("Was double descent something special about neural networks?"):
            self.play(FadeIn(net))
        self.wait(1.0)
        with self.voiceover(
            "<bookmark mark='c'/>No. "
            "In 2019, Hastie and colleagues worked it out in <bookmark mark='r'/>plain linear regression, with no "
            "regularization at all. <bookmark mark='p'/>"
            "So this video reproduces double descent on a real data set, with plain linear regression."
        ):
            self.wait_until_bookmark("c")
            self.play(Transform(net, small_net), FadeIn(net_lab))
            self.wait_until_bookmark("r")
            self.play(Create(reg_ax), LaggedStart(*[GrowFromCenter(d) for d in pts], lag_ratio=0.1),
                      FadeIn(reg_lab), FadeIn(clip, shift=UP * 0.2), FadeIn(note), run_time=1.2)
            self.play(Create(fit), run_time=0.6)
            self.wait_until_bookmark("p")
            self.play(Write(punch))
        self.wait(0.8)


class Roadmap(BlogScene):
    def build(self):
        self.slide_title("The plan")
        top, boxes, links = pyramid(
            r"\textbf{One} reason more parameters can help: the features are \emph{mis-specified},\\"
            r"many weak signals, each carrying a different piece of the picture.",
            [("Two kinds of data", r"curated vs.\\grab bag"),
             ("The experiment", r"well- vs.\\mis-specified"),
             ("Why it works", r"misspecification\\shrinks"),
             ("Practical advice", r"without\\the math")])
        with self.voiceover(
            "Here's one reason, among several: <bookmark mark='top'/>more parameters can help when the "
            "features are mis-specified: many weak signals, each carrying a different piece of the picture. We'll "
            "see when overparameterization helps using <bookmark mark='b0'/>two kinds of data, <bookmark mark='b1'/>an experiment, "
            "<bookmark mark='b2'/>why it works, and <bookmark mark='b3'/>some practical advice, "
            "without the math."
        ):
            self.wait_until_bookmark("top")
            self.play(Create(top[0]), Write(top[1]), run_time=1.5)
            for i in range(4):
                self.wait_until_bookmark(f"b{i}")
                self.play(Create(links[i]), FadeIn(boxes[i], shift=DOWN * 0.2), run_time=0.6)
        self.wait(0.8)


# ---------------------------------------------------------------------------
# 4. Regularization, then double descent
# ---------------------------------------------------------------------------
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
        axis_note = T(r"bar height $=$ how much each feature tells us (illustration)", 28, GREY_B).next_to(panels, DOWN, buff=0.3)
        with self.voiceover(
            "Here's an example. Suppose we want to predict a student's university "
            "entrance exam score, and we have one of two data sets. <bookmark mark='exam'/>The "
            "exam-scores data set has scores from earlier tests in math, science, reasoning and "
            "language: a few features, each carrying a lot of signal. <bookmark mark='social'/>The "
            "social-media data set has each student's activity logs: over a hundred features, each "
            "carrying just a little signal. Maybe one of them is a homework-help chat room."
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
        # Direct labels instead of a legend.
        legend = VGroup(T("exam scores: 4 features capture it all", 30, GREEN).next_to(ax.c2p(6, 1.0), DOWN + RIGHT, buff=0.15),
                        T("social media: each feature adds a little", 30, MIS_COLOR).next_to(ax.c2p(62, 0.55), DOWN + RIGHT, buff=0.1))
        self.slide_title("Few strong features vs. many weak ones")
        with self.voiceover(
            "Now add features one at a time. With exam scores, <bookmark mark='exam'/>four "
            "features capture everything there is to get; more parameters can only add variance. "
            "With social media, <bookmark mark='social'/>each feature adds a little, so a few "
            "parameters can't do well, and the model keeps improving as it gets more."
        ):
            self.play(Create(ax), FadeIn(x_lab, y_lab))
            self.wait_until_bookmark("exam")
            self.play(Create(exam_curve), FadeIn(legend[0]), run_time=1.2)
            self.wait_until_bookmark("social")
            self.play(Create(social_curve), FadeIn(legend[1]), run_time=3)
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

        counter = VGroup(T("sources:", 34), Integer(3, font_size=40)).arrange(RIGHT, buff=0.15).to_corner(UR, buff=0.4).shift(DOWN * 0.8 + LEFT * 0.4)
        with self.voiceover(
            "Another example: suppose we're trying to locate a cell phone. In "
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
            "x, y, and z directly. In the language of Dar and colleagues, they're mis-specified. But "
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

        takeaway = T(r"When the features are poorly chosen,\\overparameterization helps \emph{even more},\\"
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
        cols = VGroup(*real, *noise).arrange(RIGHT, buff=0.07).shift(UP * 0.15)   # leaves room above the captions
        real_lab = T("10 mtcars columns", 32, WELL_COLOR).next_to(real, UP)
        model_lab = T("each model: a plain linear regression, not a neural net", 28, GREY_A).move_to(UP * 2.6)
        # A small copy of the opening chart: plain mtcars is the well-specified data behind the classic U.
        u0 = load_csv(BV_DATA / "u_curve.csv")
        u_ax = Axes(x_range=[0, 11, 5], y_range=[0, U_CAP, 8], x_length=3.6, y_length=2.2, tips=False,
                    axis_config={"include_ticks": False, "stroke_width": 2})
        u_pts = VGroup(*[Dot(u_ax.c2p(x, min(y, U_CAP)), radius=0.05, color=TEST_COLOR) for x, y in zip(u0["params"], u0["test"])])
        u_cap = T("plain mtcars: the classic U", 26, WELL_COLOR).next_to(u_ax, DOWN, buff=0.12)
        # Built for explaining (fit on all 32 cars): weight dominates; cylinders and horsepower mostly repeat it.
        explain = VGroup(T(r"$\bullet$ weight alone explains about 75\% of mpg", 24, GREY_A),
                         T(r"$\bullet$ cylinders and horsepower mostly repeat it", 24, GREY_A)
                         ).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
        best = int(np.argmin(u0["test"]))
        sweet = VGroup(Arrow(u_ax.c2p(u0["params"][best], u0["test"][best]) + UP * 0.7,
                             u_ax.c2p(u0["params"][best], u0["test"][best]) + UP * 0.1, buff=0, color=HIGHLIGHT,
                             stroke_width=3, max_tip_length_to_length_ratio=0.3),
                       T(r"sweet spot: 3--4 parameters", 20, HIGHLIGHT))
        sweet[1].next_to(sweet[0], UP, buff=0.04)
        mini_u = VGroup(u_ax, u_pts, sweet, u_cap, explain.next_to(u_cap, DOWN, buff=0.2)).move_to(noise.get_center())
        noise_lab = T("+ 20 columns of pure noise", 32, GREY_B).next_to(noise, UP).align_to(real_lab, DOWN)
        well = T(r"well-specified: draw from the 10 mtcars columns", 32, WELL_COLOR)
        mis = T(r"mis-specified: draw from all 30 columns", 32, MIS_COLOR)
        VGroup(well, mis).arrange(DOWN, aligned_edge=LEFT, buff=0.2).next_to(cols, DOWN, buff=0.4)
        with self.voiceover(
            "To test this, here are two data sets built from the classic mtcars data, predicting "
            "cars' fuel efficiency. <bookmark mark='ws'/>On its own, mtcars is well-specified: it's the "
            "data behind the classic U at the start of this video, best at three or four parameters. It was built "
            "for explaining: fit all ten "
            "columns, and weight alone explains about three quarters of mileage, with cylinders and horsepower "
            "mostly repeating what weight says. "
            "<bookmark mark='lr'/>Each model is a plain linear regression, not a neural net, and "
            "in both data sets each model draws its columns at random. "
            "<bookmark mark='well'/>The well-specified one draws from the ten mtcars columns, like "
            "the exam scores. The <bookmark mark='mis'/>mis-specified one adds twenty columns of "
            "pure random noise and draws from all thirty: a grab bag, like the social media logs. "
            "<bookmark mark='why'/>That's on purpose: it builds the mis-specified setting from Dar "
            "and colleagues' theory. The noise columns carry nothing, but each small model sees "
            "only a random handful of columns, so it holds just a slice of the real signal."
        ):
            self.play(FadeIn(real, lag_ratio=0.1), FadeIn(real_lab))
            self.wait_until_bookmark("ws")
            self.play(FadeIn(mini_u, shift=LEFT * 0.2))
            self.wait_until_bookmark("lr")
            self.play(FadeOut(mini_u), run_time=0.5)
            self.play(FadeIn(model_lab))
            self.wait_until_bookmark("well")
            self.play(FadeIn(well))
            self.wait_until_bookmark("mis")
            self.play(FadeIn(noise, lag_ratio=0.05), FadeIn(noise_lab), FadeIn(mis))
            self.wait_until_bookmark("why")
            self.play(Transform(model_lab, T("modified to fit the conditions for double descent (Dar et al.)", 28,
                                             HIGHLIGHT).move_to(model_lab)))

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
            "ten. More columns means more chances to hit the real signal. Each model also gets an "
            "intercept, so its parameters are its columns plus one."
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
        plot = self.error_axes(32, self.Y_CAP, 5, 2, y_title="Test error (RMSE, mpg)",
                               x_title="Number of parameters (columns + intercept)")
        ax = plot[0]
        setup = T(r"10 training cars, test on the other 22, 1000 resamples", 30, GREY_A).to_corner(UR, buff=0.35).shift(DOWN * 0.75)
        well = self.dots(ax, d["params"], d["test_well"], WELL_COLOR, y_cap=self.Y_CAP)
        mis = self.dots(ax, d["params"], d["test_mis"], MIS_COLOR, y_cap=self.Y_CAP)
        line = DashedLine(ax.c2p(THRESHOLD, 0), ax.c2p(THRESHOLD, self.Y_CAP), color=WHITE, stroke_opacity=0.7)
        th_lab = T(r"threshold:\\10 parameters", 28).next_to(ax.c2p(THRESHOLD, 1.6), RIGHT, buff=0.15)
        # Direct labels instead of a legend.
        legend = VGroup(T("well-specified", 32, WELL_COLOR).next_to(well[6], LEFT, buff=0.3),
                        T("mis-specified", 32, MIS_COLOR).next_to(ax.c2p(22, 5.8), UP, buff=0.45))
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
        def level(y, color):
            return DashedLine(ax.c2p(0, y), ax.c2p(32, y), color=color, stroke_width=2.5, stroke_opacity=0.8)

        lines = VGroup(level(4.97, MIS_COLOR), level(5.96, MIS_COLOR), level(4.06, WELL_COLOR))
        with self.voiceover(
            "Compare the bests. The mis-specified data's biggest model, at "
            "<bookmark mark='big'/>4.97, beats its own best small model, at "
            "<bookmark mark='small'/>5.96. More parameters really did help. But it still loses to "
            "the <bookmark mark='well'/>well-specified sweet spot, at 4.06."
        ):
            self.play(FadeOut(setup))
            self.wait_until_bookmark("big")
            self.play(FadeIn(best_mis_big), Create(lines[0]), Indicate(mis[-1], color=HIGHLIGHT, scale_factor=2))
            self.wait_until_bookmark("small")
            self.play(FadeIn(best_mis_small), Create(lines[1]), Indicate(mis[2], color=HIGHLIGHT, scale_factor=2))
            self.wait_until_bookmark("well")
            self.play(FadeIn(best_well), Create(lines[2]), Indicate(well[2], color=HIGHLIGHT, scale_factor=2))
        self.wait(1.5)
        self.play(FadeOut(lines))
        self.wait(0.3)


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

        def total(x):
            return min(5.9, missp(x) + variance(x))

        miss_c = ax.plot(missp, x_range=[1, 31], color=GREEN, stroke_width=5)
        var_c = ax.plot(variance, x_range=[1, 31, 0.05], color=PURPLE_B, stroke_width=5)
        total_c = ax.plot(lambda x: total(x), x_range=[1, 31, 0.05], color=WHITE, stroke_width=7)
        def label(text, color, at, target, side):
            t = T(text, 28, color).move_to(ax.c2p(*at))
            a = Arrow(t.get_edge_center(side), ax.c2p(*target), buff=0.08, color=color, stroke_width=3,
                      max_tip_length_to_length_ratio=0.15)
            return VGroup(t, a)

        # Direct labels, each with a short arrow to its own curve (the curves crowd together on the right).
        legend = VGroup(
            label(r"misspecification error:\\falls as more real signal gets in", GREEN, (25, 4.05), (29.5, missp(29.5)), DOWN),
            label(r"variance: peaks at the threshold\\(poor conditioning)", PURPLE_B, (25, 5.45), (13, variance(13)), LEFT),
            label(r"total test error: double descent", WHITE, (19.5, 2.85), (19.5, total(19.5)), DOWN),
        )
        source = T(r"schematic, after Dar et al.\ (2021), Fig.~4", 26, GREY_B).to_corner(DR, buff=0.3)
        why_here = T(r"Why exactly here?\\(companion video)", 28, HIGHLIGHT).move_to(ax.c2p(4.6, 5.5))
        # The companion video's thumbnail (no viewing order assumed).
        v3_thumb = ImageMobject(str(Path(__file__).parent.parent / "double-descent-interpolation-threshold" /
                                    "youtube" / "thumbnail.jpg")).set_width(1.9)
        v3 = Group(v3_thumb, SurroundingRectangle(v3_thumb, buff=0, color=GREY_B, stroke_width=2))
        v3.to_corner(UR, buff=0.25)
        why_arrow = Arrow(why_here.get_right(), ax.c2p(THRESHOLD - 0.25, 5.1), buff=0.12, color=HIGHLIGHT, stroke_width=3,
                          max_tip_length_to_length_ratio=0.3)
        with self.voiceover(
            "Dar and colleagues explain it by splitting the error further. A "
            "<bookmark mark='m'/>misspecification error falls as the model gets more parameters, "
            "because more of the real signal gets in. A <bookmark mark='v'/>variance term peaks at "
            "the interpolation threshold, where the fit is poorly conditioned: tiny wiggles in the "
            "training data swing the weights wildly. "
            "<bookmark mark='t'/>Add them up, and you get double descent. <bookmark mark='q'/>In their words, poor "
            "conditioning creates the interpolation peak, and decreasing misspecification can make "
            "the second descent beneficial. <bookmark mark='nx'/>Why does the spike sit exactly at the "
            "threshold? The companion video shows why, with linear algebra."
        ):
            self.play(Create(ax), FadeIn(x_lab, y_lab, source))
            self.wait_until_bookmark("m")
            self.play(Create(miss_c), FadeIn(legend[0]))
            self.wait_until_bookmark("v")
            self.play(Create(var_c), FadeIn(legend[1]))
            self.wait_until_bookmark("t")
            self.play(Create(total_c), FadeIn(legend[2]), run_time=1.5)
            self.wait_until_bookmark("q")
            quote = VGroup(T(r"``Poor conditioning creates the interpolation peak, and decreasing", 26, HIGHLIGHT),
                           T(r"misspecification can make the second descent beneficial.'' (Dar et al., 2021)", 26, HIGHLIGHT)
                           ).arrange(DOWN, buff=0.06)
            qgroup = VGroup(quote).move_to(UP * 2.62)
            self.play(FadeIn(qgroup, shift=UP * 0.1))
            self.wait_until_bookmark("nx")
            self.play(FadeOut(qgroup), FadeIn(why_here), GrowArrow(why_arrow), FadeIn(v3, shift=UP * 0.1))

        self.play(FadeOut(ax, x_lab, y_lab, miss_c, var_c, total_c, legend, source, why_here, why_arrow, v3))


class WhatToDo(BlogScene):
    def build(self):
        self.slide_title("Practical advice, without the math")
        cards = VGroup()
        for head, body, color in [
            ("Well-specified features", r"Find the few that work.\\A small model will do;\\more features won't help.", WELL_COLOR),
            ("Lots of low-signal features", r"Use as many as you can,\\far past the threshold.\\Avoid parameters $\approx$ examples.", MIS_COLOR),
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
            "you can, and stay well clear of the threshold: being near it is the worst place to be. "
            "And <bookmark mark='c'/>if "
            "you don't know which kind of data you have, <bookmark mark='e'/>experiment."
        ):
            cards[2][1][1].set_opacity(0)   # "Experiment." waits for the narration
            for i, mark in enumerate("abc"):
                self.wait_until_bookmark(mark)
                self.play(FadeIn(cards[i], shift=UP * 0.2))
            self.wait_until_bookmark("e")
            self.play(cards[2][1][1].animate.set_opacity(1))
        why_q = T(r"Why did double descent only get widespread attention recently,\\if it doesn't even require neural nets to see?",
                  40, HIGHLIGHT).move_to(UP * 0.9)
        # Then: a few carefully measured features (a ruler, four tall bars). Now: a flood of weak signals.
        ruler = VGroup(Rectangle(width=2.6, height=0.32, color=GREY_A, stroke_width=2, fill_color=GREY_E, fill_opacity=1),
                       *[Line([-1.2 + 0.2 * i, 0.16, 0], [-1.2 + 0.2 * i, 0.16 - (0.16 if i % 5 == 0 else 0.09), 0],
                              color=GREY_A, stroke_width=2) for i in range(13)])
        then_bars = signal_bars(np.array([1.0, 0.75, 0.5, 0.25]), 2.6, 1.7, GREEN, gap=0.2)
        then_lab = T(r"\textbf{Then:} a trickle of\\carefully measured data", 30, GREEN)
        then = VGroup(then_lab, ruler, then_bars).arrange(DOWN, buff=0.3).move_to(LEFT * 3.4 + DOWN * 0.55)
        flood_vals = np.random.default_rng(5).exponential(1.0, 120)
        now_bars = signal_bars(0.6 * flood_vals / flood_vals.max(), 5.0, 1.7, MIS_COLOR, gap=0.008)
        now_lab = T(r"\textbf{Now:} a flood of\\low-signal data", 30, MIS_COLOR)
        now = VGroup(now_lab, now_bars).arrange(DOWN, buff=0.5).move_to(RIGHT * 3.2 + DOWN * 0.55)
        now_bars.align_to(then_bars, DOWN)
        now_lab.align_to(then_lab, UP)
        self.play(FadeOut(cards))
        self.slide_title("Why only now?")
        with self.voiceover(
            "Why did double descent only get widespread attention recently, if it doesn't even require neural nets "
            "to see?"
        ):
            self.play(FadeIn(why_q))
        self.wait(1.2)
        with self.voiceover(
            "Look at the data. <bookmark mark='then'/>We used to have a trickle of carefully measured "
            "data. <bookmark mark='now'/>Now our digital world produces a flood of massive, "
            "low-signal data sets. <bookmark mark='ideal'/>Those are often ideal conditions for double descent. "
            "<bookmark mark='ours'/>In fact, our own experiment had to take a well-specified data set and dilute it, "
            "with twenty columns of pure noise, so each model sees only a slice of the real signal. That's what let "
            "more parameters win, even though the clean data's small model was still best overall."
        ):
            self.play(why_q.animate.scale(0.75).move_to(UP * 2.55))
            self.wait_until_bookmark("then")
            self.play(FadeIn(then_lab), FadeIn(ruler), LaggedStart(*[GrowFromEdge(b, DOWN) for b in then_bars], lag_ratio=0.3),
                      run_time=1.5)
            self.wait_until_bookmark("now")
            self.play(FadeIn(now_lab), LaggedStart(*[FadeIn(b, shift=DOWN * 1.5) for b in now_bars], lag_ratio=0.03),
                      run_time=3)
            ideal = T(r"often ideal conditions for double descent", 30, HIGHLIGHT).next_to(now_bars, DOWN, buff=0.3)
            self.wait_until_bookmark("ideal")
            self.play(FadeIn(ideal, shift=UP * 0.1))
            ours = T(r"(our experiment diluted mtcars with 20 noise columns)", 24, GREY_A).next_to(ideal, DOWN, buff=0.12)
            self.wait_until_bookmark("ours")
            self.play(FadeIn(ours))
        self.wait(0.8)


class Credits(BlogScene):
    def build(self):
        self.slide_title("Try it yourself")
        lines = VGroup(
            T(r"Code: \texttt{github.com/jeanimal/farewell\_bias\_variance} (R)", 34),
            T(r"\texttt{github.com/jeanimal/double\_descent\_dar} (Python)", 34),
            T(r"Dar, Muthukumar \& Baraniuk (2021), \emph{A Farewell to the Bias-Variance Tradeoff?}", 30, GREY_A),
            T(r"Belkin, Hsu, Ma \& Mandal (2019), \emph{Reconciling modern machine learning}\\"
              r"\emph{practice and the bias-variance trade-off}", 30, GREY_A),
            T(r"Belkin, Hsu \& Xu (2020), \emph{Two models of double descent for weak features}", 30, GREY_A),
            T(r"Hastie, Montanari, Rosset \& Tibshirani (2019), \emph{Surprises in}\\"
              r"\emph{high-dimensional ridgeless least squares interpolation}", 30, GREY_A),
        ).arrange(DOWN, buff=0.28).shift(UP * 0.3)
        lines.shift(UP * 0.35)
        nxt = T(r"Companion video: \emph{why} the spike happens\\exactly at the interpolation threshold", 32,
                HIGHLIGHT).next_to(lines, DOWN, buff=0.35)
        with self.voiceover(
            "The code for these experiments is on the author's GitHub, linked in the description. The ideas "
            "come from the papers listed here. <bookmark mark='next'/>The companion video gives deeper "
            "intuition on why the spike happens exactly at the interpolation threshold. "
            "Thanks for watching."
        ):
            self.play(FadeIn(lines, lag_ratio=0.25))
            self.wait_until_bookmark("next")
            self.play(Write(nxt))
        self.wait(1)

        card = end_card("How double descent breaks the shackles of the interpolation threshold")
        self.play(FadeOut(lines, nxt), FadeOut(self._title), FadeIn(card), run_time=1)
        self.wait(10)


class Thumbnail(BlogScene):
    """YouTube thumbnail (not part of the video): render with -s -qh. Also -r 1200,675 for X/Bluesky."""
    SQUARE = False

    def build(self):
        sim = load_csv(DATA / "well_vs_mis.csv")
        u = load_csv(BV_DATA / "u_curve.csv")
        cap = 22
        ax = Axes(x_range=[0, 31, 5], y_range=[0, cap, 4], x_length=7.4 if not self.SQUARE else 11,
                  y_length=4.6 if not self.SQUARE else 5.2, tips=False,
                  axis_config={"include_ticks": False, "stroke_width": 4})
        ax.to_corner(DL, buff=0.5) if not self.SQUARE else ax.move_to(DOWN * 2.6)
        r = 0.13
        blue = VGroup(*[Dot(ax.c2p(x, min(y, cap)), radius=r, color=TEST_COLOR) for x, y in zip(u["params"], u["test"])])
        purple = VGroup(*[Dot(ax.c2p(x, y), radius=r, color=PURPLE_B)
                          for x, y in zip(sim["params"], sim["test_mis"]) if x > THRESHOLD and y is not None and y <= cap])
        line = DashedLine(ax.c2p(THRESHOLD, 0), ax.c2p(THRESHOLD, cap), color=RED, stroke_width=5)
        up = Arrow(ax.c2p(THRESHOLD, cap - 1.2), ax.c2p(THRESHOLD, cap + 1.6), buff=0, color=TEST_COLOR, stroke_width=8,
                   max_tip_length_to_length_ratio=0.35)
        self.add(ax, line, blue, purple, up)
        if self.SQUARE:
            title = VGroup(T(r"\textbf{More parameters,}", 96, HIGHLIGHT), T(r"\textbf{less error?}", 96)).arrange(DOWN, buff=0.2)
            title.move_to(UP * 3.3)
            sub = T(r"How millions of parameters can avoid overfitting", 46, GREY_A).next_to(title, DOWN, buff=0.4)
        else:
            title = VGroup(T(r"\textbf{More}", 104, HIGHLIGHT), T(r"\textbf{parameters,}", 104, HIGHLIGHT),
                           T(r"\textbf{less error?}", 104)).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
            title.to_corner(UR, buff=0.5)
            sub = VGroup(T(r"double descent,", 46, GREY_A), T(r"even in linear regression", 46, GREY_A)
                         ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).next_to(title, DOWN, buff=0.4, aligned_edge=LEFT)
        self.add(title, sub)


class SocialSquare(Thumbnail):
    """Square social image (not part of the video): render with -s -r 1080,1080."""
    SQUARE = True


SCENE_ORDER = [Title, ClassicalPicture, DeepNets, WhyHeadlines, SecondDescent, Twist, Roadmap,
               TwoDatasets, PhoneLocation, Misspecified, GrabBag, Results, Why, WhatToDo, Credits]
