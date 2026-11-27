"""Toolkit 154: the accept-if-better ratchet. Iterative tuning on a noisy evaluation.

"Try a tweak, keep it if the score went up" compares a fresh noisy score with
the best noisy score seen so far. The stored best is a maximum of noisy
draws, so it is biased upward, and the loop keeps tweaks for their luck
rather than their quality. Reported gains regress when re-measured, and the
true quality can even fall. Re-evaluating the incumbent on every step,
averaging repeats, or requiring a margin fixes most of this.
"""
import argparse
import json
import math

import numpy as np


def simulate_tuning(rng, policy="naive_ratchet", n_iter=40, noise_sd=0.5, prop_mean=-0.05,
                    prop_sd=0.15, repeats=4, margin_sd=1.0):
    """One tuning run. Returns (reported_gain, true_gain, evaluations_used).

    Each proposal changes true quality by N(prop_mean, prop_sd) (most tweaks
    are slightly harmful). An evaluation returns quality + N(0, noise_sd).
    Policies:
      naive_ratchet         accept if eval(candidate) > best eval so far
      reevaluate_incumbent  accept if eval(candidate) > fresh eval(incumbent)
      margin                as reevaluate, but require a gap > margin_sd * noise_sd * sqrt(2)
      averaged              compare means of `repeats` evals of each
    reported_gain = last accepted evaluation - first evaluation of the start point.
    """
    q = 0.0
    ev = lambda qq, k=1: qq + rng.normal(0, noise_sd, k).mean()
    first = ev(q)
    best_seen, last_accepted, used = first, first, 1
    for _ in range(n_iter):
        cand = q + rng.normal(prop_mean, prop_sd)
        if policy == "naive_ratchet":
            s = ev(cand)
            used += 1
            if s > best_seen:
                q, best_seen, last_accepted = cand, s, s
        elif policy in ("reevaluate_incumbent", "margin"):
            s, s_inc = ev(cand), ev(q)
            used += 2
            gap = margin_sd * noise_sd * math.sqrt(2) if policy == "margin" else 0.0
            if s - s_inc > gap:
                q, last_accepted = cand, s
        elif policy == "averaged":
            s, s_inc = ev(cand, repeats), ev(q, repeats)
            used += 2 * repeats
            if s > s_inc:
                q, last_accepted = cand, s
        else:
            raise ValueError(policy)
    return last_accepted - first, q, used


POLICIES = ("naive_ratchet", "reevaluate_incumbent", "margin", "averaged")


def summarise(rng, policy, runs=300, **kw):
    res = np.array([simulate_tuning(rng, policy, **kw) for _ in range(runs)])
    return {"mean_reported_gain": float(res[:, 0].mean()), "mean_true_gain": float(res[:, 1].mean()),
            "overstatement": float((res[:, 0] - res[:, 1]).mean()),
            "p_true_gain_negative": float(np.mean(res[:, 1] < 0)), "evals_per_run": float(res[:, 2].mean())}


def demo(seed=7):
    rng = np.random.default_rng(seed)
    out = {"setting": {"iterations": 40, "eval_noise_sd": 0.5, "proposal_effect": "N(-0.05, 0.15)", "runs": 300},
           "policies": {}}
    for p in POLICIES:
        out["policies"][p] = {k: round(v, 4) for k, v in summarise(rng, p).items()}
    out["good_proposals_mean_+0.05"] = {
        p: {k: round(v, 4) for k, v in summarise(rng, p, prop_mean=0.05).items()
            if k in ("mean_reported_gain", "mean_true_gain")} for p in POLICIES}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
