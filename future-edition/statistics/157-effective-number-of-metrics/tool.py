"""Toolkit 157: how many independent tests are seven correlated metrics? Effective number M_eff.

Checking "did my change improve any of the per-metric scores?" over several
correlated metrics is a multiple-testing problem, but Bonferroni over all
metrics overcorrects because the metrics move together. The effective
number of tests from the eigenvalues of the metric correlation matrix gives
a Sidak correction that is closer to exact; a max-|z| simulation with the
same correlation is the exact reference.
    Nyholt (2004):  M_eff = 1 + (M - 1) (1 - Var(lambda) / M)
    Li & Ji (2005): M_eff = sum_i [ 1(|lambda_i| >= 1) + (|lambda_i| - floor|lambda_i|) ]
"""
import argparse
import json
import math

import numpy as np

METRICS = ("de", "direction", "mmd", "variogram", "d2", "dice", "neighbourhood")


def nyholt_meff(corr):
    lam = np.linalg.eigvalsh(np.asarray(corr, float))
    m = lam.size
    return float(1 + (m - 1) * (1 - np.var(lam, ddof=1) / m))


def li_ji_meff(corr):
    lam = np.abs(np.linalg.eigvalsh(np.asarray(corr, float)))
    return float(np.sum((lam >= 1 - 1e-12).astype(float) + (lam - np.floor(lam + 1e-12)).clip(0)))


def sidak_alpha(alpha, m):
    return 1 - (1 - alpha) ** (1.0 / m)


def z_upper(p):
    lo, hi = 0.0, 12.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if 0.5 * math.erfc(mid / math.sqrt(2)) > p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def maxz_threshold(corr, alpha, rng, n_sims=100000):
    """Exact (Monte Carlo) two-sided threshold for max |z| under N(0, corr)."""
    L = np.linalg.cholesky(np.asarray(corr, float) + 1e-12 * np.eye(len(corr)))
    z = rng.normal(size=(n_sims, len(corr))) @ L.T
    return float(np.quantile(np.abs(z).max(1), 1 - alpha))


def two_factor_corr(load_expr=0.85, load_geom=0.75, cross=0.3):
    """Correlation of 3 expression metrics and 4 geometry metrics driven by two correlated factors."""
    f = np.array([[1.0, cross], [cross, 1.0]])
    load = np.zeros((7, 2))
    load[:3, 0] = load_expr
    load[3:, 1] = load_geom
    c = load @ f @ load.T
    np.fill_diagonal(c, 1.0)
    return c


def fwer(corr, thresholds, rng, n_sims=100000):
    L = np.linalg.cholesky(corr)
    z = np.abs(rng.normal(size=(n_sims, len(corr))) @ L.T)
    return {k: float(np.mean(z.max(1) >= t)) for k, t in thresholds.items()}


def demo(seed=7, alpha=0.05):
    rng = np.random.default_rng(seed)
    corr = two_factor_corr()
    m = corr.shape[0]
    ny, lj = nyholt_meff(corr), li_ji_meff(corr)
    thr = {
        "uncorrected": z_upper(alpha / 2),
        "bonferroni_7": z_upper(alpha / (2 * m)),
        "sidak_meff_nyholt": z_upper(sidak_alpha(alpha, ny) / 2),
        "sidak_meff_li_ji": z_upper(sidak_alpha(alpha, lj) / 2),
        "exact_maxz": maxz_threshold(corr, alpha, rng),
    }
    est = np.corrcoef(rng.normal(size=(12, m)) @ np.linalg.cholesky(corr).T, rowvar=False)
    r = lambda v: round(float(v), 4)
    return {
        "metrics": list(METRICS),
        "mean_offdiag_corr": r(corr[np.triu_indices(m, 1)].mean()),
        "eigenvalues": [r(v) for v in np.linalg.eigvalsh(corr)[::-1]],
        "meff_nyholt": r(ny), "meff_li_ji": r(lj),
        "z_thresholds": {k: r(v) for k, v in thr.items()},
        "fwer_at_threshold": {k: r(v) for k, v in fwer(corr, thr, rng).items()},
        "meff_from_12_noisy_score_vectors": {"nyholt": r(nyholt_meff(est)), "li_ji": r(li_ji_meff(est))},
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
