#!/usr/bin/env python3
"""Methods Kit 082: pair correlation function for cell-type co-localisation.

g(r) is the density of cells at distance r from a typical cell, relative to
what independent uniform placement would give. g = 1 means no spatial
relationship, g > 1 attraction, g < 1 avoidance. Unlike the cumulative K
function it is a differential measure, so it shows *at which distance* two
cell types are co-localised. This item implements the kernel estimator with
Ripley edge correction for auto (A with A) and cross (A with B) g, and checks
it against closed forms for a Thomas cluster process.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def circle_fraction_inside(x, y, d, W, H):
    """Fraction of the circle of radius d around (x, y) inside [0,W] x [0,H]
    (valid for d <= min(W, H) / 2; adjacent-side overlaps added back)."""
    x, y, d = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(d, float))
    ds = np.maximum(d, 1e-12)
    al = lambda a: np.arccos(np.minimum(a / ds, 1.0))
    a0, a1, b0, b1 = al(x), al(W - x), al(y), al(H - y)
    out = 2 * (a0 + a1 + b0 + b1)
    for a in (a0, a1):
        for b in (b0, b1):
            out = out - np.maximum(0.0, a + b - np.pi / 2)
    return 1.0 - out / (2 * np.pi)


def epanechnikov(u):
    return np.where(np.abs(u) < 1, 0.75 * (1 - u * u), 0.0)


def pair_correlation(A, B, window, r, h, same=False):
    """Kernel estimate of g_AB(r), with centres in A and edge-corrected pairs.

    g(r) = area / (nA nB) * sum_{i in A, j in B, i != j} w_ij k_h(r - d_ij) / (2 pi r)
    where k_h is an Epanechnikov kernel of half-width h and w_ij is the
    inverse fraction of the circle of radius d_ij around cell i that lies in
    the window. Use r >= h so the kernel does not reach below zero distance.
    """
    W, H = window
    r = np.asarray(r, float)
    if r.max() + h > min(W, H) / 2 + 1e-12:
        raise ValueError("r + h must not exceed half the shorter window side")
    A, B = np.asarray(A, float), np.asarray(B, float)
    D = np.sqrt(((A[:, None, :] - B[None, :, :]) ** 2).sum(2))
    ok = D < r.max() + h
    if same:
        ok &= ~np.eye(len(A), dtype=bool)
    i, j = np.nonzero(ok)
    d = D[i, j]
    w = 1.0 / circle_fraction_inside(A[i, 0], A[i, 1], d, W, H)
    g = np.array([np.sum(w * epanechnikov((rr - d) / h) / h) for rr in r])
    n_pairs = len(A) * (len(B) - 1 if same else len(B))
    return W * H * g / (n_pairs * 2 * np.pi * r)


def thomas_with_parents(kappa, mu, sigma, window, rng):
    """Thomas process; returns (parents inside the window, all offspring inside)."""
    W, H = window
    m = 4 * sigma
    n_par = rng.poisson(kappa * (W + 2 * m) * (H + 2 * m))
    par = rng.random((n_par, 2)) * [W + 2 * m, H + 2 * m] - m
    k = rng.poisson(mu, n_par)
    pts = np.repeat(par, k, axis=0) + rng.normal(0, sigma, (int(k.sum()), 2))
    inside = lambda p: (p[:, 0] >= 0) & (p[:, 0] <= W) & (p[:, 1] >= 0) & (p[:, 1] <= H)
    return par[inside(par)], pts[inside(pts)]


def g_thomas_auto(r, kappa, sigma):
    """Auto pair correlation of a Thomas process: 1 + exp(-r^2/4s^2) / (4 pi kappa s^2)."""
    r = np.asarray(r, float)
    return 1 + np.exp(-r ** 2 / (4 * sigma ** 2)) / (4 * np.pi * kappa * sigma ** 2)


def g_parent_offspring(r, kappa, sigma):
    """Cross g between a Thomas process's parents and its offspring:
    1 + exp(-r^2/2s^2) / (2 pi kappa s^2)."""
    r = np.asarray(r, float)
    return 1 + np.exp(-r ** 2 / (2 * sigma ** 2)) / (2 * np.pi * kappa * sigma ** 2)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    window = (1.5, 1.0)
    kappa, mu, sigma, h = 30.0, 10.0, 0.03, 0.01
    r = np.array([0.02, 0.04, 0.06, 0.09, 0.14, 0.2])
    A, B = thomas_with_parents(kappa, mu, sigma, window, rng)
    # C avoids A: uniform cells with any cell within 0.04 of an A cell removed
    C = rng.random((600, 2)) * window
    C = C[np.sqrt(((C[:, None, :] - A[None]) ** 2).sum(2)).min(1) > 0.04]
    Dn = rng.random((400, 2)) * window            # independent uniform cells
    out = {
        "A_parents_vs_B_offspring": {"estimated": [_r(v, 3) for v in pair_correlation(A, B, window, r, h)],
                                     "closed_form": [_r(v, 3) for v in g_parent_offspring(r, kappa, sigma)]},
        "B_vs_B_clustered": {"estimated": [_r(v, 3) for v in pair_correlation(B, B, window, r, h, same=True)],
                             "closed_form": [_r(v, 3) for v in g_thomas_auto(r, kappa, sigma)]},
        "A_vs_C_avoiding": [_r(v, 3) for v in pair_correlation(A, C, window, r, h)],
        "A_vs_D_independent": [_r(v, 3) for v in pair_correlation(A, Dn, window, r, h)],
    }
    # bandwidth sensitivity at the shortest distance
    sens = {}
    for hh in (0.005, 0.01, 0.02):
        sens["h=%g" % hh] = _r(pair_correlation(A, B, window, np.array([0.04]), hh)[0], 3)
    return {"item": "082-pair-correlation-colocalisation", "seed": seed, "window": list(window),
            "n_A": int(len(A)), "n_B": int(len(B)), "n_C": int(len(C)), "n_D": int(len(Dn)),
            "r": [float(v) for v in r], "bandwidth_h": h, "g": out,
            "bandwidth_sensitivity_g_AB_at_r0.04": sens,
            "closed_form_at_r0.04": _r(g_parent_offspring(0.04, kappa, sigma), 3)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
