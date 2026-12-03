# Errata: "How millions of parameters can avoid overfitting" (Farewell to bias-variance)

Found while planning the video (2026-11-08). Checked against the post PDF, the R code in
`github.com/jeanimal/farewell_bias_variance`, a corrected re-run (`simulate.py`), and the current
arXiv version of Dar, Muthukumar & Baraniuk (arXiv:2109.02355).

## The figure's data (most important)

1. **Train/test leakage in `splitTrainTest()`** (`src/bias_variance.R`). Training rows are
   `sample(nrow(X), n_train)`, but the test set is `X[-(1:n_train), ]`: every row except the
   *first* n_train, not every row except the *training* rows. So test sets usually contain some
   training cars, which an interpolating model predicts perfectly. The fix:
   `X_test <- X[-train_idx, col]` and `y_test <- y[-train_idx]`.
   - Effect: the blue (well-specified) curve in the "well-specified vs mis-specified" figure ends
     calmly at about 5.7 at p = 10. With a correct split it **spikes** there too (mean RMSE about
     124 at p = 10, from 4.06 at p = 4). Errors near the threshold in the red curve are also
     understated.
   - **The post's conclusions survive the fix.** Re-run: well-specified best = 4.06 (p = 4);
     mis-specified best below the threshold = 5.96 (p = 4); mis-specified at p = 31 = 4.97. The
     second descent beats its own small models but not the well-specified best, as the post says.
2. **`cyl` is never sampled.** `col <- sample((2:ncol(X)), ...)` skips column 1 of X, which is
   `cyl` (mpg was already removed). That's why the notebook says mtcars has "only 9 columns"; it
   has 10 predictors. Harmless for the figure, but the comments are wrong. Use `1:ncol(X)`.
3. The notebook's own text cites Dar et al. "section 3.1.3" (correct); the post says 3.3.3 (see 5).

## Content

4. **Dangling references to the "floating sphere."** "In the case of the sphere prediction…" and
   "Returning to the example of locating a floating sphere…" refer to the spotlight analogy, which
   now lives in its own post ("Spotlight on the bias-variance trade-off"). Link to it, or rephrase.
   The same goes for "Just fit a 100-dimensional deep neural net… lower than the two or
   three-dimensional model", which also assumes the sphere example.
5. **Section number:** "summary of the conditions in section 3.3.3 [2]". There is no 3.3.3; the
   conditions are in **section 3.1.3, "When does double descent occur?"** (p. 24 of the current
   arXiv version).
6. **What the conditions are for.** The post says Dar et al. "derived necessary and sufficient
   conditions when double descent would occur." The paper states the conditions as "sufficient
   and necessary for good generalization of the minimum ℓ2-norm interpolator **under a
   well-specified model**", then adds that a misspecification error term "will usually decrease
   with overparameterization… and therefore further contributes to the double descent
   phenomenon." So the list is about harmless interpolation; misspecification is an extra push,
   not one of the listed conditions. The post's emphasis on misspecification is right, but the
   framing as "the conditions for double descent" overstates it slightly.
7. **Condition list:** the paper has three bullets: (a) low-dimensional signal structure, with
   the signal aligned with the highest-variance directions; (b) low effective dimension; (c) an
   overparameterized number of low-value (but non-zero) directions. The post splits (a) into two
   items ("low-dimensional signal" and "alignment"), giving four. Fine as a paraphrase, but say so.
8. **"Rich variety of generalization behaviors"** isn't in the current arXiv version of the
   paper. It may be from v1; check before quoting it.
9. **Quotes that check out:** the "amplified misspecification…" sentence is verbatim (section 2.4,
   pp. 18–19). The Hastie et al. passage is a faithful paraphrase of section 5 ("Misspecified
   model") of arXiv:1903.08560 v5. Belkin et al. posted in Dec 2018 and introduced the term
   "double descent." The Sejnowski quote ("These empirical results should not be possible")
   could not be checked (the PNAS site refused automated access); worth confirming by hand.
10. **Figure 4 quote:** the post's quoted passage says "misspecification and in-sample
    components" in its first sentence, then "in-class" later. The current arXiv version says
    "in-class" in both places (p. 19). If you quoted v1, it may have differed; otherwise change
    "in-sample" to "in-class".

## Small wording issues

11. TL;DR ends with a stray quote mark: "…played by misspecified features.’"
12. "Dar and coauthrs" (Postscript) should be "coauthors".
13. "mis-specified" and "misspecified" are both used; pick one ("misspecified" matches the paper).
14. ESL citation lists Hastie twice: "T. Hastie, T. Hastie, R. Tibshirani…".
15. "Linear regression's simplicity made me feel I had a chance of understanding this mystery So
    I dug…" is missing a period after "mystery".

## Suggested additions

16. **Cite Zhang et al. for the "impossible" surprise.** C. Zhang, S. Bengio, M. Hardt, B. Recht &
    O. Vinyals (2017), "Understanding deep learning requires rethinking generalization" (ICLR 2017,
    arXiv:1611.03530). It's the classic demonstration: deep nets can perfectly fit even randomly
    shuffled labels, so their capacity alone can't explain why they generalize on real labels. It
    would fit next to the Sejnowski quote in the introduction. (The video uses it in its
    headlines montage.)
17. **Cite Belkin, Hsu & Xu for "weak features".** M. Belkin, D. Hsu & J. Xu (2020), "Two models
    of double descent for weak features", SIAM Journal on Mathematics of Data Science 2,
    1167–1180 (arXiv:1903.07571). One of the first explicit analyses of double descent when the
    features are picked at random from a larger pool, which is the post's mtcars-plus-noise
    design. Dar et al. cite it as [21]. Not the same as Belkin, Hsu, Ma & Mandal (2019), the
    "Reconciling…" paper the post already cites. (The video lists it in the credits.)
