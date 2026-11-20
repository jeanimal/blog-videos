"""Font comparison stills for the series (not part of any video).

Render all:  ../.venv/bin/manim -s -qh font_compare.py CurrentCM ThickCM CMBright FiraSans SansMath
"""
from manim import *

PREAMBLES = {
    "CurrentCM": "",
    "ThickCM": "",
    "CMBright": r"\usepackage{cmbright}",
    "FiraSans": r"\usepackage[T1]{fontenc}" "\n" r"\usepackage[sfdefault,lining]{FiraSans}" "\n" r"\usepackage{newtxsf}",
    "SansMath": r"\usepackage[T1]{fontenc}" "\n" r"\usepackage{sansmathfonts}" "\n" r"\renewcommand{\familydefault}{\sfdefault}",
}
LABELS = {
    "CurrentCM": "A. Current: Computer Modern (thin)",
    "ThickCM": "B. Computer Modern, thickened strokes",
    "CMBright": "C. CM Bright (sans, made for screens)",
    "FiraSans": "D. Fira Sans + matching sans math",
    "SansMath": "E. Computer Modern Sans + sans math",
}


class FontSample(Scene):
    KEY = "CurrentCM"

    def construct(self):
        tpl = TexTemplate()
        tpl.add_to_preamble(PREAMBLES[self.KEY])
        stroke = 1.1 if self.KEY == "ThickCM" else 0

        def t(s, size, color=WHITE):
            m = Tex(s, font_size=size, color=color, tex_template=tpl)
            return m.set_stroke(color, width=stroke) if stroke else m

        def m(s, size, color=WHITE):
            x = MathTex(s, font_size=size, color=color, tex_template=tpl)
            return x.set_stroke(color, width=stroke) if stroke else x

        title = t("Why the spike sits at the interpolation threshold", 46).to_edge(UP, buff=0.4)
        body = t(r"With exactly as many equations as unknowns, there is one solution,\\"
                 r"and the noise moves it wildly.", 36).next_to(title, DOWN, buff=0.6)
        eq1 = m(r"10 = 2w_1 + 4w_2", 48, YELLOW)
        eq2 = m(r"\text{ridge} = \text{RSS} + \alpha\,\lVert w \rVert^2", 48)
        eqs = VGroup(eq1, eq2).arrange(RIGHT, buff=1.2).next_to(body, DOWN, buff=0.7)
        small = t(r"weight 1 \quad weight 2 \quad test error (MAE) \quad 7 training rows", 26, GREY_B).next_to(eqs, DOWN, buff=0.7)
        nums = t(r"0 \quad 5 \quad 10 \quad 15 \quad 20 \quad 25 \quad 30", 28).next_to(small, DOWN, buff=0.4)
        label = Text(LABELS[self.KEY], font_size=26, color=BLUE_B).to_edge(DOWN, buff=0.35)
        self.add(title, body, eqs, small, nums, label)


class CurrentCM(FontSample):
    KEY = "CurrentCM"


class ThickCM(FontSample):
    KEY = "ThickCM"


class CMBright(FontSample):
    KEY = "CMBright"


class FiraSans(FontSample):
    KEY = "FiraSans"


class SansMath(FontSample):
    KEY = "SansMath"
