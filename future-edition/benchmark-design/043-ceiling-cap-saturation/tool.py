"""A 100-point cap at a split-half ceiling saturates and hides differences between top teams.

Split-half ceilings compare two noisy halves of the truth. A prediction of the population
itself is compared with one full noisy truth, so it can beat the split-half ceiling by a
wide margin (4x lower error for a mean-profile metric). Capping at 100 then turns the top
of the board into ties.
"""
import argparse
import json

import numpy as np


def kendall_tau(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    i, j = np.triu_indices(len(a), 1)
    sa, sb = np.sign(a[i] - a[j]), np.sign(b[i] - b[j])
    n0 = len(i)
    ta, tb = (sa == 0).sum(), (sb == 0).sum()
    den = np.sqrt((n0 - ta) * (n0 - tb))
    return float((sa * sb).sum() / den) if den > 0 else 0.0


def mean_profile_error(pred_mean, truth_cells):
    return float(((pred_mean - truth_cells.mean(0)) ** 2).sum())


def split_half_error(truth_cells, rng):
    idx = rng.permutation(len(truth_cells))
    h = len(idx) // 2
    a, b = truth_cells[idx[:h]], truth_cells[idx[h:2 * h]]
    return float(((a.mean(0) - b.mean(0)) ** 2).sum())


def oracle_error_estimate(truth_cells):
    """Unbiased estimate of E||mu - truth mean||^2 = trace(Sigma)/n (noise-matched ceiling)."""
    return float(truth_cells.var(0, ddof=1).sum() / len(truth_cells))


def skill(err, floor_err, ceil_err, cap=None):
    s = 50.0 + 50.0 * (floor_err - err) / (floor_err - ceil_err)
    return float(min(s, cap)) if cap is not None else float(s)


def run_demo(seed, d=50, n_truth=400, n_teams=25):
    rng = np.random.default_rng(seed)
    mu = rng.normal(size=d)
    truth = mu + rng.normal(size=(n_truth, d))
    prev_shift = rng.normal(size=d)
    prev_shift *= np.sqrt(3.0 / (prev_shift ** 2).sum())
    floor_err = mean_profile_error(mu + prev_shift, truth)
    ceil_split = split_half_error(truth, rng)
    ceil_oracle = oracle_error_estimate(truth)
    bias2 = rng.uniform(0.0, 1.0, n_teams)
    dirs = rng.normal(size=(n_teams, d))
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    errs = [mean_profile_error(mu + np.sqrt(b) * u, truth) for b, u in zip(bias2, dirs)]
    true_quality = -bias2
    capped = np.array([skill(e, floor_err, ceil_split, 100.0) for e in errs])
    uncapped = np.array([skill(e, floor_err, ceil_split) for e in errs])
    corrected = np.array([skill(e, floor_err, ceil_oracle) for e in errs])
    reps = np.array([split_half_error(mu + rng.normal(size=(n_truth, d)), rng) /
                     (d / n_truth) for _ in range(200)])
    return {
        "floor_error": round(floor_err, 4),
        "split_half_ceiling_error": round(ceil_split, 4),
        "noise_matched_ceiling_error": round(ceil_oracle, 4),
        "mean_splithalf_over_oracle_ratio_200_reps": round(float(reps.mean()), 3),
        "perfect_prediction_skill": {
            "split_half_ceiling": round(skill(mean_profile_error(mu, truth), floor_err, ceil_split), 2),
            "noise_matched_ceiling": round(skill(mean_profile_error(mu, truth), floor_err, ceil_oracle), 2)},
        "teams_at_cap_100": int((capped >= 100.0).sum()),
        "kendall_tau_vs_true_quality": {
            "capped": round(kendall_tau(capped, true_quality), 4),
            "uncapped": round(kendall_tau(uncapped, true_quality), 4),
            "noise_matched_ceiling": round(kendall_tau(corrected, true_quality), 4)},
        "top5_reported_capped": [round(v, 2) for v in np.sort(capped)[::-1][:5]],
        "top5_reported_uncapped": [round(v, 2) for v in np.sort(uncapped)[::-1][:5]],
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
