"""Toolkit 005: choose between candidate files by their expected score over an ensemble of
plausible truths, instead of their score against one proxy truth.

The hidden truth is uncertain (tempo, composition, geometry). A single local proxy truth is
one guess; files that commit to that guess look best on it and lose when the guess is off.
Scoring every candidate against K plausible truths gives an expected score, a spread, and a
worst case, and the choice by expected score has lower regret.
"""
import argparse
import json

import numpy as np


def _clean(o, nd=4):
    if isinstance(o, dict):
        return {k: _clean(v, nd) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v, nd) for v in o]
    if isinstance(o, np.ndarray):
        return _clean(o.tolist(), nd)
    if isinstance(o, (bool, np.bool_)):
        return bool(o)
    if isinstance(o, (int, np.integer)):
        return int(o)
    if isinstance(o, (float, np.floating)):
        return round(float(o), nd)
    return o


def skill(candidate, truth, floor):
    """Illustrative skill: 100 at the truth, 50 at the floor file, linear in squared error."""
    e = np.sum((candidate - truth) ** 2)
    f = np.sum((floor - truth) ** 2)
    return 100.0 - 50.0 * e / f


def score_matrix(candidates, truths, floor):
    """S[j, k] = skill of candidate j against plausible truth k."""
    return np.array([[skill(c, t, floor) for t in truths] for c in candidates])


def ensemble_summary(S):
    return {"mean": S.mean(1), "sd": S.std(1, ddof=1) if S.shape[1] > 1 else np.zeros(len(S)),
            "worst": S.min(1), "p10": np.quantile(S, 0.1, axis=1)}


def choose(S, rule="mean"):
    """Index of the chosen candidate. rule: mean | worst | single (truth 0 only)."""
    if rule == "mean":
        return int(np.argmax(S.mean(1)))
    if rule == "worst":
        return int(np.argmax(S.min(1)))
    if rule == "single":
        return int(np.argmax(S[:, 0]))
    raise ValueError(rule)


class World:
    """Truth = centre + s * tempo_direction + idiosyncratic noise, s ~ U(-1, 1) unknown.
    The floor file (a naive baseline) sits off-axis at distance 2 |direction| from the centre."""

    def __init__(self, rng, genes=60):
        self.rng = rng
        self.centre = rng.normal(0, 1, genes)
        d = rng.normal(0, 1, genes)
        d /= np.linalg.norm(d)
        o = rng.normal(0, 1, genes)
        o -= (o @ d) * d
        o /= np.linalg.norm(o)
        norm = 0.6 * np.sqrt(genes)
        self.direction = norm * d
        self.floor = self.centre + 2.0 * norm * o
        self.genes = genes

    def truth(self, s=None):
        s = self.rng.uniform(-1, 1) if s is None else s
        return self.centre + s * self.direction + self.rng.normal(0, 0.15, self.genes)

    def candidates(self, positions=(-0.8, -0.4, 0.0, 0.4, 0.8), noise=0.25):
        return [self.centre + p * self.direction + self.rng.normal(0, noise, self.genes) for p in positions]


def regret_simulation(rng, reps=300, k_truths=8):
    reg = {"mean": [], "worst": [], "single": []}
    for _ in range(reps):
        w = World(rng)
        cands = w.candidates()
        S = score_matrix(cands, [w.truth() for _ in range(k_truths)], w.floor)
        actual = w.truth()
        real = np.array([skill(c, actual, w.floor) for c in cands])
        for rule in reg:
            reg[rule].append(real.max() - real[choose(S, rule)])
    return {r: float(np.mean(v)) for r, v in reg.items()}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    args = p.parse_args(argv)
    rng = np.random.default_rng(args.seed)
    w = World(rng)
    cands = w.candidates()
    S = score_matrix(cands, [w.truth() for _ in range(8)], w.floor)
    summ = ensemble_summary(S)
    example = [{"candidate_tempo_position": pos, "score_vs_truth0": S[j, 0], "ensemble_mean": summ["mean"][j],
                "ensemble_sd": summ["sd"][j], "ensemble_worst": summ["worst"][j]}
               for j, pos in enumerate((-0.8, -0.4, 0.0, 0.4, 0.8))]
    res = {"seed": args.seed, "example_8_truths": example,
           "chosen": {r: choose(S, r) for r in ("single", "mean", "worst")},
           "mean_regret_over_300_worlds": regret_simulation(rng)}
    print(json.dumps(_clean(res), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
