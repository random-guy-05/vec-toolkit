#!/usr/bin/env python3
"""Toolkit 068: shared recipe or shared account? What public rows can and cannot tell.

Four ways two board rows can be related, simulated on a synthetic board:
  independent        - different recipes;
  recipe, new seed   - same public recipe, different random seed (cell sampling etc.);
  recipe, same seed  - same recipe and a deterministic pipeline (fixed seed);
  one file           - the same output file uploaded from two accounts.
For each pair the item reports what the board exposes: exact ties, tie evidence bits,
profile cosine (metric values centred by the board median and scaled by MAD), and
max |difference|. The last two scenarios produce identical observables, so exact-tie
flags are evidence of a shared *output*, never proof of a shared account.
"""
import argparse
import json
import math

import numpy as np

METRICS = ("dir", "mmd", "vario", "dice", "nbhd", "corr")


def recipe_output(recipe, seed):
    """Deterministic: same (recipe, seed) -> identical row, like a seeded pipeline."""
    r = np.random.default_rng([int(recipe[0]), seed])
    return np.round(recipe[1] + r.normal(0.0, 0.8, len(METRICS)), 4)


def make_recipe(rng, rid):
    return (rid, rng.normal(65, 3) + rng.normal(0, 4, len(METRICS)))


def scenario_rows(seed, n_background=60):
    rng = np.random.default_rng(seed)
    board = [recipe_output(make_recipe(rng, 1000 + i), i) for i in range(n_background)]
    shared = make_recipe(rng, 1)
    other = make_recipe(rng, 2)
    pairs = {
        "independent": (recipe_output(shared, 11), recipe_output(other, 12)),
        "recipe_new_seed": (recipe_output(shared, 21), recipe_output(shared, 22)),
        "recipe_same_seed": (recipe_output(shared, 0), recipe_output(shared, 0)),
        "one_file_two_accounts": None,
    }
    one = recipe_output(shared, 31)
    pairs["one_file_two_accounts"] = (one, one.copy())
    return np.array(board), pairs


def profile(row, board):
    med = np.median(board, axis=0)
    mad = 1.4826 * np.median(np.abs(board - med), axis=0)
    return (row - med) / mad


def cosine(a, b):
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


def observables(a, b, board):
    allrows = np.vstack([board, a, b])
    n = len(allrows)
    ties = a == b
    bits = sum(math.log2(n / int(np.sum(allrows[:, m] == a[m]))) for m in np.where(ties)[0])
    return {"exact_ties": int(ties.sum()), "tie_bits": round(float(bits), 2),
            "profile_cosine": round(cosine(profile(a, board), profile(b, board)), 4),
            "max_abs_diff": round(float(np.max(np.abs(a - b))), 4)}


def run(seed=7, reps=200):
    board, pairs = scenario_rows(seed)
    obs = {k: observables(a, b, board) for k, (a, b) in pairs.items()}
    rng = np.random.default_rng(seed + 1)
    cos_ind, cos_rec = [], []
    for r in range(reps):
        ra, rb = make_recipe(rng, 5000 + 2 * r), make_recipe(rng, 5001 + 2 * r)
        cos_ind.append(cosine(profile(recipe_output(ra, 1), board), profile(recipe_output(rb, 2), board)))
        cos_rec.append(cosine(profile(recipe_output(ra, 1), board), profile(recipe_output(ra, 2), board)))
    same = obs["recipe_same_seed"] == obs["one_file_two_accounts"]
    return {"seed": seed, "n_background_rows": len(board), "scenarios": obs,
            "same_seed_recipe_indistinguishable_from_one_file": same,
            "profile_cosine_over_%d_pairs" % reps: {
                "independent_median": round(float(np.median(cos_ind)), 3),
                "recipe_new_seed_median": round(float(np.median(cos_rec)), 3),
                "independent_q95": round(float(np.quantile(cos_ind, .95)), 3),
                "recipe_new_seed_q05": round(float(np.quantile(cos_rec, .05)), 3)}}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
