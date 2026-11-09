# Storyboard: How millions of parameters can avoid overfitting

Source: blog post "How millions of parameters can avoid overfitting: Both linear regression and
deep learning can leverage a massive number of mis-specified features" (the "Farewell to
bias-variance" article discussion). Second in the series:

1. **Spotlight on the bias-variance trade-off** (`../bias-variance-spotlight/`): the classical U.
   This video assumes it and skips the post's refresher section.
2. **This video:** double descent exists, and *when* it helps: mis-specified features.
3. **Breaking the shackles** (`../double-descent-interpolation-threshold/`): *why* the spike
   happens, and the escape.

Target length: about 8 minutes. Same style: dark slides, a title on every slide, a pyramid
roadmap, the Ava voice, and real data for every data plot.

## Background research (details in `blog-errata.md`)

- Dar, Muthukumar & Baraniuk (arXiv:2109.02355), **section 3.1.3**, states three conditions as
  "sufficient and necessary for good generalization of the minimum ℓ2-norm interpolator under a
  well-specified model", then says misspecification error "will usually decrease with
  overparameterization… and therefore further contributes to the double descent phenomenon."
- Same paper, section 2.4: "poor conditioning creates the interpolation peak and … decreasing
  model misspecification can make the second descent beneficial." This is the video's
  one-sentence explanation.
- Also there: Belkin et al. characterized double descent with "weak features" selected uniformly
  at random from a larger pool. That's exactly the mtcars-plus-noise design, sampling columns at
  random.
- Belkin et al. first posted Dec 2018 and introduced the term "double descent".
- The blog figure's R code had a train/test leakage bug. The corrected re-run supports the same
  conclusions (table below).

## Story (Minto pyramid)

**Governing thought:** Piling on parameters can beat a small model when your features are
mis-specified: many weak, partial signals. But a small model on well-specified data still wins.

1. **Double descent is real** (Belkin et al. 2018): past the interpolation threshold, test error
   can fall again, even without regularization, and even in linear regression.
2. **It depends on the data.** Curated, high-signal features ("exam scores") need only a few
   parameters. A grab bag of weak signals ("social media logs", phone telemetry) needs many.
3. **The experiment:** mtcars (well-specified) vs. mtcars plus 20 random columns sampled at
   random (mis-specified, Belkin's "weak features"). Only the mis-specified data gets a beneficial
   second descent, and it still loses to the well-specified sweet spot.
4. **Why** (Dar et al.): the spike comes from poor conditioning at the threshold; the second
   descent comes from misspecification error shrinking as more features come in.
5. **What to do:** well-specified data → find the few features that work. A pile of low-signal
   features → use as many as you can. Don't know → experiment. That's also why we see this now:
   the digital world produces lots of low-signal data.

## Data (`simulate.py`, corrected re-run)

Train on 10 random mtcars cars, test on the other 22, 1000 resamples, least squares via
pseudo-inverse with an intercept, RMSE. Parameters = sampled columns + 1.

| | best below threshold | at threshold (10) | most parameters |
|---|---|---|---|
| well-specified (10 mtcars columns) | **4.06** at 4 | 124 | — (max 10) |
| mis-specified (+20 noise columns) | 5.96 at 4 | 348 | **4.97** at 31 |

## Scenes

| # | Scene | Slide title(s) | Visuals | Narration beats |
|---|---|---|---|---|
| 1 | `Title` | (title card) | Title, subtitle, byline | Reads the title |
| 2 | `Puzzle` | "An 'impossible' result" | The U curve from video 1 (real data); a bar comparing a deep net's parameters to its training examples; a student memorizing an exam | Classical theory says this should overfit; it doesn't. Seen in deep nets, kernel methods, wide nets, and even linear regression |
| 3 | `Roadmap` | "The plan" | Pyramid: governing thought plus four branches | Punchline first |
| 4 | `DoubleDescent` | "The old workaround: regularization" → "Double descent" | A brief penalty picture; then the schematic double-descent curve (after Dar et al. Fig. 1) with regions labeled | Regularization was consistent with the theory; the surprise is low error *without* it. Belkin et al. named the second descent |
| 5 | `TwoDatasets` | "Two kinds of data" | Two panels. "Exam scores": 4 tall signal bars. "Social media logs": 120 short bars. Then a "signal captured vs. number of features" chart: exam saturates at 4; social rises slowly and keeps rising | Predicting university entrance exam scores. Curated features need few parameters; a grab bag of weak signals rewards more |
| 6 | `PhoneLocation` | "Many weak signals" | A map with a phone. Telemetry sources (towers, wifi, bluetooth, check-ins) each give a fuzzy ring; the combined estimate tightens as sources are added | No single source is the phone's x, y, z (they're mis-specified), but 100 weak ones beat 3 |
| 7 | `Misspecified` | "What 'mis-specified' means" | True drivers vs. the model's features; the Dar et al. quote, read aloud | Underparameterized models of such data are badly mis-specified, so adding features helps more |
| 8 | `GrabBag` | "The experiment: a grab bag of columns" | The data matrix (10 blue mtcars columns + 20 grey noise columns). Random draws of p columns, with a counter of real columns drawn rising as p grows (on average 10p/30) | Belkin et al.'s "weak features": columns picked at random from a big pool. Small p usually misses most real columns |
| 9 | `Results` | "Well-specified vs. mis-specified" | Blue and red test-error curves, threshold at 10 parameters, off-chart spikes; red's second descent; three labeled numbers (4.06, 5.96, 4.97) | Only the mis-specified data gets a second descent that beats its own small models, but it still loses to the well-specified sweet spot |
| 10 | `Why` | "Why it works" | Schematic (labeled as such, after Dar et al. Fig. 4): a misspecification error curve falling with p, plus a variance curve peaking at the threshold, adding up to double descent. The three conditions from section 3.1.3, simplified | "Poor conditioning creates the peak; shrinking misspecification makes the second descent beneficial" |
| 11 | `WhatToDo` | "So what should you do?" | Three cards, then "why now": a growing pile of low-signal data | The post's practical advice |
| 12 | `Credits` | "Try it yourself" | Code links; Dar et al., Belkin et al., Hastie et al.; next video teaser (shackles) | Credits and a pointer to the next video |

## Decisions

- **No refresher.** The bias-variance U is shown only as a recap (it has its own video).
- **The conditions are framed as the paper frames them:** they're about when interpolation is
  harmless, and misspecification is an extra push. This is slightly different from the post's
  "necessary and sufficient conditions for double descent" (see errata 6).
- **Sejnowski's "should not be possible" quote is paraphrased**, not quoted, until verified.
- **Phone tracking:** keeps the post's "in theory, if authorization were granted" caveat.
