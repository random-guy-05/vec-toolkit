"""Toolkit 128: transfer a knockout effect across stages type by type, with composition in log-odds.

A training knockout (KO) is measured with its control at stage t_train; the task asks
for the same KO at stage t_target, where only control cells are given. Three transfers:
no effect, one pooled pseudobulk log shift for every cell, and a per-type log shift plus
a composition shift added in log-odds space.
"""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402


def smoothed_fractions(labels, K, pseudo=0.5):
    c = np.bincount(np.asarray(labels), minlength=K) + pseudo
    return c / c.sum()


def type_effects(ctrl, ko, K):
    """K x G per-type log shift (KO type mean minus control type mean); absent types -> 0."""
    d = ds.type_mean_table(*ko, K) - ds.type_mean_table(*ctrl, K)
    return np.nan_to_num(d, nan=0.0)


def logit_shift(ctrl, ko, K, pseudo=0.5):
    """Per-type change in log proportion caused by the KO (defined up to a constant)."""
    return np.log(smoothed_fractions(ko[0], K, pseudo)) - np.log(smoothed_fractions(ctrl[0], K, pseudo))


def logodds_transfer(p_target, dlogit):
    """Add a log-odds shift to target proportions; always a valid composition."""
    return ds.softmax(np.log(np.asarray(p_target, float)) + dlogit)


def proportion_difference_transfer(p_target, p_ko_train, p_ctrl_train):
    """Naive alternative: add the raw proportion difference (can leave [0, 1])."""
    return np.asarray(p_target, float) + np.asarray(p_ko_train) - np.asarray(p_ctrl_train)


def pooled_transfer(target_ctrl, ctrl_train, ko_train):
    L, X = target_ctrl
    return L, X + (ko_train[1].mean(0) - ctrl_train[1].mean(0))


def typewise_transfer(target_ctrl, delta, dlogit, rng, n=None):
    """Resample target control cells to the log-odds-shifted composition, add per-type shift."""
    L, X = target_ctrl
    K = delta.shape[0]
    n = len(L) if n is None else n
    p_new = logodds_transfer(smoothed_fractions(L, K), dlogit)
    present = np.array([np.any(L == k) for k in range(K)])
    p_new = np.where(present, p_new, 0.0)
    p_new = p_new / p_new.sum()
    new_labels = rng.choice(K, size=n, p=p_new)
    idx = np.empty(n, int)
    for k in range(K):
        m = np.flatnonzero(new_labels == k)
        if len(m):
            idx[m] = rng.choice(np.flatnonzero(L == k), size=len(m))
    return new_labels, X[idx] + delta[new_labels]


def population_transfer(w, gene, t_train, t_target):
    """Noiseless typewise + log-odds transfer using true population quantities."""
    delta = ds.ko_delta(w, gene, t_train)
    dlogit = np.log(ds.composition(w, t_train, gene)) - np.log(ds.composition(w, t_train))
    return ds.type_means(w, t_target) + delta, logodds_transfer(ds.composition(w, t_target), dlogit)


def pooled_shift_parts(w, gene, t_train):
    """Pooled pseudobulk shift = effect part + composition part (exact split)."""
    pk, pc = ds.composition(w, t_train, gene), ds.composition(w, t_train)
    effect_part = pk @ ds.ko_delta(w, gene, t_train)
    comp_part = (pk - pc) @ ds.type_means(w, t_train)
    return effect_part, comp_part


def freeze_dose(w, gene):
    """Make the KO gene's expression (hence its dose) stage-constant."""
    w.b[:, gene] = 0.0
    w.c[:, gene] = 0.0
    return w


def evaluate(pred, w, t, gene, rng, truth_cells):
    L, X = pred
    return {
        "type_mean_rmse": round(ds.type_mean_rmse(L, X, ds.true_means(w, t, gene), ds.composition(w, t, gene)), 4),
        "comp_l1": round(ds.comp_l1(L, ds.composition(w, t, gene)), 4),
        "pseudobulk_rmse": round(ds.pseudobulk_rmse(X, ds.population_mean(w, t, gene)), 4),
        "energy": round(ds.energy_distance(X, truth_cells[1], rng), 4),
    }


def run(seed=7, n=1000, t_train=1.0, t_target=4.0):
    rng = np.random.default_rng(seed)
    w = ds.make_world(seed)
    K = w.K
    gene = int(np.argmax(w.a.mean(0)))
    ctrl_tr = ds.sample_cells(w, t_train, n, rng)
    ko_tr = ds.sample_cells(w, t_train, n, rng, ko=gene)
    ctrl_tg = ds.sample_cells(w, t_target, n, rng)
    truth = ds.sample_cells(w, t_target, n, rng, ko=gene)
    delta = type_effects(ctrl_tr, ko_tr, K)
    dl = logit_shift(ctrl_tr, ko_tr, K)
    preds = {
        "no_effect": ctrl_tg,
        "pooled_shift": pooled_transfer(ctrl_tg, ctrl_tr, ko_tr),
        "typewise_logodds": typewise_transfer(ctrl_tg, delta, dl, rng),
        "oracle_resample": ds.sample_cells(w, t_target, n, rng, ko=gene),
    }
    res = {k: evaluate(v, w, t_target, gene, rng, truth) for k, v in preds.items()}
    eff, comp = pooled_shift_parts(w, gene, t_train)
    pd = proportion_difference_transfer(ds.composition(w, t_target), ds.composition(w, t_train, gene),
                                        ds.composition(w, t_train))
    m_pred, p_pred = population_transfer(w, gene, t_train, t_target)
    resid_mean = float(np.abs(m_pred - ds.true_means(w, t_target, gene)).max())
    resid_comp = float(np.abs(p_pred - ds.composition(w, t_target, gene)).max())
    wf = freeze_dose(ds.make_world(seed), gene)
    m_f, p_f = population_transfer(wf, gene, t_train, t_target)
    return {
        "item": "128-typewise-ko-transfer",
        "seed": seed,
        "ko_gene": gene,
        "t_train": t_train,
        "t_target": t_target,
        "cell_level": res,
        "pooled_shift_split_rms": {
            "effect_part": round(float(np.sqrt((eff ** 2).mean())), 4),
            "composition_part": round(float(np.sqrt((comp ** 2).mean())), 4),
        },
        "noiseless_typewise_residual_max_abs": {
            "default_world_means": round(resid_mean, 4),
            "default_world_composition": round(resid_comp, 4),
            "frozen_dose_means": float(np.abs(m_f - ds.true_means(wf, t_target, gene)).max()),
            "frozen_dose_composition": float(np.abs(p_f - ds.composition(wf, t_target, gene)).max()),
        },
        "proportion_difference_transfer": {
            "prediction": [round(float(x), 4) for x in pd],
            "min": round(float(pd.min()), 4),
            "logodds_prediction": [round(float(x), 4) for x in p_pred],
            "truth": [round(float(x), 4) for x in ds.composition(w, t_target, gene)],
        },
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    print(json.dumps(run(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
