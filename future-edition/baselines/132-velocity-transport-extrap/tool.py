"""Toolkit 132: velocity-transport extrapolation (OT-matched displacements, kNN-smoothed).

Match the last two training stages cell to cell with exact optimal transport,
read off each cell's displacement, smooth displacements over expression-space
neighbours, and push the last stage forward: x_pred = x + h * v_knn(x).
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402


def ot_match(X0, X1):
    """Exact OT (squared Euclidean) between equal-size sets: returns col with X0[i] -> X1[col[i]]."""
    assert len(X0) == len(X1)
    return ds.lap(ds.sqdist(X0, X1))


def displacements(X0, X1):
    col = ot_match(X0, X1)
    return X1[col] - X0, col


def knn_smooth(query, anchors, values, k):
    """Average `values` of the k nearest `anchors` for every query point."""
    D = ds.sqdist(query, anchors)
    idx = np.argpartition(D, kth=min(k, len(anchors)) - 1, axis=1)[:, :k]
    return values[idx].mean(1)


def velocity_transport(X_prev, X_last, h, k=25, dt=1.0):
    """Extrapolate X_last by h stage units. Displacements are estimated on the
    (prev -> last) pair and looked up at the destinations (the last-stage cells)."""
    D, col = displacements(X_prev, X_last)
    v_at_dest = np.empty_like(D)
    v_at_dest[col] = D / dt                      # velocity carried by each last-stage cell
    v = knn_smooth(X_last, X_last, v_at_dest, k)  # smooth over last-stage neighbours
    return X_last + h * v


def global_shift(X_prev, X_last, h, dt=1.0):
    return X_last + h * (X_last.mean(0) - X_prev.mean(0)) / dt


def rmse_type_means(labels, X, w, t):
    return ds.type_mean_rmse(labels, X, ds.type_means(w, t), ds.composition(w, t))


def constant_velocity_check(seed, n=300, h=2):
    """World where every type drifts with the same velocity: transport should match the global shift."""
    rng = np.random.default_rng(seed + 500)
    w = ds.make_world(seed, slope_sd=0.4, comp_slope_sd=0.0)
    w.b[:] = w.b[0]
    L0, X0 = ds.sample_cells(w, 3.0, n, rng)
    L1, X1 = ds.sample_cells(w, 4.0, n, rng)
    t = 4.0 + h
    return {name: round(rmse_type_means(L1, P, w, t), 4) for name, P in {
        "copy_last": X1, "global_mean_shift": global_shift(X0, X1, h),
        "velocity_transport": velocity_transport(X0, X1, h)}.items()}


def run(seed=7, n=300, t_prev=3.0, t_last=4.0, horizons=(1, 2), k=25):
    rng = np.random.default_rng(seed)
    # frozen composition keeps the comparison about expression velocity (labels are carried along)
    w = ds.make_world(seed, slope_sd=0.4, comp_slope_sd=0.0)
    L0, X0 = ds.sample_cells(w, t_prev, n, rng)
    L1, X1 = ds.sample_cells(w, t_last, n, rng)
    D, col = displacements(X0, X1)
    out = {}
    for h in horizons:
        t = t_last + h
        _, Xt = ds.sample_cells(w, t, n, rng)
        preds = {
            "copy_last": X1,
            "global_mean_shift": global_shift(X0, X1, h),
            "velocity_transport": velocity_transport(X0, X1, h, k=k),
        }
        out[f"h={h}"] = {name: {"type_mean_rmse": round(rmse_type_means(L1, P, w, t), 4),
                                "energy": round(ds.energy_distance(P, Xt, rng), 4)}
                         for name, P in preds.items()}
    # k sweep at h=1: small k keeps OT noise in the velocities (wider cells),
    # large k averages across types (velocities blur toward the global shift)
    k0 = int(np.bincount(L1).argmax())
    sweep = {}
    for kk in (3, 10, 25, 75, n):
        P = velocity_transport(X0, X1, 1, k=kk)
        sweep[f"k={kk}"] = {"type_mean_rmse": round(rmse_type_means(L1, P, w, t_last + 1), 4),
                            "within_type_var_ratio": round(float(P[L1 == k0].var(0).mean() / X1[L1 == k0].var(0).mean()), 4)}
    P = velocity_transport(X0, X1, 1, k=k)
    return {
        "item": "132-velocity-transport-extrap",
        "seed": seed,
        "n_cells_per_stage": n,
        "k_neighbours": k,
        "matching_is_permutation": bool(np.array_equal(np.sort(col), np.arange(n))),
        "mean_displacement_equals_mean_difference": float(f"{np.max(np.abs(D.mean(0) - (X1.mean(0) - X0.mean(0)))):.3e}"),
        "same_type_match_fraction": round(float(np.mean(L0 == L1[col])), 4),
        "results": out,
        "k_sweep_h1": sweep,
        "constant_velocity_world_h2": constant_velocity_check(seed),
        "within_type_var_ratio_pred_over_last": round(float(P[L1 == k0].var(0).mean() / X1[L1 == k0].var(0).mean()), 4),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    print(json.dumps(run(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
