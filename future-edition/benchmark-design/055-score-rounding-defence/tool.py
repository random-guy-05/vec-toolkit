"""Score rounding as a defence: how many decimals, and why a floor clip is also needed.

Metric: s(x) = a - b||x - t||^2 with hidden t (see item 045). With rounding to d decimals
the attacker's least-squares recovery of t gets an error floor, but the error scales like
rounding_step / (2 b |x|): probes far from t amplify the signal and defeat rounding.
Clipping reported scores at a floor (here 0) caps that amplification. The cost of
rounding for honest teams is measured as ties and Kendall tau loss among close teams.
"""
import argparse
import json

import numpy as np


def reported(x, t, decimals, a=100.0, b=1.0, floor=None):
    s = a - b * float(((x - t) ** 2).sum())
    if floor is not None:
        s = max(s, floor)
    return round(s, decimals)


def recover(X, s, b=1.0):
    A = np.hstack([2 * b * X, np.ones((len(X), 1))])
    sol, *_ = np.linalg.lstsq(A, s + b * (X ** 2).sum(1), rcond=None)
    return sol[:-1]


def attack_rmse(t, decimals, scale, k, rng, floor=None):
    X = rng.normal(0, scale, (k, t.size))
    s = np.array([reported(x, t, decimals, floor=floor) for x in X])
    return float(np.sqrt(np.mean((recover(X, s) - t) ** 2)))


def kendall_tau(a, b):
    i, j = np.triu_indices(len(a), 1)
    sa, sb = np.sign(a[i] - a[j]), np.sign(b[i] - b[j])
    n0 = len(i); ta, tb = (sa == 0).sum(), (sb == 0).sum()
    den = np.sqrt((n0 - ta) * (n0 - tb))
    return float((sa * sb).sum() / den) if den > 0 else 0.0


def honest_cost(decimals, rng, n_teams=30, q=5, reps=50):
    taus, ties = [], []
    for _ in range(reps):
        t = rng.normal(size=q)
        X = t + rng.normal(0, 0.3, (n_teams, q))                 # close honest teams
        exact = np.array([reported(x, t, 12) for x in X])
        shown = np.round(exact, decimals)
        taus.append(kendall_tau(shown, exact))
        i, j = np.triu_indices(n_teams, 1)
        ties.append(float((shown[i] == shown[j]).mean()))
    return float(np.mean(taus)), float(np.mean(ties))


def run_demo(seed, q=5, k=30, reps=20):
    rng = np.random.default_rng(seed)
    rows = {}
    for d in (6, 3, 2, 1, 0):
        r = {}
        for scale in (1.0, 30.0):
            r[f"attack_rmse_probe_scale_{scale:g}"] = round(float(np.mean(
                [attack_rmse(rng.normal(size=q), d, scale, k, rng) for _ in range(reps)])), 6)
        r["attack_rmse_probe_scale_30_with_floor0"] = round(float(np.mean(
            [attack_rmse(rng.normal(size=q), d, 30.0, k, rng, floor=0.0) for _ in range(reps)])), 4)
        tau, tie = honest_cost(d, rng)
        r["honest_rank_tau"] = round(tau, 4); r["honest_tied_pairs"] = round(tie, 4)
        rows[f"decimals={d}"] = r
    return {"hidden_dims": q, "probes": k, "prior_rmse": 1.0, "by_decimals": rows}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
