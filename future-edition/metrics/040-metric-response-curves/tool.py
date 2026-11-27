#!/usr/bin/env python3
"""Toolkit 040: metric response curves under controlled degradations.

Degrade a replicate of a synthetic 3D spatial-expression embryo along one axis
at a time (expression noise, wrong cell-type composition, spatial shuffling of
expression, coordinate scaling) and record how far each metric moves, in units
of its replicate-to-replicate noise. The result is a map of which metric can
see which kind of error. Metrics are illustrative reimplementations; check
veckit for the official definitions.
"""
import argparse
import json

import numpy as np

K_TYPES = 3


def sqdist(a, b):
    return np.maximum((a * a).sum(1)[:, None] + (b * b).sum(1)[None] - 2 * a @ b.T, 0)


def _pairs(x):
    i, j = np.triu_indices(len(x), 1)
    return i, j, np.linalg.norm(x[i] - x[j], axis=1)


def mmd_median(pe, te):
    z = np.vstack([pe, te])
    s2 = np.median(sqdist(z, z)[np.triu_indices(len(z), 1)])
    k = lambda a, b: np.exp(-sqdist(a, b) / (2 * s2))
    n, m = len(pe), len(te)
    return float((k(pe, pe).sum() - n) / (n * (n - 1)) + (k(te, te).sum() - m) / (m * (m - 1)) - 2 * k(pe, te).mean())


def variogram_norm(px, pe, tx, te, edges=np.linspace(0, 1.2, 7)):
    def vg(x, e):
        i, j, d = _pairs(x)
        b = np.digitize(d, edges) - 1
        ok = (b >= 0) & (b < len(edges) - 1)
        cnt = np.maximum(np.bincount(b[ok], minlength=len(edges) - 1), 1)
        sv = 0.5 * (e[i] - e[j]) ** 2
        return np.array([np.bincount(b[ok], sv[ok, g], len(edges) - 1) / cnt / e[:, g].var(ddof=1)
                         for g in range(e.shape[1])])
    return float(np.mean(np.abs(vg(px, pe) - vg(tx, te))))


def d2_tv(px, tx):
    def h(x):
        d = _pairs(x)[2]
        return np.histogram(np.clip(d / d.mean(), 0, 2.999), 30, (0, 3))[0] / len(d)
    return float(0.5 * np.abs(h(px) - h(tx)).sum())


def dice(px, tx, voxel=0.4):
    occ = lambda x: set(map(tuple, np.floor(x / voxel).astype(int)))
    a, b = occ(px), occ(tx)
    return float(2 * len(a & b) / (len(a) + len(b)))


def nbhd_sim(px, pl, tx, tl, r=0.35):
    def C(x, l):
        adj = sqdist(x, x) <= r * r
        np.fill_diagonal(adj, False)
        cnt = adj.astype(float) @ np.eye(K_TYPES)[l]
        tot = cnt.sum(1)
        ok = tot > 0
        f = cnt[ok] / tot[ok, None]
        return np.array([f[l[ok] == a].mean(0) if np.any(l[ok] == a) else np.zeros(K_TYPES) for a in range(K_TYPES)])
    w = np.bincount(tl, minlength=K_TYPES) / len(tl)
    return float(1 - 0.5 * np.sum(w * np.abs(C(px, pl) - C(tx, tl)).sum(1)))


def scale_lr(px, tx):
    rms = lambda x: np.sqrt(np.mean(np.sum((x - x.mean(0)) ** 2, 1)))
    return float(abs(np.log(rms(px) / rms(tx))))


def all_metrics(p, t):
    """p, t = (xyz, expr, labels). Distances (lower better) except dice and nbhd (higher better)."""
    return {"mmd_expr": mmd_median(p[1], t[1]), "variogram_norm": variogram_norm(p[0], p[1], t[0], t[1]),
            "d2_tv": d2_tv(p[0], t[0]), "dice": dice(p[0], t[0]), "nbhd_sim": nbhd_sim(p[0], p[2], t[0], t[2]),
            "scale_log_ratio": scale_lr(p[0], t[0])}


class Embryo:
    """Synthetic embryo: ellipsoid, 3 AP-band cell types, type programme + smooth spatial field."""

    def __init__(self, rng, g=10):
        self.prog = rng.normal(size=(K_TYPES, g)) * 1.2
        self.w = rng.normal(size=(3, g)) * 1.5
        self.g = g

    def expr(self, rng, xyz, lab):
        return self.prog[lab] + 0.8 * np.sin(xyz @ self.w) + 0.4 * rng.normal(size=(len(xyz), self.g))

    def sample(self, rng, n=400):
        v = rng.normal(size=(n, 3))
        v /= np.linalg.norm(v, axis=1, keepdims=True)
        xyz = v * (rng.random(n) ** (1 / 3))[:, None] * np.array([1.6, 1.0, 0.8])
        lab = np.digitize(xyz[:, 0], [-0.5, 0.5])
        return xyz, self.expr(rng, xyz, lab), lab


def degrade(rng, emb, sample, axis, t):
    xyz, e, lab = sample
    if axis == "expression_noise":
        return xyz, e + t * rng.normal(size=e.shape), lab
    if axis == "composition_relabel":
        lab = lab.copy()
        m = rng.random(len(lab)) < 0.6 * t
        lab[m] = rng.integers(0, K_TYPES, m.sum())
        return xyz, emb.expr(rng, xyz, lab), lab
    if axis == "spatial_shuffle":
        m = np.where(rng.random(len(lab)) < t)[0]
        p = m[rng.permutation(len(m))]
        e, lab = e.copy(), lab.copy()
        e[m], lab[m] = e[p], lab[p]
        return xyz, e, lab
    if axis == "coordinate_scale":
        return xyz * (1 + 0.3 * t), e, lab
    raise ValueError(axis)


AXES = ("expression_noise", "composition_relabel", "spatial_shuffle", "coordinate_scale")


def run(seed=7, n_rep=5):
    rng = np.random.default_rng(seed)
    emb = Embryo(rng)
    truth = emb.sample(rng)
    reps = [all_metrics(emb.sample(rng), truth) for _ in range(n_rep)]
    names = list(reps[0])
    mu = {m: float(np.mean([r[m] for r in reps])) for m in names}
    sd = {m: float(np.std([r[m] for r in reps], ddof=1)) for m in names}
    base = emb.sample(rng)
    curves, zmap = {}, {}
    for ax in AXES:
        curves[ax], zmap[ax] = {}, {}
        vals = {tt: all_metrics(degrade(np.random.default_rng(seed + 1000), emb, base, ax, tt), truth)
                for tt in (0.0, 0.25, 0.5, 1.0)}
        for m in names:
            curves[ax][m] = [round(vals[tt][m], 4) for tt in (0.0, 0.25, 0.5, 1.0)]
            zmap[ax][m] = round(abs(vals[1.0][m] - vals[0.0][m]) / max(sd[m], 1e-12), 1)
    return {"item": "040-metric-response-curves", "seed": seed,
            "strengths": [0.0, 0.25, 0.5, 1.0],
            "replicate_mean": {m: round(v, 4) for m, v in mu.items()},
            "replicate_sd": {m: round(v, 4) for m, v in sd.items()},
            "curves": curves,
            "shift_at_full_strength_in_replicate_sd": zmap,
            "note": "illustrative reimplementations; check veckit for the official definitions"}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
