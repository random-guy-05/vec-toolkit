"""Toolkit 134: low-rank temporal model for extrapolating stage means.

Stack the stage x (type*gene) matrix of stage means, centre it, keep the top r
singular components, fit each temporal score with a low-degree polynomial in t,
extrapolate the scores and rebuild. It pays off when few shared temporal programs
need a flexible (e.g. quadratic) time course: one curvature is estimated per
program instead of one per gene.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402


# composition drift is damped so every type has cells at every stage (see Limits)
COMP_SD = 0.1


def poly_extrap(ts, Y, t_star, deg):
    """Least-squares polynomial of degree `deg` per column of Y (S x D), evaluated at t*."""
    ts = np.asarray(ts, float)
    V = np.vander(ts - ts.mean(), deg + 1)
    coef, *_ = np.linalg.lstsq(V, Y, rcond=None)
    return np.vander(np.array([t_star - ts.mean()]), deg + 1) @ coef


def per_gene_trend(ts, M, t_star, deg=1):
    return poly_extrap(ts, M, t_star, deg)[0]


def lowrank_fit(M, scale=None):
    """SVD of the centred stage matrix; columns are divided by `scale` (noise sd) first if given."""
    scale = np.ones(M.shape[1]) if scale is None else scale
    mbar = M.mean(0)
    U, s, Vt = np.linalg.svd((M - mbar) / scale, full_matrices=False)
    return mbar, U, s, Vt


def lowrank_extrap(ts, M, t_star, r, deg=1, scale=None):
    scale = np.ones(M.shape[1]) if scale is None else scale
    mbar, U, s, Vt = lowrank_fit(M, scale)
    F = U[:, :r] * s[:r]                       # S x r temporal scores
    f_star = poly_extrap(ts, F, t_star, deg)   # 1 x r
    return mbar + (f_star @ Vt[:r])[0] * scale


def select_rank(s, n_cols, factor=2.0):
    """Whitened noise gives each centred component about n_cols units of energy
    (more precisely n_cols * (1 + sqrt((S-1)/n_cols))^2 for the largest). Keep
    components above `factor` x that edge. Returns at least 1."""
    edge = n_cols * (1 + np.sqrt(len(s) / n_cols)) ** 2
    return max(1, int((s ** 2 > factor * edge).sum()))


def stage_means(w, ts, n, rng):
    """Return (M: S x K*G noisy per-type stage means, per-column noise sd of a stage mean)."""
    rows, noise = [], []
    for t in ts:
        L, X = ds.sample_cells(w, float(t), n, rng)
        T = np.empty((w.K, w.G)); V = np.empty((w.K, w.G))
        for k in range(w.K):
            m = L == k
            if m.sum() >= 2:
                T[k] = X[m].mean(0)
                V[k] = X[m].var(0, ddof=1) / m.sum()
            else:
                T[k] = X.mean(0)
                V[k] = X.var(0)
        rows.append(T.ravel()); noise.append(V.ravel())
    return np.array(rows), np.sqrt(np.mean(noise, 0))


def cw_rmse(vec, w, t):
    p = ds.composition(w, t)
    err = vec.reshape(w.K, w.G) - ds.type_means(w, t)
    return float(np.sqrt((p * (err ** 2).mean(1)).sum()))


def evaluate_world(w, ts, n, t_star, rng):
    M, sd = stage_means(w, ts, n, rng)
    _, _, s, _ = lowrank_fit(M, sd)
    r = select_rank(s, M.shape[1])
    energy = np.cumsum(s ** 2) / (s ** 2).sum()
    preds = {
        "copy_last": M[-1],
        "per_gene_linear": per_gene_trend(ts, M, t_star, 1),
        "per_gene_quadratic": per_gene_trend(ts, M, t_star, 2),
        "lowrank_linear_scores": lowrank_extrap(ts, M, t_star, r, 1, sd),
        "lowrank_quadratic_scores": lowrank_extrap(ts, M, t_star, r, 2, sd),
    }
    return {
        "t_star": t_star,
        "selected_rank": r,
        "whitened_cumulative_energy": [round(float(e), 4) for e in energy],
        "type_mean_rmse": {k: round(cw_rmse(v, w, t_star), 4) for k, v in preds.items()},
    }


def shared_program_world(seed, kappa=0.08):
    """All genes follow one curved programme: mu = a + b (t + kappa t^2) (centred rank 1)."""
    w = ds.make_world(seed, comp_slope_sd=COMP_SD)
    w.c = kappa * w.b
    return w


def noiseless_check(w, ts, r, t_star=8.0):
    M0 = np.array([ds.type_means(w, float(t)).ravel() for t in ts])
    _, _, s0, _ = lowrank_fit(M0)
    err = lowrank_extrap(ts, M0, t_star, r, 2) - ds.type_means(w, t_star).ravel()
    return {"singular_values": [float(f"{x:.4g}") for x in s0[:3]],
            f"rank{r}_quadratic_max_error_t{t_star:g}": float(f"{np.max(np.abs(err)):.3e}")}


def run(seed=7, ts=(0, 1, 2, 3, 4, 5), n=100, kappa=0.08, curvature=0.06):
    rng = np.random.default_rng(seed)
    w_lin = ds.make_world(seed, comp_slope_sd=COMP_SD)
    w_shared = shared_program_world(seed, kappa)
    w_indep = ds.make_world(seed, curvature=curvature, comp_slope_sd=COMP_SD)
    return {
        "item": "134-lowrank-temporal",
        "seed": seed,
        "training_stages": list(ts),
        "cells_per_stage": n,
        "noiseless": {
            "shared_program_world": noiseless_check(w_shared, ts, 1),
            "independent_curvature_world": noiseless_check(w_indep, ts, 2),
        },
        "linear_world": evaluate_world(w_lin, ts, n, 8.0, rng),
        "shared_program_world": evaluate_world(w_shared, ts, n, 7.0, rng),
        "independent_curvature_world": evaluate_world(w_indep, ts, n, 7.0, rng),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    print(json.dumps(run(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
