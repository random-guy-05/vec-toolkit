"""Toolkit 133: time-kernel weighting of training stages, Nadaraya-Watson vs local-linear.

Both are linear smoothers pred(t*) = sum_s l_s(t*) M_s over stage means M_s.
Nadaraya-Watson (NW) reverts to the nearest edge when extrapolating; local-linear (LL)
is exact for linear trends at any target and bandwidth, at the price of variance.
"""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402


def kernel(ts, t_star, bw):
    return np.exp(-0.5 * ((np.asarray(ts, float) - t_star) / bw) ** 2)


def nw_weights(ts, t_star, bw):
    k = kernel(ts, t_star, bw)
    return k / k.sum()


def ll_weights(ts, t_star, bw):
    """Equivalent weights of kernel-weighted least squares on [1, t], read at t*.

    Centred form: l_s = k_s/K * (1 + (t* - tbar)(t_s - tbar) / sum_r (k_r/K)(t_r - tbar)^2),
    with tbar the kernel-weighted mean stage. Ill-conditioned when one stage carries
    almost all kernel weight (narrow kernel far outside the training range)."""
    ts = np.asarray(ts, float)
    k = nw_weights(ts, t_star, bw)
    tbar = k @ ts
    v = k @ (ts - tbar) ** 2
    return k * (1.0 + (t_star - tbar) * (ts - tbar) / v)


def smooth(M, weights):
    """M: S x ... stage means; returns sum_s weights_s M_s."""
    return np.tensordot(weights, M, axes=1)


def nw_linear_bias(w, ts, t_star, bw):
    """Closed form for a linear drift: NW bias = b * (sum_s w_s t_s - t*)."""
    wt = nw_weights(ts, t_star, bw)
    return w.b * (wt @ np.asarray(ts, float) - t_star)


def ll_quadratic_bias(w, ts, t_star, bw):
    """Closed form for mu = a + b t + c t^2: LL bias = c * sum_s l_s (t_s - t*)^2."""
    l = ll_weights(ts, t_star, bw)
    return w.c * (l @ (np.asarray(ts, float) - t_star) ** 2)


def stage_means(w, ts, n, rng):
    out = []
    for t in ts:
        L, X = ds.sample_cells(w, float(t), n, rng)
        T = ds.type_mean_table(L, X, w.K)
        out.append(np.where(np.isnan(T), X.mean(0)[None, :], T))
    return np.array(out)


def cw_rmse(pred, w, t):
    p = ds.composition(w, t)
    return float(np.sqrt((p * ((pred - ds.type_means(w, t)) ** 2).mean(1)).sum()))


def cw_rms(arr, w, t):
    p = ds.composition(w, t)
    return float(np.sqrt((p * (arr ** 2).mean(1)).sum()))


def run(seed=7, ts=(0, 1, 2, 3, 4, 5), n=60, targets=(2.5, 4.6, 7.0), bws=(0.5, 1.0, 2.0, 4.0, 1e6), curvature=0.04):
    rng = np.random.default_rng(seed)
    out = {"item": "133-local-linear-time-kernel", "seed": seed, "training_stages": list(ts), "scenarios": {}}
    for name, curv in (("linear_drift", 0.0), ("curved_drift", curvature)):
        w = ds.make_world(seed, curvature=curv)
        M = stage_means(w, ts, n, rng)
        sc = {}
        for t_star in targets:
            rows = {}
            for bw in bws:
                nw = nw_weights(ts, t_star, bw); ll = ll_weights(ts, t_star, bw)
                nw_bias = smooth(np.array([ds.type_means(w, float(t)) for t in ts]), nw) - ds.type_means(w, t_star)
                rows["global" if bw >= 1e5 else f"bw={bw}"] = {
                    "nw_rmse": round(cw_rmse(smooth(M, nw), w, t_star), 4),
                    "ll_rmse": round(cw_rmse(smooth(M, ll), w, t_star), 4),
                    "nw_bias_closed_form": round(cw_rms(nw_bias, w, t_star), 4),
                    "ll_bias_closed_form": round(cw_rms(ll_quadratic_bias(w, ts, t_star, bw), w, t_star), 4),
                    "ll_sum_sq_weights": round(float(ll @ ll), 3),
                    "ll_min_weight": round(float(ll.min()), 3),
                }
            best = min(rows, key=lambda r: rows[r]["ll_rmse"])
            rows["best_ll_bandwidth"] = best
            sc[f"t*={t_star}"] = rows
        sc["copy_last_rmse"] = {f"t*={t_star}": round(cw_rmse(M[-1], w, t_star), 4) for t_star in targets}
        out["scenarios"][name] = sc
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    print(json.dumps(run(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
