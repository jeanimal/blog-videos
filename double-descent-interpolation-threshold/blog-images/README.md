# Blog images for "How double descent breaks the shackles of the interpolation threshold"

Made from the video's scenes (2026-11-20). Suggested place: the "Why? The shackles!" section.

| File | What | Suggested caption |
|---|---|---|
| `three_cases.png` (1920×1080) | Still: three equations, two unknowns (least squares, with springs pulling toward each line); two (one exact crossing); one (the circle from the origin touches the line at the closest point). Unknowns labeled as weights $w_1$, $w_2$. | "Too many, exactly enough, too few equations. Least squares balances the springs; the exact solution has no choice; minimum norm picks the point closest to the origin." |
| `three_cases_noise.gif` (800 px, 12 s loop) | The same three panels while the lines wobble with noise. The least-squares and minimum-norm points barely move; the exact solution (red) swings along the nearly parallel lines. | "Add noise: only the exact solution is shackled to it." |

**Alt text (still):** Three panels of lines in the plane of two weights. Left: three lines form a
triangle and a yellow point in the middle is held by three springs, one to each line. Middle: two
nearly parallel lines cross at a red point. Right: one line, and a yellow circle centered at the
origin just touches it at a yellow point.

**Alt text (GIF):** The lines in each panel wobble. The yellow points barely move; the red point
in the middle panel slides far back and forth along the nearly parallel lines, leaving a long red
trail.

Re-render: `../.venv/bin/manim -s -qh scenes.py ThreeCasesStill` (still) and `-qh scenes.py
ThreeCases`, then cut the GIF from the noise part with ffmpeg (palettegen/paletteuse, 12 fps, 800 px).
