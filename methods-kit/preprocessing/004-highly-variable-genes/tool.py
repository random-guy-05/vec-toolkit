#!/usr/bin/env python3
"""Methods Kit 004: highly variable genes, binned dispersion versus residual variance.

Choosing genes before PCA is a bet on which genes carry structure. Because count
variance grows with the mean, ranking genes by raw variance or raw variance/mean
mostly ranks them by expression. This item implements three scores and tests
them on planted genes:
  * variance / mean of depth-normalised counts (naive)
  * dispersion z-scored within bins of mean expression (Seurat-style)
  * variance of analytic Pearson residuals (no binning)
The question is not only "are planted genes ranked high?" but "is the score
independent of expression for genes with no structure?".

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def _rank(a):
    r = np.empty(len(a))
    r[np.argsort(a, kind="stable")] = np.arange(len(a))
    return r


def spearman(a, b):
    ra, rb = _rank(np.asarray(a, float)), _rank(np.asarray(b, float))
    return float(np.corrcoef(ra, rb)[0, 1])


def auc(score, positive):
    """P(score of a random positive > score of a random negative), ties count half."""
    s = np.asarray(score, float)
    pos, neg = s[positive], s[~positive]
    g = (pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean()
    return float(g)


def naive_dispersion(X):
    """Variance / mean of library-size-normalised counts."""
    N = X / X.sum(1, keepdims=True) * X.sum(1).mean()
    m, v = N.mean(0), N.var(0, ddof=1)
    return np.where(m > 0, v / np.where(m > 0, m, 1), 0.0)


def binned_dispersion(X, n_bins=20):
    """Seurat-style score: log(variance/mean), z-scored within equal-width bins of log mean."""
    N = X / X.sum(1, keepdims=True) * X.sum(1).mean()
    m, v = N.mean(0), N.var(0, ddof=1)
    ok = (m > 0) & (v > 0)
    disp = np.full(len(m), -np.inf)
    disp[ok] = np.log(v[ok] / m[ok])
    score = np.full(len(m), -np.inf)
    lm = np.log(m[ok])
    edges = np.linspace(lm.min(), lm.max() + 1e-9, n_bins + 1)
    b = np.clip(np.searchsorted(edges, lm, side="right") - 1, 0, n_bins - 1)
    z = np.zeros(ok.sum())
    d = disp[ok]
    for k in range(n_bins):
        sel = b == k
        if sel.sum() > 1:
            sd = d[sel].std()
            z[sel] = (d[sel] - d[sel].mean()) / (sd if sd > 0 else 1.0)
    score[ok] = z
    return score


def residual_variance(X, theta=100.0):
    """Variance of clipped analytic Pearson residuals per gene (Lause et al. 2021)."""
    n_c, g = X.sum(1), X.sum(0)
    mu = np.outer(n_c, g) / X.sum()
    with np.errstate(divide="ignore", invalid="ignore"):
        R = np.where(mu > 0, (X - mu) / np.sqrt(mu + mu * mu / theta), 0.0)
    R = np.clip(R, -np.sqrt(len(X)), np.sqrt(len(X)))
    return R.var(0)


def simulate(seed, n_cells=1500, n_genes=1500, n_var=120, fold=3.0, theta=50.0, structure=True):
    """NB counts with `n_var` planted genes up `fold`-fold in one of three subpopulations."""
    rng = np.random.default_rng(seed)
    p = np.exp(rng.normal(np.log(1e-3), 1.3, n_genes))
    p /= p.sum()
    depth = np.exp(rng.normal(np.log(3000), 0.5, n_cells))
    grp = rng.integers(0, 3, n_cells)
    var = np.zeros(n_genes, bool)
    var[rng.choice(n_genes, n_var, replace=False)] = True
    which = rng.integers(0, 3, n_genes)
    P = np.tile(p, (n_cells, 1))
    if structure:
        for g in np.nonzero(var)[0]:
            P[grp == which[g], g] *= fold
    mu = depth[:, None] * P / P.sum(1, keepdims=True)
    X = rng.poisson(mu * rng.gamma(theta, 1.0 / theta, mu.shape)).astype(float)
    return X, var


def top_k_precision(score, positive, k):
    s = np.where(np.isfinite(score), score, -1e18)
    top = np.argsort(-s, kind="stable")[:k]
    return float(positive[top].mean())


def run_demo(seed=7):
    X, var = simulate(seed)
    mean = X.mean(0)
    scores = {"naive_variance_over_mean": naive_dispersion(X),
              "binned_dispersion": binned_dispersion(X),
              "residual_variance_theta100": residual_variance(X, 100.0),
              "residual_variance_theta50_true": residual_variance(X, 50.0)}
    tert = np.digitize(mean, np.quantile(mean, [1 / 3, 2 / 3]))
    out = {"item": "004-highly-variable-genes", "seed": seed, "n_genes": int(X.shape[1]), "n_planted": int(var.sum())}
    Xn, _ = simulate(seed + 1000, structure=False)           # same design, no planted structure
    mean_n = Xn.mean(0)
    sc_null = {"naive_variance_over_mean": naive_dispersion(Xn), "binned_dispersion": binned_dispersion(Xn),
               "residual_variance_theta100": residual_variance(Xn, 100.0),
               "residual_variance_theta50_true": residual_variance(Xn, 50.0)}
    for name, s in scores.items():
        fin = np.where(np.isfinite(s), s, np.nanmin(s[np.isfinite(s)]))
        out[name] = {
            "auc_all": _r(auc(fin, var), 3),
            "precision_at_n_planted": _r(top_k_precision(s, var, int(var.sum())), 3),
            "auc_by_expression_tertile": [_r(auc(fin[tert == t], var[tert == t]), 3) for t in range(3)],
            "spearman_with_mean_on_null_data": _r(spearman(np.where(np.isfinite(sc_null[name]), sc_null[name], 0.0), mean_n), 3)}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
