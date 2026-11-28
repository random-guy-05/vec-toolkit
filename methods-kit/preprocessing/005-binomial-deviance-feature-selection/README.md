# Methods Kit 005 — Binomial-deviance feature selection

**Area:** preprocessing · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A gene with no structure should take a constant share of every cell's counts, so its count in cell c is Binomial(n_c, pi_g). The deviance of that model is a likelihood-ratio statistic: large for genes whose share varies between cells. Ranking genes by it selects features without normalising or transforming the counts first. This item implements the per-gene deviance and signed deviance residuals and tests them on multinomial counts, where the null is exact.

**Background:** Binomial deviance feature selection and deviance residuals, Townes, Hicks, Aryee & Irizarry, Genome Biology 2019 (multinomial model for scRNA-seq). Minimal NumPy implementation of the idea, not their R package.

## Where it helps
Picking informative genes before PCA on droplet scRNA-seq with UMI counts, which are close to the multinomial null. Because depth enters only through the null expectation, the score has no size-factor choice to get wrong, which matters when cell types differ in total RNA, as in tissues undergoing differentiation. The deviance residuals can also serve as a PCA input.

## How it works
With `n_c = sum_g x_cg`, `pi_g = sum_c x_cg / sum_c n_c` and `mu_cg = n_c pi_g`, the per-gene deviance is

    D_g = 2 sum_c [ x_cg log(x_cg / mu_cg) + (n_c - x_cg) log((n_c - x_cg) / (n_c - mu_cg)) ]

with `0 log 0 = 0`. If the null holds, `D_g` is approximately chi-squared with `n_cells - 1` degrees of freedom for genes with moderate counts, so the null expectation is about `n_cells - 1`. It is exactly zero when `x_cg = mu_cg` for all c. Genes are ranked by `D_g`. Signed deviance residuals `sign(x - mu) sqrt(2 d_cg)` satisfy `sum_c r_cg^2 = D_g`.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/preprocessing/005-binomial-deviance-feature-selection/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "005-binomial-deviance-feature-selection",
      "seed": 7,
      "n_cells": 800,
      "n_genes": 600,
      "n_planted": 60,
      "null_check": {
        "expected_deviance_n_cells_minus_1": 799,
        "mean_deviance_null_genes_with_mean_count_ge_5": 830.5,
        "n_such_genes": 211
      },
      "auc_planted": {
        "binomial_deviance": 0.986,
        "variance_of_log_normalised": 0.638
      },
      "auc_by_expression_tertile": {
        "binomial_deviance": [
          0.951,
          1.0,
          1.0
        ],
        "variance_of_log_normalised": [
          0.856,
          0.864,
          0.765
        ]
      },
      "null_data_rank_correlation_with_mean_expression": {
        "binomial_deviance": -0.125,
        "variance_of_log_normalised": -0.78
      }
    }

## Reading the result
In 800 cells the null expectation is 799. On a dataset with no planted structure, the 211 genes with mean count of at least 5 have mean deviance 830.5, 4% above it, from the small-count chi-squared approximation. On the dataset with 60 planted genes (up 2.5-fold in 30% of cells) the deviance AUC is 0.986, against 0.638 for the variance of log-normalised counts. By expression tertile the deviance AUC is 0.951, 1.0, 1.0. The log-variance AUC is lower because its rank correlates with expression: on null data its rank correlation with mean count is -0.78, against -0.125 for deviance. Deviance keeps a small rank trend with expression (-0.125).

## Use it in your own project
`binomial_deviance(X)` takes raw `(cells, genes)` counts and returns one number per gene; keep the top few thousand. `deviance_residuals(X)` returns a matrix of the same shape. The null here is multinomial, so data with strong overdispersion (for example plate-based reads) will give inflated deviance for many genes. For real projects see `scry::devianceFeatureSelection` in R, or `scanpy.experimental.pp.highly_variable_genes` with Pearson residuals as a Python alternative.

## Limits
Overdispersed counts raise the deviance of all abundant genes, so the ranking then follows expression as well as structure. The chi-squared reference is only approximate for sparse genes. No batch term is included: gene proportions that differ between batches count as variation.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
