#!/usr/bin/env python3
"""Methods Kit 010: regressing out a covariate that is confounded with biology (teach).

A common preprocessing step regresses every gene on a technical covariate (log total
counts, mitochondrial fraction, a batch score) and keeps the residuals. If that
covariate also differs between cell types, the regression removes part of the type
difference. For a binary type t and a covariate c, the type gap left in the residuals is
exactly

    gap_after = gap_true * (1 - R^2(t, c))      (noise-free, in-sample OLS)

where R^2 is the squared correlation between the type indicator and the covariate.
Putting the type in the design (y ~ 1 + c + t), which is the same as regressing the
covariate within each type, keeps the type gap and still removes the covariate effect,
as long as c is not a function of t.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def design(*columns):
    """Design matrix [1, columns...] of shape (cells, 1 + len(columns))."""
    n = len(np.asarray(columns[0]))
    return np.column_stack([np.ones(n)] + [np.asarray(c, float) for c in columns])


def regress_out(Y, C, remove):
    """Fit Y (cells, genes) on design C by OLS and subtract only the columns in `remove`.

    Returns (residualised Y, coefficients of shape (C.shape[1], genes)). Columns of C that
    are not removed (intercept, biology) stay in the data. Raises ValueError when C is
    rank deficient, because then the effects cannot be separated.
    """
    C = np.asarray(C, float)
    if np.linalg.matrix_rank(C) < C.shape[1]:
        raise ValueError("design is rank deficient: the covariate is a function of the other columns")
    beta = np.linalg.lstsq(C, Y, rcond=None)[0]
    remove = list(remove)
    return Y - C[:, remove] @ beta[remove], beta


def type_gap(Y, t):
    """Mean of each gene in type 1 minus type 0."""
    t = np.asarray(t, bool)
    return Y[t].mean(0) - Y[~t].mean(0)


def r2_type_covariate(t, c):
    """Squared Pearson correlation between the type indicator and the covariate."""
    return float(np.corrcoef(np.asarray(t, float), c)[0, 1] ** 2)


def simulate(seed, shift, n_cells=800, n_genes=120, frac_type1=0.4, noise=1.0):
    """Cells of two types; the covariate is shifted by `shift` (in SD units) in type 1.

    Gene groups: 0-39 type effect only (a = 1, b = 0), 40-79 covariate effect only
    (a = 0, b = 0.8), 80-119 both (a = 1, b = 0.8). Returns Y, t, c, a, b.
    """
    rng = np.random.default_rng(seed)
    t = (rng.random(n_cells) < frac_type1).astype(float)
    c = shift * t + rng.normal(0, 1, n_cells)
    a = np.r_[np.ones(40), np.zeros(40), np.ones(40)][:n_genes]
    b = np.r_[np.zeros(40), np.full(40, 0.8), np.full(40, 0.8)][:n_genes]
    Y = rng.normal(2.0, 0.3, n_genes)[None, :] + np.outer(t, a) + np.outer(c, b) + rng.normal(0, noise, (n_cells, n_genes))
    return Y, t, c, a, b


def analyse(seed, shift):
    Y, t, c, a, b = simulate(seed, shift)
    r2 = r2_type_covariate(t, c)
    naive, beta_n = regress_out(Y, design(c), remove=[1])
    joint, beta_j = regress_out(Y, design(c, t), remove=[1])
    bio = a > 0
    cov = b > 0
    return {"covariate_shift_sd": shift,
            "r2_type_vs_covariate": _r(r2, 3),
            "type_gap_kept_fraction": {
                "predicted_1_minus_r2": _r(1 - r2, 3),
                "naive_regression": _r(type_gap(naive, t)[bio].mean() / a[bio].mean(), 3),
                "type_in_design": _r(type_gap(joint, t)[bio].mean() / a[bio].mean(), 3)},
            "covariate_coef_mean_true_0.8": {
                "naive_regression": _r(beta_n[1, cov].mean(), 3),
                "type_in_design": _r(beta_j[1, cov].mean(), 3)},
            "spurious_covariate_coef_on_type_only_genes": _r(beta_n[1, (a > 0) & (b == 0)].mean(), 3)}


def run_demo(seed=7):
    out = {"item": "010-regressing-confounded-covariate", "seed": seed,
           "true_type_gap": 1.0, "true_covariate_coef": 0.8,
           "sweep": [analyse(seed, s) for s in (0.0, 0.5, 1.0, 2.0, 4.0)]}
    _, t, _, _, _ = simulate(seed, 0.0)
    try:
        regress_out(np.zeros((len(t), 1)), design(2.0 * t, t), remove=[1])
        out["covariate_equal_to_type"] = "fitted"
    except ValueError as e:
        out["covariate_equal_to_type"] = "not identifiable: " + str(e)
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
