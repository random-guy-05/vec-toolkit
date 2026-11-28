#!/usr/bin/env python3
"""Methods Kit 047: comparing clusterings with ARI, NMI and AMI (teach).

To ask "does this clustering agree with that annotation?" you need an index that does not
reward simply having many clusters. The raw Rand index and plain normalised mutual
information (NMI) both drift upwards as the number of clusters grows, even for random
labels. The adjusted Rand index (Hubert & Arabie 1985) and adjusted mutual information
(Vinh, Epps & Bailey, JMLR 2010) subtract the value expected for random labellings with
the same cluster sizes, so chance sits at zero. This item implements all three, including
the exact expected mutual information, and shows the bias on random labels.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def contingency(a, b):
    """Contingency table of two label vectors (rows: labels of a, columns: labels of b)."""
    a, b = np.asarray(a), np.asarray(b)
    if a.ndim != 1 or a.shape != b.shape or not len(a):
        raise ValueError("labels must be nonempty, aligned vectors")
    ia = np.unique(a, return_inverse=True)[1]
    ib = np.unique(b, return_inverse=True)[1]
    T = np.zeros((ia.max() + 1, ib.max() + 1), np.int64)
    np.add.at(T, (ia, ib), 1)
    return T


def ari(a, b):
    """Adjusted Rand index (Hubert & Arabie 1985); 1 = identical partitions, ~0 = chance."""
    T = contingency(a, b)
    n = T.sum()
    if n == 1:
        return 1.0
    c2 = lambda x: x * (x - 1) / 2.0
    s, sa, sb = c2(T).sum(), c2(T.sum(1)).sum(), c2(T.sum(0)).sum()
    e = sa * sb / c2(n)
    m = (sa + sb) / 2.0
    return 1.0 if m == e else float((s - e) / (m - e))


def entropy(counts):
    p = np.asarray(counts, float)
    p = p[p > 0] / p.sum()
    return float(-(p * np.log(p)).sum())


def mutual_info(T):
    """Mutual information (nats) of the joint distribution given by a contingency table."""
    T = np.asarray(T, float)
    N = T.sum()
    a, b = T.sum(1), T.sum(0)
    nz = T > 0
    ii, jj = np.nonzero(nz)
    return float((T[nz] / N * np.log(N * T[nz] / (a[ii] * b[jj]))).sum())


def nmi(x, y):
    """NMI with the arithmetic-mean normaliser: MI / ((H(x) + H(y)) / 2)."""
    T = contingency(x, y)
    hx, hy = entropy(T.sum(1)), entropy(T.sum(0))
    if hx == 0 and hy == 0:
        return 1.0
    return mutual_info(T) / (0.5 * (hx + hy)) if hx + hy > 0 else 0.0


def expected_mutual_info(T):
    """Exact E[MI] over all labellings with the same row and column sizes (hypergeometric
    model of randomness; Vinh et al. 2010)."""
    T = np.asarray(T)
    a, b, N = T.sum(1), T.sum(0), int(T.sum())
    lf = np.concatenate([[0.0], np.cumsum(np.log(np.arange(1, N + 1)))])    # log x!
    emi = 0.0
    for ai in a:
        for bj in b:
            lo, hi = max(1, ai + bj - N), min(ai, bj)
            if lo > hi:
                continue
            n = np.arange(lo, hi + 1)
            logp = (lf[ai] + lf[bj] + lf[N - ai] + lf[N - bj] - lf[N]
                    - lf[n] - lf[ai - n] - lf[bj - n] - lf[N - ai - bj + n])
            emi += float(((n / N) * np.log(N * n / (ai * bj)) * np.exp(logp)).sum())
    return emi


def ami(x, y):
    """Adjusted mutual information: (MI - E[MI]) / (mean(H) - E[MI]); 0 at chance, 1 if identical."""
    T = contingency(x, y)
    hx, hy = entropy(T.sum(1)), entropy(T.sum(0))
    if hx == 0 and hy == 0:
        return 1.0
    e = expected_mutual_info(T)
    den = 0.5 * (hx + hy) - e
    identical = np.all(np.count_nonzero(T, axis=0) == 1) and np.all(np.count_nonzero(T, axis=1) == 1)
    return float((mutual_info(T) - e) / den) if abs(den) > 1e-15 else float(identical)


def rand_index(x, y):
    T = contingency(x, y)
    n = T.sum()
    if n == 1:
        return 1.0
    c2 = lambda v: v * (v - 1) / 2.0
    return float((c2(n) + 2 * c2(T).sum() - c2(T.sum(1)).sum() - c2(T.sum(0)).sum()) / c2(n))


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    n = 200
    truth = np.repeat(np.arange(5), n // 5)
    rows = {}
    for c in (2, 5, 10, 20, 40, 80):
        vals = np.array([[rand_index(truth, r), nmi(truth, r), ari(truth, r), ami(truth, r)]
                         for r in (rng.integers(0, c, n) for _ in range(15))])
        m = vals.mean(0)
        rows["%d_random_clusters" % c] = {"Rand": _r(m[0]), "NMI": _r(m[1]), "ARI": _r(m[2]), "AMI": _r(m[3])}
    split = truth * 2 + (np.arange(n) % 2)                    # each class split in two
    merged = np.where(truth < 2, 0, truth)                    # classes 0 and 1 merged
    noisy = np.where(rng.random(n) < 0.2, rng.integers(0, 5, n), truth)
    cases = {}
    for name, lab in (("identical", truth), ("each_class_split_in_two", split),
                      ("two_classes_merged", merged), ("20pct_labels_scrambled", noisy)):
        cases[name] = {"ARI": _r(ari(truth, lab)), "NMI": _r(nmi(truth, lab)), "AMI": _r(ami(truth, lab))}
    return {"item": "047-ari-nmi-ami", "seed": seed, "n_cells": n, "true_classes": 5,
            "random_labels_vs_truth_mean_of_15": rows, "structured_disagreements": cases}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
