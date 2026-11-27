"""Lattice-valued (k/n) metrics: exact ties, a decodable truth-set size, one-flip probes.

Synthetic DE-overlap style metric: score = |called ∩ truth| / |truth|. Every score is a
multiple of 1/n, so a public board reveals n, ties are common, and flipping one gene
moves the score by exactly 1/n or 0, which reveals that gene's membership.
"""
import argparse
import json

import numpy as np


def lattice_score(called, truth_set):
    truth_set = np.asarray(truth_set)
    return float(np.isin(truth_set, called).sum()) / len(truth_set)


def weighted_score(called, truth_set, weights):
    """Continuous alternative: effect-size-weighted recall."""
    hit = np.isin(truth_set, called)
    return float(weights[hit].sum() / weights.sum())


def decode_lattice_n(scores, decimals, n_max=1000):
    """Smallest n such that every reported score is k/n up to the reporting rounding."""
    s = np.asarray(scores, dtype=float)
    tol = 0.5 * 10.0 ** (-decimals) + 1e-12
    for n in range(1, n_max + 1):
        if np.all(np.abs(s - np.round(s * n) / n) <= tol):
            return n
    return None


def tie_fraction(scores):
    s = np.asarray(scores)
    i, j = np.triu_indices(len(s), 1)
    return float((s[i] == s[j]).mean())


def run_demo(seed, n_genes=2000, n_teams=30, decimals=4):
    rng = np.random.default_rng(seed)
    n_true = int(rng.integers(30, 120))
    truth = rng.choice(n_genes, n_true, replace=False)
    w = rng.exponential(1.0, n_true)                      # hidden effect sizes
    lat, cont = [], []
    for _ in range(n_teams):
        p = rng.uniform(0.2, 0.7)
        hits = truth[rng.random(n_true) < p]
        others = rng.choice(np.setdiff1d(np.arange(n_genes), truth), 150, replace=False)
        called = np.concatenate([hits, others])
        lat.append(round(lattice_score(called, truth), decimals))
        cont.append(round(weighted_score(called, truth, w), decimals))
    lat, cont = np.array(lat), np.array(cont)
    top = np.sort(lat)[::-1][:5]
    # one-flip probe from a base called set
    base = truth[: n_true // 2]
    member, nonmember = int(truth[-1]), int(np.setdiff1d(np.arange(n_genes), truth)[0])
    s0 = lattice_score(base, truth)
    d_mem = lattice_score(np.append(base, member), truth) - s0
    d_non = lattice_score(np.append(base, nonmember), truth) - s0
    return {
        "true_truth_set_size": n_true,
        "decoded_truth_set_size_from_board": decode_lattice_n(lat, decimals),
        "reported_decimals": decimals,
        "distinct_values_possible": n_true + 1,
        "tied_pair_fraction": {"lattice_k_over_n": round(tie_fraction(lat), 4),
                               "effect_weighted": round(tie_fraction(cont), 4)},
        "top5_has_tie": bool(len(np.unique(top)) < len(top)),
        "one_flip_probe": {"delta_adding_member": round(d_mem, 6),
                           "delta_adding_nonmember": round(d_non, 6),
                           "one_over_n": round(1.0 / n_true, 6)},
        "note": "a continuous metric removes ties but a one-flip probe still reveals membership "
                "(and now effect size); limit reveals to stop probing",
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
