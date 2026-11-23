# Why least squares is a set of springs in weight space

**Claim.** In weight space, ordinary least squares (OLS) is the balance point of springs that pull the
weights toward each training row's line (hyperplane), **with each spring's strength proportional to
the squared length of that row's input vector**. If every row has the same input length, the springs
are equally strong, as in the video. Ridge regression adds one more spring, from the weights to the
origin.

This needs at least as many (independent) rows as weights, so that there is a single best fit. With
fewer rows, see "Fewer rows than weights" below.

## Setup

- Training row *k* has inputs $x_k \in \mathbb{R}^p$ (a row of $X$) and target $y_k$.
- A model is a weight vector $w \in \mathbb{R}^p$; its prediction for row *k* is $x_k \cdot w$.
  There is no separate intercept (see "Assumptions").
- The **error** (residual) on row *k* is $r_k(w) = x_k \cdot w - y_k$ (this lives in *data* space: it
  is measured in units of $y$).
- OLS minimizes $\text{RSS}(w) = \sum_k r_k(w)^2$.
- In *weight* space, row *k* is the set of models that fit it exactly: the hyperplane
  $H_k = \{w : x_k \cdot w = y_k\}$ (a line when $p = 2$).

## Step 1: each row's error is a distance in weight space, scaled by the row's length

The distance from a point $w$ to the hyperplane $H_k$ is

$$d_k(w) = \frac{|x_k \cdot w - y_k|}{\lVert x_k \rVert}.$$

*Why:* the closest point on $H_k$ is reached by moving from $w$ along the hyperplane's normal
direction $x_k$: $w - t\,x_k$ for some $t$. Requiring it to be on $H_k$ gives
$x_k \cdot (w - t\,x_k) = y_k$, so $t = r_k / \lVert x_k \rVert^2$, and the distance moved is
$|t|\,\lVert x_k \rVert = |r_k| / \lVert x_k \rVert$.

So the data-space error and the weight-space distance are related by

$$\boxed{\,r_k(w)^2 = \lVert x_k \rVert^2 \; d_k(w)^2\,}$$

and therefore

$$\text{RSS}(w) = \sum_k \lVert x_k \rVert^2 \, d_k(w)^2 .$$

## Step 2: that is the energy of a set of springs

A spring of stiffness $\kappa$ stretched by a distance $d$ stores energy $\tfrac12 \kappa d^2$ (an
ideal spring with no slack: its energy is zero only when its length is zero). Attach, from the point
$w$ to each hyperplane $H_k$, a spring that meets the hyperplane at a right angle, with stiffness
$\kappa_k = 2\lVert x_k \rVert^2$. The total energy is

$$E(w) = \sum_k \tfrac12 \kappa_k\, d_k(w)^2 = \sum_k \lVert x_k \rVert^2 d_k(w)^2 = \text{RSS}(w).$$

The springs balance where the energy is smallest, so **the balance point is exactly the OLS
solution**. (Equivalently, the forces balance where $\nabla \text{RSS} = 2\sum_k r_k x_k = 0$, which
is the normal equation $X^\top X w = X^\top y$.)

- Each spring's strength is proportional to $\lVert x_k \rVert^2$: **rows with bigger inputs pull harder.**
- If all rows have the same length $c$, then $E(w) = c^2 \sum_k d_k(w)^2$: equal springs, and the
  balance point is still exactly OLS. That is why the video uses rows of equal length.

## Fewer rows than weights: no single balance point

With fewer rows than weights (the video's Case 3), the hyperplanes meet in a whole line (or flat) of
models that fit every row exactly. Every point on it has zero energy, so the springs alone don't pick
a point. A second rule is needed: the video picks the point closest to the origin (the minimum-norm
solution, what the pseudoinverse and scikit-learn's `LinearRegression` return, and where gradient
descent started from zero ends up).

## Ridge adds one spring to the origin

Ridge minimizes $\text{RSS}(w) + \alpha \lVert w \rVert^2$. The extra term is a spring of stiffness
$2\alpha$ from $w$ to the origin (its stretch is the distance $\lVert w \rVert$). The ridge solution is
where all the springs, including this one, balance. Because this spring always pulls toward one
point, ridge has a single balance point even with fewer rows than weights.

## A diagram (two weights, one row)

```
 w2
  |   \
  |    \       o  w  (a model)
  |     \     /
  |      \   /  spring, at a right angle to H_k
  |       \ /   (its length is d_k)
  |        +
  |         \
  |          \   H_k : x_k . w = y_k
  |           \  (all models that fit row k exactly)
  +------------------------------ w1

  error in data space      r_k = x_k . w - y_k
  distance in weight space d_k = |r_k| / |x_k|      so  r_k^2 = |x_k|^2 d_k^2
```

## Numerical check (the video's numbers)

| Rows $x_k$, targets $y_k$ | Row lengths | OLS solution | Equal-spring balance point |
|---|---|---|---|
| (1, −2), (1, 2), (2, 1); y = 1, 7, 4 (video, draft 13) | √5, √5, √5 | (2.24, 1.28) | (2.24, 1.28): identical |
| (1, −2), (1, 2), (2, 0); y = 1, 7, 1 (earlier drafts) | √5, √5, 2 | (1.667, 1.500) | (1.500, 1.500): off |

The video *says* "about 2.26 and 1.29", not 2.24 and 1.28: when the dot settles, the lines already
carry a small noise shift, and the narration reads the balance point of the lines as drawn.

And for one row, $x = (1, 2)$, $y = 7$, at the model $w = (3, 0.8)$: the error is $r = -2.4$, the
distance to the line is $d = 1.073$, and $|r| / d = 2.236 = \lVert x \rVert$, as Step 1 says.

## Assumptions

- **No intercept.** The model is $\hat y = w \cdot x$. An intercept fits the picture as one more
  weight whose input is always 1. (scikit-learn's `Ridge` doesn't penalize the intercept, so the
  origin spring pulls only on the other weights.)
- **Ridge depends on the scale of the features.** Rescaling a column changes the ridge answer (OLS just
  rescales that weight to match), which is why ridge is usually run on standardized columns.
- **Noise.** "More rows average out noise" (below) assumes the noise is in the targets $y$ only,
  independent from row to row, and the same size for every row.
- **The video's noise also tilts the lines a little**, as if each new sample had slightly different
  inputs too. Tilting turns a row without changing its length, so the springs stay exact.

## What is general, and what is special

- **General (any data):** OLS = springs with strengths $\propto \lVert x_k \rVert^2$; ridge = one more
  spring to the origin; with at least as many rows as weights, more rows average out noise (the OLS
  estimate's variance, $\sigma^2 (X^\top X)^{-1}$, can only shrink when a row is added).
- **Special (this example):** equal-strength springs are exact only because all rows have the same
  input length. Minimizing the plain sum of squared distances $\sum_k d_k^2$ with unequal rows is a
  different estimator: weighted least squares with weights $1/\lVert x_k \rVert^2$. (It is also not
  "total least squares", which measures perpendicular distances in *data* space.)
