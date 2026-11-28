#!/usr/bin/env python3
"""Methods Kit 182: importance weighting for covariate shift.

When the inputs x of a new dataset are distributed differently from the
training data but y|x is the same, a model fitted on the training cells is
tuned to the wrong region. Reweighting each training cell by the density
ratio w(x) = p_target(x) / p_source(x) makes training act as if it had been
sampled from the target. The ratio is estimated with a logistic regression
that tells source cells from target cells (no labels needed on the target).

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def _sigmoid(z):
    return 0.5 * (1.0 + np.tanh(z / 2.0))


def fit_logreg(X, y, l2=1e-3, iters=50):
    n, d = X.shape
    A = np.c_[np.ones(n), X]
    pen = np.r_[0.0, np.full(d, l2)]
    w = np.zeros(d + 1)
    for _ in range(iters):
        p = _sigmoid(A @ w)
        g = A.T @ (p - y) + pen * w
        H = (A * (p * (1 - p))[:, None]).T @ A + np.diag(pen) + 1e-9 * np.eye(d + 1)
        step = np.linalg.solve(H, g)
        w -= step
        if np.max(np.abs(step)) < 1e-9:
            break
    return w


def _quad(X):
    """x and all pairwise products: makes the log density ratio of two
    Gaussians exactly representable by the logistic model."""
    d = X.shape[1]
    cols = [X] + [(X[:, i] * X[:, j])[:, None] for i in range(d) for j in range(i, d)]
    return np.hstack(cols)


def density_ratio(Xs, Xt, l2=1e-3, quad=True, clip=None):
    """Estimated w(x) = p_t(x) / p_s(x) at the source cells, by Bayes' rule on a
    source-vs-target classifier: w = (n_s / n_t) * P(target|x) / P(source|x).
    Returns weights normalised to mean 1 (optionally clipped first)."""
    Fs, Ft = (_quad(Xs), _quad(Xt)) if quad else (Xs, Xt)
    F = np.vstack([Fs, Ft])
    mu, sd = F.mean(0), F.std(0) + 1e-12
    lab = np.r_[np.zeros(len(Xs)), np.ones(len(Xt))]
    w = fit_logreg((F - mu) / sd, lab, l2)
    z = ((Fs - mu) / sd) @ w[1:] + w[0]
    ratio = (len(Xs) / len(Xt)) * np.exp(np.clip(z, -30, 30))
    if clip is not None:
        ratio = np.minimum(ratio, clip)
    return ratio / ratio.mean()


def effective_sample_size(w):
    w = np.asarray(w, float)
    return float(w.sum() ** 2 / (w ** 2).sum())


def weighted_ridge(X, y, w=None, lam=1e-6):
    """Weighted least squares with an unpenalised intercept. Returns (b, coef)."""
    n = len(X)
    w = np.ones(n) if w is None else np.asarray(w, float)
    A = np.c_[np.ones(n), X]
    P = np.diag(np.r_[0.0, np.full(X.shape[1], lam)])
    beta = np.linalg.solve((A * w[:, None]).T @ A + P, (A * w[:, None]).T @ y)
    return beta[0], beta[1:]


def true_gaussian_ratio(x, ms, ss, mt, st):
    lp = lambda m, s: -0.5 * ((x - m) / s) ** 2 - np.log(s)
    return np.exp(lp(mt, st) - lp(ms, ss))


def _f(x):
    return np.sin(1.5 * x) + 0.3 * x


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    ns, nt = 1500, 1500
    ms, ss, mt, st = 0.0, 1.0, 1.0, 0.6
    xs = rng.normal(ms, ss, (ns, 1))
    xt = rng.normal(mt, st, (nt, 1))
    ys = _f(xs[:, 0]) + rng.normal(0, 0.1, ns)
    yt = _f(xt[:, 0]) + rng.normal(0, 0.1, nt)
    w = density_ratio(xs, xt)
    true_w = true_gaussian_ratio(xs[:, 0], ms, ss, mt, st)
    true_w = true_w / true_w.mean()
    b0, c0 = weighted_ridge(xs, ys)
    b1, c1 = weighted_ridge(xs, ys, w)
    mse = lambda b, c: float(np.mean((b + xt @ c - yt) ** 2))
    wmean = float(np.sum(w * xs[:, 0]) / w.sum())
    # no shift: weights should be close to 1
    w_null = density_ratio(rng.normal(0, 1, (ns, 1)), rng.normal(0, 1, (nt, 1)))
    return {"item": "182-importance-weighting-covariate-shift", "seed": seed,
            "source": {"mean": ms, "sd": ss}, "target": {"mean": mt, "sd": st},
            "correlation_estimated_vs_true_weights": _r(np.corrcoef(w, true_w)[0, 1]),
            "source_mean_before_weighting": _r(xs.mean()),
            "source_mean_after_weighting": _r(wmean),
            "target_mean": _r(xt.mean()),
            "effective_sample_size_of_1500": _r(effective_sample_size(w), 1),
            "linear_fit_target_mse_unweighted": _r(mse(b0, c0)),
            "linear_fit_target_mse_weighted": _r(mse(b1, c1)),
            "no_shift_weight_sd": _r(w_null.std())}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
