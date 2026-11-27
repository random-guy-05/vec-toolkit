#!/usr/bin/env python3
"""Toolkit 104: resolving principal-axis sign flips.

PCA (eigh) returns each axis only up to sign, so two specimens put into their
"canonical" PCA frames can end up flipped head-to-tail. This item orients the
first two axes from data (third-moment skewness of the shape, pointing to the
bulky end, or the gradient
of a marker gene), sets the third axis by the right-hand rule, and reports a
z-score so ambiguous orientations are flagged instead of silently guessed.
Synthetic data only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def random_rotation(rng):
    q, r = np.linalg.qr(rng.normal(size=(3, 3)))
    q = q * np.sign(np.diag(r))
    if np.linalg.det(q) < 0:
        q[:, 0] = -q[:, 0]
    return q


def principal_axes(X):
    """Centroid, variances (descending) and axes (columns) of a cloud."""
    mu = X.mean(0)
    w, V = np.linalg.eigh(np.cov((X - mu).T))
    order = np.argsort(w)[::-1]
    return mu, w[order], V[:, order]


def skew_signs(X, mu, V):
    """Sign and z-score of the projected third moment on each axis.

    Convention: the returned sign points each axis toward the *bulky* end,
    where mass piles up (negative third moment along the axis), not toward the
    thin tail. z = -skewness / SE, with SE from the delta-method influence
    function of the sample skewness (plug-in, so it is valid for flat,
    bounded shapes where the normal-theory sqrt(6/n) is too large).
    """
    P = (X - mu) @ V
    P = P - P.mean(0)
    sd = np.sqrt((P ** 2).mean(0))
    U = P / sd
    sk = (U ** 3).mean(0)
    infl = U ** 3 - 3.0 * U - 1.5 * sk * (U ** 2 - 1.0)
    se = infl.std(0) / np.sqrt(len(X))
    z = -sk / np.maximum(se, 1e-12)
    return np.sign(z), z


def marker_signs(X, mu, V, marker):
    """Sign and z-score of the correlation between each projected axis and a
    marker gene (Fisher z * sqrt(n-3))."""
    P = (X - mu) @ V
    m = (marker - marker.mean()) / (marker.std() + 1e-12)
    Pz = (P - P.mean(0)) / P.std(0)
    r = np.clip((Pz * m[:, None]).mean(0), -0.999999, 0.999999)
    return np.sign(r), np.arctanh(r) * np.sqrt(len(X) - 3)


def oriented_frame(X, method="skew", markers=None, z_min=3.0):
    """Return (frame, z, ambiguous).

    frame: 3x3 proper rotation whose columns are axes 1..3 in world coords.
    method 'skew': axes 1 and 2 point toward the bulky end (negative third
    moment) of the shape along that axis.
    method 'marker': markers = (gene_for_axis1, gene_for_axis2); each axis
    points toward increasing expression. Axis 3 = axis1 x axis2.
    z: evidence (|z|) for the chosen sign of axes 1 and 2.
    ambiguous: True when z < z_min on axis 1 or 2.
    """
    mu, _, V = principal_axes(X)
    if method == "skew":
        s, z = skew_signs(X, mu, V)
    elif method == "marker":
        s1, z1 = marker_signs(X, mu, V, markers[0])
        s2, z2 = marker_signs(X, mu, V, markers[1])
        s = np.array([s1[0], s2[1], 1.0])
        z = np.array([z1[0], z2[1], 0.0])
    elif method == "none":
        s, z = np.ones(3), np.full(3, np.inf)
    else:
        raise ValueError(method)
    F = V.copy()
    F[:, 0] *= s[0] if s[0] != 0 else 1
    F[:, 1] *= s[1] if s[1] != 0 else 1
    F[:, 2] = np.cross(F[:, 0], F[:, 1])
    z = np.abs(z)  # evidence for the chosen orientation (after flipping)
    amb = bool(min(z[0], z[1]) < z_min)
    return F, z[:2], amb


def frame_error_deg(F_est, F_true):
    R = F_est @ F_true.T
    return float(np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))))


def egg_embryo(rng, n, asym, axes=(300.0, 180.0, 120.0), marker_noise=0.5):
    """Egg-shaped cloud: the cross-section widens toward +x, and the -y half is
    stretched out thinly (both scaled by `asym`), so +x and +y are the bulky
    ends. Returns cells, an AP marker rising with x and a DV marker rising
    with y."""
    a = np.asarray(axes)
    out = []
    while sum(len(o) for o in out) < n:
        P = rng.uniform(-1.6, 1.6, (3 * n, 3))
        x = P[:, 0]
        widen = 1 + asym * 0.6 * x
        bulge = 1 + asym * 0.5 * np.clip(-P[:, 1], 0, None)
        q = x ** 2 + (P[:, 1] / (widen * bulge)) ** 2 + (P[:, 2] / widen) ** 2
        out.append(P[(q < 1) & (widen > 0.2)])
    X = np.vstack(out)[:n] * a
    ap = X[:, 0] / a[0] + rng.normal(0, marker_noise, n)
    dv = X[:, 1] / a[1] + rng.normal(0, marker_noise, n)
    return X, ap, dv


def success_rates(rng, asym, n=1500, trials=40, tol_deg=20.0):
    res = {"none": 0, "skew": 0, "marker": 0}
    amb = {"skew": 0, "marker": 0}
    for _ in range(trials):
        X, ap, dv = egg_embryo(rng, n, asym)
        R = random_rotation(rng)
        Y = X @ R.T + rng.normal(0, 50, 3)
        F_true = R  # columns: world images of x, y, z
        for m in res:
            F, _, a = oriented_frame(Y, m, (ap, dv))
            res[m] += frame_error_deg(F, F_true) < tol_deg
            if m in amb:
                amb[m] += a
    return ({k: _r(v / trials, 3) for k, v in res.items()},
            {k: _r(v / trials, 3) for k, v in amb.items()})


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    table = {}
    for asym in (0.0, 0.1, 0.3, 0.6):
        succ, amb = success_rates(rng, asym)
        table["asym_%.1f" % asym] = {"frame_recovered_frac": succ, "flagged_ambiguous_frac": amb}
    X, ap, dv = egg_embryo(rng, 1500, 0.3)
    F, z, a = oriented_frame(X, "skew")
    _, zm, _ = oriented_frame(X, "marker", (ap, dv))
    return {"item": "104-axis-sign-resolution", "seed": seed, "n_cells": 1500, "trials_per_row": 40,
            "success_tolerance_deg": 20.0, "by_shape_asymmetry": table,
            "example_asym_0.3": {"skew_z_axis1_axis2": [_r(v, 2) for v in z],
                                 "marker_z_axis1_axis2": [_r(v, 2) for v in zm],
                                 "frame_det": _r(np.linalg.det(F), 6)}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
