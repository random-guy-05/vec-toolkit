"""Toolkit 141: Mann-Whitney U with the exact tie correction.

Zero-heavy single-cell expression produces huge rank ties. The textbook
normal approximation for U ignores ties and overstates Var(U), which makes
the test far too conservative. The tie-corrected variance is the exact
permutation variance of U given the observed tie pattern.
"""
import argparse
import itertools
import json
import math

import numpy as np


def rankdata(a):
    """Average ranks (1-based) and the size of every tie group."""
    a = np.asarray(a, dtype=float).ravel()
    order = np.argsort(a, kind="mergesort")
    s = a[order]
    edges = np.flatnonzero(np.r_[True, s[1:] != s[:-1], True])
    starts, ends = edges[:-1], edges[1:]
    counts = ends - starts
    avg = (starts + ends - 1) / 2.0 + 1.0
    ranks = np.empty(a.size)
    ranks[order] = np.repeat(avg, counts)
    return ranks, counts


def u_variance(n1, n2, tie_counts=None):
    """Var(U) under H0. With tie_counts it is the exact permutation variance."""
    n = n1 + n2
    tie_term = 0.0
    if tie_counts is not None:
        t = np.asarray(tie_counts, dtype=float)
        tie_term = float(np.sum(t ** 3 - t)) / (n * (n - 1))
    return n1 * n2 / 12.0 * ((n + 1) - tie_term)


def mann_whitney_u(x, y, tie_correction=True, continuity=True):
    """Two-sided Mann-Whitney U test, normal approximation.

    Returns U for x, AUC = U/(n1 n2) = P(X>Y)+0.5 P(X=Y), z and p.
    """
    x = np.asarray(x, dtype=float).ravel()
    y = np.asarray(y, dtype=float).ravel()
    n1, n2 = x.size, y.size
    ranks, counts = rankdata(np.concatenate([x, y]))
    u = float(ranks[:n1].sum() - n1 * (n1 + 1) / 2.0)
    var = u_variance(n1, n2, counts if tie_correction else None)
    d = u - n1 * n2 / 2.0
    if var <= 0:
        return {"u": u, "auc": u / (n1 * n2), "z": 0.0, "p": 1.0, "var": 0.0}
    if continuity:
        d = math.copysign(max(abs(d) - 0.5, 0.0), d)
    z = d / math.sqrt(var)
    p = min(1.0, math.erfc(abs(z) / math.sqrt(2.0)))
    return {"u": u, "auc": u / (n1 * n2), "z": z, "p": p, "var": var}


def exact_permutation_u(x, y):
    """Enumerate every relabelling (small samples only).

    Returns the permutation mean and variance of U and the exact two-sided
    p-value P(|U - mean| >= |U_obs - mean|).
    """
    x = np.asarray(x, dtype=float).ravel()
    y = np.asarray(y, dtype=float).ravel()
    n1 = x.size
    pooled = np.concatenate([x, y])
    ranks, _ = rankdata(pooled)
    n = pooled.size
    if math.comb(n, n1) > 200000:
        raise ValueError("too many relabellings for exact enumeration")
    us = np.array([ranks[list(c)].sum() for c in itertools.combinations(range(n), n1)])
    us = us - n1 * (n1 + 1) / 2.0
    mu = n1 * y.size / 2.0
    u_obs = ranks[:n1].sum() - n1 * (n1 + 1) / 2.0
    p = float(np.mean(np.abs(us - mu) >= abs(u_obs - mu) - 1e-9))
    return {"mean": float(us.mean()), "var": float(us.var()), "p": p}


def zero_heavy(rng, n, detect, lam):
    """log1p of sparse Poisson counts: mostly exact zeros, a few small integers."""
    counts = rng.poisson(lam, n) * (rng.random(n) < detect)
    return np.log1p(counts)


def rejection_rates(rng, n, detect_x, detect_y, lam, reps, alpha=0.05):
    hits = {"tie_corrected": 0, "naive": 0}
    zero_frac = []
    for _ in range(reps):
        x = zero_heavy(rng, n, detect_x, lam)
        y = zero_heavy(rng, n, detect_y, lam)
        zero_frac.append(np.mean(np.r_[x, y] == 0))
        hits["tie_corrected"] += mann_whitney_u(x, y)["p"] < alpha
        hits["naive"] += mann_whitney_u(x, y, tie_correction=False)["p"] < alpha
    return {k: v / reps for k, v in hits.items()}, float(np.mean(zero_frac))


def demo(seed=7, n=60, reps=1500):
    rng = np.random.default_rng(seed)
    type1, zf = rejection_rates(rng, n, 0.3, 0.3, 0.8, reps)
    power, _ = rejection_rates(rng, n, 0.3, 0.5, 0.8, reps)
    x = zero_heavy(rng, 7, 0.4, 1.0)
    y = zero_heavy(rng, 7, 0.8, 1.0)
    ex = exact_permutation_u(x, y)
    _, counts = rankdata(np.r_[x, y])
    corr = mann_whitney_u(x, y)
    naive = mann_whitney_u(x, y, tie_correction=False)
    r = lambda v: round(float(v), 4)
    return {
        "setting": {"cells_per_group": n, "replicates": reps, "alpha": 0.05},
        "mean_zero_fraction": r(zf),
        "type1_error": {k: r(v) for k, v in type1.items()},
        "power_detection_0.3_vs_0.5": {k: r(v) for k, v in power.items()},
        "small_sample_exact_check": {
            "x": [r(v) for v in x], "y": [r(v) for v in y],
            "permutation_var_u": r(ex["var"]),
            "tie_corrected_var_u": r(u_variance(7, 7, counts)),
            "naive_var_u": r(u_variance(7, 7)),
            "exact_p": r(ex["p"]),
            "tie_corrected_normal_p": r(corr["p"]),
            "naive_normal_p": r(naive["p"]),
        },
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
