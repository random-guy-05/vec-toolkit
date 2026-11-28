"""Methods Kit 139. Pathway-footprint activity scores for perturbations."""

import argparse
import json

import numpy as np


def footprint_scores(effect, weights):
    effect, weights = np.asarray(effect, float), np.asarray(weights, float)
    norm = np.linalg.norm(weights, axis=1)
    if effect.shape != weights.shape[1:] or np.any(norm == 0):
        raise ValueError("use matching genes and a nonzero footprint for each pathway")
    return (weights @ effect) / norm


def permutation_pvalues(effect, weights, strata, rng, draws=399):
    effect, strata = np.asarray(effect, float), np.asarray(strata)
    if strata.shape != effect.shape or draws < 1:
        raise ValueError("supply one stratum per effect and at least one draw")
    observed = footprint_scores(effect, weights)
    hit = np.ones(len(observed), dtype=int)
    groups = [np.flatnonzero(strata == label) for label in np.unique(strata)]
    for _ in range(draws):
        permuted = effect.copy()
        for group in groups:
            permuted[group] = effect[rng.permutation(group)]
        null = footprint_scores(permuted, weights)
        hit += np.abs(null) >= np.abs(observed) - 1e-12
    return observed, hit / (draws + 1)


def run_demo(seed):
    rng = np.random.default_rng(seed)
    strata = np.repeat(np.arange(4), 30)
    footprints = np.zeros((3, len(strata)))
    for row, genes in zip(footprints, rng.permutation(len(strata)).reshape(3, -1)):
        row[genes[:16]] = np.tile([-1, 1], 8)
    effect = strata / 2 + rng.normal(0, 0.5, len(strata)) + 1.8 * footprints[0]
    score, p = permutation_pvalues(effect, footprints, strata, rng)
    return {"signed_scores": score.round(4).tolist(),
            "two_sided_permutation_p_values": p.round(4).tolist()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    print(json.dumps(run_demo(parser.parse_args().seed), indent=2, allow_nan=False))
