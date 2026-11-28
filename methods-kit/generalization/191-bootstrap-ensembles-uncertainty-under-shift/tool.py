#!/usr/bin/env python3
"""Methods Kit 191: bootstrap ensembles and uncertainty under shift.

Train B copies of a model on bootstrap resamples of the training cells and
look at how much the copies disagree. Disagreement is a cheap uncertainty
signal and is often larger where the model must extrapolate. But it is only
as good as the model family: a polynomial ensemble spreads out when pushed
past the data, whereas a localised-basis (RBF) ensemble collapses to the same
constant answer everywhere far away and is confidently wrong. This item
shows both, measures how interval coverage drops under shift, and gives the
rule of thumb for what to trust.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def poly_features(x, degree=5):
    return np.vander(np.asarray(x, float), degree + 1, increasing=True)


def rbf_features(x, centres=None, width=0.35):
    centres = np.linspace(-1, 1, 12) if centres is None else centres
    x = np.asarray(x, float)
    return np.c_[np.ones(len(x)), np.exp(-0.5 * ((x[:, None] - centres[None, :]) / width) ** 2)]


def ridge(F, y, lam=1e-6):
    P = lam * np.eye(F.shape[1])
    P[0, 0] = 0.0
    return np.linalg.solve(F.T @ F + P, F.T @ y)


def bootstrap_ensemble(x, y, features, B, rng, lam=1e-6):
    """B ridge models on resampled cells. Returns a function x_new -> (B, n) predictions."""
    W = []
    for _ in range(B):
        i = rng.integers(0, len(x), len(x))
        W.append(ridge(features(x[i]), y[i], lam))
    W = np.array(W)
    return lambda xn: W @ features(xn).T


def truth(x):
    return np.sin(2.0 * np.asarray(x, float))


def make_train(rng, n=80, noise=0.1):
    x = rng.uniform(-1, 1, n)
    return x, truth(x) + rng.normal(0, noise, n)


def uncertainty_summary(pred, x, y, noise=0.1):
    """Ensemble mean, spread, and the share of observed values within
    mean +- 1.96 spread, with and without adding the measurement noise
    (the spread only measures the model's own uncertainty)."""
    mean, sd = pred.mean(0), pred.std(0, ddof=1)
    return {"mean_spread": float(sd.mean()), "mean_abs_error": float(np.abs(y - mean).mean()),
            "coverage_1.96_spread": float(np.mean(np.abs(y - mean) <= 1.96 * sd)),
            "coverage_spread_plus_noise": float(np.mean(np.abs(y - mean) <= 1.96 * np.sqrt(sd ** 2 + noise ** 2)))}


def regions(rng, noise=0.1, n=400):
    out = {}
    for name, (lo, hi) in (("inside_range", (-1, 1)), ("just_outside", (1.1, 1.5)), ("far_outside", (1.8, 2.5))):
        x = rng.uniform(lo, hi, n)
        out[name] = (x, truth(x) + rng.normal(0, noise, n))
    return out


def run_demo(seed=7):
    out = {"item": "191-bootstrap-ensembles-uncertainty-under-shift", "seed": seed,
           "note": "80 training cells on [-1, 1]; 30 bootstrap models; repeated over 20 data sets"}
    for name, feat, lam in (("polynomial_degree_5", poly_features, 1e-6), ("rbf_12_centres", rbf_features, 1e-2)):
        acc = {}
        for r in range(20):
            rng = np.random.default_rng(seed * 100 + r)
            x, y = make_train(rng)
            ens = bootstrap_ensemble(x, y, feat, 30, rng, lam)
            for reg, (xn, yn) in regions(rng).items():
                s = uncertainty_summary(ens(xn), xn, yn)
                acc.setdefault(reg, []).append(s)
        out[name] = {reg: {k: _r(np.mean([s[k] for s in v])) for k in v[0]} for reg, v in acc.items()}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
