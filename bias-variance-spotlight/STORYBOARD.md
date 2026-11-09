# Storyboard: Spotlight on the bias-variance trade-off

Source: Medium post "Spotlight on the bias-variance trade-off: Why more data is not always
better" (Sep 6, 2022). First in a planned series:

1. **Bias-variance (this video, short):** the classical picture.
2. **How millions of parameters can avoid overfitting** (`../millions-of-parameters-misspecified-features/`):
   double descent, and when it helps (mis-specified features).
3. **Breaking the shackles of the interpolation threshold** (`../double-descent-interpolation-threshold/`):
   why the spike happens and how to escape it.

Target length: about 5–6 minutes. Same style as the shackles video: dark slides, a title on every
slide, a Minto-pyramid roadmap, the Ava neural voice, real data where we plot data.

## Story (Minto pyramid)

**Governing thought:** To predict new data, the best model uses only the parameters it needs. Too
few and it's biased; too many and it chases the quirks of whichever sample it got (sampling
variance).

1. **Fitting vs. predicting.** More parameters always fit the training data better (like more pixels
   make a sharper photo), down to zero error at the interpolation threshold. But prediction error on
   new data is U-shaped, with a sweet spot in between.
2. **Two kinds of error.** Test error splits into bias (how far the best model of this size is from
   the truth) and sampling variance (how far a model fitted to one sample lands from that best
   model). Error² = bias² + variance.
3. **The spotlight picture.** Truth is a sphere floating in 3D; the model can only report a shadow
   on the 2D floor. The best shadow is directly underneath (bias = the sphere's height). Each data
   sample is a spotlight somewhere on the ceiling, casting its own shadow (variance = their
   spread). Fewer dimensions: more bias, less spread. More dimensions: no bias, more spread.
4. **Beyond.** Deep nets with millions of parameters work anyway. Bias-variance never looked far
   past the interpolation threshold. Cliffhanger into video 2.

## Data

`simulate.py` uses the well-specified experiment from `jeanimal/farewell_bias_variance`, with
the train/test split bug fixed (see `blog-errata.md`):
- train on 10 random mtcars cars, test on the other 22, 1000 resamples;
- sample 1–9 of the 10 predictors, plus an intercept, so 2–10 parameters;
- least squares via pseudo-inverse; root mean squared error (mpg).

| Parameters | 2 | 3 | **4** | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|
| Train RMSE | 3.80 | 2.84 | 2.25 | 1.93 | 1.66 | 1.38 | 1.07 | 0.68 | 0.12 (≈0, interpolation) |
| Test RMSE | 4.86 | 4.19 | **4.06** | 4.26 | 4.85 | 6.05 | 12.8 | 13.7 | 124 |

The sweet spot is at 4 parameters, matching the blog.

## Scenes

| # | Scene | Slide title(s) | Visuals | Narration beats |
|---|---|---|---|---|
| 1 | `Title` | (title card) | Title, subtitle "Why more data is not always better", byline | Reads the title |
| 2 | `MoreData` | "Is more data always better?" | A data grid; "more examples" grows rows downward, "more parameters" grows columns rightward | More data can mean two things. For decades we've known that using every parameter isn't best: there's a sweet spot, and a theory for why |
| 3 | `Roadmap` | "The plan" | Pyramid: governing thought, then four branches built one by one | Punchline first, then the four steps |
| 4 | `Fitting` | "Fitting: more parameters always help" → "The interpolation threshold" | A "photo" of a sphere sharpening from 2×2 to 32×32 pixels; then real mtcars training error falling to zero at 10 parameters (= 10 training cars), with a dashed threshold line | More pixels always make a more realistic photo; more parameters always fit better; at 10 parameters the 10 cars fit exactly |
| 5 | `Predicting` | "Predicting: the U-shaped curve" → "Same size, different samples" | Test error dots: U with a "sweet spot" arrow at 4; the point at 10 goes off the chart. Then 40 individual resamples per size as faint dots, spreading out near the threshold | Prediction error is U-shaped, best at 4. Each faint dot is one random sample of 10 cars; near the threshold the answer depends wildly on which cars you drew. That spread is sampling variance |
| 6 | `Spotlight` | "Two kinds of error" → "A spotlight analogy" | 3D: a floor grid (the model's 2D world) and a floating sphere (the truth). An overhead light casts the best shadow straight down; a red line shows its height (bias). Spotlights appear at random ceiling spots, each casting its own shadow (orange); the shadows scatter (variance). A right triangle: bias (vertical) and spread (horizontal) give total error, so Error² = bias² + variance. Slow camera rotation | Definitions of bias and sampling variance, then the analogy, then the Pythagorean formula |
| 7 | `Dimensions` | "Too few dimensions" → "Too many dimensions" | 3D: the model shrinks to a single line on the floor (latitude only): shadows snap to the line, the best point moves away (more bias), the spread shrinks. Then the model gets height: estimates float in 3D around the sphere (no bias) but scatter in all directions (more variance). A caption for 4–5 dimensions | The trade-off in one picture |
| 8 | `Summary` | "The bias-variance trade-off" | Back to the U curve: left side labeled "too few: bias", right side "too many: variance", sweet spot "happy middle" | "Samples of data are spotlights on reality…" summary; the ideal model uses exactly the parameters it needs |
| 9 | `Beyond` | "But…" → "Try it yourself" | The U curve's x-axis extends far past the threshold into a region marked "?"; "millions of parameters"; then credits | Deep nets have millions of parameters and still predict well. Bias-variance never studied what happens far past the threshold. That's the next video. Credits: Hastie, Tibshirani & Friedman; Belkin et al.; the spotlight code and data code on GitHub |

## Notes and decisions

- **Formula:** the narration calls Error² = bias² + variance the decomposition "for a model's
  estimate" and says it ignores noise in the new data itself, which adds a third, irreducible term
  in the usual statement.
- **Bias definition:** follows the blog (best model in the class vs. the truth). For least squares
  this equals the usual definition (average fitted model vs. truth); the narration doesn't dwell
  on the difference.
- **Regularization** isn't in this post, so it's not in this video. It belongs to video 2 or 3.
- **Text size:** labels use larger minimum sizes than the first video. The font family is still
  Computer Modern; changing it is pending your pick from a comparison frame.

## Draft 2 changes (2026-11-09, from the user's review)

- **Caption-safe layout:** nothing in the bottom ~15% of the frame (`CAPTION_SAFE_BOTTOM`). The
  captions the user saw ("sampling variants") were speech recognition from the player; the video
  now embeds exact-text captions, and `media/bias_variance_draft_1080p60.srt` is for YouTube.
- **Direct labels in the 3D scenes** (Tufte / 3Blue1Brown style): each label sits next to its
  object in the object's color, faces the camera, and fades when the narration moves on. The
  camera rotates more slowly.
- **Wording:** "the best model with this many parameters" (not "of this size").
- **Variance:** the triangle is now explained as Error² = bias² + (sampling error)², then
  averaged over samples, with variance = (std. dev. of sampling error)².
- **Credits:** the jsfiddle link is gone (the animation is Manim code in this repo, which is
  private); the line now says "Animations made with Manim".
