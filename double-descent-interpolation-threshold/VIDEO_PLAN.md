# Video plan: How double descent breaks the shackles of the interpolation threshold

First full draft rendered 2026-10-28, overnight, without an outline review (you asked me to skip
it this time). Everything here is a draft to react to.

- **Watch:** `media/double_descent_draft_1080p60.mp4` (about 10.5 min). There's also a quick
  480p version, `media/double_descent_draft_480p15.mp4`.
- **Voice:** gTTS draft voice. Final voice is still open (OpenAI or ElevenLabs).
- **Re-render:** `./render.sh ql` (fast draft) or `./render.sh qh` (1080p). One scene:
  `../.venv/bin/manim -ql scenes.py Ridge2D`.
- **Data:** `simulate.py` re-runs your notebook's experiments in numpy (same setup: mtcars plus 20
  standard-normal noise columns, columns sampled without replacement, MAE on held-out rows,
  1000 resamples per point) and writes `data/*.csv`. The plots in the video come from these
  files, not from tracing the blog figures. The numbers are close to the post's but not identical
  (different random draws, and 1000 resamples instead of 300).

## Scenes

| # | Scene | Length | Covers (blog section) | Visuals |
|---|---|---|---|---|
| 1 | `Intro` | 0:47 | Opening + "Why is double descent so interesting?" | Title; schematic double-descent curve (like Dar et al. fig 1) with under/over-parameterized regions and the threshold |
| 2 | `UCurve` | 1:06 | Figures 1 and 1b | mtcars, 15 training rows: test dots form a U, then train dots keep falling. Mazda RX4 "memorizing" example |
| 3 | `DoubleDescent` | 1:21 | Figure 2, parameterization ratio, munging | 10 + 20 noise = 30 columns, 7 rows. Spike at 6 flashes red; train error hits 0 at 6; "6 columns + 1 intercept = 7 parameters = 7 rows"; p/N and the three regimes |
| 4 | `MovingSpike` | 0:31 | Figure 4 | One plot morphing from N = 3 to 7 rows; a red dashed line follows the spike at N − 1 columns |
| 5 | `ThreeCases` | 0:57 | "Why? The shackles!", Interpolation | The three cases of linear systems, with the middle one highlighted; 10 = 2x on a number line, x = 5 |
| 6 | `Underparameterized` | 1:00 | Underparameterization, figure 5 | 10 = 2x and 10 = 5x disagree on a number line; RSS parabola with a sliding dot that settles at 140/58 ≈ 2.41 |
| 7 | `Overparameterized` | 1:00 | Overparameterization, figures 6 and 7 | Line of solutions 2x + 4y = 10 in the plane; a dot slides along it (RSS = 0); a circle grows from the origin until it touches at (1, 2) |
| 8 | `Reflection` | 0:24 | Reflection | Three lines of text: best case in algebra, worst with noise |
| 9 | `Ridge1D` | 0:55 | Postlude, figure 9 | RSS, x² and ridge curves for 10 = 2x; the minimum moves from x = 5 to x = 4 |
| 10 | `Ridge2D` | 0:50 | Overparameterized ridge, figure 8 | α slider moves the ridge solution from (1, 2) toward the origin; at α = 1, (0.952, 1.905); corrected numbers for the (0.95, 1.9) row |
| 11 | `RidgeData` | 0:45 | Figures 10 and 11 | OLS (orange) vs ridge (blue), then zoom in on the bottom of the plot |
| 12 | `Conclusion` | 1:05 | Conclusions | Four numbered lessons; repo link and the Dar et al. reference |

(Lengths are from the 480p draft. The 1080p render has the same timing.)

## Decisions I made without you (please check)

1. **Narrator voice is first person, but light.** It mostly says "we", plus "my GitHub" at the
   end. Easy to change if you want it more personal ("In my blog post…").
2. **All errata are corrected in the narration** (see `blog-errata.md`):
   - min-norm solution is (1, 2)
   - (0.95, 1.9) has RSS 0.25 and ridge 4.7625
   - the spike is at rows − 1 *columns*, explained on screen as columns + intercept = parameters
   - mtcars has 10 columns, so 10 + 20 = 30
   - the plateau is about 3.8, not 3.5
3. **"Parameters", not "columns".** The narration says the spike is where *parameters* equal
   training rows, and explains the intercept the first time it comes up (scene 3). Scene 4
   repeats it for N = 3.
4. **The "x² + y² is the L2 norm" wording became "squared L2 norm".**
5. **I cut** the sklearn `train_test_split` API discussion (Prelude). It's code detail that
   doesn't animate well. The repo link at the end covers it.
6. **I added** two things that aren't in the post:
   - the circle-touching-the-line picture of the minimum-norm solution (scene 7)
   - the α slider showing ridge pulling the solution toward the origin (scene 10)

   Both are the "visual intuition" the post asks for, in 3Blue1Brown style.
7. **RidgeData zoom.** Ridge and OLS overlap visually at the 0–55 scale, so the scene zooms to
   0–12 and caps the spike with an "↑ 50" label. The narration says ridge is lower at every size
   up to about 20 columns, after which they're tied around 3.8. That's what the re-run data shows
   (in the post's Figure 11, too).
8. **No photos.** The handcuffs photo isn't used. The "shackles" are only verbal so far.

## Ideas for the next pass

- **Shackles visual:** literal shackles (an SVG) snapping shut on the single solution x = 5 in
  scene 5, and breaking open in scene 9 when ridge moves it to 4.
- **Tables:** show the blog's tables (figures 5–9) as Manim `Table`s that fill in row by row.
  Right now the key numbers are shown in a readout instead.
- **Prediction scene:** before scene 4, ask the viewer "where will the spike be with 4 rows?"
  and pause.
- **Pacing:** gTTS reads numbers awkwardly ("0 point 9 5 2"). A better TTS voice will fix most
  of that. Scene 10's narration is the densest; consider cutting the nearby-point comparison.
- **Thumbnail and title card** for YouTube.
- **Linking the two errors:** the min-norm and ridge scenes could show the train/test dots from
  scene 3, to tie the toy algebra back to the experiment.
