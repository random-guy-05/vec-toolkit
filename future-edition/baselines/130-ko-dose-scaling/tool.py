"""Toolkit 130: rescale a knockout effect by the knocked-out gene's dose at the new stage.

Same KO gene, different stage. If the downstream effect is proportional to how much of
the KO gene the cells expressed (its "dose"), copying the training effect is biased by
(1 - ratio) * effect. Scaling per type by dose_target / dose_train, with the dose read off
control expression at both stages, removes that bias when the dose law is right.
"""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402


def type_effects(ctrl, ko, K):
    d = ds.type_mean_table(*ko, K) - ds.type_mean_table(*ctrl, K)
    return np.nan_to_num(d, nan=0.0)


def dose_ratio(ctrl_train, ctrl_target, gene, K, law="sigmoid"):
    """Per-type dose ratio from control type means of the KO gene at the two stages.
    law='sigmoid' (saturating, the simulator's law) or 'exp' (dose = expression level)."""
    m1 = np.nan_to_num(ds.type_mean_table(*ctrl_train, K)[:, gene])
    m2 = np.nan_to_num(ds.type_mean_table(*ctrl_target, K)[:, gene])
    if law == "sigmoid":
        return ds.sigmoid(m2) / ds.sigmoid(m1)
    if law == "exp":
        return np.exp(m2 - m1)
    raise ValueError(law)


def scale_effect(delta_train, ratio, gene):
    """Scale every downstream gene by the per-type ratio; keep the KO gene's own (self) effect."""
    out = delta_train * ratio[:, None]
    out[:, gene] = delta_train[:, gene]
    return out


def population_scaled(w, gene, t1, t2):
    """Noiseless version using the true type means and true training effect."""
    ratio = ds.sigmoid(ds.type_means(w, t2)[:, gene]) / ds.sigmoid(ds.type_means(w, t1)[:, gene])
    return scale_effect(ds.ko_delta(w, gene, t1), ratio, gene), ratio


def pick_gene(w, t1, t2):
    """KO gene with the largest mean |log dose ratio| between the two stages."""
    r = np.log(ds.sigmoid(ds.type_means(w, t2)) / ds.sigmoid(ds.type_means(w, t1)))
    return int(np.argmax(np.abs(r).mean(0)))


def rmse(a, b):
    return float(np.sqrt(((a - b) ** 2).mean()))


def run(seed=7, n=1000, t1=0.0, t2=5.0, gene=None):
    rng = np.random.default_rng(seed)
    w = ds.make_world(seed)
    K = w.K
    gene = pick_gene(w, t1, t2) if gene is None else gene
    ctrl1 = ds.sample_cells(w, t1, n, rng)
    ko1 = ds.sample_cells(w, t1, n, rng, ko=gene)
    ctrl2 = ds.sample_cells(w, t2, n, rng)
    d1 = type_effects(ctrl1, ko1, K)
    truth = ds.ko_delta(w, gene, t2)
    preds = {
        "zero": np.zeros_like(d1),
        "unscaled_copy": d1,
        "scaled_sigmoid_law": scale_effect(d1, dose_ratio(ctrl1, ctrl2, gene, K, "sigmoid"), gene),
        "scaled_exp_law_misspecified": scale_effect(d1, dose_ratio(ctrl1, ctrl2, gene, K, "exp"), gene),
    }
    ctrl2_means = np.nan_to_num(ds.type_mean_table(*ctrl2, K))
    true_ko_means = ds.true_means(w, t2, gene)
    pop, ratio_true = population_scaled(w, gene, t1, t2)
    non_self = np.ones(w.G, bool)
    non_self[gene] = False
    d_true1 = ds.ko_delta(w, gene, t1)
    return {
        "item": "130-ko-dose-scaling",
        "seed": seed,
        "ko_gene": gene,
        "t_train": t1,
        "t_target": t2,
        "true_dose_ratio_per_type": [round(float(x), 3) for x in ratio_true],
        "estimated_dose_ratio_per_type": [round(float(x), 3)
                                          for x in dose_ratio(ctrl1, ctrl2, gene, K, "sigmoid")],
        "effect_rmse": {k: round(rmse(v, truth), 4) for k, v in preds.items()},
        "ko_type_mean_rmse": {k: round(rmse(ctrl2_means + v, true_ko_means), 4) for k, v in preds.items()},
        "noiseless_scaled_max_abs_error": float(np.abs(pop - truth).max()),
        "unscaled_bias_identity_max_abs_error": float(np.abs(
            (d_true1 - truth)[:, non_self] - ((1 - ratio_true)[:, None] * d_true1)[:, non_self]).max()),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    print(json.dumps(run(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
