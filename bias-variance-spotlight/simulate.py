"""Bias-variance curve on mtcars: train and test error vs number of parameters.

Same setup as the well-specified case in github.com/jeanimal/farewell_bias_variance, with the
train/test split fixed (test rows are the rows not used for training): train on 10 random cars,
test on the other 22, sample k of the 10 predictor columns, fit least squares with an intercept
(pseudo-inverse), and report root mean squared error. Parameters = k + 1.

Run:  ../.venv/bin/python simulate.py
Writes data/u_curve.csv (means) and data/u_curve_samples.csv (individual resamples, for the
"spread" animation).
"""
from pathlib import Path
import csv

import numpy as np

DATA = Path(__file__).parent / "data"
N_TRAIN = 10
SAMPLES = 1000
SHOWN_SAMPLES = 40


def load_mtcars():
    with open(DATA / "mt_cars.csv") as f:
        rows = list(csv.DictReader(f))
    names = [k for k in rows[0] if k not in ("model", "mpg")]
    X = np.array([[float(r[k]) for k in names] for r in rows])
    y = np.array([float(r["mpg"]) for r in rows])
    return X, y


def main():
    X, y = load_mtcars()
    n = len(y)
    rng = np.random.default_rng(1)
    means, samples = [], []
    for k in range(1, X.shape[1]):
        train_err, test_err = [], []
        for _ in range(SAMPLES):
            perm = rng.permutation(n)
            train, test = perm[:N_TRAIN], perm[N_TRAIN:]
            cols = rng.choice(X.shape[1], k, replace=False)
            A = np.column_stack([np.ones(n), X[:, cols]])
            b = np.linalg.pinv(A[train]) @ y[train]
            train_err.append(np.sqrt(np.mean((A[train] @ b - y[train]) ** 2)))
            test_err.append(np.sqrt(np.mean((A[test] @ b - y[test]) ** 2)))
        means.append((k + 1, np.mean(train_err), np.mean(test_err)))
        samples += [(k + 1, e) for e in test_err[:SHOWN_SAMPLES]]

    with open(DATA / "u_curve.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["params", "train", "test"])
        out.writerows([(p, f"{tr:.4f}", f"{te:.4f}") for p, tr, te in means])
    with open(DATA / "u_curve_samples.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["params", "test"])
        out.writerows([(p, f"{e:.4f}") for p, e in samples])
    for row in means:
        print("params %2d  train %6.2f  test %7.2f" % row)


if __name__ == "__main__":
    main()

