#!/usr/bin/env python3
"""Toolkit 031: DE gene-set overlap: ceilings, chance level and threshold flips.

Illustrative reimplementation; check veckit for the official definition.
A DE set made with a hard effect threshold (|delta| >= 0.25 on the log scale)
is unstable for genes whose true effect sits near the threshold. Even a perfect
model's independent replicate overlaps the truth set imperfectly. Here the set
uses the effect threshold only; the official DE call also requires a
BH-adjusted Mann-Whitney test.
"""
import argparse
import json

import numpy as np


def de_set(delta_hat, thr=0.25):
    return set(np.where(np.abs(delta_hat) >= thr)[0].tolist())


def overlap(pred, truth):
    i = len(pred & truth)
    u = len(pred | truth)
    prec = i / len(pred) if pred else 0.0
    rec = i / len(truth) if truth else 0.0
    f1 = 2 * i / (len(pred) + len(truth)) if (pred or truth) else 1.0
    return {"jaccard": i / u if u else 1.0, "f1": f1, "precision": prec, "recall": rec,
            "size_pred": len(pred), "size_truth": len(truth)}


def chance_jaccard(a, b, g):
    """Jaccard expected for a random set of size a against a fixed set of size b among g genes."""
    e = a * b / g
    return e / (a + b - e)


def simulate(rng, g=500, n_eff=80):
    d = np.zeros(g)
    idx = rng.choice(g, n_eff, replace=False)
    d[idx] = rng.uniform(0.05, 1.0, n_eff) * rng.choice([-1, 1], n_eff)
    return d


def run(seed=7, se=0.08, g=500, reps=100):
    rng = np.random.default_rng(seed)
    d = simulate(rng, g)
    est = lambda scale=1.0: scale * d + rng.normal(0, se, g)
    makers = {"perfect_model_replicate": lambda t: de_set(est()),
              "effects_inflated_x1.3": lambda t: de_set(est(1.3)),
              "effects_shrunk_x0.7": lambda t: de_set(est(0.7)),
              "random_same_size": lambda t: set(rng.choice(g, len(t), replace=False).tolist())}
    acc = {k: [] for k in makers}
    sizes = []
    for _ in range(reps):  # truth set and prediction both re-estimated each draw
        truth = de_set(est())
        sizes.append(len(truth))
        for k, f in makers.items():
            acc[k].append(overlap(f(truth), truth))
    res = {k: {m: round(float(np.mean([o[m] for o in v])), 4) for m in v[0]} for k, v in acc.items()}
    truth = de_set(est())
    hits = np.zeros(g)
    for _ in range(200):
        for j in de_set(est()):
            hits[j] += 1
    p_in = hits / 200
    flippy = (p_in > 0.1) & (p_in < 0.9)
    near = np.abs(np.abs(d) - 0.25) <= 0.1
    return {
        "item": "031-de-set-overlap",
        "seed": seed, "estimation_se": se, "threshold": 0.25,
        "mean_overlap_vs_truth_set_over_draws": res,
        "chance_jaccard_same_size": round(chance_jaccard(int(np.mean(sizes)), int(np.mean(sizes)), g), 4),
        "threshold_flips": {"genes_with_0.1<P(in set)<0.9": int(flippy.sum()),
                            "of_which_true_effect_within_0.1_of_threshold": int((flippy & near).sum())},
        "note": "illustrative reimplementation; check veckit for the official definition",
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
