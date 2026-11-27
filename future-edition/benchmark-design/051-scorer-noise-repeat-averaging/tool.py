"""Scorer noise from random subsampling: how many repeats, and common random numbers.

A scorer that evaluates m random cells per submission (as recommended once the seed is
secret) adds evaluation noise. The tool measures score SD for several m and K (average
of K independent subsamples), the probability that two submissions with a small true gap
swap order, and the variance reduction from using the same truth subsample for every
submission within an evaluation round (common random numbers).
"""
import argparse
import json

import numpy as np


def _mean_dist(a, b):
    d2 = (a * a).sum(1)[:, None] + (b * b).sum(1)[None, :] - 2.0 * a @ b.T
    return float(np.sqrt(np.maximum(d2, 0.0)).mean())


def energy_distance(x, y):
    return 2.0 * _mean_dist(x, y) - _mean_dist(x, x) - _mean_dist(y, y)


def evaluate(sub, truth, m, K, rng, truth_idx=None):
    vals = []
    for k in range(K):
        ti = truth_idx[k] if truth_idx is not None else rng.choice(len(truth), m, replace=False)
        vals.append(energy_distance(sub[rng.choice(len(sub), m, replace=False)], truth[ti]))
    return float(np.mean(vals))


def run_demo(seed, n=3000, d=6, ms=(100, 300), Ks=(1, 4, 16), reps=24, shift_a=0.10, shift_b=0.20):
    rng = np.random.default_rng(seed)
    truth = rng.normal(size=(n, d))
    sub_a = rng.normal(size=(n, d)); sub_a[:, 0] += shift_a     # better
    sub_b = rng.normal(size=(n, d)); sub_b[:, 0] += shift_b     # worse
    table = {}
    for m in ms:
        for K in Ks:
            ind_a, ind_b, crn_d = [], [], []
            for _ in range(reps):
                ind_a.append(evaluate(sub_a, truth, m, K, rng))
                ind_b.append(evaluate(sub_b, truth, m, K, rng))
                shared = [rng.choice(n, m, replace=False) for _ in range(K)]
                crn_d.append(evaluate(sub_b, truth, m, K, rng, shared) - evaluate(sub_a, truth, m, K, rng, shared))
            ind_a, ind_b, crn_d = map(np.array, (ind_a, ind_b, crn_d))
            diff = ind_b - ind_a
            table[f"m={m},K={K}"] = {
                "score_sd": round(float(ind_a.std(ddof=1)), 5),
                "diff_sd_independent_truth": round(float(diff.std(ddof=1)), 5),
                "diff_sd_common_truth": round(float(crn_d.std(ddof=1)), 5),
                "p_order_swap_independent": round(float((diff < 0).mean()), 3),
                "p_order_swap_common": round(float((crn_d < 0).mean()), 3)}
    return {"true_shift_a": shift_a, "true_shift_b": shift_b, "reps": reps,
            "full_data_energy_a": round(energy_distance(sub_a[:1000], truth[:1000]), 5),
            "full_data_energy_b": round(energy_distance(sub_b[:1000], truth[:1000]), 5),
            "by_setting": table}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
