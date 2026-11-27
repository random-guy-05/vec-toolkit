"""Toolkit 126: ensembling two cell-level predictions: pool the cells or average them?

Two baselines give two predicted cell sets for the same target. You can pool cells from
both (a mixture) or average them cell by cell. Both give the same pseudobulk mean. They
differ in spread, and which is right depends on what the disagreement means:

* the truth lies between the two (each prediction is off in opposite directions):
  the average is right, provided the two predictions share residuals (paired cells);
  averaging independently drawn cells shrinks the within-type covariance.
* the truth is one of the two and you do not know which: the mixture minimises the
  expected energy distance (and any squared MMD), exactly, because the cross term of
  those divergences is linear in the truth distribution.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402


def residuals(labels, X, K):
    """Cell residuals around per-type means."""
    tab = ds.type_mean_table(labels, X, K)
    return X - tab[labels]


def cells_from_means(means, labels, R):
    return means[labels] + R


def mixture(A, B, w, rng):
    """Each output cell comes from A with probability w (same cell index), else from B."""
    pick = rng.random(len(A)) < w
    return np.where(pick[:, None], A, B)


def average(A, B, w):
    return w * A + (1 - w) * B


def energy_full(A, B):
    """V-statistic energy distance on all cells (illustrative, not a challenge metric)."""
    def md(P, Q):
        return np.sqrt(ds.sqdist(P, Q)).mean()
    return float(2 * md(A, B) - md(A, A) - md(B, B))


def cross(A, B):
    return float(np.sqrt(ds.sqdist(A, B)).mean())


def expected_energy_identity(P, TA, TB):
    """E_T ED(P, T) - ED(P, T_A u T_B) for a 50/50 choice of truth, equal sample sizes.

    ED(P, Q) = 2 E|P - Q| - E|P - P'| - E|Q - Q'| and the cross term is linear in Q, so the
    difference is E|U - U'| - (E|TA - TA'| + E|TB - TB'|) / 2 = ED(TA, TB) / 4 for the
    union U: it does not involve P. With V-statistics on fixed samples this is exact."""
    exp_ed = 0.5 * energy_full(P, TA) + 0.5 * energy_full(P, TB)
    return exp_ed - energy_full(P, np.concatenate([TA, TB]))


def within_trace(labels, X, K, comp):
    return float(sum(comp[k] * np.trace(np.cov(X[labels == k].T)) for k in range(K)))


def type_mean_rmse(labels, X, truth_means, comp):
    tab = ds.type_mean_table(labels, X, truth_means.shape[0])
    return float(np.sqrt((comp * ((tab - truth_means) ** 2).mean(1)).sum()))


def run(seed=7, n=600, t_last=4.0, t_target=6.0, weights=(0.25, 0.5, 0.75)):
    w_ = ds.make_world(seed, comp_slope_sd=0.0)
    K = w_.K
    rng = np.random.default_rng(seed)
    comp = ds.composition(w_, t_last)
    lab, X = ds.sample_cells(w_, t_last, n, rng)
    R = residuals(lab, X, K)                                   # shared residual pool
    lab2, X2 = ds.sample_cells(w_, t_last, n, rng, labels=lab)
    R2 = residuals(lab2, X2, K)                                # an independent residual draw
    mA = ds.type_means(w_, t_target)                           # prediction A: the trend
    mB = ds.type_means(w_, t_last)                             # prediction B: copy-last means
    d = mA - mB
    A, B, B_ind = cells_from_means(mA, lab, R), cells_from_means(mB, lab, R), cells_from_means(mB, lab, R2)

    trS = within_trace(lab, R, K, comp)
    d2 = float((comp * (d ** 2).sum(1)).sum())
    fresh = lambda m: cells_from_means(m, lab, residuals(lab, ds.sample_cells(w_, t_last, n, rng, labels=lab)[1], K))

    between = []
    for wt in weights:
        mw = wt * mA + (1 - wt) * mB
        T = fresh(mw)
        preds = {"oracle_resample": fresh(mw), "mixture": mixture(A, B, wt, rng),
                 "paired_average": average(A, B, wt), "independent_average": average(A, B_ind, wt)}
        between.append({
            "weight_on_A": wt,
            "methods": {k: {"energy": round(energy_full(P, T), 4),
                            "type_mean_rmse": round(type_mean_rmse(lab, P, mw, comp), 4),
                            "within_trace": round(within_trace(lab, P, K, comp), 3)}
                        for k, P in preds.items()},
            "closed_form_within_trace": {
                "truth": round(trS, 3),
                "mixture": round(trS + wt * (1 - wt) * d2, 3),
                "paired_average": round(trS, 3),
                "independent_average": round((wt ** 2 + (1 - wt) ** 2) * trS, 3)},
            "best": None})
        e = {k: v["energy"] for k, v in between[-1]["methods"].items() if k != "oracle_resample"}
        between[-1]["best"] = min(e, key=e.get)

    # truth is A-world or B-world with probability 1/2 each
    TA, TB = fresh(mA), fresh(mB)
    cands = {"A_only": A, "B_only": B, "mixture": mixture(A, B, 0.5, rng),
             "paired_average": average(A, B, 0.5), "independent_average": average(A, B_ind, 0.5)}
    either = {}
    gaps = []
    for k, P in cands.items():
        either[k] = {"expected_energy": round(0.5 * energy_full(P, TA) + 0.5 * energy_full(P, TB), 4),
                     "expected_sq_type_mean_err": round(0.5 * type_mean_rmse(lab, P, mA, comp) ** 2
                                                        + 0.5 * type_mean_rmse(lab, P, mB, comp) ** 2, 4)}
        gaps.append(expected_energy_identity(P, TA, TB))
        either[k]["excess_over_floor"] = round(energy_full(P, np.concatenate([TA, TB])), 4)
    best = min(either, key=lambda k: either[k]["expected_energy"])
    return {"item": "126-ensemble-mixture-vs-average", "seed": seed,
            "setup": "A = trend prediction (stage 6 means), B = copy-last means (stage 4); both carry the "
                     "same 600 stage-4 residuals; independent_average pairs A with a fresh residual draw",
            "disagreement_sq_norm": round(d2, 3),
            "truth_between_A_and_B": between,
            "truth_is_A_or_B": {"methods": either, "best_expected_energy": best,
                                "identity_constant_spread": float(f"{np.ptp(gaps):.2e}"),
                                "identity_constant": round(float(np.mean(gaps)), 6),
                                "identity_constant_closed_form_ED_AB_over_4": round(energy_full(TA, TB) / 4, 6)}}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    print(json.dumps(run(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
