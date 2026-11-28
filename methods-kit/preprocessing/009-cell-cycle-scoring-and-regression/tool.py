#!/usr/bin/env python3
"""Methods Kit 009: cell-cycle scoring and what regressing it out removes.

Cycling cells switch on S-phase and G2/M gene sets; the signal can dominate a PCA
and hide the biology you care about. A module score summarises each set per cell:
the mean of the set minus the mean of control genes drawn from the same expression
bins, so that depth and overall expression drop out. Regression then removes the
linear effect of the two scores from every gene. This item implements the score,
a phase call and the regression, and shows both sides: the cycle signal is gone, but
so is any part of a difference between cell types that runs through the cycle.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def module_score(Y, genes, n_bins=25, n_ctrl=5, seed=0, exclude=()):
    """Mean of `genes` minus the mean of expression-matched control genes, per cell.

    Y: (cells, genes) log-scale expression. Genes are ranked by mean expression and cut
    into `n_bins` equal-sized bins; for each gene in the set, `n_ctrl` control genes are
    drawn without replacement from its bin, excluding `exclude` and the set itself.
    """
    genes = np.asarray(genes, dtype=int)
    if not genes.size or n_ctrl < 1 or n_bins < 1:
        raise ValueError("provide marker genes, positive bins, and positive control count")
    gm = Y.mean(0)
    order = np.argsort(gm, kind="stable")
    bin_of = np.empty(len(gm), int)
    bin_of[order] = np.minimum(np.arange(len(gm)) * n_bins // len(gm), n_bins - 1)
    banned = np.zeros(len(gm), bool)
    banned[genes] = True
    banned[np.asarray(list(exclude), int)] = True
    rng = np.random.default_rng(seed)
    ctrl = []
    for g in genes:
        pool = np.nonzero((bin_of == bin_of[g]) & ~banned)[0]
        ctrl.extend(rng.choice(pool, min(n_ctrl, len(pool)), replace=False))
    ctrl = np.unique(np.asarray(ctrl, dtype=int))
    if not ctrl.size:
        raise ValueError("no matched controls available; use fewer expression bins or exclusions")
    return Y[:, genes].mean(1) - Y[:, ctrl].mean(1)


def assign_phase(s_score, g2m_score):
    """Seurat-style call: G1 if both scores <= 0, otherwise the phase with the higher score."""
    phase = np.where(s_score >= g2m_score, "S", "G2M")
    return np.where(np.maximum(s_score, g2m_score) <= 0, "G1", phase)


def regress_out(Y, covariates):
    """Residuals of every gene after OLS on [1, covariates] with the original gene means restored.

    Returns (corrected, coefficients) with coefficients of shape (n_covariates, genes).
    """
    C = np.atleast_2d(np.asarray(covariates, dtype=float)).T
    if len(C) != len(Y):
        raise ValueError("each covariate must have one value per cell")
    C = C - C.mean(axis=0)
    beta = np.linalg.lstsq(C, Y - Y.mean(axis=0), rcond=None)[0]
    return Y - C @ beta, beta


def simulate(seed, n_cells=900, n_genes=400):
    """Two cell types with different cycling fractions, on log-scale expression.

    Gene groups (index ranges): S markers (50), G2M markers (50), pure type-B genes (40),
    pure type-A genes (40), type-A genes that also load on cycling (40).
    """
    rng = np.random.default_rng(seed)
    typ = np.r_[np.zeros(n_cells // 2, int), np.ones(n_cells - n_cells // 2, int)]       # 0 = A, 1 = B
    probs = np.array([[0.4, 0.3, 0.3], [0.9, 0.05, 0.05]])
    phase = np.array([rng.choice(3, p=probs[t]) for t in typ])                          # 0 G1, 1 S, 2 G2M
    mu = rng.uniform(0.5, 4.0, n_genes)
    depth = rng.normal(0, 0.5, n_cells)
    idx = np.arange(n_genes)
    groups = {"S": idx[:50], "G2M": idx[50:100], "typeB": idx[100:140], "typeA": idx[140:180], "typeA_cycling": idx[180:220]}
    Y = mu[None, :] + depth[:, None] + rng.normal(0, 1.0, (n_cells, n_genes))
    Y[np.ix_(phase == 1, groups["S"])] += 1.5
    Y[np.ix_(phase == 2, groups["G2M"])] += 1.5
    Y[np.ix_(typ == 1, groups["typeB"])] += 1.5
    Y[np.ix_(typ == 0, groups["typeA"])] += 1.0
    Y[np.ix_(typ == 0, groups["typeA_cycling"])] += 1.0
    Y[np.ix_(phase > 0, groups["typeA_cycling"])] += 0.8
    return Y, typ, phase, depth, groups


def run_demo(seed=7):
    Y, typ, phase, depth, groups = simulate(seed)
    s_set, g_set = groups["S"][:30], groups["G2M"][:30]          # the routine uses a partial marker list
    sc_s = module_score(Y, s_set, seed=seed, exclude=np.r_[groups["S"], groups["G2M"]])
    sc_g = module_score(Y, g_set, seed=seed, exclude=np.r_[groups["S"], groups["G2M"]])
    raw_s, raw_g = Y[:, s_set].mean(1), Y[:, g_set].mean(1)
    called = assign_phase(sc_s, sc_g)
    truth = np.array(["G1", "S", "G2M"])[phase]
    Yc, beta = regress_out(Y, [sc_s, sc_g])
    def gap(Z, name):                                           # type A minus type B, mean over a gene group
        return Z[typ == 0][:, groups[name]].mean() - Z[typ == 1][:, groups[name]].mean()
    def r2(Z, name):
        return float(1 - Z[:, groups[name]].var(0).sum() / Y[:, groups[name]].var(0).sum())
    return {"item": "009-cell-cycle-scoring-and-regression", "seed": seed,
            "depth_effect_corr_with_score": {"raw_set_mean_S": _r(np.corrcoef(raw_s, depth)[0, 1], 3),
                                              "control_subtracted_S": _r(np.corrcoef(sc_s, depth)[0, 1], 3)},
            "phase_call_accuracy": _r((called == truth).mean(), 3),
            "phase_call_accuracy_by_true_phase": {p: _r((called[truth == p] == p).mean(), 3) for p in ("G1", "S", "G2M")},
            "variance_removed_by_regression": {"S_markers": _r(r2(Yc, "S"), 3), "G2M_markers": _r(r2(Yc, "G2M"), 3),
                                                "typeB_genes": _r(r2(Yc, "typeB"), 3)},
            "type_A_minus_B_gap_before_after": {
                "typeA_genes_no_cycle_link": [_r(gap(Y, "typeA"), 3), _r(gap(Yc, "typeA"), 3)],
                "typeA_genes_with_cycle_link": [_r(gap(Y, "typeA_cycling"), 3), _r(gap(Yc, "typeA_cycling"), 3)]},
            "mean_score_A_minus_B": {"S": _r(sc_s[typ == 0].mean() - sc_s[typ == 1].mean(), 3),
                                      "G2M": _r(sc_g[typ == 0].mean() - sc_g[typ == 1].mean(), 3)}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
