"""Choosing the public/private split of a fixed truth budget.

Each team tries V variants with slightly different true accuracy and keeps the one with
the best public score; the final board ranks the chosen variants on the private part.
A larger public part gives better feedback (less selection regret, less optimism) but a
smaller private part ranks teams less reliably. The tool tabulates the trade-off.
"""
import argparse
import json

import numpy as np


def kendall_tau(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    i, j = np.triu_indices(len(a), 1)
    sa, sb = np.sign(a[i] - a[j]), np.sign(b[i] - b[j])
    n0 = len(i); ta, tb = (sa == 0).sum(), (sb == 0).sum()
    den = np.sqrt((n0 - ta) * (n0 - tb))
    return float((sa * sb).sum() / den) if den > 0 else 0.0


def simulate(rng, n_units, n_teams, n_variants, fracs):
    q_team = 0.62 + rng.uniform(0.0, 0.04, n_teams)
    q = np.clip(q_team[:, None] + rng.normal(0, 0.01, (n_teams, n_variants)), 0, 1)
    correct = rng.random((n_teams, n_variants, n_units)) < q[..., None]
    out = {}
    for f in fracs:
        npub = int(round(f * n_units))
        pub = correct[..., :npub].mean(-1)
        priv = correct[..., npub:].mean(-1)
        pick = pub.argmax(1)
        t = np.arange(n_teams)
        q_pick = q[t, pick]
        out[f] = (float((pub[t, pick] - q_pick).mean()),           # optimism of public score
                  float((q.max(1) - q_pick).mean()),               # selection regret
                  kendall_tau(priv[t, pick], q_pick))              # private ranking reliability
    return out


def run_demo(seed, n_units=2000, n_teams=20, n_variants=10, reps=30,
             fracs=(0.1, 0.2, 0.3, 0.5, 0.7, 0.9)):
    rng = np.random.default_rng(seed)
    acc = {f: [] for f in fracs}
    for _ in range(reps):
        for f, v in simulate(rng, n_units, n_teams, n_variants, fracs).items():
            acc[f].append(v)
    table = {}
    for f in fracs:
        m = np.mean(acc[f], axis=0)
        table[str(f)] = {"public_optimism": round(m[0], 5), "selection_regret": round(m[1], 5),
                         "private_rank_tau": round(m[2], 4)}
    best = max(fracs, key=lambda f: np.mean(acc[f], axis=0)[2] - 50 * np.mean(acc[f], axis=0)[1])
    return {"truth_units": n_units, "teams": n_teams, "variants_per_team": n_variants, "reps": reps,
            "by_public_fraction": table,
            "example_choice_tau_minus_50x_regret": best}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
