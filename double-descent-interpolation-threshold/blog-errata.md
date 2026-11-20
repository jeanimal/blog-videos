# Errata: "How double descent breaks the shackles of the interpolation threshold"

Found while turning the post into a video (2026-10-28). Checked against the post PDF, the
`double_descent_dar` notebook, and a numpy re-run of the simulations (`simulate.py`, results in
`data/`). The video narration avoids all of these.

## Math errors

1. **Minimum-L2 solution of `10 = 2x + 4y`** (text after Figure 7).
   Says: "the L2-minimizing solution is (x=2, y=4)".
   Should be: **(x=1, y=2)**, which is the highlighted row of Figure 7. (2, 4) doesn't even solve
   the equation: 2·2 + 4·4 = 20.

2. **Figure 8, row (0.95, 1.90)**, and the sentence below it.
   Prediction 2(0.95) + 4(1.9) = 9.5, so RSS = (10 − 9.5)² = **0.25**, not 0.3025
   (0.3025 = 0.55²). Ridge = 0.25 + 4.5125 = **4.7625**, not 4.8150.
   The row is still the minimum in the table, so the conclusion holds. Optional addition: the
   exact ridge optimum (α = 1) is (10/21)·(2, 4) ≈ (0.952, 1.905), so the grid search landed
   very close.

## The spike is at num_rows − 1 columns, not num_rows

sklearn's `LinearRegression(fit_intercept=True)` fits an intercept, so p = num_columns + 1 and
interpolation happens at **num_columns = num_rows − 1**. The plots show this correctly; the text
doesn't match them:

3. **Figure 4 bullets**: "3 rows ... peak at 3 columns", "4 rows ... 4 columns", "5 rows ... 5
   columns". The plot shows peaks at **2, 3, 4, 5, 6** columns for 3–7 rows.
4. **Ridge section** (after Figure 10): "With OLS, we saw a big spike ... at 7 sampled columns".
   Figure 2 and Figure 11 show it at **6**.
5. **Figure 11 caption**: "OLS has a spike in error at the interpolation threshold of 7 columns"
   should be **6**.
6. **Prelude**: "to do a run at the interpolation threshold, we would call
   `test_train_split_by_rows_and_cols(X, y, num_rows=8, num_columns=8)`" should be
   `num_columns=7` (with an intercept). The function name is also backwards: the library
   function is `train_test_split_by_rows_and_cols`.
7. The general statements "peak at the interpolation threshold when num_columns = num_rows",
   "(because num_rows = num_columns)" in "Why? The shackles!", and "creating training sets where
   num_rows = num_columns" in Conclusions are fine if you say **parameters** instead of
   **columns**, or add a sentence about the intercept. One sentence near Figure 2 fixes all of
   these: *"sklearn fits an intercept, so p = columns + 1, and the spike is at
   columns = rows − 1."* (The notebook notices this offset and leaves it "for further
   investigation"; this is the explanation.)

## Data facts

8. **mtcars has 10 predictor columns, not 9.** `mt_cars.csv` has mpg plus 10 numeric columns
   (cyl, disp, hp, drat, wt, qsec, vs, am, gear, carb). The plots stop at 9 because the notebook
   uses `range(1, X.shape[1])`, which excludes the last value. So:
   - "32 models of car using 9 numeric variables" should be **10**.
   - "This created a data set of 9 + 20 = 29 columns" should be **10 + 20 = 30**. (This also
     resolves the conflict with the earlier "30 parameters".)
   - Figures 1, 1b, 2, 10 and 11 stop one column short of the full data set. That's harmless, but
     you could say "up to 9 of the 10 columns".
9. **Plateau value** (after Figure 10): "the more generalization error went down until it
   plateau at about 3.5." Figure 10 levels off at about **3.8** (its lowest point is ~3.72), and
   the re-run also levels off around 3.8–3.9.

## Citations

10. Dar et al. is cited as **(2023)** in "Why is double descent so interesting?" but as
    **(2021)** everywhere else and in the References. The arXiv paper is 2021 (2109.02355).
    Check which one the link goes to.

## Smaller wording issues

11. "I list a few possible options for x and y in **figure 5**." That table is **Figure 6**.
12. "Every row would result in `x2+4y` having a value of 10" should be `2x+4y`.
13. "the pair with the shortest distance, x² + y², also called the L2 norm". x² + y² is the
    **squared** L2 norm (the distance is √(x² + y²)). The tables and ridge use the squared
    version, which is standard for ridge, so just say "squared L2 norm" once.
14. Figure 9 caption: "Selecting (x, y)" but there is only x.
15. Typos: "doulbe" (Fig 2 intro), "again**when**" (definition), "the the bias-variance",
    "Error initial decreases" (Fig 1 caption), "But the math complicated", "num_colums",
    "artifically", "paramters", "mostly likely", "Rember", "which well-studied", "becuase
    ittrained", "regressions" (ridge regressions), "controling", "inution", "a simple linear
    regressions" (intro; also "simple linear regression" usually means one predictor; "ordinary
    linear regression" may be clearer).

## Suggested additions (recommendations, not errors)

- **Why one exact solution swings so much (2026-11-20).** The post explains that at the threshold
  there is exactly one solution, so it must fit the noise. Consider adding *why* that hurts so
  much: at the threshold the equations are often nearly redundant (in two unknowns, the lines are
  nearly parallel), so a tiny wobble in the data moves their crossing point a long way. In linear
  algebra terms, a square system tends to be badly conditioned. This matches the post's own data:
  the fitted weights blow up at the threshold. The video says "When the lines are nearly parallel,
  as they often are right at the threshold, a tiny wobble sends it flying."
- **Error metric (2026-11-20).** `double_descent_mtcars_reg.ipynb` sets
  `metric = mean_absolute_error` (with `root_mean_squared_error` commented out), while its text
  says "We will look at the train and test error with the root mean squared metric". The earlier
  post's R code uses RMSE. Pick one; RMSE matches least squares and Error² = bias² + variance.
