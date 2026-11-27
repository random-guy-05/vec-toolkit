"""Toolkit 127: calibrate the effective developmental time of specimens with noisy stage labels.

Specimens labelled with the same stage are not at the same true stage. Fit a linear
trajectory of type-mean expression against the labels, project every specimen onto
it (least squares in time), map the projections back onto the label scale, and refit.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402


def specimen_profile(labels, X, K):
    """Flattened K*G vector of per-type means (NaN where a type is absent)."""
    return ds.type_mean_table(labels, X, K).ravel()


def fit_trajectory(M, t):
    """Per-coordinate least squares M[:, j] ~ A_j + B_j t, ignoring NaN entries."""
    S, D = M.shape
    A = np.full(D, np.nan); B = np.full(D, np.nan)
    for j in range(D):
        ok = ~np.isnan(M[:, j])
        if ok.sum() >= 3 and np.var(t[ok]) > 0:
            tt = t[ok]; mm = M[ok, j]
            B[j] = np.cov(tt, mm, bias=True)[0, 1] / np.var(tt)
            A[j] = mm.mean() - B[j] * tt.mean()
    return A, B


def project_times(M, A, B):
    """t_hat_i = argmin_t sum_j (M_ij - A_j - B_j t)^2 over observed coordinates."""
    out = np.empty(M.shape[0])
    for i in range(M.shape[0]):
        ok = ~np.isnan(M[i]) & ~np.isnan(B)
        out[i] = (B[ok] * (M[i, ok] - A[ok])).sum() / (B[ok] ** 2).sum()
    return out


def gauge_to_labels(t_hat, labels):
    """Map projections onto the label scale: regress t_hat = c + d * label, return (t_hat - c) / d.

    Under label noise of the Berkson type (true t = label + e), E[t_hat | label] is
    affine in the label, so this inverse map is the right gauge."""
    d = np.cov(labels, t_hat, bias=True)[0, 1] / np.var(labels)
    c = t_hat.mean() - d * labels.mean()
    return (t_hat - c) / d


def calibrate(M, labels, n_iter=3):
    """Return (calibrated times, history of max change per iteration)."""
    t = np.asarray(labels, float).copy()
    hist = []
    for _ in range(n_iter):
        A, B = fit_trajectory(M, t)
        new = gauge_to_labels(project_times(M, A, B), np.asarray(labels, float))
        hist.append(float(np.max(np.abs(new - t))))
        t = new
    return t, hist


def spearman(x, y):
    rx = np.argsort(np.argsort(x)); ry = np.argsort(np.argsort(y))
    return float(np.corrcoef(rx, ry)[0, 1])


def within_label_spearman(labels, t_est, t_true):
    """Mean Spearman between estimate and truth inside each label group (labels alone give 0)."""
    vals = []
    for L in np.unique(labels):
        m = labels == L
        if m.sum() >= 3 and np.ptp(t_est[m]) > 0:
            vals.append(spearman(t_est[m], t_true[m]))
        elif m.sum() >= 3:
            vals.append(0.0)
    return float(np.mean(vals))


def comp_weighted_rmse(pred, w, t):
    p = ds.composition(w, t)
    return float(np.sqrt((p * ((pred - ds.type_means(w, t)) ** 2).mean(1)).sum()))


def make_specimens(w, rng, label_stages=(0, 1, 2, 3, 4), per_stage=4, n=300, s=0.35, noiseless=False):
    labels = np.repeat(np.asarray(label_stages, float), per_stage)
    t_true = labels + rng.normal(0, s, len(labels))
    if noiseless:
        M = np.array([ds.type_means(w, t).ravel() for t in t_true])
    else:
        M = np.array([specimen_profile(*ds.sample_cells(w, t, n, rng), w.K) for t in t_true])
    return labels, t_true, M


def run(seed=7, s=0.35, t_target=5.0):
    rng = np.random.default_rng(seed)
    w = ds.make_world(seed)
    labels, t_true, M = make_specimens(w, rng, s=s)
    t_cal, hist = calibrate(M, labels)

    # noiseless check: projections are an exact affine function of true time
    _, tt0, M0 = make_specimens(w, np.random.default_rng(seed + 1000), noiseless=True)
    A0, B0 = fit_trajectory(M0, labels)
    p0 = project_times(M0, A0, B0)
    resid = p0 - np.polyval(np.polyfit(tt0, p0, 1), tt0)

    # prediction of the target type means
    def trajectory_pred(times):
        A, B = fit_trajectory(M, times)
        return (A + B * t_target).reshape(w.K, w.G)

    def latest_copy(times):
        i = int(np.argmax(times))  # argmax breaks label ties by first index
        prof = M[i].reshape(w.K, w.G)
        return np.where(np.isnan(prof), np.nanmean(prof, 0)[None, :], prof), float(t_true[i])

    cp_lab, t_lab = latest_copy(labels)
    cp_cal, t_cal_pick = latest_copy(t_cal)
    return {
        "item": "127-stage-calibration",
        "seed": seed,
        "n_specimens": int(len(labels)),
        "label_noise_sd": s,
        "time_rmse_vs_truth": {
            "labels": round(float(np.sqrt(np.mean((labels - t_true) ** 2))), 4),
            "calibrated": round(float(np.sqrt(np.mean((t_cal - t_true) ** 2))), 4),
            "calibrated_after_best_affine_map": round(float(np.sqrt(np.mean(
                (t_true - np.polyval(np.polyfit(t_cal, t_true, 1), t_cal)) ** 2))), 4),
        },
        "spearman_vs_truth": {
            "labels": round(spearman(labels, t_true), 4),
            "calibrated": round(spearman(t_cal, t_true), 4),
        },
        "within_label_group_spearman": {
            "labels": 0.0,
            "calibrated": round(within_label_spearman(labels, t_cal, t_true), 4),
        },
        "iteration_max_change": [round(h, 5) for h in hist],
        "noiseless_affine_residual_max": float(f"{np.max(np.abs(resid)):.3e}"),
        "target": {
            "t_target": t_target,
            "trajectory_extrap_rmse": {
                "fit_on_labels": round(comp_weighted_rmse(trajectory_pred(labels), w, t_target), 4),
                "fit_on_calibrated": round(comp_weighted_rmse(trajectory_pred(t_cal), w, t_target), 4),
            },
            "copy_latest_specimen": {
                "by_label": {"true_t_of_pick": round(t_lab, 3), "rmse": round(comp_weighted_rmse(cp_lab, w, t_target), 4)},
                "by_calibrated": {"true_t_of_pick": round(t_cal_pick, 3), "rmse": round(comp_weighted_rmse(cp_cal, w, t_target), 4)},
                "true_t_of_most_advanced": round(float(t_true.max()), 3),
            },
        },
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    print(json.dumps(run(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
