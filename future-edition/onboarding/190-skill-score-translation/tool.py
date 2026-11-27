"""Toolkit 190: translating a 50-100 skill score back into raw-metric terms.

Many benchmark scores map a raw metric linearly so that a reference floor
scores 50 and the split-half ceiling scores 100:

    skill = 50 + 50 * (raw - floor) / (ceiling - floor)

This works whether lower or higher raw values are better (the sign of
ceiling - floor handles it). The tool inverts the map, shows how much raw
improvement one skill point costs on metrics with different floor-ceiling
gaps, and demonstrates with a toy that a prediction can land above 100,
because the split-half ceiling is a noisy reference, not a hard maximum.
Whether the official scorer clips, and how it defines floors and ceilings,
is set by the organisers (see the site and veckit).
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def skill(raw, floor, ceiling):
    return 50.0 + 50.0 * (np.asarray(raw, float) - floor) / (ceiling - floor)


def raw_from_skill(s, floor, ceiling):
    return floor + (np.asarray(s, float) - 50.0) * (ceiling - floor) / 50.0


def raw_per_point(floor, ceiling):
    """Raw change that buys +1 skill point (signed)."""
    return (ceiling - floor) / 50.0


def toy_above_ceiling(rng, n_truth=400, n_pred=1600, g=20):
    """Split-half ceiling vs a large, unbiased prediction scored against the full truth.

    Distance = RMS difference of per-gene means. Ceiling here = distance
    between the two truth halves (each half has n_truth/2 cells), while the
    floor and the prediction are compared with the full truth. That size
    mismatch is one simple way a prediction can beat the ceiling.
    """
    pop_mu = rng.normal(0, 1, g)
    truth = rng.normal(pop_mu, 1.0, (n_truth, g))
    idx = rng.permutation(n_truth)
    a, b = truth[idx[: n_truth // 2]], truth[idx[n_truth // 2:]]
    dist = lambda x, y: float(np.sqrt(np.mean((x.mean(0) - y.mean(0)) ** 2)))
    ceiling = dist(a, b)
    floor = dist(rng.normal(pop_mu + 0.5, 1.0, (n_pred, g)), truth)  # biased baseline
    pred = rng.normal(pop_mu, 1.0, (n_pred, g))
    d_pred = dist(pred, truth)
    return {"floor_raw": _r(floor), "ceiling_raw": _r(ceiling), "unbiased_pred_raw": _r(d_pred),
            "unbiased_pred_skill": _r(skill(d_pred, floor, ceiling), 2)}


METRICS = {  # invented floors/ceilings for three toy metrics
    "toy_distance_A (lower better)": (0.80, 0.20),
    "toy_distance_B (lower better)": (0.30, 0.25),
    "toy_similarity_C (higher better)": (0.40, 0.90),
}


def run(seed):
    rng = np.random.default_rng(seed)
    rows = {}
    for name, (fl, ce) in METRICS.items():
        raw = float(raw_from_skill(rng.uniform(60, 85), fl, ce))
        s = float(skill(raw, fl, ce))
        rows[name] = {"floor": fl, "ceiling": ce, "example_raw": _r(raw), "skill": _r(s, 2),
                      "raw_change_per_skill_point": _r(raw_per_point(fl, ce), 5),
                      "raw_needed_for_skill_75": _r(raw_from_skill(75, fl, ce)),
                      "raw_needed_for_skill_90": _r(raw_from_skill(90, fl, ce))}
    mean_skill = float(np.mean([v["skill"] for v in rows.values()]))
    above = [toy_above_ceiling(np.random.default_rng(seed * 10 + k)) for k in range(20)]
    return {"seed": seed, "metrics": rows, "mean_skill_of_example_row": _r(mean_skill, 2),
            "toy_above_ceiling_example": above[0],
            "toy_above_ceiling_fraction_over_100_in_20_draws":
                _r(np.mean([a["unbiased_pred_skill"] > 100 for a in above]), 2)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
