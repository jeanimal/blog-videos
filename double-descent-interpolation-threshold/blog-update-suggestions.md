# Suggested updates to the post "How double descent breaks the shackles of the interpolation threshold"

Written 2026-11-22, after finishing video 3. These are **suggestions, not errata**: they bring the post
in line with what the video learned while being made. The actual mistakes are in `blog-errata.md`
(the (1, 2) minimum-norm solution, the Figure 8 numbers, the spike at N − 1 columns, 10 columns not
9); fix those too while editing. Ordered by importance.

## 1. Switch the error measure to RMSE (do before video 3 goes public)

The notebook `double_descent_mtcars_reg.ipynb` sets `metric = mean_absolute_error` (with
`root_mean_squared_error` commented out), while its own text says "the root mean squared metric".
The earlier post's R code and videos 1–3 all use RMSE, and RMSE matches what least squares minimizes
and the bias-variance equation (Error² = bias² + variance).

1. In the notebook, comment out `metric = mean_absolute_error` and uncomment
   `metric = root_mean_squared_error`. Re-run all cells.
2. Re-export every error figure: Figures 1, 1b, 2, 4, 10 and 11. The y-axis label will change
   automatically ("Mean of root_mean_squared_error"); consider a friendlier label such as
   "Test error (RMSE, mpg)".
3. Re-read every sentence that quotes an error value (for example the plateau value after
   Figure 10, also flagged in `blog-errata.md` item 9) and update the numbers. Expect values about
   25% higher; the shapes and the spike positions don't change.
4. Optional, one sentence: "Error is root mean squared error (RMSE), in miles per gallon."

## 2. Lead the experiment with its motivation

Today the post says "To get an overparameterized regime… since the theory said double descent was
most likely… I added 20 columns of random noise." The reason (build the data set the theory
describes) is the point of the experiment, so put it first, and give plain mtcars as the "before":

> On its own, mtcars is a well-specified data set: its columns, like engine size and horsepower,
> were measured and published in a 1974 car magazine, then collected for teaching regression,
> because they might matter for fuel efficiency (unlike software logs, which record whatever a
> program happened to output). With 15 training rows it shows the classic bias-variance U, and no
> spike. So what does it take to get one? Dar et al.'s theory says double descent is most likely
> with a little real signal, hidden among many noisy features, and more parameters than training
> rows. So I deliberately modified mtcars to fit those conditions: I added 20 columns of pure random
> noise and trained on just 7 cars.

(Check the history before publishing: the R documentation says the data was extracted from the 1974
*Motor Trend* US magazine; it was popularized for regression teaching by Henderson & Velleman, 1981.)

## 3. Name the unknowns as weights

The toy equations use x and y for the unknowns (e.g. "I list a few possible options for x and y in
figure 6", "(x=1, y=2)"). In regression, x is the data and y the target, so readers can't tell
whether a plot is in data space or weight space. Call them w₁ and w₂ (or w for one unknown):
`10 = 2w₁ + 4w₂`, the minimum-norm solution (w₁, w₂) = (1, 2), Figure 8's ridge solution
(w₁, w₂) ≈ (0.952, 1.905). Label figure axes "weight 1" and "weight 2".

## 4. Add the "why it swings" sentence at the shackles

Already drafted in `blog-errata.md` ("Suggested additions"): at the threshold the equations are often
nearly redundant (two nearly parallel lines), so a tiny wobble in the data moves their crossing a long
way. This is what turns "one solution" into "bound to follow the noise", and it matches the post's own
weight-norm data.

## 5. Say that the minimum-norm solution is what the software returns

The overparameterized section presents picking the point closest to the origin as an analyst's
choice. Add: "This is also what standard least-squares software (the pseudo-inverse; scikit-learn's
LinearRegression) returns by default when there are more columns than rows, and it's why the real
test error falls after the spike." That links the toy picture to the real curve.

## 6. Sharpen the conclusion: two escapes, not equal

The post's Postlude and Conclusions already contrast regularization ("cheap") with double descent.
Make the difference explicit; it also makes the title read as the thesis:

> Regularization is the cheap way to break the shackles: choose one number, alpha (for example by
> cross-validation), and it tames the spike on any data set. Double descent is the expensive way: it
> needs much more data and computing, and it only pays off on certain data sets, like those with
> many weak features. But when it works, as in today's giant neural nets, more parameters can keep
> helping.

Accuracy note: ridge removes the *spike*; it can't add signal the features don't have, so it doesn't
make every model good.

## 7. Use the video's pictures

- Embed video 3 at the top (a YouTube link on its own line becomes a player on Medium).
- In the "shackles" section, add `blog-images/three_cases.png` (least squares as springs, the
  padlocked exact solution, the circle picking the minimum-norm point) and
  `blog-images/three_cases_noise.gif` (only the exact solution swings with noise). Captions and alt
  text are in `blog-images/README.md`.
- Link the series: "Part 1: Spotlight on the bias-variance trade-off" and "Part 2: Even linear
  regression can escape the bias-variance trade-off", with their videos.

## 8. Small consistency points

- Training rows vs. parameters: say once that p counts the intercept, so 6 columns + 1 intercept = 7
  parameters = 7 rows (this also explains the N − 1 errata).
- Define RSS where it first appears as "the total squared miss on the training data" (the post
  defines it as "the residual sum of squared errors", which is fine; just keep it next to the first
  use).
