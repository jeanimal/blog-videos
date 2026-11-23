# Related work: is the three-cases visualization new? (search 2026-11-22)

Curiosity, not a priority claim. Summary: the pieces are well known; the combination (one line per
training example in the (w₁, w₂) plane, panels across N = 3, 2, 1 at fixed p = 2, springs for least
squares, padlock at the threshold, noise wobble, ridge as a spring to the origin) was not found
anywhere. YouTube and X were not searched directly, so a video version may exist.

## Closest relatives (read)

- **Nakkiran (2019), "More Data Can Hurt for Linear Regression: Sample-wise Double Descent"**,
  arXiv:1912.07242. Fixes p and varies N, exactly like the panels; at n = d "there is exactly one
  interpolating estimator", so it must fit the noise with a large norm. Prose and risk curves only.
  *Borrow:* the "more data can hurt" hook (going from 1 row to 2 makes things worse); cite it.
- **Schaeffer et al. (2023/ICLR 2024 blog), "Double Descent Demystified"**, arXiv:2303.14151,
  iclr-blogposts.github.io/2024/blog/double-descent-demystified. The spike needs three things at once:
  small singular values, test points outside the training row space, and noise. Pictures are in data
  space, not weight space. *Borrow:* the ablation idea ("no noise, no spike"); cite it.
- **MLU-Explain "Double Descent"** (Wilber & Werness), mlu-explain.github.io/double-descent/.
  Function space only (fitted curves through the points). *Borrow:* a small data-space inset showing
  what the wild swing does to predictions.
- **Loftus (2020), "Least squares as springs"**, joshualoftus.com. The classic analogy, but in data
  space (vertical springs from points to the fitted line; energy = RSS). The video's springs live in
  weight space, a real twist. *Note:* with perpendicular springs of equal stiffness, the balance point
  is exactly least squares only when every row has the same length; otherwise stiffness should scale
  with the row's squared length. In the video the rows are nearly equal (√5, √5, 2), so the picture is
  very close, and the dot is drawn at the true least-squares point.
- **Kotha (2025), "double descent"**, kothasuhas.github.io. Min-norm as the pseudo-inverse, the
  ridge λ→0 limit, and where gradient descent from zero converges. *Borrow:* "gradient descent from
  zero finds the min-norm solution" answers "why would a model pick the circle point?"

## Background (seen in search results)

- **Strang (MIT 18.06; "A 2020 Vision of Linear Algebra")**: the row picture; the pseudo-inverse gives
  the minimum-norm solution, the one closest to 0 (also Embree's VT CMDA 3606 notes).
- **Nearly parallel lines = ill-conditioning**: standard numerical analysis (Illinois CS450: the
  condition number grows like 1/θ as the angle θ between the lines shrinks; SciPython "intersecting
  lines": a 0.001 slope change moves the crossing ~9%). *Borrow:* a concrete number for the noise beat.
- **Ridge as a spring to the origin**: no source found; standard texts say ridge "pulls coefficients
  toward zero" (ESL draws the circle-and-contours picture). The spring seems to be this video's own.
- To check by hand: Aghajanyan, "The Geometry of the Double Descent" (Medium, blocked to the search);
  Belkin, "Fit without fear" (arXiv:2105.14368).
