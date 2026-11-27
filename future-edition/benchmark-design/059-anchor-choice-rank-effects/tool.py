"""Anchor choice in skill mapping sets each metric's effective weight and can flip winners.

Skill = 50 + 50 (raw_floor - raw)/(raw_floor - raw_ceiling). One raw unit is worth
w = 50/(raw_floor - raw_ceiling) skill points, so a strong floor baseline (close to the
ceiling) makes its metric steep and dominant in a summed total. The tool compares totals
under alternative floor anchors and reports winner changes and rank agreement.
"""
import argparse
import json

import numpy as np


def skill(raw, floor, ceil):
    return 50.0 + 50.0 * (floor - np.asarray(raw, float)) / (floor - ceil)


def effective_weight(floor, ceil):
    return 50.0 / (floor - ceil)


def kendall_tau(a, b):
    i, j = np.triu_indices(len(a), 1)
    return float((np.sign(a[i] - a[j]) * np.sign(b[i] - b[j])).sum() / len(i))


def make_teams(rng, n=8):
    """Teams on a trade-off frontier between two raw errors (lower is better)."""
    u = np.linspace(0, 1, n) + rng.normal(0, 0.02, n)
    raw1 = 0.20 + 0.30 * u + rng.normal(0, 0.005, n)          # metric 1 error
    raw2 = 0.20 + 0.30 * (1 - u) + rng.normal(0, 0.005, n)    # metric 2 error
    return raw1, raw2


ANCHOR_SETS = {
    # name: ((floor1, ceil1), (floor2, ceil2))
    "A_metric1_floor_is_strong_baseline": ((0.35, 0.10), (0.60, 0.10)),
    "B_metric2_floor_is_strong_baseline": ((0.60, 0.10), (0.35, 0.10)),
    "C_same_floor_difficulty": ((0.60, 0.10), (0.60, 0.10)),
}


def run_demo(seed):
    rng = np.random.default_rng(seed)
    raw1, raw2 = make_teams(rng)
    totals, out = {}, {}
    for name, ((f1, c1), (f2, c2)) in ANCHOR_SETS.items():
        tot = skill(raw1, f1, c1) + skill(raw2, f2, c2)
        totals[name] = tot
        out[name] = {"weight_ratio_metric1_over_metric2": round(effective_weight(f1, c1) / effective_weight(f2, c2), 3),
                     "winner_team": int(np.argmax(tot)),
                     "totals": [round(float(v), 2) for v in tot]}
    names = list(ANCHOR_SETS)
    taus = {f"{a}|{b}": round(kendall_tau(totals[a], totals[b]), 3)
            for k, a in enumerate(names) for b in names[k + 1:]}
    return {"teams": len(raw1), "raw_metric1": [round(float(v), 3) for v in raw1],
            "raw_metric2": [round(float(v), 3) for v in raw2], "by_anchor_set": out,
            "kendall_tau_between_anchor_sets": taus,
            "winner_changes": len({o["winner_team"] for o in out.values()}) > 1}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
