"""Sanity suite: degenerate submissions a scorer must not reward.

Runs fixed degenerate files (truth copy, previous-stage copy, constant mean cell, gene-
permuted truth, one repeated cell, unrelated noise) through any scorer and checks each
against an expected skill band. Demo: a mean-profile correlation scorer gives a zero-
spread constant file a near-perfect skill; a distributional (energy) scorer does not.
"""
import argparse
import json

import numpy as np


def _mean_dist(a, b):
    d2 = (a * a).sum(1)[:, None] + (b * b).sum(1)[None, :] - 2.0 * a @ b.T
    return float(np.sqrt(np.maximum(d2, 0.0)).mean())


def energy_distance(x, y):
    return 2.0 * _mean_dist(x, y) - _mean_dist(x, x) - _mean_dist(y, y)


def mean_corr_distance(x, y):
    return float(1.0 - np.corrcoef(x.mean(0), y.mean(0))[0, 1])


SCORERS = {"mean_profile_correlation": mean_corr_distance, "energy_distance": energy_distance}

# (name, lowest allowed skill, highest allowed skill)
EXPECTATIONS = [
    ("truth_copy", 95.0, None),
    ("previous_stage_copy", 45.0, 55.0),
    ("constant_truth_mean", None, 75.0),
    ("gene_permuted_truth", None, 55.0),
    ("single_cell_repeated", None, 55.0),
    ("unrelated_noise", None, 50.0),
]


def make_world(rng, n=400, d=20):
    centers = rng.normal(0, 2.0, (3, d)) + 3.0
    truth = centers[rng.choice(3, n, p=[0.5, 0.3, 0.2])] + rng.normal(size=(n, d))
    prev_centers = centers + rng.normal(0, 0.8, centers.shape)
    prev = prev_centers[rng.choice(3, n, p=[0.3, 0.3, 0.4])] + rng.normal(size=(n, d))
    return truth, prev


def degenerates(truth, prev, rng):
    n, d = truth.shape
    return {
        "truth_copy": truth.copy(),
        "previous_stage_copy": prev,
        "constant_truth_mean": np.tile(truth.mean(0), (n, 1)),
        "gene_permuted_truth": truth[:, rng.permutation(d)],
        "single_cell_repeated": np.tile(truth[rng.integers(n)], (n, 1)),
        "unrelated_noise": rng.normal(size=(n, d)),
    }


def run_suite(scorer, truth, prev, rng):
    idx = rng.permutation(len(truth)); h = len(idx) // 2
    ceil = scorer(truth[idx[:h]], truth[idx[h:]])
    floor = scorer(prev, truth)
    subs = degenerates(truth, prev, rng)
    rows, flags = {}, []
    for name, lo, hi in EXPECTATIONS:
        sk = 50.0 + 50.0 * (floor - scorer(subs[name], truth)) / (floor - ceil)
        ok = (lo is None or sk >= lo) and (hi is None or sk <= hi)
        rows[name] = round(float(sk), 2)
        if not ok:
            flags.append(name)
    return rows, flags


def run_demo(seed):
    rng = np.random.default_rng(seed)
    truth, prev = make_world(rng)
    out = {"expected_bands": {n: [lo, hi] for n, lo, hi in EXPECTATIONS}}
    for name, sc in SCORERS.items():
        rows, flags = run_suite(sc, truth, prev, rng)
        out[name] = {"skill": rows, "flagged": flags}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
