#!/usr/bin/env python3
"""Toolkit 030: DE direction concordance and how ties at zero are scored.

Illustrative reimplementation; check veckit for the official definition.
Direction score = fraction of truth-DE genes whose predicted change has the
same sign as the true change. A prediction with exactly zero change on some
genes gets a different score under three reasonable conventions, and a
prediction estimated from few cells loses sign on small effects at a rate
you can compute in advance: P(correct sign) = Phi(|delta| / se).
"""
import argparse
import json
import math

import numpy as np


def direction_score(d_pred, d_true, de_mask, zero="wrong"):
    """zero: 'wrong' (a 0 counts as a miss), 'half' (0.5 credit) or 'exclude' (drop those genes)."""
    sp = np.sign(d_pred[de_mask])
    st = np.sign(d_true[de_mask])
    hit = (sp == st) & (sp != 0)
    if zero == "wrong":
        return float(hit.mean())
    if zero == "half":
        return float((hit + 0.5 * (sp == 0)).mean())
    if zero == "exclude":
        nz = sp != 0
        return float(hit[nz].mean()) if nz.any() else None
    raise ValueError(zero)


def expected_direction(d_true, de_mask, se):
    """Expected score for an unbiased estimate with Gaussian error se: mean Phi(|d|/se)."""
    z = np.abs(d_true[de_mask]) / se
    return float(np.mean([0.5 * (1 + math.erf(v / math.sqrt(2))) for v in z]))


def simulate_truth(rng, g=500, n_de=60):
    d = np.zeros(g)
    idx = rng.choice(g, n_de, replace=False)
    d[idx] = rng.uniform(0.25, 1.2, n_de) * rng.choice([-1, 1], n_de)
    return d, np.abs(d) >= 0.25


def run(seed=7):
    rng = np.random.default_rng(seed)
    dt, de = simulate_truth(rng)
    g = len(dt)
    preds = {"copy_control_all_zero": np.zeros(g),
             "good_half_scale_plus_noise": 0.5 * dt + rng.normal(0, 0.2, g)}
    part = dt.copy()
    zero_idx = rng.choice(np.where(de)[0], de.sum() // 2, replace=False)
    part[zero_idx] = 0.0
    preds["half_genes_left_at_zero"] = part
    sigma, m = 1.0, 15  # per-cell sd on log scale, cells per group in the prediction
    se = sigma * math.sqrt(2.0 / m)
    preds["estimated_from_15_cells"] = dt + rng.normal(0, se, g)
    table = {k: {z: (None if (v := direction_score(p, dt, de, z)) is None else round(v, 4))
                 for z in ("wrong", "half", "exclude")} for k, p in preds.items()}
    sims = [direction_score(dt + rng.normal(0, se, g), dt, de) for _ in range(200)]
    return {
        "item": "030-de-direction-concordance",
        "seed": seed, "n_truth_de": int(de.sum()),
        "scores_by_zero_convention": table,
        "finite_cell_estimate": {"se": round(se, 4),
                                 "expected_Phi": round(expected_direction(dt, de, se), 4),
                                 "simulated_mean_200": round(float(np.mean(sims)), 4)},
        "note": "illustrative reimplementation; check veckit for the official definition",
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
