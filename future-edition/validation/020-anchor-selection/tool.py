"""Toolkit 020: choose which files to turn into calibration anchors (the ones whose real
score you will learn), and flag candidates that sit outside the anchors' domain.

The natural habit is to get real scores for your best files. Those cluster in proxy space,
so the calibration line through them is poorly determined exactly where it matters. With a
linear calibration real ~ [1, proxy features] beta and noise sigma^2, the prediction variance at a
target f is sigma^2 f' (X'X)^{-1} f. Greedy I-optimal selection adds, one at a time, the pool
file that most reduces the average of f'(X'X)^{-1} f over your intended final candidates,
then refines the set by exchange passes.
A candidate whose leverage h = f'(X'X)^{-1} f exceeds every anchor's own leverage is an
extrapolation: its interval must be widened by sqrt(1 + h) at least, and the linear form is
untested there.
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


def features(proxy):
    proxy = np.atleast_2d(np.asarray(proxy, float))
    return np.column_stack([np.ones(len(proxy)), proxy])


def avg_pred_var(F_anchor, F_target, ridge=1e-6):
    M = np.linalg.inv(F_anchor.T @ F_anchor + ridge * np.eye(F_anchor.shape[1]))
    return float(np.mean(np.einsum("ij,jk,ik->i", F_target, M, F_target)))


def greedy_i_optimal(F_pool, F_target, k, refine=True):
    """Greedy forward selection, then (refine=True) Fedorov-style exchange passes that swap a
    chosen file for an unchosen one while the criterion improves."""
    chosen = []
    for _ in range(k):
        best, bv = None, np.inf
        for j in range(len(F_pool)):
            if j in chosen:
                continue
            v = avg_pred_var(F_pool[chosen + [j]], F_target)
            if v < bv:
                best, bv = j, v
        chosen.append(best)
    improved = refine
    while improved:
        improved = False
        cur = avg_pred_var(F_pool[chosen], F_target)
        for a in range(k):
            for j in range(len(F_pool)):
                if j in chosen:
                    continue
                trial = chosen[:a] + [j] + chosen[a + 1:]
                v = avg_pred_var(F_pool[trial], F_target)
                if v < cur - 1e-12:
                    chosen, cur, improved = trial, v, True
    return chosen


def leverage(F_anchor, F):
    M = np.linalg.inv(F_anchor.T @ F_anchor)
    return np.einsum("ij,jk,ik->i", F, M, F)


def domain_flags(F_anchor, F_cand):
    h_anchor = leverage(F_anchor, F_anchor)
    h = leverage(F_anchor, F_cand)
    return [{"leverage": float(v), "interval_inflation": float(np.sqrt(1 + v)),
             "extrapolation": bool(v > h_anchor.max())} for v in h]


def make_pool(rng, n=30):
    """Two proxy metrics per file; real = 20 + 0.5 p1 + 0.3 p2 + noise."""
    P = np.column_stack([rng.uniform(40, 80, n), rng.uniform(30, 70, n)])
    y = 20 + 0.5 * P[:, 0] + 0.3 * P[:, 1]
    return P, y


def simulate(seed, k=6, reps=300, noise=1.0):
    rng = np.random.default_rng(seed)
    P, y_clean = make_pool(rng)
    s = P[:, 0] + P[:, 1]
    targets = np.argsort(-s)[:3]                       # intended finals: the 3 best files
    pool = np.setdiff1d(np.arange(len(P)), targets)
    F = features(P)
    sel_greedy = list(pool[greedy_i_optimal(F[pool], F[targets], k)])
    sel_top = list(pool[np.argsort(-s[pool])[:k]])    # habit: anchor on your next-best files
    crit = {"greedy_i_optimal": avg_pred_var(F[sel_greedy], F[targets]),
            "top_k_by_proxy": avg_pred_var(F[sel_top], F[targets])}
    rand_crit = [avg_pred_var(F[rng.choice(pool, k, replace=False)], F[targets]) for _ in range(200)]
    crit["random_median"] = float(np.median(rand_crit))
    err = {"greedy_i_optimal": [], "top_k_by_proxy": []}
    for _ in range(reps):
        y = y_clean + rng.normal(0, noise, len(P))
        for name, sel in (("greedy_i_optimal", sel_greedy), ("top_k_by_proxy", sel_top)):
            beta, *_ = np.linalg.lstsq(F[sel], y[sel], rcond=None)
            err[name].append(np.sqrt(np.mean((F[targets] @ beta - y_clean[targets]) ** 2)))
    far = features([[95.0, 90.0]])
    return {"k_anchors": k, "avg_target_pred_var_over_sigma2": crit,
            "simulated_target_rmse": {n: float(np.mean(v)) for n, v in err.items()},
            "greedy_anchor_proxies": P[sel_greedy].tolist(),
            "target_domain_check_greedy": domain_flags(F[sel_greedy], F[targets]),
            "target_domain_check_top_k": domain_flags(F[sel_top], F[targets]),
            "far_candidate_check_greedy": domain_flags(F[sel_greedy], far)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    args = p.parse_args(argv)
    print(json.dumps(_clean({"seed": args.seed, **simulate(args.seed)}, 3), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
