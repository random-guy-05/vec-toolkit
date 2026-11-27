"""Toolkit 184: what 3D MERFISH-style data look like (synthetic generator + describer).

The generator makes a SYNTHETIC serial-section dataset: cells inside an
ellipsoid, sampled on a stack of thin sections, a fixed gene panel, low counts
per cell, and a few genes with spatial gradients. `describe_spatial` reports
the same summaries on your own arrays (X: cells x genes, xyz: cells x 3).
Numbers are illustrative; real datasets differ by protocol, panel and tissue.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def generate_merfish_like(rng, n_cells=4000, n_genes=500, n_sections=12, dz=12.0,
                          radii=(400.0, 250.0, 200.0), n_patterned=10,
                          median_counts=150.0):
    """Return X (int counts), xyz (toy micrometres), info dict."""
    # z planes centred on 0, cells jitter slightly around their plane
    planes = (np.arange(n_sections) - (n_sections - 1) / 2.0) * dz
    pts = []
    while sum(len(p) for p in pts) < n_cells:
        cand = rng.uniform(-1, 1, (n_cells, 3)) * np.array(radii)
        z = planes[rng.integers(0, n_sections, n_cells)] + rng.normal(0, 1.0, n_cells)
        cand[:, 2] = z
        inside = np.sum((cand / np.array(radii)) ** 2, 1) <= 1.0
        pts.append(cand[inside])
    xyz = np.vstack(pts)[:n_cells]
    gene_mu = rng.lognormal(0.0, 1.2, n_genes)
    gene_mu = gene_mu / gene_mu.sum()
    patterned = np.arange(n_patterned)
    logit = np.zeros((n_cells, n_genes))
    axis_of = rng.integers(0, 2, n_patterned)  # x or y gradients
    for gi, ax in zip(patterned, axis_of):
        logit[:, gi] = 2.0 * xyz[:, ax] / radii[ax]
    w = gene_mu[None, :] * np.exp(logit)
    w = w / w.sum(1, keepdims=True)
    depth = rng.lognormal(np.log(median_counts), 0.4, n_cells)
    X = rng.poisson(w * depth[:, None]).astype(np.int64)
    return X, xyz, {"planes": planes, "patterned_genes": patterned.tolist(),
                    "patterned_axis": axis_of.tolist(), "dz": dz}


def find_sections(z, min_ratio=2.0, max_sections=500):
    """Group cells into sections by the large gaps in sorted z.

    Sort the gaps between consecutive z values in decreasing order and cut at
    the biggest relative drop (gap[k] / gap[k+1]) among gaps at least 1/4 of
    the largest; the gaps before the drop are section breaks. If no drop exceeds min_ratio, everything is one section.
    """
    zs = np.sort(np.asarray(z, float))
    d = np.diff(zs)
    if d.size == 0:
        return np.array([zs.mean()]), np.array([zs.size])
    order = np.argsort(-d)
    top = d[order[: max_sections + 1]]
    ratios = top[:-1] / np.maximum(top[1:], 1e-12)
    # only gaps at least a quarter of the largest can be breaks; this stops
    # ratios between tiny within-section gaps from winning
    ratios = np.where(top[:-1] >= 0.25 * top[0], ratios, 0.0)
    k = int(np.argmax(ratios)) if ratios.size else 0
    n_breaks = k + 1 if ratios.size and ratios[k] >= min_ratio else 0
    breaks = np.sort(order[:n_breaks])
    starts = np.concatenate([[0], breaks + 1])
    ends = np.concatenate([breaks + 1, [zs.size]])
    centres = np.array([np.median(zs[a:b]) for a, b in zip(starts, ends)])
    return centres, ends - starts


def describe_spatial(X, xyz, top=5):
    X = np.asarray(X)
    xyz = np.asarray(xyz, float)
    lib = X.sum(1)
    detected = (X > 0).sum(1)
    centres, sizes = find_sections(xyz[:, 2])
    L = np.log1p(X / np.maximum(lib[:, None], 1) * np.median(lib))
    Lc = L - L.mean(0)
    best = []
    for ax, name in enumerate("xyz"):
        c = xyz[:, ax] - xyz[:, ax].mean()
        denom = np.sqrt((Lc ** 2).sum(0) * (c ** 2).sum()) + 1e-12
        corr = (Lc * c[:, None]).sum(0) / denom
        best.append((name, corr))
    allcorr = np.max(np.abs(np.stack([b[1] for b in best])), axis=0)
    order = np.argsort(-allcorr)[:top]
    return {
        "n_cells": int(X.shape[0]),
        "n_genes": int(X.shape[1]),
        "counts_per_cell_quantiles_5_50_95": [float(q) for q in np.percentile(lib, [5, 50, 95])],
        "genes_detected_per_cell_median": float(np.median(detected)),
        "fraction_zero_entries": _r((X == 0).mean()),
        "extent_xyz": [_r(np.ptp(xyz[:, i]), 1) for i in range(3)],
        "n_sections_found": int(centres.size),
        "section_spacing_median": _r(np.median(np.diff(centres)), 2) if centres.size > 1 else None,
        "cells_per_section_min_max": [int(sizes.min()), int(sizes.max())],
        "most_spatially_patterned_genes": [int(g) for g in order],
        "their_max_abs_axis_correlation": [_r(allcorr[g], 3) for g in order],
    }


def run(seed):
    rng = np.random.default_rng(seed)
    X, xyz, info = generate_merfish_like(rng)
    d = describe_spatial(X, xyz)
    recovered = len(set(d["most_spatially_patterned_genes"]) & set(info["patterned_genes"]))
    return {"seed": seed,
            "generator_truth": {"n_sections": int(info["planes"].size), "dz": info["dz"],
                                "patterned_genes": info["patterned_genes"]},
            "description": d,
            "top5_patterned_that_are_true_gradients": recovered}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
