#!/usr/bin/env python3
"""Toolkit 106: tissue volume from a cell cloud: 3D convex hull with Efron's
vertex-count correction, a k-nearest-neighbour volume, and what both do on a
bent (non-convex) organ.

A pure NumPy incremental convex hull is included. For n uniform cells in a
convex body K, Efron's identity E[N_{n+1}] = (n + 1) (1 - E[V(hull_n)] / V(K))
links the number of hull vertices N to the volume the hull misses, so
V(hull) / (1 - N / n) removes the small-sample shrinkage. No correction can fix
the hull on a curved tube: it measures the space the tube spans, not the tube.
Synthetic data only. NumPy + stdlib.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def _normals(P, F):
    a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]
    n = np.cross(b - a, c - a)
    return n / np.linalg.norm(n, axis=1, keepdims=True), a


def convex_hull(P, eps_rel=1e-10):
    """Incremental 3D convex hull.

    Returns (faces, vertices): faces is (m, 3) int array of point indices with
    outward orientation (counter-clockwise seen from outside); vertices are the
    sorted unique indices on the hull. Points must not be all coplanar.
    """
    P = np.asarray(P, float)
    scale = float(np.ptp(P, 0).max()) or 1.0
    eps = eps_rel * scale
    i0 = int(np.argmin(P[:, 0]))
    i1 = int(np.argmax(np.linalg.norm(P - P[i0], axis=1)))
    d = P[i1] - P[i0]
    i2 = int(np.argmax(np.linalg.norm(np.cross(P - P[i0], d), axis=1)))
    nrm = np.cross(P[i1] - P[i0], P[i2] - P[i0])
    i3 = int(np.argmax(np.abs((P - P[i0]) @ nrm)))
    if abs((P[i3] - P[i0]) @ nrm) < eps * scale ** 2:
        raise ValueError("points are (nearly) coplanar")
    tet = [i0, i1, i2, i3]
    inner = P[tet].mean(0)
    F = []
    for f in ([i0, i1, i2], [i0, i1, i3], [i0, i2, i3], [i1, i2, i3]):
        a, b, c = P[f]
        if np.cross(b - a, c - a) @ (inner - a) > 0:
            f = [f[0], f[2], f[1]]
        F.append(f)
    F = np.array(F, int)
    N, A = _normals(P, F)
    order = np.argsort(-np.linalg.norm(P - inner, axis=1))  # far points first
    for i in order:
        if i in tet:
            continue
        vis = ((P[i] - A) * N).sum(1) > eps
        if not vis.any():
            continue
        V = F[vis]
        edges = set()
        for a, b, c in V:
            edges.update(((a, b), (b, c), (c, a)))
        horizon = [(a, b) for (a, b) in edges if (b, a) not in edges]
        newF = np.array([[a, b, i] for (a, b) in horizon], int)
        F = np.vstack([F[~vis], newF])
        n_new, a_new = _normals(P, newF)
        N = np.vstack([N[~vis], n_new])
        A = np.vstack([A[~vis], a_new])
    return F, np.unique(F)


def hull_volume(P, F):
    c = P[np.unique(F)].mean(0)
    a, b, d = P[F[:, 0]] - c, P[F[:, 1]] - c, P[F[:, 2]] - c
    return float(np.abs(np.einsum("ij,ij->i", a, np.cross(b, d)).sum()) / 6.0)


def efron_corrected_volume(P):
    """V(hull) / (1 - N / n) with N the number of hull vertices."""
    F, verts = convex_hull(P)
    n = len(P)
    return hull_volume(P, F) / (1.0 - len(verts) / n), hull_volume(P, F), len(verts)


def knn_volume(P, k=6, chunk=1024):
    """sum over cells of (4/3 pi r_k^3) / k * (n - 1) / n: the mean k-NN ball
    volume is k / density for a uniform interior; boundary cells inflate it."""
    P = np.asarray(P, float)
    n = len(P)
    sq = (P ** 2).sum(1)
    rk = np.empty(n)
    for s in range(0, n, chunk):
        D = sq[s:s + chunk, None] - 2 * P[s:s + chunk] @ P.T + sq[None, :]
        rk[s:s + chunk] = np.sqrt(np.maximum(np.partition(D, k, axis=1)[:, k], 0))
    return float((4.0 / 3.0 * np.pi * rk ** 3).mean() / k * (n - 1))


def voxel_volume(P, h):
    idx = np.floor((P - P.min(0)) / h).astype(np.int64)
    return float(len(np.unique(idx, axis=0)) * h ** 3)


def sample_ball(rng, n, R=100.0):
    u = rng.normal(size=(n, 3))
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    return u * (R * rng.random(n) ** (1 / 3))[:, None]


def sample_bent_tube(rng, n, r=25.0, Rc=90.0, span_deg=270.0, length=None):
    """Uniform cells in a tube of radius r around a circular arc (radius Rc,
    angular span) with flat ends. Exact volume by Pappus: pi r^2 Rc span.
    span_deg = 0 gives a straight cylinder of the same length (Rc * span)."""
    if length is None:
        length = Rc * np.radians(span_deg)
    if span_deg == 0:
        z = rng.uniform(0, length, n)
        u = rng.normal(size=(n, 2))
        u /= np.linalg.norm(u, axis=1, keepdims=True)
        rho = r * np.sqrt(rng.random(n))
        return np.column_stack([u * rho[:, None], z]), math.pi * r * r * length
    phi_max = np.radians(span_deg)
    out = []
    while sum(len(o) for o in out) < n:
        Q = rng.uniform([-Rc - r, -Rc - r, -r], [Rc + r, Rc + r, r], (4 * n, 3))
        rad = np.hypot(Q[:, 0], Q[:, 1])
        phi = np.mod(np.arctan2(Q[:, 1], Q[:, 0]), 2 * np.pi)
        ok = ((rad - Rc) ** 2 + Q[:, 2] ** 2 < r * r) & (phi < phi_max)
        out.append(Q[ok])
    return np.vstack(out)[:n], math.pi * r * r * Rc * phi_max


def _estimates(P, true_v, spacing):
    corr, hv, nv = efron_corrected_volume(P)
    return {"hull": _r(hv / true_v, 4), "hull_efron_corrected": _r(corr / true_v, 4),
            "hull_vertices": int(nv), "knn_k6": _r(knn_volume(P) / true_v, 4),
            "voxel_h_2x_spacing": _r(voxel_volume(P, 2 * spacing) / true_v, 4)}


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    R = 100.0
    vb = 4 / 3 * np.pi * R ** 3
    ball = {}
    ns = (250, 1000, 4000, 16000)
    deficits = []
    for n in ns:
        reps = [efron_corrected_volume(sample_ball(rng, n, R)) for _ in range(4)]
        raw = np.mean([h for _, h, _ in reps]) / vb
        cor = np.mean([c for c, _, _ in reps]) / vb
        deficits.append(1 - raw)
        ball["n_%d" % n] = {"hull_ratio": _r(raw, 4), "efron_corrected_ratio": _r(cor, 4),
                            "mean_hull_vertices": _r(np.mean([v for _, _, v in reps]), 1)}
    slope = float(np.polyfit(np.log(ns), np.log(deficits), 1)[0])

    n = 4000
    straight, v_s = sample_bent_tube(rng, n, span_deg=0, length=90.0 * np.radians(270.0))
    bent, v_b = sample_bent_tube(rng, n, span_deg=270.0)
    spacing = (v_b / n) ** (1 / 3)
    est_s = _estimates(straight, v_s, spacing)
    est_b = _estimates(bent, v_b, spacing)
    growth = {k: _r(est_b[k] / est_s[k], 3) for k in ("hull", "hull_efron_corrected", "knn_k6", "voxel_h_2x_spacing")}
    return {
        "item": "106-hull-volume", "seed": seed,
        "uniform_ball_R100": {"by_n": ball, "deficit_log_slope": _r(slope, 3),
                              "deficit_slope_theory": -0.5},
        "tube_same_length_and_radius": {
            "n_cells": n, "true_volume_ratio_bent_over_straight": _r(v_b / v_s, 4),
            "straight_estimate_over_true": est_s, "bent_270deg_estimate_over_true": est_b,
            "apparent_growth_bent_over_straight": growth,
        },
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
