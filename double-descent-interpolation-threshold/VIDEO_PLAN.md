# Video plan: How double descent breaks the shackles of the interpolation threshold

- **Watch:** `media/double_descent_draft_1080p60.mp4`. Finished drafts are also uploaded as GitHub
  release assets (private), e.g.
  [draft 3](https://github.com/jeanimal/blog-videos/releases/tag/double-descent-draft-3).
  Rendered videos stay out of git history (`media/` is ignored). The quick 480p draft is
  `media/double_descent_draft_480p15.mp4`.
- **Voice:** Microsoft Edge neural voice "Ava" via `edge-tts` (free, no API key; it sends the
  narration text to Microsoft). To compare voices, listen to the samples in
  `media/voice_samples/` and change `VOICE` at the top of `scenes.py`. OpenAI or ElevenLabs
  would need an API key; manim-voiceover supports both.
- **Re-render:** `./render.sh ql` (fast draft) or `./render.sh qh` (1080p). One scene:
  `../.venv/bin/manim -ql scenes.py ThreeCases`.
- **Data:** `simulate.py` re-runs your notebook's experiments in numpy and writes `data/*.csv`
  (mtcars plus 20 noise columns, columns sampled without replacement, MAE on held-out rows,
  1000 resamples per point). It also records the median size of the fitted weights.

## Story structure (Minto pyramid)

The governing thought comes first; each level below answers "why?" or "how do we know?" for the
level above it. The `Roadmap` scene shows this pyramid, and it reappears with the current branch
highlighted at the start of the "Why" and "Escape" sections.

**Governing thought:** The test-error spike sits where parameters = training rows, because there
the model has exactly one solution and must fit the noise.

1. **Theory to test** (Dar, Muthukumar & Baraniuk 2021): test error depends on the
   parameterization ratio p/N. Below 1 it follows the bias-variance U; at 1 it spikes; above 1 it
   can descend a second time.
2. **How we test it:** resample one small data set (mtcars) so that we control both numbers in
   p/N.
   - Sample **rows** to set N (train on N random cars, test on the rest).
   - Sample **columns** to set p (one weight per column, plus the intercept). This is unusual:
     most analyses use every column.
   - Average over 1000 resamples, so the curves reflect p/N and not one lucky split.
   - **Experiment 1:** mtcars only, 15 training rows, 1–10 columns. p/N stays below 1, so we can
     only see the bias-variance U. That confirms the classic theory but can't reach the
     threshold.
   - **Experiment 2:** to get past p/N = 1 we need more columns than rows, so we add 20 random-noise
     columns (30 in all) and train on 7 rows. The spike is at 6 columns (+ intercept = 7 = N),
     followed by a second descent. Noise columns also match Dar et al.'s favorable condition (a
     little signal hidden among many noisy features).
   - **Experiment 3:** vary N from 3 to 7. The spike moves to N − 1 columns every time, so it's
     the threshold that causes it, not anything about particular columns.
3. **Why:** with exactly as many equations as unknowns there's one solution and no freedom.
   Noise moves it wildly (ThreeCases, Shackled), and the weights blow up (Weights). With fewer or
   more parameters, a rule (least squares, minimum norm) chooses a stable solution.
4. **Escape:** regularization (ridge) gives freedom even at the threshold and removes the spike.
   Double descent itself is the expensive route: lots of data and parameters.

## Scenes (draft 2, 2026-10-29)

| # | Scene | Covers (blog section) | Visuals |
|---|---|---|---|
| 1 | `ColdOpen` | Opening | The real 7-row double-descent plot appears; the spike flashes red on "explodes"; then the title card |
| 2 | `UCurve` | Figures 1, 1b | mtcars table (mpg boxed as the target, Mazda RX4 highlighted, 10 feature columns); then the U-shaped test curve and falling train curve |
| 3 | `DoubleDescent` | Figure 2, munging, parameterization ratio | Data matrix: 10 blue columns + 20 grey noise columns, 7 training rows highlighted. Spike at 6; train error hits 0; "6 columns + 1 intercept = 7 parameters = 7 rows"; threshold and regions labeled on the plot; p/N card |
| 4 | `MovingSpike` | Figure 4 | Big yellow row count and a growing stack of training rows on the left; the spike and its dashed line move right, timed to the narration ("Four rows…") |
| 5 | `ThreeCases` | "Why? The shackles!" | Three panels of lines in the plane: 3 equations (least squares), 2 equations (one crossing), 1 equation (closest to origin). Then noise wobbles the lines and each chosen point leaves a trail. The exact crossing streaks across the panel; the others barely move |
| 6 | `Shackled` | Interpolation | **New noise framing:** true effect x = 4, measurement 10 = 8 signal + 2 noise, so 10 = 2x forces x = 5 and "fitted noise" is braced |
| 7 | `Underparameterized` | Underparameterization, figure 5 | 10 = 2x vs 10 = 5x on a number line; RSS parabola with a sliding dot to 140/58 ≈ 2.41 |
| 8 | `Overparameterized` | Overparameterization, figures 6–7 | Line of solutions; circle grows from the origin to touch at (1, 2) |
| 9 | `Weights` | **New** (also replaces Reflection) | Test error and the size of the weights side by side; same shape, peak at 6. Closing line: "Algebra's best case… is the worst case for noisy data" |
| 10 | `Ridge1D` | Postlude, figure 9 | RSS, penalty and ridge curves; minimum moves from x = 5 to x = 4, and a dashed "true effect" line at 4 pays off the noise framing |
| 11 | `Ridge2D` | Overparameterized ridge, figure 8 | α slider pulls the solution from (1, 2) toward the origin, then a zoom-in at α = 1 shows the small miss (9.52) and the smaller weights |
| 12 | `RidgeData` | Figures 10–11 | OLS vs ridge, then zoom to 0–12 with the spike marked off-chart |
| 13 | `Conclusion` | Conclusions | 2×2 grid of mini-visuals from earlier scenes, one per lesson; then the repo and paper card |

## Changes from draft 1 (your review)

1. **Weights blow up** (new `Weights` scene). Median ‖w‖ in the data has the same double-descent
   shape as the test error (2.1 → 14.8 at 6 columns → 1.3 at 30).
2. **Three cases as lines in the plane**, with noise. A and B are nearly parallel
   (2x + 4y = 10, 2.5x + 4y = 11), so the exact solution swings across the panel while least
   squares and minimum norm barely move.
3. **Ridge zoom.** `Ridge2D` zooms in around (1, 2), and the spoken numbers are mostly gone.
4. **Cold open** on the real spike before the title.
5. **Visual lessons** grid; `Reflection` folded into `Weights`.
6. **Polish:**
   - all plain text is set in LaTeX, so it matches the math
   - "=" in the p/N formula
   - MovingSpike y-axis capped at 30, with off-chart arrows
   - ridge curves all exit at the top of the plot
   - circle no longer clipped
7. **Neural voice**, with narration synced to animations via bookmarks.
8. **MovingSpike row count:** big yellow number, a growing stack of row bars, a pulse on each
   change, and narration timed to each step.
9. **Noise framing** (`Shackled` + `Ridge1D`): truth x = 4, measured 10 = 8 + 2. The narration
   says plainly that ridge landing exactly on 4 is partly luck, and that in general it just
   pulls weights toward zero.

## Open questions for you

- Do you like the noise framing (scenes 6 and 10), or should the toy examples stay as in the post?
- Voice: Ava, or one of the other samples?
- ThreeCases says the lines "tend to be nearly parallel right at the threshold". That's the
  standard ill-conditioning story (a random square matrix tends to be badly conditioned) and
  matches the weight-norm data, but it's a claim the blog doesn't make. Keep it?

## Feedback to address next (2026-10-29)

- **Font too thin** to read comfortably. Make a comparison frame (CM Bright, Fira Sans + Fira Math, stroke-thickened CM, with bigger minimum sizes) and let the user pick.
- **Shackles aren't visible.** Proposal discussed: springs (least squares) / shackles (exact solution) / bead on a wire (min norm) in the ThreeCases panels, with ridge as an extra spring to the origin that turns the shackles into springs.
- **The ridge section is confusing and unmotivated.** It should start from the problem shown in `Weights` (huge weights at the threshold), so "charge for big weights" is the obvious next idea. Then show ridge in the shackled panel, then on the data. Consider cutting or shrinking `Ridge2D`.
- **Unclear what the ridge plots show** (x, y, or weights?). Root cause: the toy equations call the unknowns x and y, but in regression x is the data and y the target, and here the unknowns are the *weights*. Rename the unknowns w₁, w₂ throughout (ThreeCases, Shackled, Underparameterized, Overparameterized, Ridge1D, Ridge2D), label the axes "weight 1" and "weight 2", and title each plot "weight space" vs. "error vs. columns".
- Fixed: audio dropouts. The scenes were stream-copied together, which misaligned the narration; `join.py` now pads each scene's audio and re-encodes one continuous track.

## Ideas for later

- Literal shackles (an SVG) snapping shut on x = 5 in `Shackled` and breaking open in `Ridge1D`.
- A "pause and predict" beat before `MovingSpike`: "Where will the spike be with 4 rows?"
- Thumbnail and YouTube title card.
