#!/usr/bin/env python3
"""Methods Kit 112: smoothed bootstrap (kernel density) sampling of cells.

The plain bootstrap generates "new" cells by resampling observed cells with replacement, so
every generated cell is an exact copy of a real one. The smoothed bootstrap draws from a
kernel density estimate instead: pick an observed cell x_i at random and add Gaussian noise
with covariance H,

    y = x_i + e,   e ~ N(0, H),   H = h^2 S   (S = covariance of the data),

which is the same as sampling from f_hat(y) = (1/n) sum_i N(y; x_i, H). This adds H to the
covariance of the generated population. The shrunk (variance-corrected) version

    y = m + (x_i - m + e) / sqrt(1 + h^2)

keeps the mean m and covariance S exactly. The bandwidth h comes from a rule of thumb
(Silverman's normal-reference rule) or from leave-one-out KDE log-likelihood.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json
import math

import numpy as np


def toy_cells(rng, n, d=5):
    """Two cell states in a d-dimensional PCA-like space, unequal sizes and spreads."""
    k = rng.random(n) < 0.65
    mu_a, mu_b = np.zeros(d), np.r_[3.0, 1.5, np.zeros(d - 2)]
    sd_a, sd_b = np.linspace(1.0, 0.4, d), np.linspace(0.6, 0.3, d)
    xa = mu_a + sd_a * rng.normal(size=(n, d))
    xb = mu_b + sd_b * rng.normal(size=(n, d))
    return np.where(k[:, None], xa, xb)


def cov0(x):
    """Covariance with divisor n (the covariance of the empirical distribution)."""
    c = x - x.mean(0)
    return c.T @ c / len(x)


def silverman_h(n, d):
    """Normal-reference bandwidth factor: H = h^2 S is optimal for Gaussian data."""
    return (4.0 / (d + 2)) ** (1.0 / (d + 4)) * n ** (-1.0 / (d + 4))


def plain_bootstrap(x, m, rng):
    return x[rng.integers(len(x), size=m)]


def smoothed_bootstrap(x, m, h, rng, corrected=False):
    """Sample m cells from the Gaussian KDE with H = h^2 cov0(x); optionally variance-corrected."""
    L = np.linalg.cholesky(cov0(x))
    y = x[rng.integers(len(x), size=m)] + h * rng.normal(size=(m, x.shape[1])) @ L.T
    if corrected:
        mu = x.mean(0)
        y = mu + (y - mu) / math.sqrt(1.0 + h * h)
    return y


def _mahal2(a, b, S):
    """Squared Mahalanobis distances between rows of a and rows of b under S."""
    W = np.linalg.cholesky(np.linalg.inv(S))          # S^-1 = W W^T
    aw, bw = a @ W, b @ W
    return np.maximum((aw ** 2).sum(1)[:, None] + (bw ** 2).sum(1)[None] - 2 * aw @ bw.T, 0.0)


def _logsumexp(a, axis):
    mx = a.max(axis, keepdims=True)
    return np.squeeze(mx, axis) + np.log(np.exp(a - mx).sum(axis))


def kde_logpdf(y, x, h, S=None):
    """log f_hat(y) for the Gaussian KDE with centres x and H = h^2 S (S defaults to cov0(x))."""
    S = cov0(x) if S is None else S
    d = x.shape[1]
    lognorm = -0.5 * d * math.log(2 * math.pi) - d * math.log(h) - 0.5 * np.linalg.slogdet(S)[1]
    return _logsumexp(-_mahal2(y, x, S) / (2 * h * h), 1) + lognorm - math.log(len(x))


def loo_loglik(x, hs):
    """Mean leave-one-out log-likelihood of the KDE for each bandwidth factor in hs."""
    S = cov0(x)
    n, d = x.shape
    D2 = _mahal2(x, x, S)
    np.fill_diagonal(D2, np.inf)                       # leave cell i out of its own estimate
    base = -0.5 * d * math.log(2 * math.pi) - 0.5 * np.linalg.slogdet(S)[1] - math.log(n - 1)
    return np.array([float(np.mean(_logsumexp(-D2 / (2 * h * h), 1) + base - d * math.log(h))) for h in hs])


def loo_bandwidth(x, hs=None):
    hs = np.geomspace(0.05, 2.0, 40) if hs is None else np.asarray(hs)
    ll = loo_loglik(x, hs)
    return float(hs[int(np.argmax(ll))]), ll


def energy_distance(a, b):
    """2 E|A-B| - E|A-A'| - E|B-B'| (V-statistic); zero only when the distributions match."""
    def md(u, v):
        return np.sqrt(np.maximum((u ** 2).sum(1)[:, None] + (v ** 2).sum(1)[None] - 2 * u @ v.T, 0.0)).mean()
    return float(2 * md(a, b) - md(a, a) - md(b, b))


def duplicate_fraction(y, x):
    """Fraction of generated rows that are exact copies of a training row."""
    seen = {r.tobytes() for r in x}
    return float(np.mean([r.tobytes() in seen for r in y]))


def run_demo(seed):
    rng = np.random.default_rng(seed)
    n, d, m = 300, 5, 1500
    x, held = toy_cells(rng, n, d), toy_cells(rng, 1500, d)
    h_rule = silverman_h(n, d)
    h_loo, _ = loo_bandwidth(x)
    tr = np.trace(cov0(x))
    gens = {"plain_bootstrap": plain_bootstrap(x, m, rng),
            "smoothed": smoothed_bootstrap(x, m, h_loo, rng),
            "smoothed_corrected": smoothed_bootstrap(x, m, h_loo, rng, corrected=True)}
    # reference: a second independent sample from the true population
    fresh = toy_cells(rng, m, d)
    rows = {}
    for name, y in list(gens.items()) + [("fresh_real_sample", fresh)]:
        rows[name] = {"exact_copies_of_training_cells": round(duplicate_fraction(y, x), 3),
                      "covariance_trace_ratio": round(float(np.trace(cov0(y)) / tr), 3),
                      "energy_distance_to_held_out": round(energy_distance(y, held), 4)}
    return {"item": "112-smoothed-bootstrap-kde", "seed": seed, "training_cells": n, "dims": d,
            "generated_cells": m,
            "bandwidth_factor": {"silverman_rule": round(h_rule, 3), "leave_one_out": round(h_loo, 3)},
            "expected_trace_ratio_smoothed": round(1 + h_loo ** 2, 3),
            "held_out_mean_log_density": {"kde_silverman": round(float(kde_logpdf(held, x, h_rule).mean()), 3),
                                          "kde_leave_one_out": round(float(kde_logpdf(held, x, h_loo).mean()), 3)},
            "samplers": rows}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
