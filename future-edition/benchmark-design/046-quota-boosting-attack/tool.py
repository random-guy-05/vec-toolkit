"""Submission quota vs leak: the boosting attack on a public score (Blum & Hardt 2015).

Truth is n binary calls (e.g. up/down direction per gene), split into public and private
halves. The attacker submits k random call vectors, keeps those whose public accuracy is
above 0.5, and submits their majority vote. Public accuracy rises roughly like sqrt(k/n)
while private accuracy stays at chance, with no model at all.
"""
import argparse
import json

import numpy as np


def boosting_attack(y, public_mask, k, rng):
    n = len(y)
    Q = rng.integers(0, 2, size=(k, n))
    pub_acc = (Q[:, public_mask] == y[public_mask]).mean(1)
    keep = Q[pub_acc > 0.5]
    if len(keep) == 0:
        keep = Q[:1]
    vote = keep.mean(0)
    final = np.where(vote == 0.5, rng.integers(0, 2, n), (vote > 0.5).astype(int))
    acc = lambda m: float((final[m] == y[m]).mean())
    return acc(public_mask), acc(~public_mask), float(pub_acc.max())


def run_demo(seed, n=1000, quotas=(1, 5, 10, 25, 50, 100, 250, 500), reps=30):
    rng = np.random.default_rng(seed)
    rows = {}
    for k in quotas:
        pub, priv, mx = [], [], []
        for _ in range(reps):
            y = rng.integers(0, 2, n)
            mask = np.zeros(n, bool); mask[rng.permutation(n)[: n // 2]] = True
            a, b, c = boosting_attack(y, mask, k, rng)
            pub.append(a); priv.append(b); mx.append(c)
        rows[str(k)] = {"public_acc": round(float(np.mean(pub)), 4),
                        "private_acc": round(float(np.mean(priv)), 4),
                        "gap": round(float(np.mean(pub) - np.mean(priv)), 4),
                        "best_single_random_public": round(float(np.mean(mx)), 4)}
    return {"n_items": n, "public_items": n // 2, "reps": reps, "by_quota": rows,
            "reading": "gap grows with quota; private stays ~0.5 because the attack has no model"}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
