#!/usr/bin/env python3
"""Methods Kit 184: split-conformal prediction intervals for expression regression.

Any point predictor (here ridge regression on a smooth basis of developmental
time) can be wrapped to give intervals with a finite-sample coverage
guarantee: hold out a calibration set, take the (1 - alpha) quantile of the
absolute residuals with the (n + 1) correction, and add and subtract it. The
guarantee needs only that calibration and new cells are exchangeable. A
normalised variant divides residuals by a fitted noise scale so intervals
are narrow where expression is stable and wide where it is noisy.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def basis(t, degree=5):
    """Polynomial basis on t scaled to [-1, 1] (t assumed in [0, 1])."""
    u = 2 * np.asarray(t, float) - 1
    return np.vander(u, degree + 1, increasing=True)


def ridge_fit(F, y, lam=1e-3):
    P = lam * np.eye(F.shape[1])
    P[0, 0] = 0.0
    return np.linalg.solve(F.T @ F + P, F.T @ y)


def conformal_quantile(scores, alpha):
    """The ceil((n + 1)(1 - alpha))-th smallest score; +inf if that rank exceeds n."""
    s = np.sort(np.asarray(scores, float))
    k = math.ceil((len(s) + 1) * (1 - alpha) - 1e-9)        # tolerance guards against float round-up
    return float("inf") if k > len(s) else float(s[k - 1])


def split_conformal(pred_cal, y_cal, pred_new, alpha=0.1, scale_cal=None, scale_new=None):
    """Interval (lo, hi) around pred_new. With scales given, the score is
    |y - pred| / scale and the half-width is q * scale_new."""
    sc = np.ones_like(pred_cal) if scale_cal is None else scale_cal
    sn = np.ones_like(pred_new) if scale_new is None else scale_new
    q = conformal_quantile(np.abs(y_cal - pred_cal) / sc, alpha)
    return pred_new - q * sn, pred_new + q * sn


def sigma_true(t):
    return 0.2 + 1.0 * np.asarray(t, float) ** 2


def mean_true(t):
    t = np.asarray(t, float)
    return 2 * np.sin(3 * t) + t


def simulate(rng, n, lo=0.0, hi=1.0):
    t = rng.uniform(lo, hi, n)
    return t, mean_true(t) + sigma_true(t) * rng.normal(size=n)


def fit_split_conformal(rng, n_train, n_cal, alpha, normalised):
    """Fit on a training half, calibrate on a second half. Returns a predictor
    function t -> (mean, lo, hi)."""
    ttr, ytr = simulate(rng, n_train)
    tca, yca = simulate(rng, n_cal)
    beta = ridge_fit(basis(ttr), ytr)
    mu = lambda t: basis(t) @ beta
    gam = ridge_fit(basis(ttr, 3), np.abs(ytr - mu(ttr)))           # noise-scale model
    sig = lambda t: np.maximum(basis(t, 3) @ gam, 0.05)

    def predict(t):
        if normalised:
            lo, hi = split_conformal(mu(tca), yca, mu(t), alpha, sig(tca), sig(t))
        else:
            lo, hi = split_conformal(mu(tca), yca, mu(t), alpha)
        return mu(t), lo, hi
    return predict


def coverage(predict, lo=0.0, hi=1.0, n=4000, seed=0):
    t, y = simulate(np.random.default_rng(seed), n, lo, hi)
    _, a, b = predict(t)
    return float(np.mean((y >= a) & (y <= b))), float(np.mean(b - a))


def run_demo(seed=7):
    alpha, n_cal = 0.1, 99
    out = {"item": "184-split-conformal-regression-intervals", "seed": seed, "alpha": alpha,
           "n_calibration": n_cal,
           "expected_marginal_coverage_k_over_n_plus_1": _r(math.ceil((n_cal + 1) * (1 - alpha)) / (n_cal + 1))}
    for name, norm in (("plain", False), ("normalised_by_noise_scale", True)):
        covs, bins = [], []
        for r in range(60):
            rng = np.random.default_rng(seed * 1000 + r)
            pr = fit_split_conformal(rng, 300, n_cal, alpha, norm)
            covs.append(coverage(pr, seed=r)[0])
            bins.append([coverage(pr, a, b, 1500, seed=r)[0] for a, b in ((0, 0.25), (0.75, 1.0))])
        bins = np.mean(bins, 0)
        out[name] = {"mean_coverage_60_repeats": _r(np.mean(covs)),
                     "coverage_in_quiet_region_t_0_to_0.25": _r(bins[0]),
                     "coverage_in_noisy_region_t_0.75_to_1": _r(bins[1])}
    # shift: new cells come from a later, noisier time window outside the calibration range
    pr = fit_split_conformal(np.random.default_rng(seed), 300, n_cal, alpha, False)
    out["plain_coverage_on_new_window_t_1_to_1.3"] = _r(coverage_shift(pr))
    return out


def coverage_shift(pr, seed=0):
    rng = np.random.default_rng(seed)
    t = rng.uniform(1.0, 1.3, 4000)
    y = mean_true(t) + sigma_true(t) * rng.normal(size=4000)
    _, a, b = pr(t)
    return float(np.mean((y >= a) & (y <= b)))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
