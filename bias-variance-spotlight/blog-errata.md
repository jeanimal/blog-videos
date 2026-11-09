# Errata: "Spotlight on the bias-variance trade-off"

Medium, Sep 6, 2022. Found while making the video (2026-11-08). None of these change the post's
argument; the narration avoids or fixes them.

## Content

1. **Missing noise term in the formula.** "Error² = bias² + variance" leaves out the irreducible
   noise in the new data. The usual statement is expected squared error = bias² + variance +
   σ². Fine for the sphere analogy, where the truth is fixed, but worth one clause in the post.
   The video says the formula "ignores noise in the new data itself."
2. **Bias definition is a simplification.** The post defines bias as the best model in the class
   vs. the truth. The textbook definition compares the *average* fitted model to the truth. They
   coincide for ordinary least squares (the average fit is the best-in-class projection), which
   is the case here, but not in general (e.g. regularized or nonlinear fitting). A short
   parenthetical would cover it.
3. **The data behind the U-curve figure.** The figure is a schematic redrawn from Belkin et al.
   If you add a real-data version, note that the R code in `jeanimal/farewell_bias_variance`
   has a train/test leakage bug (see the errata in `../millions-of-parameters-misspecified-features/`).
   The video uses a corrected re-run: sweet spot at 4 parameters, as in the blog.

## References

4. **ESL citation:** "T. Hastie, T. Hastie, R. Tibshirani, and J. H. Friedman" lists Hastie twice.
   Should be "T. Hastie, R. Tibshirani, and J. H. Friedman." The same typo is in the
   "Farewell to bias-variance" post.

## Small wording issues

5. "And from that formula, the effect of number of parameters is not obvious" is missing its
   period.
6. Subtitle "Why more data is not always better": the post is about more *parameters* (columns),
   not more examples (rows). The intro explains this, but a reader skimming the subtitle may
   expect a point about sample size. Optional: "Why more parameters are not always better".
