# Storyboard v2 (draft 2026-11-25): mechanism-first intro, case 3 saved for Escape 1

Status: **sketch for review, nothing built yet** (except the intro preview,
`media/preview_intro_mechanism.mp4`, which this revises). Changed sections have the most detail.

Governing idea (Minto top): *The spike is one exact solution, shackled to the noise. Two escapes:
many solutions to choose from, or a pull toward small weights.*

## 0. Title (4 s, unchanged)

## 1. Intro: the irony (about 65 s) — CHANGED

On-screen title: **"An irony"**, then **"Two equations, two unknown weights"**.

1. **The irony (5 s).**
   > "Here's an irony: the best case in high school algebra is the worst case for a model that
   > learns from data."

   *Wording note:* "deep learning models" would overclaim (this video's examples are linear
   regression, and the spike shows up in both). "A model that learns from data" covers both and
   sets up "even linear regression" later.
2. **Algebra's best case (15 s).** `x + 2y = 5` and `3x + 4y = 11` appear; their lines draw on x, y
   axes.
   > "Two equations, two unknowns. You graphed them with the unknowns on the axes: each equation is
   > a line, and they cross at exactly one point. One answer: algebra's best case."
3. **Relabel (10 s).** Axes x, y → w₁, w₂; equations → "row 1: 1w₁ + 2w₂ = 5", "row 2: …"; the
   model ŷ = w₁x₁ + w₂x₂ appears.
   > "In regression, the unknowns are the model's weights, and each equation is one training row.
   > Each line holds every pair of weights that fits that row exactly."
4. **The worst case (12 s).** Lines wobble; the point swings, leaving a red trail; padlock.
   > "But in algebra, the numbers are exact. In statistics, they're noisy. The one answer must
   > follow every wobble. It's shackled to the noise: the worst case for a model."
5. **New data (12 s, unchanged idea).** Dashed "new data" lines with their own noise; gold gaps.
   > "New data bring new lines. The shackled answer keeps missing them: it doesn't generalize."

   Footnote: "Gap to a row's line ∝ prediction error on that row. Derivation: link in the
   description."
6. **Linear regression on real data (20 s, unchanged).** mtcars curve, spike with padlock at
   rows = parameters; sketched stays-high paths; ours falls below "where it started": double descent.
7. **The question (3 s).** "So how do models break free?"

## 2. The plan (about 25 s) — wording CHANGED

Top: "The spike: one exact solution, shackled to the noise. Two escapes: many solutions, or a
pull toward small weights." Boxes: **Why the spike?** · **Escape 1: why can more parameters
help?** · **Escape 2: what does regularization do?** · **Real data: three predictions**.

## 3. Why the spike: three cases (about 2:30, was 3:20) — CHANGED

**Setup slide: shorter.** The intro already set up weight space, so this becomes a 15 s
reminder: the three-row table, "each row = one line in weight space", the candidate dot, "Which
point should we choose?" (Cut: the build-up from table → model → equations → numbers, about 30 s.)

**Case 1, more rows than weights:** unchanged (billiard ball, springs, least squares, fitted model,
springs footnote).

**Case 2, as many rows as weights:** unchanged (one solution, algebra's best case; callback:
"the irony from the start").

**Case 3, fewer rows than weights: now left OPEN.**
- Remove a row: one line, so every point on it fits exactly. The dot slides along the line,
  undecided; a "?" rides on it.
- Caption: "infinitely many solutions: which one?"
- > "With fewer rows than weights, every point on the line fits the data perfectly. Infinitely
  > many solutions. Which one should the model pick? Hold that question: it's the first escape."
- (Moved out: the circle, the minimum-norm rule, gradient descent from zero. All go to Escape 1.)

**Noise: cases 1 and 2 only.** Case 3 stays dimmed with its "?" (its line wobbles, but there's no
chosen point to watch).
> "Now add noise. With extra rows, least squares averages the noise out: the point barely moves.
> But at the threshold, the one solution must follow every wobble. Those are the shackles."

## 4. Escape 1: far past the threshold (about 1:20, was 0:46) — CHANGED, the heart

Title: **"Escape 1: more parameters than rows"**. Box: "why can more parameters help?"

1. **Back to the open question (10 s).** Case 3 enlarged, the dot still sliding with its "?".
   > "Back to case three: many perfect fits. Which one?"
2. **The rule: closest to the origin (20 s).** The circle grows from the origin until it touches
   the line; the point settles: "minimum-norm solution: the smallest weights that fit exactly."
   > "A natural choice is the fit with the smallest weights: grow a circle from the origin until it
   > touches the line. And you don't have to add this rule yourself. Gradient descent, started
   > from zero, lands exactly here, with no regularization at all. It's what standard
   > least-squares software returns, too."
3. **It tames the sampling variance (25 s): the three cases side by side, all moving** (the
   thumbnail picture). Case 1 springs calm, case 2 flying with the padlock, case 3 circle calm.
   > "Now add the same noise to all three. Least squares averages it out. The shackled solution
   > flies. And the minimum-norm solution barely moves: with many fits to choose from, it isn't
   > forced to follow the noise. More parameters tamed the sampling variance."
4. **But variance isn't everything (15 s).** On screen: "low variance ✓ · low bias? depends on the
   data". Small inset: the intro's chart, the stays-high sketch vs our curve.
   > "Taming variance isn't the whole story. Whether this choice also gets close enough to the
   > truth, to beat the best small model, depends on the data: that's the companion video."
5. **The point (10 s).**
   > "So more parameters can help, even in plain linear regression. That's not a deep-learning
   > mystery. Deep nets like AlexNet use the same escape at scale, with gradient descent doing the
   > choosing. That's how double descent breaks the shackles."

   On screen: "More parameters CAN help: even for linear regression." Then the punch line.

## 5. Escape 2: regularization (about 1:15, unchanged)

Definition → ridge formula → ridge as a spring to the origin in the shackled case; noise; "the
shackles have become springs".

## 6. Real data: three predictions (about 4:40, unchanged, plus small edits)

Setup (well-specified U, Dar's conditions, the modification) → Prediction 1 (spike at rows =
parameters; moving the spike by changing the training rows) → Prediction 2 (weights blow up) →
Prediction 3 (ridge removes the spike). Green "confirmed" banners.

*Small edit:* Prediction 2's "past the threshold, the minimum-norm rule picks the smallest
weights" now calls back to Escape 1's circle ("the circle from Escape 1").

(The separate Escape 1 prediction draft, `PredictionEscape1`, stays out.)

## 7. What we learned (about 1:20) — point 3 CHANGED

1. Double descent isn't just neural nets; linear regression shows it.
2. The spike sits where parameters = training rows, and moves with them.
3. **Why:** one exact solution must follow the noise. Fewer parameters: least squares averages
   the noise. More: many fits, and gradient descent's minimum-norm choice tames the variance.
   **Whether it also beats the best small model depends on the data.**
4. Ridge: cheap and reliable. Double descent: needs the right data, and much more compute.

## Length

| Section | v1 (draft 15) | v2 (estimate) |
|---|---|---|
| Intro | 1:14 | 1:05 |
| Why the spike (setup + cases + noise) | 3:20 | 2:30 |
| Escape 1 | 0:46 | 1:20 |
| Everything else | 7:59 | 8:00 |
| **Total** | **13:19** | **about 12:55** |

## Open questions

- The irony sentence: "a model that learns from data" (recommended) vs. "deep learning models"?
- Case 3's "?": a slowly sliding dot, or a static row of faint candidate dots?
- In Escape 1, step 4: a small inset of the intro's chart, or just words?

## Decisions 2026-11-26 (after the 13:44 render; not built yet)

1. **Three-cases grid verdicts: option A.** One large symbol plus a short phrase in every cell, mirrored
   between the rows so the grid shows the irony:
   - Algebra: ✗ no exact answer · ✓ one answer: the best case · ? infinitely many answers
   - Statistics: ✓ fine: averages out noise · ✗ the worst: follows the noise · ? better than the threshold
   - ✓ green, ✗ red, ? yellow.
2. **Link the new-data gaps to the spike (the key to the spike).** In the noise beat, new-data lines and gold
   gaps in case 1 *and* case 2; a small dimmed error curve under the title with live markers whose height is
   the average gap in each panel (case 1 low, case 2 jumping high at the spike, case 3 "?"). Narration: "Test
   error is exactly this: the gaps to new data, averaged over many new rows…". In Escape 1's all-three noise
   step, case 3 gets gaps too and its marker drops low on the right, completing the double-descent shape.
   About +25 s, recovered by cutting: the "Remember the irony" sentence (noise beat), the "Zoom in…" part of
   Prediction 2, and the pause-and-predict in Moving the spike.
