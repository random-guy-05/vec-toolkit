"""Toolkit 148: permutation tests done right: the +1 rule and restricted (stratified) shuffles.

A permutation test is valid for any statistic when the shuffled labels are
exchangeable under the null. Two details matter in practice:
  * report p = (1 + #{T* >= T}) / (1 + B), never 0, which is exactly valid
    for Monte Carlo B;
  * if a nuisance factor (stage, specimen batch, slide) is unevenly split
    between groups, shuffle only within its levels; otherwise the test
    answers "do the groups differ?" instead of "does the label matter
    within comparable cells?".
"""
import argparse
import itertools
import json

import numpy as np


def diff_means(values, mask):
    return values[mask].mean() - values[~mask].mean()


def diff_medians(values, mask):
    return np.median(values[mask]) - np.median(values[~mask])


def permuted_masks(mask, rng, n_perm, strata=None):
    """(n_perm, N) boolean masks; group sizes (within each stratum) are preserved."""
    mask = np.asarray(mask, bool)
    n = mask.size
    strata = np.zeros(n, int) if strata is None else np.asarray(strata)
    _, sid = np.unique(strata, return_inverse=True)
    base = np.argsort(sid, kind="mergesort")
    keys = rng.random((n_perm, n)) + sid[None, :] * 2.0
    order = np.argsort(keys, axis=1)
    out = np.empty((n_perm, n), bool)
    out[:, base] = mask[order]
    return out


def permutation_test(values, mask, rng, stat=diff_means, n_perm=999, strata=None,
                     alternative="two-sided"):
    """Monte Carlo permutation test. Returns (observed statistic, p)."""
    values = np.asarray(values, float)
    obs = stat(values, np.asarray(mask, bool))
    null = np.array([stat(values, m) for m in permuted_masks(mask, rng, n_perm, strata)])
    if alternative == "greater":
        k = np.sum(null >= obs - 1e-12)
    elif alternative == "less":
        k = np.sum(null <= obs + 1e-12)
    else:
        k = np.sum(np.abs(null) >= abs(obs) - 1e-12)
    return float(obs), float((1 + k) / (1 + n_perm))


def exact_permutation_p(values, mask, stat=diff_means):
    """All relabellings (small N only), two-sided."""
    values = np.asarray(values, float)
    mask = np.asarray(mask, bool)
    obs = abs(stat(values, mask))
    hits, total = 0, 0
    for c in itertools.combinations(range(values.size), int(mask.sum())):
        m = np.zeros(values.size, bool)
        m[list(c)] = True
        hits += abs(stat(values, m)) >= obs - 1e-12
        total += 1
    return hits / total


def confounded_sample(rng, n=120, stage_effect=1.0, label_effect=0.0):
    """Two stages; the 'perturbed' label is 75% late-stage, the control 25%.
    Expression depends on stage (and optionally on the label)."""
    stage = (rng.random(n) < 0.5).astype(int)
    p_label = np.where(stage == 1, 0.75, 0.25)
    label = rng.random(n) < p_label
    values = stage_effect * stage + label_effect * label + rng.normal(0, 1, n)
    return values, label, stage


def demo(seed=7, sims=200, n_perm=199):
    rng = np.random.default_rng(seed)
    out = {"n_perm": n_perm, "sims": sims}
    # +1 rule: an extreme observed split
    v = np.r_[np.zeros(10), np.full(10, 5.0)] + rng.normal(0, 0.01, 20)
    m = np.r_[np.zeros(10, bool), np.ones(10, bool)]
    out["extreme_split_p_with_plus_one"] = round(permutation_test(v, m, rng, n_perm=n_perm)[1], 4)
    out["smallest_possible_p"] = round(1 / (n_perm + 1), 4)
    # calibration on balanced null data, median statistic
    pv = [permutation_test(rng.standard_cauchy(40), np.arange(40) < 20, rng, diff_medians, n_perm)[1]
          for _ in range(sims)]
    out["balanced_null_heavy_tailed_median_stat"] = {
        "rejection_rate_0.05": round(float(np.mean(np.array(pv) <= 0.05)), 4),
        "mean_p": round(float(np.mean(pv)), 4)}
    # confounded: label has no within-stage effect
    un, st = [], []
    for _ in range(sims):
        v, lab, stage = confounded_sample(rng)
        un.append(permutation_test(v, lab, rng, n_perm=n_perm)[1] <= 0.05)
        st.append(permutation_test(v, lab, rng, n_perm=n_perm, strata=stage)[1] <= 0.05)
    out["stage_confounded_no_label_effect"] = {
        "unstratified_rejection_rate": round(float(np.mean(un)), 4),
        "stratified_rejection_rate": round(float(np.mean(st)), 4)}
    pw = []
    for _ in range(sims):
        v, lab, stage = confounded_sample(rng, label_effect=0.6)
        pw.append(permutation_test(v, lab, rng, n_perm=n_perm, strata=stage)[1] <= 0.05)
    out["stage_confounded_label_effect_0.6_stratified_power"] = round(float(np.mean(pw)), 4)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
