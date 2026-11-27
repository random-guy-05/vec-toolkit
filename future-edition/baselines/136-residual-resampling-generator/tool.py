"""Toolkit 136: turning predicted type means into predicted cells (residual resampling).

A temporal baseline usually predicts K x G type means. A submission needs cells.
This compares three generators that share the same means: independent per-gene
Gaussian noise, residual resampling from the nearest training stage, and no noise.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402


def residuals_by_type(train_labels, train_X, K):
    """Return {k: residual matrix} with each type's training mean removed."""
    out = {}
    for k in range(K):
        m = train_labels == k
        if m.any():
            out[k] = train_X[m] - train_X[m].mean(0)
    return out


def at_mean(pred_means, labels_out):
    """(c) every cell sits exactly on its type's predicted mean."""
    return pred_means[labels_out].copy()


def independent_gaussian(pred_means, train_labels, train_X, labels_out, rng):
    """(a) per-type, per-gene variance from training cells; genes sampled independently."""
    X = pred_means[labels_out].copy()
    for k, R in residuals_by_type(train_labels, train_X, pred_means.shape[0]).items():
        m = labels_out == k
        X[m] += rng.normal(size=(m.sum(), R.shape[1])) * R.std(0, ddof=1)
    return X


def residual_resample(pred_means, train_labels, train_X, labels_out, rng, replace=True):
    """(b) add a real training residual of the same type to each predicted mean.

    Types missing from training fall back to the pooled residuals of all types."""
    K = pred_means.shape[0]
    res = residuals_by_type(train_labels, train_X, K)
    pooled = np.concatenate(list(res.values()))
    X = pred_means[labels_out].copy()
    for k in range(K):
        m = np.flatnonzero(labels_out == k)
        if len(m) == 0:
            continue
        R = res.get(k, pooled)
        idx = rng.choice(len(R), size=len(m), replace=replace)
        X[m] += R[idx]
    return X


def cov_error(labels, X, w, comp):
    """Composition-weighted relative Frobenius error of within-type covariance vs truth."""
    errs = []
    for k in range(w.K):
        m = labels == k
        C = ds.type_cov(w, k)
        if m.sum() < 3:
            errs.append(1.0)
            continue
        S = np.cov(X[m], rowvar=False)
        errs.append(np.linalg.norm(S - C) / np.linalg.norm(C))
    return float(np.sum(comp * np.asarray(errs)))


def mean_abs_offdiag_corr(labels, X, k):
    Cm = np.corrcoef(X[labels == k], rowvar=False)
    return float(np.abs(Cm[~np.eye(len(Cm), dtype=bool)]).mean())


def run(seed=7, n=600, t_train=3.0, t_target=4.0):
    rng = np.random.default_rng(seed)
    w = ds.make_world(seed)
    tl, tX = ds.sample_cells(w, t_train, n, rng)
    truth_l, truth_X = ds.sample_cells(w, t_target, n, rng)
    # Same predicted means and labels for every generator: the true target means,
    # so the only thing that differs is how cells are spread around them.
    pred_means = ds.type_means(w, t_target)
    labels_out = rng.choice(w.K, size=n, p=ds.composition(w, t_target))
    comp = ds.composition(w, t_target)
    gens = {
        "at_mean": at_mean(pred_means, labels_out),
        "independent_gaussian": independent_gaussian(pred_means, tl, tX, labels_out, rng),
        "residual_resample": residual_resample(pred_means, tl, tX, labels_out, rng),
    }
    oracle_l, oracle_X = ds.sample_cells(w, t_target, n, rng)
    gens_l = {g: labels_out for g in gens}
    gens["oracle_resample"] = oracle_X
    gens_l["oracle_resample"] = oracle_l
    k_main = int(np.argmax(comp))
    out = {}
    for g, X in gens.items():
        L = gens_l[g]
        out[g] = {
            "energy": round(ds.energy_distance(X, truth_X, rng, n=n), 4),
            "cov_rel_frobenius": round(cov_error(L, X, w, comp), 4),
            "mean_abs_offdiag_corr_main_type": (round(mean_abs_offdiag_corr(L, X, k_main), 4)
                                                if g != "at_mean" else None),
            "type_mean_rmse": round(ds.type_mean_rmse(L, X, pred_means, comp), 4),
        }
    truth_corr = ds.type_cov(w, k_main)
    d = np.sqrt(np.diag(truth_corr))
    truth_corr = truth_corr / np.outer(d, d)
    return {
        "item": "136-residual-resampling-generator",
        "seed": seed,
        "generators": out,
        "truth_mean_abs_offdiag_corr_main_type": round(
            float(np.abs(truth_corr[~np.eye(w.G, dtype=bool)]).mean()), 4),
        "energy_ranking_best_first": sorted(out, key=lambda g: out[g]["energy"]),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    print(json.dumps(run(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
