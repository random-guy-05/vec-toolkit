#!/usr/bin/env python3
"""Methods Kit 188: fine-tuning toward source weights with few target samples.

You have a model trained on plenty of source cells and only a handful of
labelled cells from the new dataset. Training from scratch on the handful
overfits; using the source model unchanged ignores the shift. Fine-tuning
with a penalty on the distance from the source weights,

    min_w  ||y - X w||^2 + lam ||w - w_source||^2,

interpolates between the two: lam -> infinity returns the source model,
lam -> 0 returns the target-only fit. The penalty strength is chosen by
leave-one-out error, which has a closed form for this linear model.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def _augment(X):
    return np.c_[np.ones(len(X)), X]


def fine_tune(X, y, w_src, lam):
    """Ridge toward w_src. w_src = [intercept, slopes...]; only the slopes are
    penalised. Closed form: w = w_src + (A'A + P)^-1 A' (y - A w_src)."""
    A = _augment(X)
    P = lam * np.eye(A.shape[1])
    P[0, 0] = 0.0
    u = y - A @ w_src
    return w_src + np.linalg.solve(A.T @ A + P + 1e-10 * np.eye(A.shape[1]), A.T @ u)


def loo_residuals(X, y, w_src, lam):
    """Exact leave-one-out residuals via the hat matrix of the offset problem
    u = y - A w_src (a plain ridge towards zero)."""
    A = _augment(X)
    P = lam * np.eye(A.shape[1])
    P[0, 0] = 0.0
    H = A @ np.linalg.solve(A.T @ A + P + 1e-10 * np.eye(A.shape[1]), A.T)
    u = y - A @ w_src
    return (u - H @ u) / (1 - np.diag(H))


def choose_lambda(X, y, w_src, grid=None):
    grid = np.logspace(-3, 7, 41) if grid is None else grid
    errs = [np.mean(loo_residuals(X, y, w_src, g) ** 2) for g in grid]
    i = int(np.argmin(errs))
    return float(grid[i]), float(errs[i])


def predict(X, w):
    return _augment(X) @ w


def fit_source(X, y, lam=1e-6):
    A = _augment(X)
    P = lam * np.eye(A.shape[1])
    P[0, 0] = 0.0
    return np.linalg.solve(A.T @ A + P, A.T @ y)


def make_task(rng, d, delta_sd, n_src=2000):
    w_s = np.r_[0.5, rng.normal(0, 1, d)]
    w_t = w_s + np.r_[0.0, rng.normal(0, delta_sd, d)]
    Xs = rng.normal(size=(n_src, d))
    ys = _augment(Xs) @ w_s + rng.normal(0, 0.5, n_src)
    return fit_source(Xs, ys), w_t


def sample_target(rng, w_t, n):
    X = rng.normal(size=(n, len(w_t) - 1))
    return X, _augment(X) @ w_t + rng.normal(0, 0.5, n)


def evaluate(seed, d=20, delta_sd=0.3, n_t=15, n_test=3000):
    rng = np.random.default_rng(seed)
    w_src, w_t = make_task(rng, d, delta_sd)
    X, y = sample_target(rng, w_t, n_t)
    Xe, ye = sample_target(rng, w_t, n_test)
    lam, _ = choose_lambda(X, y, w_src)
    mse = lambda w: float(np.mean((predict(Xe, w) - ye) ** 2))
    only = fine_tune(X, y, np.zeros(d + 1), 1e-3 if n_t < d else 1e-6)       # target-only (tiny ridge)
    return {"lam": lam, "source_only": mse(w_src), "target_only": mse(only), "fine_tuned": mse(fine_tune(X, y, w_src, lam))}


def run_demo(seed=7):
    out = {"item": "188-fine-tuning-toward-source-weights", "seed": seed, "n_features": 20,
           "note": "test MSE on 3000 new target cells; noise variance is 0.25"}
    rows = {}
    for delta_sd in (0.0, 0.3, 1.0):
        for n_t in (10, 40):
            rs = [evaluate(seed * 100 + r, 20, delta_sd, n_t) for r in range(30)]
            key = "shift_sd_%.1f_n_target_%d" % (delta_sd, n_t)
            rows[key] = {k: _r(np.mean([x[k] for x in rs])) for k in rs[0] if k != "lam"}
            rows[key]["median_lambda"] = float("%.3g" % np.median([x["lam"] for x in rs]))
    out["mean_over_30_repeats"] = rows
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
