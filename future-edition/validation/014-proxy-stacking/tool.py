"""Toolkit 014: combine several calibrated proxies by pseudo-Bayesian model averaging (LOO
predictive likelihood weights) or by stacking (simplex weights minimising LOO error), with an
honest nested leave-one-out comparison against the best single proxy.

Each proxy j is calibrated to the real score on anchors (real ~ a_j + b_j proxy_j). Its LOO
predictions give a predictive log-likelihood ll_j; pseudo-BMA uses w_j ~ exp(ll_j). Stacking
solves min_w ||y - P w||^2 over the simplex (exactly, by support enumeration), where P holds LOO predictions; it handles
proxies that share errors better. Picking "the best proxy on LOO" is itself a fit, so every
rule is scored by nested LOO (weights re-chosen without the held-out anchor).
"""
import argparse
import json
import math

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


def loo_matrix(Xp, y):
    """n x m LOO predictions of y from each proxy column (closed-form PRESS)."""
    n, m = Xp.shape
    P = np.empty((n, m))
    for j in range(m):
        X = np.column_stack([np.ones(n), Xp[:, j]])
        H = X @ np.linalg.pinv(X.T @ X) @ X.T
        e = (y - H @ y) / (1 - np.diag(H))
        P[:, j] = y - e
    return P


def pseudo_bma_weights(P, y):
    r = y[:, None] - P
    s2 = np.maximum(np.mean(r ** 2, 0), 1e-12)
    ll = -0.5 * np.sum(r ** 2, 0) / s2 - 0.5 * len(y) * np.log(2 * math.pi * s2)
    w = np.exp(ll - ll.max())
    return w / w.sum()


def project_simplex(v):
    """Euclidean projection onto the probability simplex (Duchi et al. 2008)."""
    u = np.sort(v)[::-1]
    css = np.cumsum(u)
    rho = np.nonzero(u * np.arange(1, len(v) + 1) > (css - 1))[0][-1]
    theta = (css[rho] - 1) / (rho + 1.0)
    return np.maximum(v - theta, 0)


def stacking_weights(P, y):
    """Exact simplex-constrained least squares by enumerating supports (fine for <= 10 proxies):
    on each support solve min ||y - P_S w||^2 s.t. sum w = 1 (KKT system), keep w >= 0, take the best."""
    n, m = P.shape
    best_w, best_obj = None, np.inf
    for mask in range(1, 2 ** m):
        S = [j for j in range(m) if mask >> j & 1]
        k = len(S)
        A = np.zeros((k + 1, k + 1))
        A[:k, :k] = 2 * P[:, S].T @ P[:, S] + 1e-10 * np.eye(k)
        A[:k, k] = 1.0
        A[k, :k] = 1.0
        ws = np.linalg.solve(A, np.r_[2 * P[:, S].T @ y, 1.0])[:k]
        if np.any(ws < -1e-12):
            continue
        w = np.zeros(m)
        w[S] = np.maximum(ws, 0)
        w /= w.sum()
        obj = float(np.sum((y - P @ w) ** 2))
        if obj < best_obj - 1e-12:
            best_w, best_obj = w, obj
    return best_w


def _fit_predict(Xp, y, xnew):
    out = np.empty(Xp.shape[1])
    for j in range(Xp.shape[1]):
        X = np.column_stack([np.ones(len(y)), Xp[:, j]])
        c, *_ = np.linalg.lstsq(X, y, rcond=None)
        out[j] = c[0] + c[1] * xnew[j]
    return out


def nested_loo(Xp, y):
    """Nested-LOO absolute errors for each combination rule and each single proxy."""
    n, m = Xp.shape
    rules = {"best_single_by_inner_loo": [], "equal_weights": [], "pseudo_bma": [], "stacking": []}
    singles = [[] for _ in range(m)]
    for i in range(n):
        k = np.arange(n) != i
        P = loo_matrix(Xp[k], y[k])
        pred = _fit_predict(Xp[k], y[k], Xp[i])
        for j in range(m):
            singles[j].append(abs(pred[j] - y[i]))
        inner_mse = np.mean((y[k][:, None] - P) ** 2, 0)
        rules["best_single_by_inner_loo"].append(abs(pred[np.argmin(inner_mse)] - y[i]))
        rules["equal_weights"].append(abs(pred.mean() - y[i]))
        rules["pseudo_bma"].append(abs(pred @ pseudo_bma_weights(P, y[k]) - y[i]))
        rules["stacking"].append(abs(pred @ stacking_weights(P, y[k]) - y[i]))
    return ({r: float(np.mean(v)) for r, v in rules.items()},
            [float(np.mean(v)) for v in singles])


def make_anchors(rng, n=12):
    y = rng.uniform(58, 82, n)
    shared = rng.normal(0, 2.0, n)                     # error shared by proxies 1 and 4
    Xp = np.column_stack([
        5 + 0.6 * y + 0.6 * shared + rng.normal(0, 0.6, n),   # p1: good, shares an error
        -10 + 1.1 * y + rng.normal(0, 3.5, n),               # p2: independent, noisier
        40 + 0.05 * y + rng.normal(0, 1.5, n),               # p3: almost pure noise
        12 + 0.5 * y + 0.5 * shared + rng.normal(0, 0.8, n),  # p4: near-copy of p1
    ])
    return Xp, y


def simulate(seed, reps=60):
    rng = np.random.default_rng(seed)
    acc, singles = {}, []
    for _ in range(reps):
        Xp, y = make_anchors(rng)
        r, s = nested_loo(Xp, y)
        for k, v in r.items():
            acc.setdefault(k, []).append(v)
        singles.append(s)
    Xp, y = make_anchors(rng)
    P = loo_matrix(Xp, y)
    return {"nested_loo_mae": {k: float(np.mean(v)) for k, v in acc.items()},
            "single_proxy_loo_mae": np.mean(singles, 0).tolist(),
            "example_weights": {"pseudo_bma": pseudo_bma_weights(P, y).tolist(),
                                "stacking": stacking_weights(P, y).tolist()}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    args = p.parse_args(argv)
    out = {"seed": args.seed, "n_anchors": 12, "proxies": ["p1 good+shared err", "p2 noisy independent",
                                                          "p3 near-noise", "p4 near-copy of p1"],
           **simulate(args.seed)}
    print(json.dumps(_clean(out), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
