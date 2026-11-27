"""Per-metric score reveals multiply what each submission leaks about a hidden target.

Each synthetic metric j is a known quadratic of a block of the submission:
    s_j(x) = a - b * ||x_j - t_j||^2,   t hidden.
Rearranged, s_j + b||x_j||^2 = 2b x_j.t_j + (a - b||t_j||^2) is linear in (t_j, c_j),
so q+1 submissions pin a q-dimensional block exactly. With per-metric reveals all M blocks
are solved in parallel; with only the total revealed, M*q+1 submissions are needed.
"""
import argparse
import json

import numpy as np


def metric_scores(x, t, n_metrics, a=100.0, b=10.0):
    xb, tb = x.reshape(n_metrics, -1), t.reshape(n_metrics, -1)
    return a - b * ((xb - tb) ** 2).sum(1)


def recover_block(X, s, b=10.0):
    """Least-squares solve of s + b||x||^2 = 2b x.t + c for (t, c). X: (k, q)."""
    A = np.hstack([2 * b * X, np.ones((len(X), 1))])
    rhs = s + b * (X ** 2).sum(1)
    sol, *_ = np.linalg.lstsq(A, rhs, rcond=None)
    return sol[:-1]


def attack(t, n_metrics, k, rng, mode, b=10.0):
    p = t.size
    X = rng.normal(size=(k, p))
    S = np.array([metric_scores(x, t, n_metrics, b=b) for x in X])     # (k, M)
    if mode == "per_metric":
        q = p // n_metrics
        return np.concatenate([recover_block(X[:, j * q:(j + 1) * q], S[:, j], b) for j in range(n_metrics)])
    if mode == "aggregate":
        return recover_block(X, S.sum(1), b)
    raise ValueError(mode)


def rmse(a, b):
    return float(np.sqrt(np.mean((a - b) ** 2)))


def run_demo(seed, n_metrics=4, q=5):
    rng = np.random.default_rng(seed)
    t = rng.normal(size=n_metrics * q)
    p = t.size
    out = {"n_metrics": n_metrics, "dims_per_metric": q, "hidden_dims": p,
           "prior_rmse_no_reveal": round(rmse(np.zeros(p), t), 4), "recovery_rmse": {}}
    for k in (q + 1, 2 * (q + 1), p + 1):
        out["recovery_rmse"][f"k={k}"] = {
            "per_metric_reveal": round(rmse(attack(t, n_metrics, k, rng, "per_metric"), t), 6),
            "aggregate_reveal": round(rmse(attack(t, n_metrics, k, rng, "aggregate"), t), 6)}
    out["submissions_for_exact_recovery"] = {"per_metric_reveal": q + 1, "aggregate_reveal": p + 1,
                                             "final_only_reveal": None}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
