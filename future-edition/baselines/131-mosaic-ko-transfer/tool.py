"""Toolkit 131: transfer a mosaic knockout as a mixture, not as a mean shift.

With incomplete recombination only a fraction rho of cells lose the gene. The mean shift
(KO mean minus control mean) is rho * delta: the right average, but it moves every cell
halfway, creating cells that exist in neither population. The mixture transfer estimates
rho and the full per-type effect delta from the training KO (a two-component EM on the
KO gene's own expression) and applies delta to a rho fraction of target cells.
"""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402


def mosaic_ko(w, t, n, rng, gene, rho):
    """Simulate a mosaic KO on top of devsim: responders get the full effect, others none.
    Composition is left at control (the KO composition shift is not modelled here)."""
    L, X = ds.sample_cells(w, t, n, rng)
    resp = rng.random(n) < rho
    return L, X + ds.ko_delta(w, gene, t)[L] * resp[:, None], resp


def _ctrl_stats(ctrl, gene, K):
    L, X = ctrl
    means = np.nan_to_num(ds.type_mean_table(L, X, K))
    resid = X[:, gene] - means[L, gene]
    return means, float(resid.std())


def estimate_mosaic(ctrl, ko, gene, K, iters=200):
    """Two-component EM on the KO gene's residual (KO cell minus control type mean).
    Component 0: N(0, s0^2) (non-responders, s0 from control); component 1: N(m1, s0^2).
    Returns rho, posterior responsibility per KO cell, and the full per-type effect."""
    means, s0 = _ctrl_stats(ctrl, gene, K)
    L, X = ko
    r = X[:, gene] - means[L, gene]
    pi, m1 = 0.5, float(np.quantile(r, 0.1))
    for _ in range(iters):
        l1 = pi * np.exp(-0.5 * ((r - m1) / s0) ** 2)
        l0 = (1 - pi) * np.exp(-0.5 * (r / s0) ** 2)
        post = l1 / np.maximum(l0 + l1, 1e-300)
        pi = float(post.mean())
        m1 = float((post * r).sum() / max(post.sum(), 1e-12))
    resp = post > 0.5
    delta = np.zeros((K, X.shape[1]))
    mean_shift = np.nan_to_num(ds.type_mean_table(L, X, K)) - means
    for k in range(K):
        m = (L == k) & resp
        delta[k] = X[m].mean(0) - means[k] if m.sum() >= 3 else mean_shift[k] / max(pi, 1e-3)
    return pi, post, delta


def mean_shift_effect(ctrl, ko, K):
    return np.nan_to_num(ds.type_mean_table(*ko, K) - ds.type_mean_table(*ctrl, K))


def mean_shift_transfer(target_ctrl, delta_mean):
    L, X = target_ctrl
    return L, X + delta_mean[L]


def mixture_transfer(target_ctrl, delta_full, rho, rng):
    L, X = target_ctrl
    m = rng.random(len(L)) < rho
    return L, X + delta_full[L] * m[:, None]


def halfway_fraction(X, L, w, t, gene):
    """Fraction of cells whose KO-gene residual (vs the true control type mean) sits
    between 25% and 75% of the full self effect: 'half-knocked-out' cells."""
    r = X[:, gene] - ds.type_means(w, t)[L, gene]
    return float(np.mean((r < -0.25 * w.ko_self) & (r > -0.75 * w.ko_self)))


def scenario(w, rng, gene, rho, n, t1, t2):
    K = w.K
    ctrl1 = ds.sample_cells(w, t1, n, rng)
    L1, X1, _ = mosaic_ko(w, t1, n, rng, gene, rho)
    ctrl2 = ds.sample_cells(w, t2, n, rng)
    L2, X2, _ = mosaic_ko(w, t2, n, rng, gene, rho)
    rho_hat, _, d_full = estimate_mosaic(ctrl1, (L1, X1), gene, K)
    d_mean = mean_shift_effect(ctrl1, (L1, X1), K)
    preds = {
        "no_effect": ctrl2,
        "mean_shift": mean_shift_transfer(ctrl2, d_mean),
        "mixture": mixture_transfer(ctrl2, d_full, rho_hat, rng),
        "oracle_resample": mosaic_ko(w, t2, n, rng, gene, rho)[:2],
    }
    pop = ds.composition(w, t2) @ (ds.type_means(w, t2) + rho * ds.ko_delta(w, gene, t2))
    affected = np.abs(ds.ko_delta(w, gene, t2)).max(0) > 0.1
    res = {}
    for k, (L, X) in preds.items():
        res[k] = {
            "pseudobulk_rmse": round(ds.pseudobulk_rmse(X, pop), 4),
            "energy_all_genes": round(ds.energy_distance(X, X2, rng, n=600), 4),
            "energy_affected_genes": round(ds.energy_distance(X[:, affected], X2[:, affected], rng, n=600), 4),
            "halfway_cell_fraction": round(halfway_fraction(X, L, w, t2, gene), 3),
        }
    return {"rho_true": rho, "rho_hat": round(rho_hat, 3), "n_affected_genes": int(affected.sum()),
            "truth_halfway_cell_fraction": round(halfway_fraction(X2, L2, w, t2, gene), 3),
            "predictions": res}


def run(seed=7, n=1000, t1=2.0, t2=3.0, rho=0.6):
    rng = np.random.default_rng(seed)
    w = ds.make_world(seed)
    gene = int(np.argmax(w.a.mean(0)))
    return {
        "item": "131-mosaic-ko-transfer",
        "seed": seed,
        "ko_gene": gene,
        "t_train": t1,
        "t_target": t2,
        "mosaic": scenario(w, rng, gene, rho, n, t1, t2),
        "complete_ko_rho_1": scenario(w, rng, gene, 1.0, n, t1, t2),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    print(json.dumps(run(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
