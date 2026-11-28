#!/usr/bin/env python3
"""Methods Kit 102: zero inflation, a likelihood-ratio test of ZINB against NB.

Single-cell counts have many zeros. Two different things can produce them: a low or very
over-dispersed negative binomial (zeros are just the likely value), or an extra excess of
zeros on top of the NB (a zero-inflated NB, ZINB, with inflation probability pi). This item
fits both by maximum likelihood (EM for ZINB), forms 2 (l_ZINB - l_NB), and tests pi = 0.
Because pi = 0 is on the edge of the parameter space, the null distribution is
0.5 chi2_0 + 0.5 chi2_1, so p = 0.5 * P(chi2_1 > LRT) for LRT > 0.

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

def zinb_loglik(x, mu, theta, pi):
    lp = nb_logpmf(x, mu, theta)
    return np.where(x == 0, np.log(pi + (1 - pi) * np.exp(lp)), np.log1p(-pi) + lp)


def zinb_fit(x, s=None, iters=80, tol=1e-8):
    """EM for a zero-inflated NB: zero with probability pi, otherwise NB(s_i m, theta)."""
    x = np.asarray(x, float)
    s = np.ones_like(x) if s is None else np.asarray(s, float)
    fit = nb_fit(x, s)
    m, theta, pi = fit["m"], fit["theta"], 0.05
    ll = np.sum(zinb_loglik(x, s * m, theta, pi))
    for it in range(1, iters + 1):
        p0 = np.exp(nb_logpmf(0.0, s * m, theta))
        z = np.where(x == 0, pi / (pi + (1 - pi) * p0), 0.0)
        pi = float(np.clip(z.mean(), 1e-6, 1 - 1e-6))
        f = nb_fit(x, s, w=1.0 - z, start=(m, theta), iters=3)
        m, theta = f["m"], f["theta"]
        new = np.sum(zinb_loglik(x, s * m, theta, pi))
        if abs(new - ll) < tol * (1 + abs(new)):
            ll = new
            break
        ll = new
    return {"m": m, "theta": theta, "pi": pi, "loglik": float(ll), "n_iter": it}


def simulate_zinb(rng, n, m, theta, pi, s):
    mu = s * m
    x = rng.poisson(rng.gamma(theta, mu / theta)).astype(float)
    x[rng.random(n) < pi] = 0.0
    return x


def lrt_zinb_vs_nb(x, s=None):
    """Return the NB fit, the ZINB fit, the LRT statistic and the boundary p-value."""
    x = np.asarray(x, float)
    nb = nb_fit(x, s)
    zi = zinb_fit(x, s)
    stat = max(0.0, 2.0 * (zi["loglik"] - nb["loglik"]))
    # P(chi2_1 > stat) = erfc(sqrt(stat / 2)); half of it by the boundary mixture
    p = 0.5 * math.erfc(math.sqrt(stat / 2.0)) if stat > 0 else 1.0
    return {"nb": nb, "zinb": zi, "lrt": stat, "p": p}


def run_demo(seed):
    rng = np.random.default_rng(seed)
    n = 300
    s = np.exp(rng.normal(0.0, 0.3, n))
    s /= s.mean()
    out = {}
    # low-mean, over-dispersed NB gene: lots of zeros, no inflation
    x = simulate_zinb(rng, n, 0.5, 0.3, 0.0, s)
    r = lrt_zinb_vs_nb(x, s)
    out["zero_rich_nb_gene"] = {"observed_zero_fraction": round(float((x == 0).mean()), 3),
                                "nb_expected_zero_fraction": round(float(np.exp(nb_logpmf(0.0, s * r["nb"]["m"], r["nb"]["theta"])).mean()), 3),
                                "fitted_pi": round(r["zinb"]["pi"], 3), "lrt": round(r["lrt"], 3), "p": round(r["p"], 3)}
    # a gene with a planted 30% inflation
    x = simulate_zinb(rng, n, 4.0, 3.0, 0.3, s)
    r = lrt_zinb_vs_nb(x, s)
    out["inflated_gene"] = {"true_pi": 0.3, "observed_zero_fraction": round(float((x == 0).mean()), 3),
                            "fitted_pi": round(r["zinb"]["pi"], 3), "lrt": round(r["lrt"], 2), "p": float("%.3g" % r["p"])}
    # calibration over many null genes and power over inflated genes
    null_p = [lrt_zinb_vs_nb(simulate_zinb(rng, n, 1.0, 1.0, 0.0, s), s)["p"] for _ in range(60)]
    alt_p = [lrt_zinb_vs_nb(simulate_zinb(rng, n, 3.0, 2.0, 0.15, s), s)["p"] for _ in range(20)]
    out["calibration"] = {"null_genes": 60, "fraction_p_below_0.05": round(float(np.mean(np.array(null_p) < 0.05)), 3),
                          "fraction_p_below_0.20": round(float(np.mean(np.array(null_p) < 0.2)), 3)}
    out["power_pi_0.15"] = {"genes": 20, "fraction_p_below_0.05": round(float(np.mean(np.array(alt_p) < 0.05)), 3)}
    return {"item": "102-zinb-vs-nb-lrt", "seed": seed, "cells": n, **out}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
