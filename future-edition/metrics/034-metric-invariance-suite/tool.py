#!/usr/bin/env python3
"""Toolkit 034: invariance test suite for spatial-transcriptomics metrics.

Apply controlled transformations to a prediction (cell reorder, rotation,
translation, mirror, coordinate scale, expression scale/shift, gene reorder)
and report which metric values stay fixed. Plug in your own metric
implementations to catch frame, ordering and unit assumptions before you rely
on them. Built-in metrics are illustrative reimplementations; check veckit for
the official definitions.
"""
import argparse
import json

import numpy as np


def sqdist(a, b):
    return np.maximum((a * a).sum(1)[:, None] + (b * b).sum(1)[None, :] - 2 * a @ b.T, 0.0)


def _mmd(x, y, s2):
    kxx, kyy, kxy = (np.exp(-sqdist(a, b) / (2 * s2)) for a, b in ((x, x), (y, y), (x, y)))
    n, m = len(x), len(y)
    return float((kxx.sum() - n) / (n * (n - 1)) + (kyy.sum() - m) / (m * (m - 1)) - 2 * kxy.mean())


def m_mean_profile_mse(pe, px, te, tx):
    return float(np.mean((pe.mean(0) - te.mean(0)) ** 2))


def m_mmd_fixed(pe, px, te, tx):
    return _mmd(pe, te, 1.0)


def m_mmd_median(pe, px, te, tx):
    z = np.vstack([pe, te])
    iu = np.triu_indices(len(z), 1)
    return _mmd(pe, te, float(np.median(sqdist(z, z)[iu])))


def m_energy(pe, px, te, tx):
    d = lambda a, b: np.sqrt(sqdist(a, b))
    return float(2 * d(pe, te).mean() - d(pe, pe).mean() - d(te, te).mean())


def _pd(x):
    i, j = np.triu_indices(len(x), 1)
    return np.linalg.norm(x[i] - x[j], axis=1)


def m_d2_tv(pe, px, te, tx):
    h = lambda x: np.histogram(np.clip((d := _pd(x)) / d.mean(), 0, 2.999), 30, (0, 3))[0] / len(d)
    return float(0.5 * np.abs(h(px) - h(tx)).sum())


def m_dice(pe, px, te, tx, voxel=0.6):
    occ = lambda x: set(map(tuple, np.floor(x / voxel).astype(int)))
    a, b = occ(px), occ(tx)
    return float(2 * len(a & b) / (len(a) + len(b)))


def m_sliced_w(pe, px, te, tx):
    dirs = np.random.default_rng(12345).normal(size=(64, 3))
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    return float(np.sqrt(np.mean((np.sort(px @ dirs.T, 0) - np.sort(tx @ dirs.T, 0)) ** 2)))


def m_scale_log_ratio(pe, px, te, tx):
    rms = lambda x: np.sqrt(np.mean(np.sum((x - x.mean(0)) ** 2, 1)))
    return float(abs(np.log(rms(px) / rms(tx))))


def m_variogram_norm(pe, px, te, tx, edges=np.linspace(0, 1.5, 7)):
    def vg(x, e):
        i, j = np.triu_indices(len(x), 1)
        b = np.digitize(np.linalg.norm(x[i] - x[j], axis=1), edges) - 1
        ok = (b >= 0) & (b < len(edges) - 1)
        cnt = np.bincount(b[ok], minlength=len(edges) - 1)
        out = []
        for g in range(e.shape[1]):
            sv = 0.5 * (e[i, g] - e[j, g]) ** 2
            out.append(np.bincount(b[ok], sv[ok], len(edges) - 1) / np.maximum(cnt, 1) / e[:, g].var(ddof=1))
        return np.array(out)
    return float(np.mean(np.abs(vg(px, pe) - vg(tx, te))))


METRICS = {"mean_profile_mse": m_mean_profile_mse, "mmd_fixed_sigma": m_mmd_fixed,
           "mmd_median_pooled": m_mmd_median, "energy": m_energy, "d2_normalised": m_d2_tv,
           "occupancy_dice": m_dice, "sliced_wasserstein": m_sliced_w,
           "scale_log_ratio_rms": m_scale_log_ratio, "variogram_normalised": m_variogram_norm}


def random_rotation(rng):
    q, r = np.linalg.qr(rng.normal(size=(3, 3)))
    q = q * np.sign(np.diag(r))
    if np.linalg.det(q) < 0:
        q[:, 0] *= -1
    return q


def transforms(rng, g):
    R = random_rotation(rng)
    gp = rng.permutation(g)
    t = rng.normal(size=3) * 2

    def cell_perm(pe, px, te, tx):
        p = rng.permutation(len(pe))
        return pe[p], px[p], te, tx

    return {
        "cell_permutation": cell_perm,
        "rotate_pred": lambda pe, px, te, tx: (pe, px @ R.T, te, tx),
        "translate_pred": lambda pe, px, te, tx: (pe, px + t, te, tx),
        "mirror_pred": lambda pe, px, te, tx: (pe, px * np.array([-1.0, 1, 1]), te, tx),
        "rotate_both": lambda pe, px, te, tx: (pe, px @ R.T, te, tx @ R.T),
        "scale_coords_pred_1.3": lambda pe, px, te, tx: (pe, 1.3 * px, te, tx),
        "scale_expr_pred_x2": lambda pe, px, te, tx: (2 * pe, px, te, tx),
        "shift_expr_pred_+1": lambda pe, px, te, tx: (pe + 1, px, te, tx),
        "gene_permutation_both": lambda pe, px, te, tx: (pe[:, gp], px, te[:, gp], tx),
        "gene_permutation_pred_only": lambda pe, px, te, tx: (pe[:, gp], px, te, tx),
    }


def check_invariance(metrics, pred_expr, pred_xyz, truth_expr, truth_xyz, rng, rtol=1e-6):
    """Return {metric: {transform: {"value":..., "invariant": bool}}, "base": ...}."""
    tr = transforms(rng, pred_expr.shape[1])
    out = {}
    for name, f in metrics.items():
        base = f(pred_expr, pred_xyz, truth_expr, truth_xyz)
        row = {"base": round(base, 6)}
        for tn, t in tr.items():
            v = f(*t(pred_expr, pred_xyz, truth_expr, truth_xyz))
            row[tn] = bool(abs(v - base) <= rtol * (1 + abs(base)))
        out[name] = row
    return out


def synthetic_pair(rng, n=300, g=10):
    def one():
        # off-origin cloud so that mirroring about x=0 cannot coincide with the original by symmetry
        xyz = rng.normal(size=(n, 3)) * np.array([1.5, 1.0, 0.8]) + np.array([0.6, -0.4, 0.3])
        w = rng.normal(size=(3, g))
        e = np.sin(xyz @ w) + 0.3 * rng.normal(size=(n, g)) + np.linspace(0, 2, g)
        return e, xyz
    (te, tx), (pe, px) = one(), one()
    return pe * 1.1, px * 1.05, te, tx


def run(seed=7):
    rng = np.random.default_rng(seed)
    pe, px, te, tx = synthetic_pair(rng)
    table = check_invariance(METRICS, pe, px, te, tx, rng)
    return {"item": "034-metric-invariance-suite", "seed": seed,
            "invariant_table": table,
            "note": "True = value unchanged (rel tol 1e-6). Built-in metrics are illustrative "
                    "reimplementations; check veckit for the official definitions."}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
