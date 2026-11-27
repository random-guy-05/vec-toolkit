"""Toolkit 147: pseudoreplication. Cells are not independent replicates of a condition.

When cells come from a few specimens (embryos, hearts) and specimens differ,
a cell-level test treats thousands of correlated cells as independent and
its false-positive rate explodes. The fix is to test at the level that was
replicated: pseudobulk (specimen means) or specimen-label permutation.
Design effect: Var inflation = 1 + (m - 1) ICC for m cells per specimen.
"""
import argparse
import itertools
import json
import math

import numpy as np


# ---- Student t distribution via the regularised incomplete beta function ----
def _betacf(a, b, x, itmax=300, eps=3e-14):
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
    h = d
    for m in range(1, itmax + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1.0 + aa / c if abs(c) > 1e-300 else 1e300
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1.0 + aa / c if abs(c) > 1e-300 else 1e300
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def betainc(a, b, x):
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                     + a * math.log(x) + b * math.log1p(-x))
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


def t_two_sided_p(t, df):
    return min(1.0, betainc(df / 2.0, 0.5, df / (df + t * t)))


def welch_t(x, y):
    """Welch two-sample t test: returns (t, df, two-sided p)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    vx, vy = x.var(ddof=1) / x.size, y.var(ddof=1) / y.size
    se2 = vx + vy
    if se2 <= 0:
        return 0.0, float(x.size + y.size - 2), 1.0
    t = (y.mean() - x.mean()) / math.sqrt(se2)
    df = se2 ** 2 / (vx ** 2 / (x.size - 1) + vy ** 2 / (y.size - 1))
    return float(t), float(df), t_two_sided_p(t, df)


def mwu_p(x, y):
    a = np.concatenate([x, y])
    order = np.argsort(a, kind="mergesort")
    s = a[order]
    e = np.flatnonzero(np.r_[True, s[1:] != s[:-1], True])
    r = np.empty(a.size)
    r[order] = np.repeat((e[:-1] + e[1:] - 1) / 2.0 + 1.0, np.diff(e))
    n1, n2, n = len(x), len(y), a.size
    t = np.diff(e)
    var = n1 * n2 / 12.0 * ((n + 1) - np.sum(t ** 3 - t) / (n * (n - 1)))
    d = abs(r[:n1].sum() - n1 * (n1 + 1) / 2.0 - n1 * n2 / 2.0)
    return min(1.0, math.erfc(max(d - 0.5, 0) / math.sqrt(2 * var)))


def pseudobulk(values, specimen):
    """Mean value per specimen, in sorted specimen order."""
    ids = np.unique(specimen)
    return np.array([values[specimen == i].mean() for i in ids]), ids


def specimen_permutation_p(means_a, means_b):
    """Exact permutation p on the difference of specimen means (all relabellings)."""
    pooled = np.r_[means_a, means_b]
    na = len(means_a)
    obs = abs(np.mean(means_b) - np.mean(means_a))
    stats = []
    for c in itertools.combinations(range(pooled.size), na):
        mask = np.zeros(pooled.size, bool)
        mask[list(c)] = True
        stats.append(abs(pooled[~mask].mean() - pooled[mask].mean()))
    return float(np.mean(np.array(stats) >= obs - 1e-12))


def icc_oneway(values, groups):
    """ANOVA estimator of the intraclass correlation (balanced or near-balanced)."""
    ids = np.unique(groups)
    k = len(values) / len(ids)
    means = np.array([values[groups == i].mean() for i in ids])
    msb = k * np.sum((means - values.mean()) ** 2) / (len(ids) - 1)
    msw = sum(np.sum((values[groups == i] - m) ** 2) for i, m in zip(ids, means)) / (len(values) - len(ids))
    return float(max(0.0, (msb - msw) / (msb + (k - 1) * msw)))


def design_effect(cells_per_specimen, icc):
    return 1.0 + (cells_per_specimen - 1.0) * icc


def simulate(rng, specimens=4, cells=250, specimen_sd=0.3, effect=0.0):
    """Two conditions x `specimens` each; value = effect*cond + specimen offset + cell noise."""
    cond = np.repeat([0, 1], specimens * cells)
    spec = np.repeat(np.arange(2 * specimens), cells)
    offs = rng.normal(0, specimen_sd, 2 * specimens)
    values = effect * cond + offs[spec] + rng.normal(0, 1, cond.size)
    return values, cond, spec


def rejection_rates(rng, specimen_sd, effect=0.0, reps=200, alpha=0.05, specimens=4, cells=250):
    hits = {"cell_level_mwu": 0, "cell_level_welch": 0, "pseudobulk_welch": 0, "specimen_permutation": 0}
    for _ in range(reps):
        v, c, s = simulate(rng, specimens, cells, specimen_sd, effect)
        hits["cell_level_mwu"] += mwu_p(v[c == 0], v[c == 1]) < alpha
        hits["cell_level_welch"] += welch_t(v[c == 0], v[c == 1])[2] < alpha
        m0, _ = pseudobulk(v[c == 0], s[c == 0])
        m1, _ = pseudobulk(v[c == 1], s[c == 1])
        hits["pseudobulk_welch"] += welch_t(m0, m1)[2] < alpha
        hits["specimen_permutation"] += specimen_permutation_p(m0, m1) < alpha
    return {k: round(h / reps, 4) for k, h in hits.items()}


def demo(seed=7):
    rng = np.random.default_rng(seed)
    out = {"design": "2 conditions x 4 specimens x 250 cells, cell sd 1", "alpha": 0.05,
           "false_positive_rate_by_specimen_sd": {}}
    for sd in (0.0, 0.1, 0.3):
        out["false_positive_rate_by_specimen_sd"][str(sd)] = rejection_rates(rng, sd)
    v, c, s = simulate(rng, specimen_sd=0.3)
    icc = icc_oneway(v, s)
    out["icc_true_sd_0.3"] = round(0.09 / 1.09, 4)
    out["icc_estimated"] = round(icc, 4)
    out["design_effect"] = round(design_effect(250, icc), 2)
    out["effective_cells_per_condition"] = round(1000 / design_effect(250, icc), 1)
    out["power_effect_0.5_specimen_sd_0.3"] = rejection_rates(rng, 0.3, effect=0.5)
    out["note"] = "specimen_permutation with 4 vs 4 has smallest attainable p = 2/70 = 0.0286"
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
