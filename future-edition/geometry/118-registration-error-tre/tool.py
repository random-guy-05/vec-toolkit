#!/usr/bin/env python3
"""Toolkit 118: landmark registration error - FRE, TRE and why a small
residual does not mean a good alignment.

When a prediction is aligned to a reference with a few matched landmarks
(fiducials), three errors are easy to mix up:
  FLE - how wrong each landmark position is (localisation error),
  FRE - the residual at the landmarks after the rigid fit,
  TRE - the error the fit leaves at other points (the cells you care about).
For isotropic FLE with mean square <FLE^2> (3D) and N landmarks, first-order
theory (Fitzpatrick, West & Maurer 1998) gives

  <FRE^2>    = (1 - 2/N) <FLE^2>
  <TRE^2(r)> = <FLE^2>/N * (1 + 1/3 * sum_k d_k^2 / f_k^2)

with d_k the distance of target r from principal axis k of the landmark
configuration and f_k the RMS distance of the landmarks from that axis.
FRE and TRE are, to first order, uncorrelated. This item implements the
formulas, checks them by Monte Carlo and maps TRE over a synthetic organ for a
clustered and a spread landmark set.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def ellipsoid_cloud(rng, n, axes=(300.0, 200.0, 150.0)):
    u = rng.normal(size=(n, 3))
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    r = rng.random(n) ** (1 / 3)
    return u * r[:, None] * np.asarray(axes)


def kabsch(P, Q):
    """Rigid fit minimising sum ||R P_i + t - Q_i||^2. Returns (R, t)."""
    P = np.asarray(P, float)
    Q = np.asarray(Q, float)
    mp, mq = P.mean(0), Q.mean(0)
    U, _, Vt = np.linalg.svd((Q - mq).T @ (P - mp))
    E = np.diag([1.0, 1.0, np.sign(np.linalg.det(U @ Vt))])
    R = U @ E @ Vt
    return R, mq - R @ mp


def fiducial_frame(F):
    """Centroid, principal axes (columns) and f_k^2 = mean squared distance
    of the landmarks from principal axis k."""
    F = np.asarray(F, float)
    c = F.mean(0)
    _, V = np.linalg.eigh((F - c).T @ (F - c))
    Y = (F - c) @ V
    sq = Y ** 2
    f2 = sq.sum(1, keepdims=True).mean(0) - sq.mean(0)
    return c, V, f2


def predicted_fre2(n_fiducials, fle2):
    """Expected mean squared FRE for a rigid fit in 3D: (1 - 2/N) <FLE^2>."""
    return (1.0 - 2.0 / n_fiducials) * fle2


def predicted_tre2(F, targets, fle2):
    """Expected squared TRE at each target (first-order formula)."""
    c, V, f2 = fiducial_frame(F)
    Y = (np.atleast_2d(targets) - c) @ V
    sq = Y ** 2
    d2 = sq.sum(1, keepdims=True) - sq
    return fle2 / len(F) * (1.0 + (d2 / f2[None, :]).sum(1) / 3.0)


def simulate(F, targets, sigma, n_trials, rng):
    """Monte Carlo: landmarks observed with isotropic N(0, sigma^2) error per
    axis, rigidly fitted onto the true landmarks. Returns (fre2 per trial,
    tre2 per trial x target)."""
    F = np.asarray(F, float)
    T = np.atleast_2d(targets)
    fre2 = np.empty(n_trials)
    tre2 = np.empty((n_trials, len(T)))
    for k in range(n_trials):
        P = F + rng.normal(0, sigma, F.shape)
        R, t = kabsch(P, F)
        fre2[k] = np.mean(((P @ R.T + t - F) ** 2).sum(1))
        tre2[k] = ((T @ R.T + t - T) ** 2).sum(1)
    return fre2, tre2


def landmark_sets(rng):
    """Two six-landmark designs on the toy organ (300 x 200 x 150 um)."""
    clustered = np.array([200.0, 0.0, 0.0]) + rng.normal(0, 30.0, (6, 3))
    spread = np.array([[260.0, 0, 0], [-260.0, 0, 0], [0, 170.0, 0],
                       [0, -170.0, 0], [0, 0, 130.0], [0, 0, -130.0]])
    spread = spread + rng.normal(0, 10.0, spread.shape)
    return {"clustered_6": clustered, "spread_6": spread}


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    sigma = 5.0
    fle2 = 3 * sigma ** 2
    cells = ellipsoid_cloud(rng, 3000)
    probe = cells[rng.choice(len(cells), 200, replace=False)]
    designs = {}
    for name, F in landmark_sets(rng).items():
        fre2, tre2 = simulate(F, probe, sigma, 1500, rng)
        pred = predicted_tre2(F, probe, fle2)
        mc = tre2.mean(0)
        far = int(np.argmax(pred))
        p_cells = np.sqrt(predicted_tre2(F, cells, fle2))
        designs[name] = {
            "fre_rms_mc_um": _r(np.sqrt(fre2.mean()), 3),
            "fre_rms_predicted_um": _r(np.sqrt(predicted_fre2(len(F), fle2)), 3),
            "tre_rms_at_landmark_centroid_predicted_um": _r(np.sqrt(fle2 / len(F)), 3),
            "tre_rms_median_over_cells_predicted_um": _r(np.median(p_cells), 2),
            "tre_rms_max_over_cells_predicted_um": _r(p_cells.max(), 2),
            "tre_mc_over_predicted_mean_ratio": _r(np.mean(mc / pred), 4),
            "tre_mc_vs_predicted_corr_over_probes": _r(np.corrcoef(mc, pred)[0, 1], 4),
            "frac_cells_tre_rms_above_fre_rms": _r(np.mean(p_cells > np.sqrt(fre2.mean())), 3),
            "corr_fre_vs_tre_at_farthest_probe": _r(np.corrcoef(fre2, tre2[:, far])[0, 1], 3),
        }
    sweep = {}
    for N in (4, 8, 16, 32):
        u = rng.normal(size=(N, 3))
        u /= np.linalg.norm(u, axis=1, keepdims=True)
        F = u * np.array([260.0, 170.0, 130.0])
        fre2, tre2 = simulate(F, probe, sigma, 800, rng)
        sweep[str(N)] = {
            "fre_rms_mc_um": _r(np.sqrt(fre2.mean()), 3),
            "fre_rms_predicted_um": _r(np.sqrt(predicted_fre2(N, fle2)), 3),
            "tre_rms_mean_over_probes_mc_um": _r(np.sqrt(tre2.mean()), 3),
            "tre_rms_mean_over_probes_predicted_um": _r(np.sqrt(predicted_tre2(F, probe, fle2).mean()), 3),
        }
    return {"item": "118-registration-error-tre", "seed": seed, "fle_sd_per_axis_um": sigma,
            "fle_rms_3d_um": _r(np.sqrt(fle2), 3), "n_cells": len(cells),
            "designs": designs, "n_landmarks_sweep_on_ellipsoid_surface": sweep}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
