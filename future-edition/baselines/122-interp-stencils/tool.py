"""Toolkit 122: choosing an interpolation stencil for an unseen middle stage.

Linear interpolation between the two bracketing stages has a curvature bias;
higher-order stencils remove it but amplify the noise of each measured stage
mean. Both effects have closed forms, so the choice can be made per gene.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402


def lagrange_weights(nodes, t):
    """Weights l_i with sum_i l_i f(nodes_i) = polynomial interpolant at t."""
    nodes = np.asarray(nodes, float)
    l = np.ones(len(nodes))
    for i, xi in enumerate(nodes):
        for j, xj in enumerate(nodes):
            if i != j:
                l[i] *= (t - xj) / (xi - xj)
    return l


def stencils(t, stages):
    """Linear (2 bracketing), quadratic (3 nearest), cubic (4 nearest) weights over `stages`."""
    stages = np.asarray(stages, float)
    order = np.argsort(np.abs(stages - t), kind="stable")
    lo = stages[stages < t].max()
    hi = stages[stages > t].min()
    out = {}
    for name, nodes in (("linear", [lo, hi]),
                        ("quadratic", np.sort(stages[order[:3]])),
                        ("cubic", np.sort(stages[order[:4]]))):
        wvec = np.zeros(len(stages))
        lw = lagrange_weights(nodes, t)
        for node, v in zip(nodes, lw):
            wvec[np.flatnonzero(stages == node)[0]] = v
        out[name] = wvec
    return out


def linear_bias_closed_form(c, t0, t1, t):
    """Chord minus truth for f = c t^2 (+ any linear part): c (t - t0)(t1 - t)."""
    return c * (t - t0) * (t1 - t)


def expected_mse(weights, stages, t, curv, noise_var):
    """Per-gene expected squared error = bias^2 + sum(l_i^2 var_i).

    curv: (..., ) quadratic coefficient c; noise_var: (S, ...) variance of each stage mean.
    Bias for a quadratic truth: c * (sum_i l_i s_i^2 - t^2) (linear parts are reproduced exactly).
    """
    stages = np.asarray(stages, float)
    bias = curv * (weights @ stages ** 2 - t ** 2)
    return bias ** 2 + np.tensordot(weights ** 2, noise_var, axes=(0, 0))


def interpolate(stage_means, weights):
    """stage_means: (S, K, G) -> (K, G)."""
    return np.tensordot(weights, stage_means, axes=(0, 0))


def measure(w, stages, n, rng):
    """Measured type means (S, K, G) and their sampling variances (S, K, G)."""
    M = np.zeros((len(stages), w.K, w.G))
    V = np.zeros_like(M)
    for i, s in enumerate(stages):
        lab, X = ds.sample_cells(w, float(s), n, rng)
        for k in range(w.K):
            m = lab == k
            nk = max(m.sum(), 1)
            M[i, k] = X[m].mean(0) if m.any() else X.mean(0)
            V[i, k] = (X[m].var(0, ddof=1) if m.sum() > 1 else X.var(0)) / nk
    return M, V


def select_per_gene(W, M, V, stages, t):
    """Plug-in choice: estimate curvature from the cubic fit's second derivative
    (least squares over all stages), then pick the stencil with lowest expected MSE."""
    stages = np.asarray(stages, float)
    D = np.vander(stages, 3, increasing=True)              # 1, t, t^2
    coef = np.linalg.lstsq(D, M.reshape(len(stages), -1), rcond=None)[0]
    c_hat = coef[2].reshape(M.shape[1:])
    names = list(W)
    mse = np.stack([expected_mse(W[nm], stages, t, c_hat, V) for nm in names])
    pick = mse.argmin(0)
    preds = np.stack([interpolate(M, W[nm]) for nm in names])
    return np.take_along_axis(preds, pick[None], 0)[0], pick


def run(seed=7, stages=(0, 1, 2, 3), t=1.5, reps=40,
        curvatures=(0.0, 0.05, 0.15), cells=(80, 1500)):
    stages = list(stages)
    W = stencils(t, stages)
    out = {"item": "122-interp-stencils", "seed": seed, "target_stage": t, "stages": stages,
           "weights": {k: [round(float(x), 4) for x in v] for k, v in W.items()},
           "noise_amplification_sum_l2": {k: round(float((v ** 2).sum()), 4) for k, v in W.items()},
           "scenarios": []}
    for ci, curv in enumerate(curvatures):
        w = ds.make_world(seed, curvature=curv)
        truth = ds.type_means(w, t)
        pop = np.stack([ds.type_means(w, float(s)) for s in stages])
        noiseless = {k: float(np.abs(interpolate(pop, v) - truth).max()) for k, v in W.items()}
        for n in cells:
            rng = np.random.default_rng([seed, ci, n])
            err = {k: [] for k in list(W) + ["per_gene_choice"]}
            exp = {k: [] for k in W}
            for _ in range(reps):
                M, V = measure(w, stages, n, rng)
                for k, v in W.items():
                    err[k].append(((interpolate(M, v) - truth) ** 2).mean())
                    exp[k].append(expected_mse(v, stages, t, w.c, V).mean())
                sel, _ = select_per_gene(W, M, V, stages, t)
                err["per_gene_choice"].append(((sel - truth) ** 2).mean())
            out["scenarios"].append({
                "curvature_sd": curv, "cells_per_stage": n,
                "empirical_mse": {k: round(float(np.mean(v)), 5) for k, v in err.items()},
                "closed_form_mse": {k: round(float(np.mean(v)), 5) for k, v in exp.items()},
                "noiseless_max_abs_error": {k: round(v, 6) for k, v in noiseless.items()},
                "best_fixed": min(W, key=lambda k: np.mean(err[k])),
            })
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    print(json.dumps(run(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
