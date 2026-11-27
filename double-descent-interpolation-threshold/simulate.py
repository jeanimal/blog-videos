"""Reproduce the blog post's simulations and save the curves the video plots.

Mirrors github.com/jeanimal/double_descent_dar (double_descent_mtcars_reg.ipynb) using
numpy only, so the Manim venv needs no sklearn:
- LinearRegression(fit_intercept=True) == min-norm least squares on centered data
  (sklearn uses scipy lstsq, which returns the minimum-L2-norm solution).
- Ridge(alpha) == ridge on centered data, intercept unpenalized.
- train_test_split_by_rows_and_cols(replace=False): sample num_columns columns without
  replacement, train on num_rows random rows, test on the rest.
- Error: root mean squared error (RMSE), matching videos 1 and 2. The notebook sets
  metric = mean_absolute_error; the curves have the same shape and the spikes the same place.

Run:  ../.venv/bin/python simulate.py   (writes data/*.csv)
"""
from pathlib import Path
import csv

import numpy as np

HERE = Path(__file__).parent
DATA = HERE / "data"


def load_mtcars():
    with open(DATA / "mt_cars.csv") as f:
        rows = list(csv.reader(f))
    header, body = rows[0], rows[1:]
    values = np.array([[float(v) for v in r[1:]] for r in body])  # drop "model"
    names = header[1:]
    y = values[:, names.index("mpg")]
    X = np.delete(values, names.index("mpg"), axis=1)
    return X, y


def fit(X, y, alpha=0.0):
    """Return (weights, intercept) like sklearn LinearRegression (alpha=0) or Ridge."""
    x_mean, y_mean = X.mean(axis=0), y.mean()
    Xc, yc = X - x_mean, y - y_mean
    if alpha == 0:
        w = np.linalg.lstsq(Xc, yc, rcond=None)[0]
    else:
        # Dual form works for both n < p and n >= p.
        w = Xc.T @ np.linalg.solve(Xc @ Xc.T + alpha * np.eye(len(yc)), yc)
    return w, y_mean - x_mean @ w


def rmse(y, yhat):
    """Root mean squared error: the same measure as videos 1 and 2 (the blog notebook used MAE)."""
    return float(np.sqrt(np.mean((y - yhat) ** 2)))


def sweep(X, y, num_rows, num_columns_list, num_samples, rng, alpha=0.0):
    """Mean train and test RMSE for each number of sampled columns."""
    n = len(y)
    train_err, test_err = [], []
    for k in num_columns_list:
        tr_sum = te_sum = 0.0
        for _ in range(num_samples):
            cols = rng.choice(X.shape[1], k, replace=False)
            perm = rng.permutation(n)
            tr, te = perm[:num_rows], perm[num_rows:]
            w, b = fit(X[np.ix_(tr, cols)], y[tr], alpha)
            tr_sum += rmse(y[tr], X[np.ix_(tr, cols)] @ w + b)
            te_sum += rmse(y[te], X[np.ix_(te, cols)] @ w + b)
        train_err.append(tr_sum / num_samples)
        test_err.append(te_sum / num_samples)
    return train_err, test_err


def median_weight_norms(X, y, num_rows, num_columns_list, num_samples, rng):
    """Median L2 norm of the fitted weights (intercept excluded) for each number of columns."""
    out = []
    for k in num_columns_list:
        norms = []
        for _ in range(num_samples):
            cols = rng.choice(X.shape[1], k, replace=False)
            tr = rng.permutation(len(y))[:num_rows]
            norms.append(np.linalg.norm(fit(X[np.ix_(tr, cols)], y[tr])[0]))
        out.append(float(np.median(norms)))
    return out


def write(name, columns):
    keys = list(columns)
    with open(DATA / name, "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(keys)
        for row in zip(*columns.values()):
            out.writerow([f"{v:.4f}" if isinstance(v, float) else v for v in row])
    print("wrote", name)


def main():
    X, y = load_mtcars()
    rng = np.random.default_rng(2)
    X_noise = np.hstack([X, rng.standard_normal((X.shape[0], 20))])
    samples = 1000

    # Fig 1b: mtcars only, 15 training rows -> bias-variance U.
    cols = list(range(1, X.shape[1] + 1))
    tr, te = sweep(X, y, 15, cols, samples, np.random.default_rng(11))
    write("u_curve_15rows.csv", {"columns": cols, "train": tr, "test": te})

    # Fig 2 / 11: mtcars + 20 noise columns, 7 training rows, OLS vs ridge.
    cols = list(range(1, X_noise.shape[1] + 1))
    tr, te = sweep(X_noise, y, 7, cols, samples, np.random.default_rng(33))
    _, te_ridge = sweep(X_noise, y, 7, cols, samples, np.random.default_rng(55), alpha=1.0)
    norms = median_weight_norms(X_noise, y, 7, cols, samples, np.random.default_rng(77))
    write("double_descent_7rows.csv",
          {"columns": cols, "train": tr, "test": te, "test_ridge": te_ridge, "weight_norm": norms})

    # Fig 4: move the spike by changing the number of training rows.
    cols = list(range(1, 15))
    table = {"columns": cols}
    for rows in range(3, 8):
        table[f"test_{rows}rows"] = sweep(X_noise, y, rows, cols, samples,
                                          np.random.default_rng(23 + rows))[1]
    write("moving_spike.csv", table)


def plain_7rows():
    """Plain mtcars (no noise columns), 7 training rows: it runs out of columns just past the threshold.
    Used by the Escape 1 prediction (the 'right data' contrast)."""
    X, y = load_mtcars()
    cols = list(range(1, X.shape[1] + 1))
    _, te = sweep(X, y, 7, cols, 1000, np.random.default_rng(33))
    write("plain_7rows.csv", {"columns": cols, "test": te})


if __name__ == "__main__":
    main()
    plain_7rows()
