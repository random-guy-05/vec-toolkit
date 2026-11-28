#!/usr/bin/env python3
"""Methods Kit 192: Gaussian-process regression over developmental time.

Expression of a gene measured at a few embryonic stages (with replicates)
is a noisy sample of a smooth curve. A Gaussian process with a squared
exponential kernel gives the posterior mean curve and, importantly, a
variance that is small where stages were sampled, grows between them, and
returns to the prior variance far outside the sampled window. Length-scale,
signal variance and noise variance are chosen by maximising the marginal
likelihood on a grid (no optimiser needed for three parameters).

Background: Gaussian processes as in Rasmussen & Williams (2006).
NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def kernel(a, b, ell, sf):
    d = np.asarray(a, float)[:, None] - np.asarray(b, float)[None, :]
    return sf ** 2 * np.exp(-0.5 * (d / ell) ** 2)


def _chol_solve(L, b):
    return np.linalg.solve(L.T, np.linalg.solve(L, b))


def log_marginal_likelihood(t, y, ell, sf, sn):
    """log p(y | t) for a zero-mean GP (y centred by the caller)."""
    n = len(t)
    L = np.linalg.cholesky(kernel(t, t, ell, sf) + (sn ** 2 + 1e-9) * np.eye(n))
    a = _chol_solve(L, y)
    return float(-0.5 * y @ a - np.log(np.diag(L)).sum() - 0.5 * n * math.log(2 * math.pi))


def posterior(t, y, tn, ell, sf, sn, prior_mean=None):
    """Posterior mean and variance of the latent curve at tn. The prior mean
    is the sample mean of y unless given (use 0 for a strict zero-mean GP).
    Add sn**2 to the variance for a new noisy observation."""
    t, y, tn = np.asarray(t, float), np.asarray(y, float), np.asarray(tn, float)
    m = y.mean() if prior_mean is None else prior_mean
    L = np.linalg.cholesky(kernel(t, t, ell, sf) + (sn ** 2 + 1e-9) * np.eye(len(t)))
    Ks = kernel(t, tn, ell, sf)
    mean = Ks.T @ _chol_solve(L, y - m) + m
    v = np.linalg.solve(L, Ks)
    var = sf ** 2 - (v ** 2).sum(0)
    return mean, np.maximum(var, 0.0)


def fit_hyperparameters(t, y):
    """Maximise the marginal likelihood over (ell, sf, sn) by a coarse grid then
    a finer grid around the best cell."""
    t, y = np.asarray(t, float), np.asarray(y, float)
    yc = y - y.mean()
    span = max(t.max() - t.min(), 1e-9)
    sy = max(yc.std(), 1e-9)
    grids = (np.geomspace(span / 40, 2 * span, 14), sy * np.geomspace(0.3, 4, 8), sy * np.geomspace(0.03, 1.5, 9))
    best = None
    for _ in range(2):
        for ell in grids[0]:
            for sf in grids[1]:
                for sn in grids[2]:
                    try:
                        v = log_marginal_likelihood(t, yc, ell, sf, sn)
                    except np.linalg.LinAlgError:
                        continue
                    if best is None or v > best[0]:
                        best = (v, ell, sf, sn)
        grids = tuple(np.geomspace(b / 1.5, b * 1.5, 7) for b in best[1:])
    return {"ell": best[1], "sf": best[2], "sn": best[3], "log_marginal_likelihood": best[0]}


def draw_curve(rng, tg, ell, sf):
    K = kernel(tg, tg, ell, sf) + 1e-8 * np.eye(len(tg))
    return np.linalg.cholesky(K) @ rng.normal(size=len(tg))


def experiment(seed, fit=True, true_hyp=(1.5, 1.0, 0.25)):
    """One data set: 9 stages (days 8 to 12) x 2 replicates; evaluate on a dense
    grid inside the window and on days 12.5 to 15."""
    rng = np.random.default_rng(seed)
    ell, sf, sn = true_hyp
    tg = np.r_[np.linspace(8, 15, 29)]
    f = draw_curve(rng, tg, ell, sf)
    obs_t = np.repeat(np.linspace(8, 12, 9), 2)
    y = f[np.clip(np.round((obs_t - 8) / 0.25).astype(int), 0, len(tg) - 1)] + rng.normal(0, sn, len(obs_t))
    h = fit_hyperparameters(obs_t, y) if fit else {"ell": ell, "sf": sf, "sn": sn}
    mean, var = posterior(obs_t, y, tg, h["ell"], h["sf"], h["sn"], prior_mean=None if fit else 0.0)
    inside = (tg > 8) & (tg < 12) & (np.abs(((tg - 8) / 0.5) - np.round((tg - 8) / 0.5)) > 1e-9)
    outside = tg > 12.4
    z = np.abs(f - mean) <= 1.96 * np.sqrt(var + 1e-12)
    return {"cover_between_stages": float(z[inside].mean()), "cover_extrapolation": float(z[outside].mean()),
            "sd_between": float(np.sqrt(var[inside]).mean()), "sd_extrap": float(np.sqrt(var[outside]).mean()), "hyp": h}


def run_demo(seed=7):
    out = {"item": "192-gaussian-process-developmental-time", "seed": seed,
           "true_hyperparameters": {"length_scale_days": 1.5, "signal_sd": 1.0, "noise_sd": 0.25}}
    for name, fit in (("known_hyperparameters", False), ("fitted_by_marginal_likelihood", True)):
        rs = [experiment(seed * 1000 + r, fit) for r in range(40)]
        out[name] = {"coverage_95pct_between_stages": _r(np.mean([r["cover_between_stages"] for r in rs])),
                     "coverage_95pct_extrapolating_to_day_15": _r(np.mean([r["cover_extrapolation"] for r in rs])),
                     "mean_posterior_sd_between_stages": _r(np.mean([r["sd_between"] for r in rs])),
                     "mean_posterior_sd_extrapolating": _r(np.mean([r["sd_extrap"] for r in rs]))}
        if fit:
            out[name]["median_fitted_length_scale"] = _r(np.median([r["hyp"]["ell"] for r in rs]), 3)
            out[name]["median_fitted_signal_sd"] = _r(np.median([r["hyp"]["sf"] for r in rs]), 3)
            out[name]["median_fitted_noise_sd"] = _r(np.median([r["hyp"]["sn"] for r in rs]), 3)
    t = np.array([8, 9, 10, 11, 12.0])
    mean, var = posterior(t, np.sin(t), np.array([10.0, 14.0, 60.0]), 1.5, 1.0, 0.1)
    out["posterior_sd_at_day_10_14_60_with_prior_sd_1"] = [_r(v) for v in np.sqrt(var)]
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
