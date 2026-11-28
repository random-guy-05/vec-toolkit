#!/usr/bin/env python3
"""Methods Kit 194: invariant causal prediction.

Predictors that are merely correlated with a target can stop working in a new
condition. Predictors whose relation to the target is *invariant* across
conditions (batches, genotypes, perturbations, stages) are the ones a model
can rely on when the condition changes. Invariant causal prediction (ICP)
tests every subset S of candidate features: S is accepted if the residuals
of a pooled regression of y on S look the same in every environment (same
mean and variance). The output is the intersection of all accepted subsets,
which with probability >= 1 - alpha contains only true direct causes of y.

Background: Peters, Buhlmann & Meinshausen, "Causal inference by using
invariant prediction", JRSS B, 2016. This is a minimal linear-Gaussian
NumPy version with Bonferroni correction over environments.
NumPy + stdlib only. All data are synthetic.
"""
import argparse
import itertools
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def _betacf(a, b, x):
    tiny, c, d = 1e-300, 1.0, 1.0 - (a + b) * x / (a + 1.0)
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        for aa in (m * (b - m) * x / ((a - 1 + m2) * (a + m2)), -(a + m) * (a + b + m) * x / ((a + m2) * (a + 1 + m2))):
            d = 1.0 + aa * d
            d = d if abs(d) > tiny else tiny
            c = 1.0 + aa / c
            c = c if abs(c) > tiny else tiny
            d = 1.0 / d
            h *= d * c
        if abs(d * c - 1.0) < 1e-14:
            break
    return h


def betainc(a, b, x):
    """Regularised incomplete beta function I_x(a, b)."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x))
    if x < (a + 1) / (a + b + 2):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1 - x) / b


def t_pvalue(t, df):
    """Two-sided p-value of a Student t statistic."""
    return betainc(df / 2.0, 0.5, df / (df + t * t))


def f_cdf(f, d1, d2):
    return betainc(d1 / 2.0, d2 / 2.0, d1 * f / (d1 * f + d2))


def _residuals(X, y, S):
    A = np.c_[np.ones(len(y)), X[:, list(S)]]
    return y - A @ np.linalg.lstsq(A, y, rcond=None)[0]


def invariance_pvalue(X, y, env, S):
    """p-value for 'the residuals of y ~ X[S] have the same distribution in all
    environments': for each environment compare its residual mean (t test) and
    variance (F test) with the others', Bonferroni over the two tests and over
    the environments."""
    res = _residuals(X, y, S)
    envs = np.unique(env)
    best = 1.0
    for e in envs:
        a, b = res[env == e], res[env != e]
        n1, n2 = len(a), len(b)
        sp = math.sqrt(((n1 - 1) * a.var(ddof=1) + (n2 - 1) * b.var(ddof=1)) / (n1 + n2 - 2))
        pt = t_pvalue((a.mean() - b.mean()) / (sp * math.sqrt(1 / n1 + 1 / n2) + 1e-300), n1 + n2 - 2)
        F = a.var(ddof=1) / b.var(ddof=1)
        c = f_cdf(F, n1 - 1, n2 - 1)
        pf = 2 * min(c, 1 - c)
        best = min(best, 2 * min(pt, pf))
    return min(1.0, len(envs) * best)


def icp(X, y, env, alpha=0.05):
    """Test every subset. Returns dict(accepted=[(S, p)], estimate=sorted tuple)."""
    p = X.shape[1]
    accepted = []
    for size in range(p + 1):
        for S in itertools.combinations(range(p), size):
            pv = invariance_pvalue(X, y, env, S)
            if pv > alpha:
                accepted.append((S, pv))
    if not accepted:
        return {"accepted": [], "estimate": ()}
    inter = set(accepted[0][0])
    for S, _ in accepted[1:]:
        inter &= set(S)
    return {"accepted": accepted, "estimate": tuple(sorted(inter))}


def simulate(rng, n=400, envs=("obs", "do_x1", "do_x2", "do_x3")):
    """x1 -> x2, (x1, x2) -> y, y -> x3 (a child), x1 -> x4 (a non-parent
    correlated with y), x5 pure noise. Each environment intervenes on one
    variable by replacing its mechanism. True parents of y: x1 and x2 (columns 0, 1)."""
    Xs, ys, es = [], [], []
    for k, e in enumerate(envs):
        x1 = rng.normal(2.0, 1.5, n) if e == "do_x1" else rng.normal(size=n)
        x2 = rng.normal(1.5, 1.5, n) if e == "do_x2" else 0.5 * x1 + rng.normal(size=n)
        y = 1.5 * x1 - 1.0 * x2 + rng.normal(size=n)
        x3 = rng.normal(0, 2.0, n) if e == "do_x3" else 0.8 * y + rng.normal(size=n)
        x4 = 0.7 * x1 + rng.normal(size=n)
        x5 = rng.normal(size=n)
        Xs.append(np.c_[x1, x2, x3, x4, x5])
        ys.append(y)
        es.append(np.full(n, k))
    return np.vstack(Xs), np.concatenate(ys), np.concatenate(es)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    X, y, env = simulate(rng)
    res = icp(X, y, env)
    names = ["x1", "x2", "x3_child_of_y", "x4_child_of_x1", "x5_noise"]
    A = np.c_[np.ones(len(y)), X]
    pooled = np.linalg.lstsq(A, y, rcond=None)[0][1:]
    hits, subset_ok, no_env_nonempty = 0, 0, 0
    reps = 40
    for r in range(reps):
        r_rng = np.random.default_rng(seed * 1000 + r)
        Xr, yr, er = simulate(r_rng)
        est = icp(Xr, yr, er)["estimate"]
        subset_ok += set(est) <= {0, 1}
        hits += est == (0, 1)
        Xn, yn, en = simulate(r_rng, envs=("obs", "obs", "obs", "obs"))
        no_env_nonempty += len(icp(Xn, yn, en)["estimate"]) > 0
    return {"item": "194-invariant-causal-prediction", "seed": seed, "features": names,
            "true_parents_of_y": ["x1", "x2"],
            "pooled_regression_coefficients": [_r(v, 3) for v in pooled],
            "n_subsets_accepted": len(res["accepted"]),
            "accepted_subsets": [list(S) for S, _ in res["accepted"]],
            "icp_estimate": [names[i] for i in res["estimate"]],
            "repeats": reps,
            "fraction_estimate_inside_true_parents": _r(subset_ok / reps, 3),
            "fraction_estimate_equals_true_parents": _r(hits / reps, 3),
            "fraction_nonempty_when_environments_are_identical": _r(no_env_nonempty / reps, 3)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
