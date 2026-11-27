"""Toolkit 012: pick K final files to maximise the expected best real score when candidates'
real scores are correlated, instead of taking the top K by expected score.

When the rule counts the best of K designated finals, two near-duplicate files carry almost
the same information: if one disappoints, so does the other. The expected maximum rewards
diversity. For K = 2 Clark's formula is exact:
    E[max(X1, X2)] = mu1 Phi(a) + mu2 Phi(-a) + theta phi(a),
    theta = sqrt(s1^2 + s2^2 - 2 rho s1 s2),  a = (mu1 - mu2) / theta.
For K > 2 the tool uses Monte Carlo with common random numbers over all subsets.
"""
import argparse
import itertools
import json
import math

import numpy as np


def _clean(o, nd=4):
    if isinstance(o, dict):
        return {k: _clean(v, nd) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v, nd) for v in o]
    if isinstance(o, np.ndarray):
        return _clean(o.tolist(), nd)
    if isinstance(o, (bool, np.bool_)):
        return bool(o)
    if isinstance(o, (int, np.integer)):
        return int(o)
    if isinstance(o, (float, np.floating)):
        return round(float(o), nd)
    return o


def _pdf(z):
    return math.exp(-0.5 * z * z) / math.sqrt(2 * math.pi)


def _cdf(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def clark_emax2(mu1, mu2, s1, s2, rho):
    theta2 = s1 ** 2 + s2 ** 2 - 2 * rho * s1 * s2
    if theta2 <= 1e-15:
        return max(mu1, mu2)
    th = math.sqrt(theta2)
    a = (mu1 - mu2) / th
    return mu1 * _cdf(a) + mu2 * _cdf(-a) + th * _pdf(a)


def emax_mc(mu, cov, idx, Z):
    """E[max_{i in idx} X_i] using fixed standard normals Z (draws x dim)."""
    L = np.linalg.cholesky(cov + 1e-12 * np.eye(len(mu)))
    X = mu + Z @ L.T
    return float(X[:, list(idx)].max(1).mean())


def best_subset(mu, cov, K, Z):
    best = None
    for idx in itertools.combinations(range(len(mu)), K):
        v = emax_mc(mu, cov, idx, Z)
        if best is None or v > best[1]:
            best = (idx, v)
    return best


def build_candidates():
    """Six invented candidates: means and a covariance from shared method components."""
    names = ["A_v3", "A_v3_tweak", "A_v2", "B_v1", "C_v1", "A_B_blend"]
    mu = np.array([74.0, 73.9, 73.0, 72.8, 71.5, 73.3])
    # loadings on three shared components (A family, B family, C family) + idiosyncratic sd
    Lf = np.array([[2.0, 0.0, 0.0], [2.0, 0.0, 0.0], [1.8, 0.0, 0.0],
                   [0.0, 2.2, 0.0], [0.0, 0.0, 2.5], [1.2, 1.2, 0.0]])
    idio = np.array([0.4, 0.4, 0.6, 0.6, 0.6, 0.5])
    cov = Lf @ Lf.T + np.diag(idio ** 2)
    return names, mu, cov


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--k", type=int, default=2)
    args = p.parse_args(argv)
    rng = np.random.default_rng(args.seed)
    names, mu, cov = build_candidates()
    Z = rng.standard_normal((100000, len(mu)))
    topk = tuple(np.argsort(-mu)[: args.k])
    sd = np.sqrt(np.diag(cov))
    corr = cov / np.outer(sd, sd)
    best_idx, best_val = best_subset(mu, cov, args.k, Z)
    out = {"seed": args.seed, "K": args.k,
           "candidates": [{"name": n, "mean": m, "sd": s} for n, m, s in zip(names, mu, sd)],
           "corr_top2": float(corr[topk[0], topk[1]]) if args.k >= 2 else 1.0,
           "top_k_by_mean": {"files": [names[i] for i in topk], "expected_best": emax_mc(mu, cov, topk, Z)},
           "best_portfolio": {"files": [names[i] for i in best_idx], "expected_best": best_val},
           "single_best_mean": float(mu.max())}
    if args.k == 2:
        i, j = best_idx
        out["best_portfolio"]["clark_exact"] = clark_emax2(mu[i], mu[j], sd[i], sd[j], corr[i, j])
        i, j = topk
        out["top_k_by_mean"]["clark_exact"] = clark_emax2(mu[i], mu[j], sd[i], sd[j], corr[i, j])
    print(json.dumps(_clean(out), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
