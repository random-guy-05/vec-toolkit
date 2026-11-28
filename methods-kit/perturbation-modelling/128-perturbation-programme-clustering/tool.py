#!/usr/bin/env python3
"""Methods Kit 128: clustering perturbations into shared response programmes.

Many perturbations act through the same downstream programme. Clustering the
perturbations by the similarity of their effect profiles groups genes that
work in the same pathway or complex. This item filters out perturbations
without a detectable effect, clusters the rest by average-linkage
hierarchical clustering on correlation distance (signed, or sign-blind),
chooses the number of clusters by silhouette, and scores a clustering against
a known truth with the adjusted Rand index.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def correlation_distance(E, use_abs=False):
    """E: (perturbations, genes). Distance 1 - r, or 1 - |r| if use_abs."""
    Z = E - E.mean(1, keepdims=True)
    Z = Z / np.linalg.norm(Z, axis=1, keepdims=True)
    R = Z @ Z.T
    return 1.0 - (np.abs(R) if use_abs else R)


def average_linkage(D, k):
    """Agglomerative clustering (UPGMA) on a distance matrix until k clusters remain.
    Returns labels 0..k-1."""
    n = len(D)
    D = D.astype(float).copy()
    np.fill_diagonal(D, np.inf)
    members = {i: [i] for i in range(n)}
    active = list(range(n))
    while len(active) > k:
        sub = D[np.ix_(active, active)]
        a, b = np.unravel_index(np.argmin(sub), sub.shape)
        i, j = active[a], active[b]
        ni, nj = len(members[i]), len(members[j])
        for m in active:
            if m not in (i, j):
                D[i, m] = D[m, i] = (ni * D[i, m] + nj * D[j, m]) / (ni + nj)
        members[i] += members.pop(j)
        active.remove(j)
        D[j, :] = D[:, j] = np.inf
    labels = np.empty(n, int)
    for c, i in enumerate(active):
        labels[members[i]] = c
    return labels


def silhouette(D, labels):
    D = D.copy()
    np.fill_diagonal(D, 0.0)
    n = len(D)
    s = np.zeros(n)
    for i in range(n):
        same = labels == labels[i]
        if same.sum() < 2:
            continue
        a = D[i, same].sum() / (same.sum() - 1)
        b = min(D[i, labels == c].mean() for c in set(labels) if c != labels[i])
        s[i] = (b - a) / max(a, b)
    return float(s.mean())


def choose_k(D, k_max=8):
    best = max(range(2, k_max + 1), key=lambda k: silhouette(D, average_linkage(D, k)))
    return best


def adjusted_rand(a, b):
    a, b = np.asarray(a), np.asarray(b)
    ua, ia = np.unique(a, return_inverse=True)
    ub, ib = np.unique(b, return_inverse=True)
    T = np.zeros((len(ua), len(ub)))
    np.add.at(T, (ia, ib), 1)
    c2 = lambda x: x * (x - 1) / 2.0
    sij, sa, sb = c2(T).sum(), c2(T.sum(1)).sum(), c2(T.sum(0)).sum()
    exp = sa * sb / c2(len(a))
    mx = (sa + sb) / 2.0
    return float((sij - exp) / (mx - exp)) if mx != exp else 1.0


def active_mask(E, noise_sd, z=3.0):
    """Perturbations whose effect norm exceeds the noise-only norm. For pure noise the
    norm is about noise_sd * sqrt(genes) with standard deviation about noise_sd / sqrt(2),
    so the cut-off is that mean plus z standard deviations."""
    return np.linalg.norm(E, axis=1) > noise_sd * (np.sqrt(E.shape[1] - 0.5) + z / np.sqrt(2))


def simulate(rng, per_prog=15, n_inactive=10, P=200, noise=1.0, strength=2.0, flip=False):
    """Three programmes on separate gene sets. With flip, half of programme 2's
    members act in the opposite direction."""
    progs = np.zeros((3, P))
    for p in range(3):
        progs[p, p * 50:(p + 1) * 50] = rng.choice([-1.0, 1.0], 50)
    rows, lab = [], []
    for p in range(3):
        for i in range(per_prog):
            sgn = -1.0 if (flip and p == 2 and i % 2 == 0) else 1.0
            rows.append(sgn * strength * rng.uniform(0.7, 1.3) * progs[p])
            lab.append(p + (3 if sgn < 0 else 0))
    for _ in range(n_inactive):
        rows.append(np.zeros(P))
        lab.append(-1)
    E = np.array(rows) + rng.normal(0, noise, (len(rows), P))
    return E, np.array(lab)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    out = {}
    E, lab = simulate(rng)
    act = active_mask(E, 1.0)
    D = correlation_distance(E[act])
    k = choose_k(D)
    cl = average_linkage(D, k)
    out["main"] = {"perturbations": int(len(E)), "truly_inactive": int((lab < 0).sum()),
                   "flagged_inactive": int((~act).sum()),
                   "inactive_flagged_correctly": int((~act & (lab < 0)).sum()),
                   "k_by_silhouette": int(k), "adjusted_rand_index": _r(adjusted_rand(cl, lab[act]))}
    out["ari_by_strength"] = {}
    for s in (0.5, 1.0, 1.5, 2.5):
        vals = []
        for _ in range(10):
            E, lab = simulate(rng, strength=s, n_inactive=0)
            vals.append(adjusted_rand(average_linkage(correlation_distance(E), 3), lab))
        out["ari_by_strength"][str(s)] = _r(np.mean(vals), 3)
    E, lab = simulate(rng, flip=True, n_inactive=0)
    out["sign_flipped_members"] = {
        "k_signed_by_silhouette": int(choose_k(correlation_distance(E))),
        "k_sign_blind_by_silhouette": int(choose_k(correlation_distance(E, use_abs=True)))}
    return {"item": "128-perturbation-programme-clustering", "seed": seed, **out}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
