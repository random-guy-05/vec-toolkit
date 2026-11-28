# Methods Kit 002 — Analytic Pearson residuals for negative-binomial counts

**Area:** preprocessing · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Log-normalisation leaves the variance of a gene dependent on how highly it is expressed, and it leaves some depth signal in the data. Analytic Pearson residuals replace it: the expected count of gene g in cell c is estimated from the margins of the matrix, and the observed count is standardised against a negative-binomial variance. There is nothing to fit. This item implements the residuals and tests the properties that make them useful as input to PCA or feature selection.

**Background:** Analytic Pearson residuals, Lause, Berens & Kobak, Genome Biology 2021 (building on Hafemeister & Satija, Genome Biology 2019, who used regularised negative-binomial regression). This is a minimal NumPy implementation of the idea in the first paper.

## Where it helps
Any scRNA-seq or imaging-count matrix where cells differ in depth and genes differ widely in mean expression, which is nearly all of them: PCA, nearest-neighbour graphs and highly-variable-gene selection on atlases or developmental time courses all get a more even weighting of genes. It is also a cheap way to see which genes vary beyond depth, because the variance of a gene's residuals is about 1 unless the gene has real structure.

## How it works
With `n_c` the cell total, `g_g` the gene total and `N` the grand total, the expected count is `mu_cg = n_c g_g / N`. The residual is

    r_cg = (x_cg - mu_cg) / sqrt(mu_cg + mu_cg^2 / theta)

where `theta` is the negative-binomial inverse dispersion (`theta = inf` is Poisson; values near 100 are a common default). Residuals are clipped at `+-sqrt(n_cells)` so that a few extreme cells cannot dominate a gene. The choice of `theta` matters little for genes with low mean and more for highly expressed genes.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/preprocessing/002-analytic-pearson-residuals/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "002-analytic-pearson-residuals",
      "seed": 7,
      "n_cells": 1000,
      "n_genes": 300,
      "null_gene_variance_by_expression_quartile": {
        "pearson_residuals_theta50": [
          1.006,
          1.016,
          1.041,
          1.119
        ],
        "log_normalised": [
          1.058,
          0.971,
          0.602,
          0.187
        ]
      },
      "theta_choice_null_variance_mean": {
        "theta_50_correct": 1.045,
        "theta_100": 1.111,
        "poisson_theta_inf": 1.206
      },
      "marker_genes": {
        "mean_residual_variance_marker": 4.494,
        "mean_residual_variance_null": 1.045,
        "mean_residual_in_subpopulation": 2.538,
        "mean_residual_elsewhere": -1.135
      },
      "depth_dependence_corr_of_cell_mean_with_log_depth": {
        "pearson_residuals": -0.013,
        "log_normalised": 0.749
      },
      "clip_limit": 31.623,
      "max_abs_residual_clipped": 10.799,
      "max_abs_residual_unclipped": 10.799
    }

## Reading the result
For null genes, residual variance by expression quartile is 1.006, 1.016, 1.041 and 1.119, so it is close to 1 at every level. Log-normalised variance for the same genes is 1.058, 0.971, 0.602 and 0.187, which falls steeply with expression. The correlation between a cell's mean value over null genes and its log depth is -0.013 for residuals and 0.749 for log-normalised data. The 20 planted marker genes have mean residual variance 4.494 against 1.045 for null genes, and a mean residual of 2.538 inside the subpopulation against -1.135 outside it. Using theta = 100 or Poisson instead of the true 50 raises the mean null variance to 1.111 and 1.206 from 1.045, so residual variance above 1 on its own is weak evidence of structure when theta is underestimated. Nothing was clipped here (maximum 10.8 against a limit of 31.6).

## Use it in your own project
`pearson_residuals(X, theta=100.0, clip="auto")` takes a `(cells, genes)` raw count array and returns residuals of the same shape; `clip=None` disables clipping. Pass the residuals to PCA directly. For a large sparse matrix, compute `mu` in chunks of cells rather than as one dense matrix. In practice use scanpy's `experimental.pp.normalize_pearson_residuals` or scTransform v2, which add gene-wise dispersion estimates.

## Limits
A single theta for all genes and a rank-one expected value (depth times gene share) are assumed; with strong cell-type composition differences the margins themselves are contaminated by the structure you want to find. The simulation has constant dispersion. Residuals are not counts and should not be used for count-based models.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
