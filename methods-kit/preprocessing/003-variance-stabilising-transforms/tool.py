#!/usr/bin/env python3
"""Methods Kit 003: variance-stabilising transforms compared (teach).

Count noise grows with the mean, so a transform that makes every gene's noise
the same size helps PCA, distances and regression. This item compares four
choices on negative-binomial counts with variance mu + alpha mu^2:
  * log(1 + x)                       pseudo-count 1
  * log(x + 1/(4 alpha))             shifted log with a dispersion-matched pseudo-count
  * acosh(2 alpha x + 1) / sqrt(alpha)   the delta-method transform for this variance law
  * Pearson residuals                (x - mu) / sd
The variance of each transform is computed exactly from the negative-binomial
probability mass function (no sampling noise), then checked by simulation with
unequal cell depths.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np

_LGAMMA = np.vectorize(math.lgamma)


def _r(x, d=4):
    return float(round(float(x), d))


def acosh_vst(x, alpha):
    """Delta-method transform for variance mu + alpha mu^2: acosh(2 alpha x + 1) / sqrt(alpha)."""
    return np.arccosh(2.0 * alpha * np.asarray(x, float) + 1.0) / np.sqrt(alpha)


def shifted_log(x, alpha):
    """log(x + 1/(4 alpha)), minus the constant at zero so that zero maps to zero."""
    c = 1.0 / (4.0 * alpha)
    return np.log(np.asarray(x, float) + c) - np.log(c)


def log1p_transform(x, alpha=None):
    return np.log1p(np.asarray(x, float))


def nb_pmf(mu, alpha, tail=14.0):
    """(support k, probability) of a negative binomial with mean mu and variance mu + alpha mu^2."""
    sd = math.sqrt(mu + alpha * mu * mu)
    kmax = int(mu + tail * sd + 30)
    k = np.arange(kmax + 1, dtype=float)
    r = 1.0 / alpha
    logp = (_LGAMMA(k + r) - _LGAMMA(r) - _LGAMMA(k + 1.0)
            + r * math.log(r / (r + mu)) + k * math.log(mu / (r + mu)))
    p = np.exp(logp)
    return k, p / p.sum()


def exact_variance(f, mu, alpha):
    """Exact variance of f(x), x ~ NB(mu, alpha), from the pmf (no sampling)."""
    k, p = nb_pmf(mu, alpha)
    y = f(k)
    m = (p * y).sum()
    return float((p * (y - m) ** 2).sum())


def pearson_variance(mu, alpha):
    """Pearson residuals with the true mean and dispersion have variance 1 by construction
    (this is the best case; in real data mu and alpha are estimated)."""
    k, p = nb_pmf(mu, alpha)
    z = (k - mu) / math.sqrt(mu + alpha * mu * mu)
    return float((p * z * z).sum() - (p * z).sum() ** 2)


def simulate_with_depth(seed, mu, alpha, depth_sd, n=40000):
    """Variance of each transform of depth-normalised counts when cells differ in depth.

    x ~ NB(s * mu, alpha); the transform is applied to x / s.
    """
    rng = np.random.default_rng(seed)
    s = np.exp(rng.normal(0, depth_sd, n))
    s /= s.mean()
    m = s * mu
    x = rng.poisson(m * rng.gamma(1.0 / alpha, alpha, n)).astype(float)
    z = x / s
    res = {"acosh": acosh_vst(z, alpha).var(), "shifted_log": shifted_log(z, alpha).var(),
           "log1p": log1p_transform(z).var()}
    pr = (x - m) / np.sqrt(m + alpha * m * m)
    res["pearson_residual_true_depth"] = pr.var()
    return {k: _r(v, 3) for k, v in res.items()}


def run_demo(seed=7, alpha=0.1):
    mus = [0.1, 0.3, 1.0, 3.0, 10.0, 30.0, 100.0, 300.0]
    table = {}
    for mu in mus:
        table["mu=%g" % mu] = {
            "log1p": _r(exact_variance(log1p_transform, mu, alpha), 3),
            "shifted_log": _r(exact_variance(lambda x: shifted_log(x, alpha), mu, alpha), 3),
            "acosh": _r(exact_variance(lambda x: acosh_vst(x, alpha), mu, alpha), 3),
            "pearson_residual": _r(pearson_variance(mu, alpha), 3)}
    spread = {"mu_ge_3": {}, "all_means": {}}
    for name in ("log1p", "shifted_log", "acosh", "pearson_residual"):
        v = np.array([table["mu=%g" % m][name] for m in mus if m >= 3.0])
        spread["mu_ge_3"][name] = _r(v.max() / v.min(), 3)
        v = np.array([table["mu=%g" % m][name] for m in mus])
        spread["all_means"][name] = _r(v.max() / v.min(), 3)
    out = {"item": "003-variance-stabilising-transforms", "seed": seed, "alpha": alpha,
           "exact_variance_by_mean": table,
           "max_over_min_variance": spread,
           "with_unequal_depth_sd0.5_mu30": simulate_with_depth(seed, 30.0, alpha, 0.5),
           "with_equal_depth_mu30": simulate_with_depth(seed, 30.0, alpha, 0.0)}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
