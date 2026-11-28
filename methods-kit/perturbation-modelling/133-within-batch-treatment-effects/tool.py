#!/usr/bin/env python3
"""Methods Kit 133: estimating treatment effects with controls shared across batches.

A perturbation effect is estimated by comparing perturbed cells with control
cells. If the two kinds of cell are not spread over the same batches (lanes,
channels, days), the batch effects do not cancel: the comparison picks up
(share of perturbed cells in each batch - share of control cells in each batch)
times the batch effects. This item makes that bias explicit, compares three
placements of the control cells, and shows that a within-batch estimator
removes the bias, at a cost in variance when the design is unbalanced.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def allocate(n_pert, n_ctrl, p_pert, p_ctrl, rng):
    """Multinomial counts per batch for perturbed and control cells."""
    return rng.multinomial(n_pert, p_pert), rng.multinomial(n_ctrl, p_ctrl)


def simulate_effect_data(rng, n1, n0, batch_effect, delta, sd=1.0):
    """Sample means per batch and arm for one gene: y = batch + delta * arm + noise."""
    B = len(n1)
    m1 = np.where(n1 > 0, batch_effect + delta + rng.normal(0, sd, B) / np.sqrt(np.maximum(n1, 1)), np.nan)
    m0 = np.where(n0 > 0, batch_effect + rng.normal(0, sd, B) / np.sqrt(np.maximum(n0, 1)), np.nan)
    return m1, m0


def naive_effect(n1, n0, m1, m0):
    ok1, ok0 = n1 > 0, n0 > 0
    return float((n1[ok1] * m1[ok1]).sum() / n1[ok1].sum() - (n0[ok0] * m0[ok0]).sum() / n0[ok0].sum())


def adjusted_effect(n1, n0, m1, m0):
    """Within-batch contrast, weighted by n1 n0 / (n1 + n0) (equal to the fixed-effect estimate with
    one coefficient per batch). Only batches that contain both arms contribute; NaN if none."""
    ok = (n1 > 0) & (n0 > 0)
    if not ok.any():
        return float("nan")
    w = n1[ok] * n0[ok] / (n1[ok] + n0[ok])
    return float((w * (m1[ok] - m0[ok])).sum() / w.sum())


def naive_bias_sd(p_pert, p_ctrl, sigma_batch):
    """Standard deviation (over random batch effects) of the naive bias: sigma_b * ||p_pert - p_ctrl||."""
    return float(sigma_batch * np.linalg.norm(np.asarray(p_pert) - np.asarray(p_ctrl)))


def within_batch_se(p_pert, p_ctrl, n_pert, n_ctrl, sd=1.0):
    """Approximate standard error of the within-batch estimate at the expected allocation:
    sd / sqrt(sum_b n1_b n0_b / (n1_b + n0_b)). Batches without both arms add nothing."""
    n1, n0 = n_pert * np.asarray(p_pert, float), n_ctrl * np.asarray(p_ctrl, float)
    tot = n1 + n0
    w = np.divide(n1 * n0, tot, out=np.zeros_like(tot), where=tot > 0)
    return float(sd / np.sqrt(w.sum())) if w.sum() > 0 else float("inf")


def evaluate(design_name, p_pert, p_ctrl, n_pert=600, n_ctrl=600, sigma_batch=1.0, reps=400, seed=0):
    rng = np.random.default_rng(seed)
    naive, adj = [], []
    for _ in range(reps):
        b = rng.normal(0, sigma_batch, len(p_pert))
        n1, n0 = allocate(n_pert, n_ctrl, p_pert, p_ctrl, rng)
        m1, m0 = simulate_effect_data(rng, n1, n0, b, delta=0.0)
        naive.append(naive_effect(n1, n0, m1, m0))
        adj.append(adjusted_effect(n1, n0, m1, m0))
    naive, adj = np.array(naive), np.array(adj)
    return {"design": design_name,
            "naive_rmse": _r(np.sqrt(np.mean(naive ** 2))),
            "within_batch_rmse": _r(np.sqrt(np.nanmean(adj ** 2))),
            "predicted_naive_bias_sd": _r(naive_bias_sd(p_pert, p_ctrl, sigma_batch)),
            "predicted_within_batch_se": _r(within_batch_se(p_pert, p_ctrl, n_pert, n_ctrl))}


def run_demo(seed=7):
    B = 4
    even = np.full(B, 1 / B)
    designs = [("controls spread like perturbed cells", even, even),
               ("controls mostly in one batch (70/10/10/10)", even, np.array([0.7, 0.1, 0.1, 0.1])),
               ("controls in one batch only", even, np.array([1.0, 0.0, 0.0, 0.0]))]
    rows = [evaluate(n, p, c, seed=seed + i) for i, (n, p, c) in enumerate(designs)]
    return {"item": "133-within-batch-treatment-effects", "seed": seed,
            "setting": "4 batches, batch-effect sd 1, 600 perturbed and 600 control cells, true effect 0, noise sd 1 per cell",
            "designs": rows}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
