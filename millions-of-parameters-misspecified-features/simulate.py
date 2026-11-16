"""Re-run the blog post's well-specified vs mis-specified experiment and save the curves.

Mirrors github.com/jeanimal/farewell_bias_variance (BiasVarianceNpLinearRegression.Rmd), with
two fixes to its splitTrainTest():
- test rows are the rows *not used for training* (the R code used X[-(1:n_train), ], so test
  sets usually contained training cars, which an interpolating model fits perfectly);
- columns are sampled from all predictors (the R code sampled from 2:ncol(X), skipping cyl).

Model: "ridgeless" least squares, b = pinv(A) y with an intercept column in A, as in the R code
(MASS::ginv). Error: root mean squared error on the test rows, averaged over resamples.

Run:  ../.venv/bin/python simulate.py   (writes data/well_vs_mis.csv)
"""
from pathlib import Path
import csv

import numpy as np

HERE = Path(__file__).parent
DATA = HERE / "data"
N_TRAIN = 10
SAMPLES = 1000


def load_mtcars():
    with open(DATA / "mt_cars.csv") as f:
        rows = list(csv.DictReader(f))
    names = [k for k in rows[0] if k not in ("model", "mpg")]
    X = np.array([[float(r[k]) for k in names] for r in rows])
    y = np.array([float(r["mpg"]) for r in rows])
    return X, y


def mean_test_rmse(X, y, num_columns, rng):
    n = len(y)
    errors = []
    for _ in range(SAMPLES):
        perm = rng.permutation(n)
        train, test = perm[:N_TRAIN], perm[N_TRAIN:]
        cols = rng.choice(X.shape[1], num_columns, replace=False)
        A = np.column_stack([np.ones(n), X[:, cols]])
        b = np.linalg.pinv(A[train]) @ y[train]
        errors.append(np.sqrt(np.mean((A[test] @ b - y[test]) ** 2)))
    return float(np.mean(errors))


def main():
    X, y = load_mtcars()
    X_mis = np.hstack([X, np.random.default_rng(2).standard_normal((len(y), 20))])
    rng = np.random.default_rng(1)

    # Parameters = sampled columns + intercept. 10 training rows -> threshold at 10 parameters.
    well = {k + 1: mean_test_rmse(X, y, k, rng) for k in range(1, X.shape[1])}
    mis = {k + 1: mean_test_rmse(X_mis, y, k, rng) for k in range(1, X_mis.shape[1] + 1)}
    # A case with no real second descent: the same noise columns, but 10 times louder. The
    # minimum-norm fit leans on the loud columns, so test error stays high past the threshold.
    X_loud = np.hstack([X, 10 * np.random.default_rng(2).standard_normal((len(y), 20))])
    loud = {k + 1: mean_test_rmse(X_loud, y, k, np.random.default_rng(3)) for k in range(1, X_loud.shape[1] + 1)}

    with open(DATA / "well_vs_mis.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["params", "test_well", "test_mis", "expected_real_columns", "test_loud_noise"])
        for p in sorted(mis):
            out.writerow([p, f"{well[p]:.4f}" if p in well else "", f"{mis[p]:.4f}",
                          f"{10 * (p - 1) / 30:.4f}", f"{loud[p]:.4f}"])
    print("wrote well_vs_mis.csv")


if __name__ == "__main__":
    main()
