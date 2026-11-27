"""Toolkit 193: four modelling mistakes newcomers make, each with a check that catches it.

Each entry plants one mistake in a synthetic prediction, shows the symptom in
numbers, and gives a reusable check function:

  1. mean collapse       - averaging cells keeps means but erases spread
  2. in-sample scoring   - scoring a resampling model on its own training cells
  3. rare-type loss      - over-confident composition drops small populations
  4. independent genes   - sampling each gene separately keeps every marginal
                           but destroys gene-gene structure (cell identity)

File-format mistakes are covered by the io area; these are modelling ones.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def make_population(rng, n=1200, g=25, comp=(0.55, 0.3, 0.12, 0.03)):
    k = len(comp)
    centres = rng.normal(0, 2.0, (k, g))
    labels = rng.choice(k, n, p=np.asarray(comp) / np.sum(comp))
    X = centres[labels] + rng.normal(0, 1.0, (n, g))
    return X, labels, centres


# ---- checks (use on your own arrays: cells x features) ---------------------

def check_spread(pred, truth):
    """Median per-feature SD ratio pred/truth; well below 1 signals collapse."""
    return float(np.median(pred.std(0) / (truth.std(0) + 1e-12)))


def check_mean_error(pred, truth):
    return float(np.sqrt(np.mean((pred.mean(0) - truth.mean(0)) ** 2)))


def check_memorisation(pred, train, k_dup_tol=1e-9):
    """Fraction of predicted cells that are exact copies of a training cell."""
    d = ((pred[:, None, :] - train[None]) ** 2).sum(2).min(1)
    return float(np.mean(d <= k_dup_tol))


def mean_nn_distance(a, b):
    return float(np.sqrt(((a[:, None, :] - b[None]) ** 2).sum(2).min(1)).mean())


def check_rare_types(pred_labels, truth_labels, k, rare_below=0.05):
    ft = np.bincount(truth_labels, minlength=k) / truth_labels.size
    fp = np.bincount(pred_labels, minlength=k) / pred_labels.size
    rare = ft < rare_below
    return {"tv_distance": float(0.5 * np.abs(fp - ft).sum()),
            "rare_types": int(rare.sum()),
            "rare_mass_truth": float(ft[rare].sum()), "rare_mass_pred": float(fp[rare].sum())}


def check_correlation_structure(pred, truth):
    """Mean absolute difference of the gene-gene correlation matrices."""
    cp, ct = np.corrcoef(pred.T), np.corrcoef(truth.T)
    iu = np.triu_indices_from(cp, 1)
    return float(np.mean(np.abs(cp[iu] - ct[iu])))


# ---- demos -----------------------------------------------------------------

def demo_mean_collapse(rng):
    X, lab, _ = make_population(rng)
    truth, pred_ok, lab_ok = X[:600], X[600:], lab[600:]
    collapsed = pred_ok.copy()
    for t in np.unique(lab_ok):
        collapsed[lab_ok == t] = pred_ok[lab_ok == t].mean(0)
    return {"good": {"mean_error": _r(check_mean_error(pred_ok, truth)),
                     "spread_ratio": _r(check_spread(pred_ok, truth))},
            "collapsed": {"mean_error": _r(check_mean_error(collapsed, truth)),
                          "spread_ratio": _r(check_spread(collapsed, truth))}}


def demo_in_sample(rng):
    X, _, _ = make_population(rng, n=900)
    train, fresh = X[:450], X[450:]
    pred = train[rng.integers(0, 450, 450)]  # "model" = resample training cells
    return {"nn_distance_vs_training_cells": _r(mean_nn_distance(pred, train)),
            "nn_distance_vs_fresh_cells_same_stage": _r(mean_nn_distance(pred, fresh)),
            "fraction_exact_training_copies": _r(check_memorisation(pred, train))}


def demo_rare_types(rng, gamma=3.0):
    k = 4
    _, truth_labels, _ = make_population(rng)
    f = np.bincount(truth_labels, minlength=k) / truth_labels.size
    sharp = f ** gamma / np.sum(f ** gamma)
    pred_labels = rng.choice(k, truth_labels.size, p=sharp)
    honest = rng.choice(k, truth_labels.size, p=f)
    return {"honest_sampling": {k2: (v if isinstance(v, int) else _r(v)) for k2, v in check_rare_types(honest, truth_labels, k).items()},
            "over_confident_gamma3": {k2: (v if isinstance(v, int) else _r(v)) for k2, v in check_rare_types(pred_labels, truth_labels, k).items()}}


def demo_independent_genes(rng):
    X, _, _ = make_population(rng)
    truth, pred = X[:600], X[600:]
    indep = np.column_stack([rng.permutation(pred[:, j]) for j in range(pred.shape[1])])
    return {"good": {"corr_structure_error": _r(check_correlation_structure(pred, truth)),
                     "spread_ratio": _r(check_spread(pred, truth))},
            "independent_genes": {"corr_structure_error": _r(check_correlation_structure(indep, truth)),
                                  "spread_ratio": _r(check_spread(indep, truth)),
                                  "marginals_identical_to_good": bool(np.allclose(np.sort(indep, 0), np.sort(pred, 0)))}}


CATALOGUE = [
    ("mean_collapse", "Averaging cells (type means, kNN smoothing, ensembling by averaging) keeps the mean and erases within-type spread.",
     "check_spread(pred, truth) well below 1", demo_mean_collapse),
    ("in_sample_scoring", "Scoring a model on the cells it was built from rewards memorisation.",
     "score only against cells the model never saw; check_memorisation(pred, train)", demo_in_sample),
    ("rare_type_loss", "Sharpening or argmax-style composition removes small populations.",
     "check_rare_types(pred_labels, truth_labels, k)", demo_rare_types),
    ("independent_genes", "Sampling each gene from its own marginal keeps every per-gene distribution but destroys cell identity.",
     "check_correlation_structure(pred, truth)", demo_independent_genes),
]


def run(seed):
    out = []
    for i, (name, what, check, demo) in enumerate(CATALOGUE):
        out.append({"mistake": name, "what_happens": what, "check": check,
                    "demo": demo(np.random.default_rng(seed * 31 + i))})
    return {"seed": seed, "catalogue": out}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
