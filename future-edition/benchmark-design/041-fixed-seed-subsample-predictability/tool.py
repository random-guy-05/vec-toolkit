"""Fixed-seed subsampling makes the scored subset predictable (synthetic demo).

A scorer that scores m of n submitted rows chosen by np.random.default_rng(FIXED)
tells every participant exactly which rows count. The rest are "free rows" that can
hold anything. A secret, submission-dependent salt removes the predictability while
keeping each evaluation reproducible for the organiser.
"""
import argparse
import hashlib
import json

import numpy as np


def scored_indices(n_rows, m, seed):
    """Rows a subsampling scorer would score, given its RNG seed."""
    rng = np.random.default_rng(seed)
    return np.sort(rng.choice(n_rows, size=min(m, n_rows), replace=False))


def salted_seed(secret, submission):
    """Organiser-side seed: sha256(secret || submission bytes). Reproducible, not predictable."""
    h = hashlib.sha256(bytes(secret) + np.ascontiguousarray(submission).tobytes()).digest()
    return int.from_bytes(h[:8], "little")


def _mean_dist(a, b):
    d2 = (a * a).sum(1)[:, None] + (b * b).sum(1)[None, :] - 2.0 * a @ b.T
    return float(np.sqrt(np.maximum(d2, 0.0)).mean())


def energy_distance(x, y):
    """Plug-in energy distance 2E|X-Y| - E|X-X'| - E|Y-Y'| (lower is better)."""
    return 2.0 * _mean_dist(x, y) - _mean_dist(x, x) - _mean_dist(y, y)


def sample_cells(rng, n, d=6, centers=None):
    if centers is None:
        centers = np.array([[0.0] * d, [3.0] + [0.0] * (d - 1), [0.0, 3.0] + [0.0] * (d - 2)])
    lab = rng.integers(0, len(centers), n)
    return centers[lab] + rng.normal(size=(n, d))


def subsample_score(sub, truth, m, seed):
    idx = scored_indices(len(sub), m, seed)
    return energy_distance(sub[idx], truth)


def run_demo(seed, n_rows=2000, m=400, n_truth=600):
    rng = np.random.default_rng(seed)
    truth = sample_cells(rng, n_truth)
    honest = sample_cells(rng, n_rows)
    fixed_seed = 0
    known = scored_indices(n_rows, m, fixed_seed)          # what anyone can compute
    attack = np.zeros_like(honest)                          # junk everywhere ...
    attack[known] = honest[known]                           # ... except predicted scored rows
    secret = rng.bytes(32)                                  # organiser secret, never published

    def salted(sub):
        return subsample_score(sub, truth, m, salted_seed(secret, sub))

    hit_fixed = float(np.isin(scored_indices(n_rows, m, fixed_seed), known).mean())
    hit_salted = float(np.isin(scored_indices(n_rows, m, salted_seed(secret, attack)), known).mean())
    res = {
        "n_rows": n_rows, "m_scored": m, "free_row_fraction": round(1 - m / n_rows, 4),
        "attack_junk_row_fraction": round(1 - m / n_rows, 4),
        "fixed_seed_policy": {
            "honest_energy": round(subsample_score(honest, truth, m, fixed_seed), 6),
            "attack_energy": round(subsample_score(attack, truth, m, fixed_seed), 6),
            "predicted_rows_hit_rate": round(hit_fixed, 4),
        },
        "salted_seed_policy": {
            "honest_energy": round(salted(honest), 6),
            "attack_energy": round(salted(attack), 6),
            "predicted_rows_hit_rate": round(hit_salted, 4),
        },
        "score_all_rows_policy": {
            "honest_energy": round(energy_distance(honest, truth), 6),
            "attack_energy": round(energy_distance(attack, truth), 6),
        },
    }
    res["verdict"] = ("fixed seed: attack scores identically to honest; salted or all-rows "
                      "scoring exposes the junk rows")
    return res


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
