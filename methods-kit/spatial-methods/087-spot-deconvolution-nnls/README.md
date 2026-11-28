# Methods Kit 087 — Spot deconvolution with non-negative least squares

**Area:** spatial-methods · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A spot in a spot-based spatial assay covers several cells. If each cell type has a reference profile, a spot's expression is roughly a non-negative mixture of those profiles, and non-negative least squares (NNLS) recovers the mixing proportions with the sign constraint built in. This item implements the Lawson–Hanson active-set NNLS solver from scratch, adds a variance-weighted refit for count noise, and shows what sequencing depth and near-identical reference profiles do to the answer.

**Background:** NNLS active-set algorithm, Lawson & Hanson, *Solving Least Squares Problems* (Prentice-Hall 1974); NNLS as a baseline for expression deconvolution, e.g. Abbas et al., PLoS ONE 2009 (bulk tissue). A minimal NumPy implementation of the idea, not a port of any deconvolution package.

## Where it helps
Spot-based spatial data (55 µm spots, slide-seq beads, binned imaging data) with a matching single-cell reference, to map cell-type proportions across a section; pseudobulk samples or bulk RNA-seq of dissected embryo regions, to estimate composition. It is the baseline that more elaborate methods (item 088) should beat, and its collinearity behaviour applies to all of them.

## How it works
For a spot y (genes) and signature matrix S (genes x types, columns sum to 1), solve

    min_p ||S p − y||^2  subject to  p >= 0,   proportions = p / sum(p).

**Lawson–Hanson:** keep a passive set P of free (positive) coefficients. Repeatedly add the coordinate with the largest gradient w = S'(y − S p) (the one that most wants to grow), solve unconstrained least squares on P, and if any coefficient would go negative step back along the line to the first boundary and drop it from P. Stop when every coefficient outside P has w <= 0: these are the KKT conditions, so the solution is exact.

**Variance weighting:** counts have variance roughly proportional to their mean, so high-expression genes dominate an unweighted fit. One refit with row weights 1 / sqrt(S p_hat + floor) gives approximately inverse-variance weighting.

**Clipped OLS** (unconstrained least squares, set negatives to zero, renormalise) is the shortcut it is compared with.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/spatial-methods/087-spot-deconvolution-nnls/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "087-spot-deconvolution-nnls",
      "seed": 7,
      "n_genes": 300,
      "n_types": 8,
      "condition_number_of_S": 3.03,
      "by_depth": {
        "counts_per_spot=300": {
          "rmse_ols_clipped": 0.0459,
          "rmse_nnls": 0.0459,
          "rmse_weighted_nnls": 0.0411,
          "fraction_negative_ols_coefficients": 0.204,
          "corr_weighted_nnls": 0.9664,
          "fraction_exact_zeros_nnls": 0.21,
          "fraction_true_zeros": 0.106
        },
        "counts_per_spot=1500": {
          "rmse_ols_clipped": 0.0214,
          "rmse_nnls": 0.0212,
          "rmse_weighted_nnls": 0.0185,
          "fraction_negative_ols_coefficients": 0.142,
          "corr_weighted_nnls": 0.9932,
          "fraction_exact_zeros_nnls": 0.147,
          "fraction_true_zeros": 0.101
        },
        "counts_per_spot=8000": {
          "rmse_ols_clipped": 0.0097,
          "rmse_nnls": 0.0096,
          "rmse_weighted_nnls": 0.0084,
          "fraction_negative_ols_coefficients": 0.095,
          "corr_weighted_nnls": 0.9987,
          "fraction_exact_zeros_nnls": 0.092,
          "fraction_true_zeros": 0.102
        }
      },
      "collinear_signatures": {
        "copy_fraction=0.00": {
          "condition_number": 3.0,
          "mean_abs_error_type7_alone": 0.0132,
          "mean_abs_error_types6+7_summed": 0.0192
        },
        "copy_fraction=0.70": {
          "condition_number": 10.0,
          "mean_abs_error_type7_alone": 0.0344,
          "mean_abs_error_types6+7_summed": 0.0199
        },
        "copy_fraction=0.95": {
          "condition_number": 66.1,
          "mean_abs_error_type7_alone": 0.0713,
          "mean_abs_error_types6+7_summed": 0.0186
        }
      }
    }

## Reading the result
- **Depth:** the error of the weighted NNLS proportions falls from 0.0411 RMSE at 300 counts per spot to 0.0185 at 1,500 and 0.0084 at 8,000, roughly as 1/sqrt(depth).
- **Weighting matters more than the constraint here:** plain NNLS and clipped OLS are almost identical (0.0212 against 0.0214 at 1,500 counts), while the variance-weighted refit improves both at every depth. Unconstrained OLS does produce negative coefficients (20.4% of them at 300 counts), so clipping is doing real work, but with a well-conditioned reference (condition number 3.03) it lands close to the NNLS answer.
- **Sparsity:** NNLS returns exact zeros, 21% of coefficients at 300 counts against 10.6% true near-zero proportions; at low depth it over-zeroes small types, and at 8,000 counts the two agree (9.2% against 10.2%).
- **Collinearity:** as type 7's profile becomes a 95% copy of type 6's, the condition number rises from 3.0 to 66.1 and the error for type 7 alone rises from 0.0132 to 0.0713, while the error of types 6 + 7 summed stays near 0.019. When two reference types are nearly identical, report their sum.

## Use it in your own project
- `nnls(A, b)` solves one problem; it is general-purpose.
- `deconvolve(Y, S, weighted=True, floor=None)`: `Y` `(n_spots, n_genes)` normalised to the same scale as `S` (for example counts / total counts), `S` `(n_genes, n_types)` mean profiles from your reference, columns summing to 1. Returns proportions and raw coefficients.

Build S from marker-rich genes (a few hundred), using the same gene identifiers and normalisation as the spatial data. Merge or flag reference types whose profiles correlate above about 0.95. For production use scipy's `nnls`, or a likelihood-based method with platform effects (item 088; RCTD, cell2location).

## Limits
No platform effect between reference and spatial assay (item 088 handles that), no overdispersion, and no spatial smoothing of proportions. The reference is assumed complete: a cell type missing from S is absorbed into the others.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
