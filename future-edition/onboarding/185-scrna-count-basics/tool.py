"""Toolkit 185: reading a scRNA counts matrix - depth, detection and where zeros come from.

Synthetic gamma-Poisson (negative binomial) counts with cell-specific depth.
The tool shows that (1) genes detected per cell tracks depth, and (2) the
fraction of zeros per gene is largely predicted by sampling at that gene's
mean: a Poisson model under-predicts zeros when counts are overdispersed,
while a negative binomial with one fitted dispersion matches closely.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def simulate_counts(rng, n_cells=2000, n_genes=400, theta=2.0, depth_sd=0.5):
    size = rng.lognormal(0.0, depth_sd, n_cells)
    size = size / size.mean()
    gene_mean = rng.lognormal(-0.5, 1.5, n_genes)
    mu = size[:, None] * gene_mean[None, :]
    lam = rng.gamma(theta, mu / theta)
    return rng.poisson(lam).astype(np.int64), size, gene_mean


def size_factors(X):
    lib = X.sum(1).astype(float)
    return lib / lib.mean()


def fit_theta(X, s):
    """One global NB dispersion by method of moments on size-adjusted counts.

    Under X_cg ~ NB(s_c m_g, theta): E[X^2] - E[X] = (1 + 1/theta) E[s^2] m^2.
    Pool over genes with weights m^2.
    """
    m = X.mean(0) / s.mean()
    ex2 = (X.astype(float) ** 2).mean(0) - X.mean(0)
    s2 = np.mean(s ** 2)
    keep = m > 0.05
    ratio = ex2[keep].sum() / (s2 * (m[keep] ** 2).sum())  # = 1 + 1/theta
    return float(1.0 / max(ratio - 1.0, 1e-6))


def predicted_zero_fraction(s, m, theta=None):
    mu = s[:, None] * m[None, :]
    if theta is None:
        return np.exp(-mu).mean(0)
    return ((1.0 + mu / theta) ** (-theta)).mean(0)


def describe_counts(X):
    lib = X.sum(1)
    det = (X > 0).sum(1)
    s = size_factors(X)
    m = X.mean(0) / s.mean()
    theta = fit_theta(X, s)
    obs0 = (X == 0).mean(0)
    p_pois = predicted_zero_fraction(s, m)
    p_nb = predicted_zero_fraction(s, m, theta)
    return {
        "n_cells": int(X.shape[0]), "n_genes": int(X.shape[1]),
        "library_size_quantiles_5_50_95": [_r(q, 1) for q in np.percentile(lib, [5, 50, 95])],
        "genes_detected_quantiles_5_50_95": [_r(q, 1) for q in np.percentile(det, [5, 50, 95])],
        "corr_log_library_vs_genes_detected": _r(np.corrcoef(np.log1p(lib), det)[0, 1]),
        "overall_fraction_zero": _r((X == 0).mean()),
        "fitted_theta": _r(theta, 3),
        "zero_fraction_mean_abs_error": {"poisson": _r(np.mean(np.abs(obs0 - p_pois))),
                                         "negative_binomial": _r(np.mean(np.abs(obs0 - p_nb)))},
        "_obs0": obs0, "_pois": p_pois, "_nb": p_nb, "_m": m,
    }


def run(seed):
    rng = np.random.default_rng(seed)
    X, size, gm = simulate_counts(rng)
    d = describe_counts(X)
    order = np.argsort(d["_m"])
    picks = order[np.linspace(0, len(order) - 1, 5).astype(int)]
    table = [{"gene": int(g), "mean_count": _r(d["_m"][g], 3),
              "observed_zero": _r(d["_obs0"][g], 3), "poisson_pred": _r(d["_pois"][g], 3),
              "nb_pred": _r(d["_nb"][g], 3)} for g in picks]
    out = {"seed": seed, "true_theta": 2.0}
    out.update({k: v for k, v in d.items() if not k.startswith("_")})
    out["genes_by_mean"] = table
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
