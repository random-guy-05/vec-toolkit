"""Toolkit 123: interpolating an unseen middle stage with optimal-transport midpoints.

Pair the cells of the two bracketing stages with optimal transport and put each pair at
its midpoint (McCann displacement interpolation). Compared with pooling the two stages
(a mixture), the midpoint population sits in the right place. Two things go wrong in
practice: entropic (Sinkhorn) plans blur the pairing, which shrinks the spread through
the barycentric projection, and a balanced plan must match cells across types when the
composition changes. A type-aware variant fixes the second.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402


def _lse(M, axis):
    m = M.max(axis=axis, keepdims=True)
    return (m + np.log(np.exp(M - m).sum(axis=axis, keepdims=True))).squeeze(axis)


def sinkhorn_plan(C, eps, a=None, b=None, n_iter=600):
    """Log-domain Sinkhorn. Returns the plan P (n x m) with column sums b exact."""
    n, m = C.shape
    a = np.full(n, 1.0 / n) if a is None else np.asarray(a, float)
    b = np.full(m, 1.0 / m) if b is None else np.asarray(b, float)
    la, lb = np.log(a), np.log(b)
    f = np.zeros(n); g = np.zeros(m)
    for _ in range(n_iter):
        f = eps * (la - _lse((g[None, :] - C) / eps, 1))
        g = eps * (lb - _lse((f[:, None] - C) / eps, 0))
    return np.exp((f[:, None] + g[None, :] - C) / eps)


def barycentric_map(P, Y):
    """T(x_i) = sum_j P_ij y_j / sum_j P_ij."""
    return (P @ Y) / P.sum(1, keepdims=True)


def exact_midpoint(X, Y, s=0.5):
    """Exact assignment (equal sizes), then x_i + s (y_sigma(i) - x_i). Returns (cells, sigma)."""
    sig = ds.lap(ds.sqdist(X, Y))
    return (1 - s) * X + s * Y[sig], sig


def sinkhorn_midpoint(X, Y, eps_rel, s=0.5, both_sides=True):
    """Entropic midpoint; eps is eps_rel times the median pairwise squared distance."""
    C = ds.sqdist(X, Y)
    eps = eps_rel * float(np.median(C))
    P = sinkhorn_plan(C, eps)
    out = [(1 - s) * X + s * barycentric_map(P, Y)]
    if both_sides:
        out.append(s * Y + (1 - s) * barycentric_map(P.T, X))
    return np.concatenate(out)


def logodds_mid_composition(f0, f1, s=0.5, pseudo=0.5, n0=1, n1=1):
    """Interpolate type fractions linearly in log space (softmax of averaged log-fractions)."""
    l0 = np.log((f0 * n0 + pseudo) / (n0 + pseudo * len(f0)))
    l1 = np.log((f1 * n1 + pseudo) / (n1 + pseudo * len(f1)))
    return ds.softmax((1 - s) * l0 + s * l1)


def _sqrtm(S, inv=False, floor=1e-8):
    vals, vecs = np.linalg.eigh(0.5 * (S + S.T))
    vals = np.maximum(vals, floor)
    return (vecs * (vals ** (-0.5 if inv else 0.5))) @ vecs.T


def recolour(Z, target_cov):
    """Affine map of Z keeping its mean and giving it covariance target_cov exactly."""
    c = Z.mean(0)
    return c + (Z - c) @ _sqrtm(np.cov(Z.T), inv=True) @ _sqrtm(target_cov)


def typewise_midpoint(lab0, X0, lab1, X1, K, n_out, rng, eps_rel=0.02, s=0.5, restore_spread=False):
    """Sinkhorn midpoints inside each type, then resample to a log-odds-interpolated composition.

    restore_spread: recolour each type's midpoint pool to the average of the two brackets'
    within-type covariances (undoes the averaging of unmatched noise)."""
    comp = logodds_mid_composition(ds.fractions(lab0, K), ds.fractions(lab1, K), s,
                                   n0=len(lab0), n1=len(lab1))
    labels = rng.choice(K, size=n_out, p=comp)
    out = np.empty((n_out, X0.shape[1]))
    for k in range(K):
        m0, m1, mo = lab0 == k, lab1 == k, labels == k
        if not mo.any():
            continue
        if m0.sum() >= 2 and m1.sum() >= 2:
            pool = sinkhorn_midpoint(X0[m0], X1[m1], eps_rel, s)
            if restore_spread and len(pool) > X0.shape[1] + 1:
                pool = recolour(pool, (1 - s) * np.cov(X0[m0].T) + s * np.cov(X1[m1].T))
        else:                                   # type missing at one end: keep the side we have
            pool = X0[m0] if m0.any() else X1[m1]
        out[mo] = pool[rng.integers(0, len(pool), mo.sum())]
    return labels, out


def energy_full(A, B):
    """V-statistic energy distance on all cells (illustrative, not a challenge metric)."""
    def md(P, Q):
        return np.sqrt(ds.sqdist(P, Q)).mean()
    return float(2 * md(A, B) - md(A, A) - md(B, B))


def spread_ratio(P, T):
    return float(np.trace(np.cov(P.T)) / np.trace(np.cov(T.T)))


def tv(f0, f1):
    return float(0.5 * np.abs(f0 - f1).sum())


def evaluate(pred, truth):
    Xt = truth
    return {"energy": round(energy_full(pred, Xt), 4),
            "pseudobulk_rmse": round(float(np.sqrt(((pred.mean(0) - Xt.mean(0)) ** 2).mean())), 4),
            "spread_ratio": round(spread_ratio(pred, Xt), 4)}


def scenario(seed, slope_sd, n=300, t0=1.0, t1=3.0, eps_list=(0.01, 0.1, 1.0)):
    w = ds.make_world(seed, slope_sd=slope_sd)
    rng = np.random.default_rng([seed, int(slope_sd * 100)])
    tm = 0.5 * (t0 + t1)
    lab0, X0 = ds.sample_cells(w, t0, n, rng)
    lab1, X1 = ds.sample_cells(w, t1, n, rng)
    labT, XT = ds.sample_cells(w, tm, 2 * n, rng)
    _, Xo = ds.sample_cells(w, tm, 2 * n, rng)

    mid, sig = exact_midpoint(X0, X1)
    drift = np.sqrt((ds.composition(w, tm) * ((ds.type_means(w, t1) - ds.type_means(w, t0)) ** 2).sum(1)).sum())
    noise = np.sqrt(np.mean([np.trace(ds.type_cov(w, k)) for k in range(w.K)]))
    res = {"slope_sd": slope_sd,
           "drift_to_spread_ratio": round(float(drift / noise), 3),
           "true_comp_tv_t0_t1": round(tv(ds.composition(w, t0), ds.composition(w, t1)), 4),
           "methods": {
               "oracle_resample": evaluate(Xo, XT),
               "mixture_of_brackets": evaluate(np.concatenate([X0, X1]), XT),
               "random_pair_midpoint": evaluate(0.5 * (X0 + X1[rng.permutation(n)]), XT),
               "exact_ot_midpoint": evaluate(mid, XT)}}
    for e in eps_list:
        res["methods"]["sinkhorn_midpoint_eps%g" % e] = evaluate(sinkhorn_midpoint(X0, X1, e), XT)
    _, Xtw = typewise_midpoint(lab0, X0, lab1, X1, w.K, 2 * n, rng)
    res["methods"]["typewise_sinkhorn_midpoint"] = evaluate(Xtw, XT)
    _, Xtr = typewise_midpoint(lab0, X0, lab1, X1, w.K, 2 * n, rng, restore_spread=True)
    res["methods"]["typewise_midpoint_spread_restored"] = evaluate(Xtr, XT)
    res["exact_ot_cross_type_fraction"] = round(float(np.mean(lab0 != lab1[sig])), 4)
    res["min_possible_cross_type_fraction"] = round(tv(ds.fractions(lab0, w.K), ds.fractions(lab1, w.K)), 4)
    res["midpoint_mean_error_max"] = float(f"{np.abs(mid.mean(0) - 0.5 * (X0.mean(0) + X1.mean(0))).max():.3e}")
    return res


def run(seed=7):
    return {"item": "123-ot-midpoint-interp", "seed": seed,
            "setup": "stages 1 and 3 -> predict stage 2; 300 cells per bracket, 600 truth cells, 30 genes",
            "eps_definition": "eps = eps_rel * median squared distance between bracket cells",
            "scenarios": [scenario(seed, 0.25), scenario(seed, 1.0)]}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    print(json.dumps(run(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
