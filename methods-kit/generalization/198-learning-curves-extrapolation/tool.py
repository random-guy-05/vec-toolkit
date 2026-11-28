#!/usr/bin/env python3
"""Methods Kit 198: learning curves, fitting and extrapolating performance versus data size.

Before collecting more cells, embryos or perturbations, it helps to know
how much better the model would get. Train on nested subsets of increasing
size n, measure held-out error at each size, and fit the inverse power law

    err(n) = a + b * n^(-c),        a, b >= 0, c > 0,

where a is the error that remains with unlimited data (noise plus model
bias). Extrapolating the fit answers "what error at 4x the data?" and "how
many samples to reach error e?". Dropping the asymptote (a = 0) is a common
mistake: the curve then promises that error keeps falling to zero.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


# ---------------------------------------------------------------- fitting
def _fit_ab(x, err, w, with_asymptote):
    """Weighted non-negative least squares for err ~ a + b x (x = n^-c)."""
    if with_asymptote:
        A = np.c_[np.ones_like(x), x]
        sol = np.linalg.lstsq(A * np.sqrt(w)[:, None], err * np.sqrt(w), rcond=None)[0]
        if sol[0] >= 0 and sol[1] >= 0:
            return sol
        cands = [np.array([0.0, max(np.sum(w * x * err) / np.sum(w * x * x), 0.0)]),
                 np.array([max(np.sum(w * err) / np.sum(w), 0.0), 0.0])]
    else:
        cands = [np.array([0.0, max(np.sum(w * x * err) / np.sum(w * x * x), 0.0)])]
    return min(cands, key=lambda s: np.sum(w * (err - s[0] - s[1] * x) ** 2))


def fit_power_law(n, err, weights=None, with_asymptote=True, c_grid=None):
    """Fit err = a + b n^-c. For each c on a grid, (a, b) is a weighted
    non-negative least-squares solve; the grid is refined twice around the
    best c. Returns dict(a, b, c, sse)."""
    n, err = np.asarray(n, float), np.asarray(err, float)
    w = np.ones_like(err) if weights is None else np.asarray(weights, float)
    grid = np.geomspace(0.05, 3.0, 60) if c_grid is None else np.asarray(c_grid, float)
    best = None
    for _ in range(3):
        for c in grid:
            a, b = _fit_ab(n ** -c, err, w, with_asymptote)
            sse = float(np.sum(w * (err - a - b * n ** -c) ** 2))
            if best is None or sse < best[0]:
                best = (sse, a, b, c)
        c0 = best[3]
        grid = np.geomspace(c0 / 1.15, c0 * 1.15, 31)
    return {"a": float(best[1]), "b": float(best[2]), "c": float(best[3]), "sse": best[0]}


def predict(fit, n):
    return fit["a"] + fit["b"] * np.asarray(n, float) ** -fit["c"]


def samples_needed(fit, target):
    """Smallest n with predicted error <= target (inf if target <= asymptote)."""
    if target <= fit["a"] or fit["b"] <= 0:
        return float("inf")
    return float((fit["b"] / (target - fit["a"])) ** (1 / fit["c"]))


def learning_curve(train_and_eval, sizes, reps, seed):
    """Mean and standard error of held-out error at each training size.
    train_and_eval(n, rng) -> error. Returns (mean, sem) arrays."""
    E = np.array([[train_and_eval(n, np.random.default_rng([seed, i, r])) for r in range(reps)] for i, n in enumerate(sizes)])
    return E.mean(1), E.std(1, ddof=1) / math.sqrt(reps)


# ---------------------------------------------------------------- tasks with known answers
def ols_expected_mse(n, d, sigma2):
    """Exact expected test MSE of OLS with an intercept on d standard-normal
    features and noise variance sigma2, for n > d + 2:

        sigma2 * (1 + 1/n) * (n - 2) / (n - d - 2)

    (prediction variance sigma2 * (1/n + (1 + 1/n) d / (n - d - 2)), using
    E[S^-1] = I / (n - d - 2) for the centred Wishart scatter matrix S)."""
    n = np.asarray(n, float)
    return sigma2 * (1 + 1 / n) * (n - 2) / (n - d - 2)


def ols_task(d=10, sigma=1.0, n_test=4000):
    beta = np.linspace(-1, 1, d)

    def run(n, rng):
        X = rng.normal(size=(n, d))
        y = 0.5 + X @ beta + sigma * rng.normal(size=n)
        A = np.c_[np.ones(n), X]
        w = np.linalg.lstsq(A, y, rcond=None)[0]
        Xt = rng.normal(size=(n_test, d))
        yt = 0.5 + Xt @ beta + sigma * rng.normal(size=n_test)
        return float(np.mean((np.c_[np.ones(n_test), Xt] @ w - yt) ** 2))
    return run


def lda_task(d=20, delta=2.0, n_test=4000):
    """Two cell types, shared identity covariance, Mahalanobis separation
    delta spread over all genes. Bayes error = Phi(-delta / 2)."""
    mu1 = np.full(d, delta / math.sqrt(d))

    def run(n, rng):
        y = np.arange(n) % 2
        X = rng.normal(size=(n, d)) + y[:, None] * mu1
        m0, m1 = X[y == 0].mean(0), X[y == 1].mean(0)
        R = np.r_[X[y == 0] - m0, X[y == 1] - m1]
        S = R.T @ R / (n - 2) + 1e-3 * np.eye(d)
        w = np.linalg.solve(S, m1 - m0)
        b = -w @ (m0 + m1) / 2
        yt = rng.integers(0, 2, n_test)
        Xt = rng.normal(size=(n_test, d)) + yt[:, None] * mu1
        return float(np.mean(((Xt @ w + b) > 0) != (yt == 1)))
    return run


def bayes_error(delta):
    return 0.5 * math.erfc(delta / 2 / math.sqrt(2))


def run_demo(seed=7):
    small = np.array([30, 40, 60, 80, 120, 160])
    large = np.array([320, 640, 1280])
    out = {"item": "198-learning-curves-extrapolation", "seed": seed,
           "fit_sizes": small.tolist(), "check_sizes": large.tolist()}
    tasks = {"ols_regression_10_features": (ols_task(), 40, ols_expected_mse(large, 10, 1.0), 1.0),
             "lda_two_types_20_genes": (lda_task(), 60, None, bayes_error(2.0))}
    for name, (task, reps, exact, floor) in tasks.items():
        m, se = learning_curve(task, small, reps, seed)
        fit = fit_power_law(small, m, 1 / se ** 2)
        fit0 = fit_power_law(small, m, 1 / se ** 2, with_asymptote=False)
        mL, _ = learning_curve(task, large, 10, seed + 1)
        res = {"measured_error_at_fit_sizes": [_r(v) for v in m],
               "fit": {k: _r(fit[k]) for k in ("a", "b", "c")},
               "true_error_floor": _r(floor),
               "fit_without_asymptote": {k: _r(fit0[k]) for k in ("b", "c")},
               "measured_error_at_check_sizes": [_r(v) for v in mL],
               "predicted_with_asymptote": [_r(v) for v in predict(fit, large)],
               "predicted_without_asymptote": [_r(v) for v in predict(fit0, large)],
               "samples_needed_for_error_floor_plus_10pct": _r(samples_needed(fit, 1.1 * floor), 0)}
        if exact is not None:
            res["exact_expected_error_at_check_sizes"] = [_r(v) for v in exact]
        out[name] = res
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
