#!/usr/bin/env python3
"""Methods Kit 101: negative-binomial maximum likelihood per gene, with a moments start.

Count data from one gene in one cell population are usually modelled as
x_i ~ NB(mean = s_i * m, size = theta), with variance mu + mu^2 / theta, where s_i is a
per-cell size factor. The moments estimate of theta is cheap but very noisy for sparse genes;
maximum likelihood is much better. This item implements the maximum-likelihood fit from
scratch (digamma and trigamma included), starts it at the moments estimate, and compares the
two on synthetic genes whose true mean and size are known.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json
import math

import numpy as np

_lgamma = np.vectorize(math.lgamma, otypes=[float])


def digamma(x):
    """psi(x) for x > 0: recurrence up to x >= 6, then the asymptotic series."""
    x = np.array(x, float)
    shape = x.shape
    x = np.atleast_1d(x).ravel().copy()
    r = np.zeros_like(x)
    while True:
        m = x < 6.0
        if not m.any():
            break
        r[m] -= 1.0 / x[m]
        x[m] += 1.0
    f = 1.0 / (x * x)
    out = r + np.log(x) - 0.5 / x - f * (1 / 12 - f * (1 / 120 - f * (1 / 252 - f * (1 / 240 - f / 132))))
    return out.reshape(shape)


def trigamma(x):
    """psi'(x) for x > 0."""
    x = np.array(x, float)
    shape = x.shape
    x = np.atleast_1d(x).ravel().copy()
    r = np.zeros_like(x)
    while True:
        m = x < 6.0
        if not m.any():
            break
        r[m] += 1.0 / (x[m] ** 2)
        x[m] += 1.0
    inv = 1.0 / x
    f = inv * inv
    out = r + inv + 0.5 * f + inv * f * (1 / 6 - f * (1 / 30 - f * (1 / 42 - f / 30)))
    return out.reshape(shape)


def nb_logpmf(x, mu, theta):
    """log NB(x | mean mu, size theta); variance mu + mu^2 / theta."""
    x = np.asarray(x, float)
    return (_lgamma(x + theta) - _lgamma(theta) - _lgamma(x + 1.0)
            + theta * (np.log(theta) - np.log(theta + mu)) + x * (np.log(mu) - np.log(theta + mu)))


def nb_theta_score(x, mu, theta, w=None):
    """First and second derivative of the (weighted) NB log-likelihood in theta."""
    w = np.ones_like(x, float) if w is None else w
    g = np.sum(w * (digamma(x + theta) - digamma(theta) + np.log(theta) + 1.0 - np.log(theta + mu)
                    - (x + theta) / (theta + mu)))
    h = np.sum(w * (trigamma(x + theta) - trigamma(theta) + 1.0 / theta - 1.0 / (theta + mu)
                    - (mu - x) / (theta + mu) ** 2))
    return g, h


def nb_moments_start(x, s, w=None):
    """Moments start: m = sum x / sum s, theta from var = mu + mu^2 / theta."""
    w = np.ones_like(x, float) if w is None else w
    m = np.sum(w * x) / np.sum(w * s)
    mu = s * m
    phi = np.sum(w * ((x - mu) ** 2 - mu)) / max(np.sum(w * mu ** 2), 1e-12)
    theta = 1.0 / phi if phi > 1e-4 else 1e4
    return max(m, 1e-8), float(np.clip(theta, 1e-2, 1e6))


def nb_fit(x, s=None, w=None, start=None, iters=40, tol=1e-9):
    """Maximum-likelihood NB for one gene: mu_i = s_i * m, size theta.

    Alternates a Newton step for log m (concave for fixed theta) with a damped Newton step for
    log theta. Starts at the moments estimate unless `start=(m, theta)` is given.
    """
    x = np.asarray(x, float)
    s = np.ones_like(x) if s is None else np.asarray(s, float)
    w = np.ones_like(x) if w is None else np.asarray(w, float)
    m, theta = start if start is not None else nb_moments_start(x, s, w)
    lo, hi = math.log(1e-3), math.log(1e6)
    ll = np.sum(w * nb_logpmf(x, s * m, theta))
    n_it = 0
    for n_it in range(1, iters + 1):
        old = ll
        for _ in range(3):
            mu = s * m
            g = np.sum(w * (x - mu) * theta / (theta + mu))
            h = np.sum(w * theta * mu * (theta + x) / (theta + mu) ** 2)
            m = m * math.exp(float(np.clip(g / max(h, 1e-12), -2, 2)))
        g, h = nb_theta_score(x, s * m, theta, w)
        gz, hz = theta * g, theta * g + theta ** 2 * h
        step = -gz / hz if hz < 0 else math.copysign(1.0, gz)
        step = float(np.clip(step, -2, 2))
        z0 = math.log(theta)
        ll0 = np.sum(w * nb_logpmf(x, s * m, theta))
        for _ in range(12):
            z = float(np.clip(z0 + step, lo, hi))
            ll_new = np.sum(w * nb_logpmf(x, s * m, math.exp(z)))
            if ll_new >= ll0 - 1e-12:
                break
            step *= 0.5
        else:
            z, ll_new = z0, ll0
        theta = math.exp(z)
        ll = ll_new
        if abs(ll - old) < tol * (1.0 + abs(ll)):
            break
    return {"m": float(m), "theta": float(theta), "loglik": float(ll), "n_iter": n_it}


def naive_theta(x):
    """Textbook estimate theta = mean^2 / (var - mean), ignoring size factors."""
    v, m = x.var(ddof=1), x.mean()
    return float(np.clip(m * m / (v - m), 1e-2, 1e6)) if v > m else 1e6


def simulate_gene(rng, n, m, theta, s):
    """NB draws as a gamma-Poisson mixture: lambda ~ Gamma(theta, mu / theta), x ~ Poisson(lambda)."""
    mu = s * m
    return rng.poisson(rng.gamma(theta, mu / theta)).astype(float)


def run_demo(seed):
    rng = np.random.default_rng(seed)
    n = 500
    s = np.exp(rng.normal(0.0, 0.3, n))
    s /= s.mean()
    rows = []
    for m, theta in [(0.3, 0.5), (0.3, 5.0), (2.0, 0.5), (2.0, 5.0), (10.0, 1.0), (10.0, 20.0)]:
        err_mle, err_mom, err_naive, gain, nit = [], [], [], [], []
        for _ in range(20):
            x = simulate_gene(rng, n, m, theta, s)
            fit = nb_fit(x, s)
            mom = nb_moments_start(x, s)
            ll_mom = np.sum(nb_logpmf(x, s * mom[0], mom[1]))
            err_mle.append(abs(math.log(fit["theta"] / theta)))
            err_mom.append(abs(math.log(mom[1] / theta)))
            err_naive.append(abs(math.log(naive_theta(x) / theta)))
            gain.append(fit["loglik"] - ll_mom)
            nit.append(fit["n_iter"])
        rows.append({"true_mean": m, "true_theta": theta,
                     "median_abs_log_error_theta_mle": round(float(np.median(err_mle)), 3),
                     "median_abs_log_error_theta_moments_start": round(float(np.median(err_mom)), 3),
                     "median_abs_log_error_theta_naive_mean_var": round(float(np.median(err_naive)), 3),
                     "median_loglik_gain_over_moments": round(float(np.median(gain)), 3),
                     "median_iterations": int(np.median(nit))})
    # a truly Poisson gene: the likelihood is nearly flat in large theta, so the fit gains almost nothing over Poisson
    x = rng.poisson(3.0 * s).astype(float)
    pois = nb_fit(x, s)
    ll_pois = float(np.sum(-s * x.sum() / s.sum() + x * np.log(s * x.sum() / s.sum()) - _lgamma(x + 1.0)))
    return {"item": "101-nb-mle-moments-start", "seed": seed, "cells": n,
            "genes": rows,
            "poisson_gene": {"fitted_mean": round(pois["m"], 3), "fitted_theta": round(pois["theta"], 1),
                         "loglik_gain_over_poisson": round(pois["loglik"] - ll_pois, 3)}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
