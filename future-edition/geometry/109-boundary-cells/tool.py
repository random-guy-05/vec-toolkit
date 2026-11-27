#!/usr/bin/env python3
"""Toolkit 109: finding surface cells and cell depth without a mesh.

Score each cell by how far the centroid of its k nearest neighbours sits from
it, in units of the k-th neighbour distance r_k. Deep in uniform tissue the
offset is noise (E|v|^2 ~ 3 / (5 k)). On a flat surface the neighbourhood is
a half ball and the offset is 3/8 toward the interior. A breadth-first search
over the kNN graph from the detected surface then gives a hop-count depth.
The common shortcut, "outermost cells by Mahalanobis radius", only works for
ellipsoid-like organs and fails on a bent tube.
Synthetic data only. NumPy + stdlib.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def knn(Q, X, k, exclude_self=False, chunk=2048):
    """Indices (sorted by distance) and distances of the k nearest X points."""
    XX = (X ** 2).sum(1)
    off = 1 if exclude_self else 0
    idx = np.empty((len(Q), k), int)
    dist = np.empty((len(Q), k))
    for s in range(0, len(Q), chunk):
        q = Q[s:s + chunk]
        D = np.maximum((q ** 2).sum(1)[:, None] - 2 * q @ X.T + XX[None, :], 0.0)
        part = np.argpartition(D, k + off - 1, axis=1)[:, :k + off]
        dp = np.take_along_axis(D, part, 1)
        o = np.argsort(dp, 1)
        idx[s:s + chunk] = np.take_along_axis(part, o, 1)[:, off:]
        dist[s:s + chunk] = np.sqrt(np.take_along_axis(dp, o, 1))[:, off:]
    return idx, dist


def centroid_offset(Q, X, k=30, exclude_self=False):
    """(mean of k nearest X points - q) / r_k for each query q."""
    idx, dist = knn(Q, X, k, exclude_self)
    return (X[idx].mean(1) - Q) / dist[:, -1:]


def boundary_score(X, k=30):
    return np.linalg.norm(centroid_offset(X, X, k, exclude_self=True), axis=1)


def mahalanobis_radius(X):
    Xc = X - X.mean(0)
    return np.sqrt(np.einsum("ij,jk,ik->i", Xc, np.linalg.inv(np.cov(Xc.T)), Xc))


def hop_depth(X, is_boundary, k=8):
    """Breadth-first hop count over the symmetrised kNN graph from the
    boundary set (boundary cells have depth 0)."""
    idx, _ = knn(X, X, k, exclude_self=True)
    n = len(X)
    nbrs = [set() for _ in range(n)]
    for i in range(n):
        for j in idx[i]:
            nbrs[i].add(int(j))
            nbrs[int(j)].add(i)
    depth = np.full(n, -1)
    frontier = list(np.flatnonzero(is_boundary))
    depth[frontier] = 0
    d = 0
    while frontier:
        d += 1
        nxt = []
        for i in frontier:
            for j in nbrs[i]:
                if depth[j] < 0:
                    depth[j] = d
                    nxt.append(j)
        frontier = nxt
    depth[depth < 0] = d
    return depth


def spearman(a, b):
    ra = np.argsort(np.argsort(a)).astype(float)
    rb = np.argsort(np.argsort(b)).astype(float)
    return float(np.corrcoef(ra, rb)[0, 1])


def top_m_f1(score, truth):
    """F1 when the m highest scores are called, m = number of true positives."""
    m = int(truth.sum())
    called = np.zeros(len(score), bool)
    called[np.argsort(-score)[:m]] = True
    tp = (called & truth).sum()
    return float(tp / m) if m else 1.0


# shapes with analytic distance to the surface ---------------------------------

def ellipsoid_surface_distance(X, axes):
    """Exact distance from interior points to an ellipsoid surface: the
    closest point is a^2 x / (a^2 + t) with t in (-min a^2, 0] solving
    sum a^2 x^2 / (a^2 + t)^2 = 1 (found by bisection)."""
    a2 = np.asarray(axes, float) ** 2
    lo = np.full(len(X), -a2.min() * (1 - 1e-12))
    hi = np.zeros(len(X))
    for _ in range(80):
        t = 0.5 * (lo + hi)
        f = (a2 * X ** 2 / (a2 + t[:, None]) ** 2).sum(1) - 1.0
        lo = np.where(f > 0, t, lo)
        hi = np.where(f > 0, hi, t)
    t = 0.5 * (lo + hi)
    P = a2 * X / (a2 + t[:, None])
    # degenerate case: zero component along the shortest axis and no root
    # (e.g. the centre): t = -c^2 and that coordinate is free on the surface
    m = int(np.argmin(a2))
    others = [i for i in range(3) if i != m]
    with np.errstate(divide="ignore", invalid="ignore"):
        Po = a2[others] * X[:, others] / (a2[others] - a2[m])
    rest = 1.0 - (Po ** 2 / a2[others]).sum(1)
    deg = (np.abs(X[:, m]) < 1e-12 * np.sqrt(a2[m])) & (rest > 0) & np.all(np.isfinite(Po), 1)
    if deg.any():
        P[np.ix_(deg, others)] = Po[deg]
        P[deg, m] = np.sqrt(a2[m] * rest[deg])
    return np.linalg.norm(X - P, axis=1)


def ellipsoid_shape(rng, n, axes=(200.0, 140.0, 110.0)):
    a = np.asarray(axes)
    u = rng.normal(size=(n, 3))
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    X = u * (rng.random(n) ** (1 / 3))[:, None] * a
    return X, ellipsoid_surface_distance(X, a)


def bent_tube_shape(rng, n, r=30.0, Rc=100.0, span_deg=270.0):
    """Uniform cells in a tube of radius r around a circular arc with flat
    end caps. Depth = min(distance to the tube wall, arc distance to the
    nearer end cap measured along the centre line); the cap term is
    approximate off the centre line."""
    phi_max = np.radians(span_deg)
    out = []
    while sum(len(o) for o in out) < n:
        Q = rng.uniform([-Rc - r, -Rc - r, -r], [Rc + r, Rc + r, r], (4 * n, 3))
        rad = np.hypot(Q[:, 0], Q[:, 1])
        phi = np.mod(np.arctan2(Q[:, 1], Q[:, 0]), 2 * np.pi)
        ok = ((rad - Rc) ** 2 + Q[:, 2] ** 2 < r * r) & (phi < phi_max)
        out.append(Q[ok])
    X = np.vstack(out)[:n]
    rad = np.hypot(X[:, 0], X[:, 1])
    phi = np.mod(np.arctan2(X[:, 1], X[:, 0]), 2 * np.pi)
    d_tube = r - np.sqrt((rad - Rc) ** 2 + X[:, 2] ** 2)
    d_cap = Rc * np.minimum(phi, phi_max - phi)  # arc length to the nearer end
    return X, np.minimum(d_tube, d_cap)


def evaluate(X, depth, k=30, band=None):
    n = len(X)
    spacing = float(knn(X, X, 1, True)[1].mean())
    band = 1.5 * spacing if band is None else band
    truth = depth < band
    s = boundary_score(X, k)
    mah = mahalanobis_radius(X)
    called = s > 0.25
    hd = hop_depth(X, called)
    return {"n_cells": n, "mean_nn_spacing_um": _r(spacing, 2), "boundary_band_um": _r(band, 2),
            "true_boundary_frac": _r(truth.mean(), 4),
            "frac_within_20um_of_surface": _r((depth < 20.0).mean(), 4),
            "top_m_f1": {"centroid_offset": _r(top_m_f1(s, truth), 4),
                         "mahalanobis_radius": _r(top_m_f1(mah, truth), 4)},
            "score_mean": {"boundary": _r(s[truth].mean(), 4), "deep_interior": _r(s[depth > 3 * band].mean(), 4)},
            "threshold_0.25": {"called_frac": _r(called.mean(), 4),
                               "precision": _r((called & truth).sum() / max(called.sum(), 1), 4),
                               "recall": _r((called & truth).sum() / max(truth.sum(), 1), 4)},
            "hop_depth_spearman_vs_true_depth": _r(spearman(hd, depth), 4)}


def run_demo(seed=7, k=30):
    rng = np.random.default_rng(seed)
    Xe, de = ellipsoid_shape(rng, 4000)
    Xt, dt = bent_tube_shape(rng, 4000)
    # flat half-space check of the 3/8 law
    H = rng.uniform([-1, -1, 0], [1, 1, 1], (40000, 3)) * 100.0
    Q = np.column_stack([rng.uniform(-40, 40, (300, 2)), np.zeros(300)])
    v = centroid_offset(Q, H, k)
    deep = H[(np.abs(H[:, :2]) < 50).all(1) & (H[:, 2] > 40) & (H[:, 2] < 60)][:300]
    vd = centroid_offset(deep, H, k, exclude_self=True)
    return {"item": "109-boundary-cells", "seed": seed, "k": k,
            "ellipsoid": evaluate(Xe, de, k), "bent_tube_270deg": evaluate(Xt, dt, k),
            "closed_form_checks": {
                "flat_surface_inward_offset": _r(v[:, 2].mean(), 4),
                "flat_surface_theory_(k-1)*3/8+1/2_over_k": _r(((k - 1) * 3 / 8 + 0.5) / k, 4),
                "interior_mean_sq_offset_times_k": _r((vd ** 2).sum(1).mean() * k, 3),
                "interior_theory_approx": 0.6}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
