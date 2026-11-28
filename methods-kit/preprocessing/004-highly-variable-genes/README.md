# Methods Kit 004 — Highly variable genes: binned dispersion versus residual variance, scored on planted genes

**Area:** preprocessing · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Selecting highly variable genes (HVGs) before PCA or clustering is a bet on which genes carry structure. Count variance rises with the mean, so a score that ignores this mostly ranks genes by how highly they are expressed. This item implements variance/mean, dispersion z-scored within bins of mean expression, and the variance of Pearson residuals, and scores them on planted variable genes and on a no-structure control.

**Background:** Mean-binned normalised dispersion, as in Satija et al., Nature Biotechnology 2015 (Seurat); variance of analytic Pearson residuals, Lause, Berens & Kobak, Genome Biology 2021. Minimal NumPy implementations of the ideas, not the published software.

## Where it helps
Reducing a gene panel before PCA on scRNA-seq atlases or time courses, choosing genes for an embedding of a developing tissue, or deciding which genes of an imaging panel vary beyond noise. The no-structure control is the part to copy: simulate your own null with matching depth and mean distribution, and check that the score has no residual trend with expression.

## How it works
Naive: `var / mean` of library-normalised counts. For negative-binomial noise this equals `1 + alpha * mean`, so it rises with expression even without structure.

Binned dispersion: compute `log(var / mean)` per gene, split genes into 20 equal-width bins of log mean, and z-score within each bin. A gene is variable if it is high relative to genes of similar mean.

Residual variance: compute Pearson residuals `(x - mu) / sqrt(mu + mu^2 / theta)` with `mu = n_c g_g / N`, clip at `sqrt(n_cells)` and take the variance per gene. Genes without structure have variance near 1 at any mean if `theta` is right; a `theta` that is too large leaves a mean trend, as the output shows.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/preprocessing/004-highly-variable-genes/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "004-highly-variable-genes",
      "seed": 7,
      "n_genes": 1500,
      "n_planted": 120,
      "naive_variance_over_mean": {
        "auc_all": 0.933,
        "precision_at_n_planted": 0.667,
        "auc_by_expression_tertile": [
          0.872,
          0.996,
          0.997
        ],
        "spearman_with_mean_on_null_data": 0.489
      },
      "binned_dispersion": {
        "auc_all": 0.967,
        "precision_at_n_planted": 0.808,
        "auc_by_expression_tertile": [
          0.873,
          0.999,
          1.0
        ],
        "spearman_with_mean_on_null_data": 0.016
      },
      "residual_variance_theta100": {
        "auc_all": 0.96,
        "precision_at_n_planted": 0.792,
        "auc_by_expression_tertile": [
          0.903,
          1.0,
          1.0
        ],
        "spearman_with_mean_on_null_data": 0.382
      },
      "residual_variance_theta50_true": {
        "auc_all": 0.974,
        "precision_at_n_planted": 0.875,
        "auc_by_expression_tertile": [
          0.905,
          1.0,
          1.0
        ],
        "spearman_with_mean_on_null_data": 0.0
      }
    }

## Reading the result
There are 120 planted genes among 1500 (each 3-fold up in one of three subpopulations). Overall AUC is 0.933 for variance/mean, 0.967 for binned dispersion and 0.960 for residual variance with theta = 100 (0.974 with the true theta = 50). Precision among the top 120 genes is 0.667, 0.808, 0.792 (0.875 with true theta). All three do well for mid and high expression (AUC 0.996 to 1.0) and worst for the lowest third (0.872, 0.873, 0.903) where counts carry little information. On a separate no-structure dataset the Spearman correlation of the score with mean expression is 0.489 for variance/mean, 0.016 for binned dispersion, 0.382 for residual variance with the wrong theta and 0.0 with the right one. A score that tracks expression on null data will pull in high-expression genes whether or not they vary.

## Use it in your own project
Inputs are raw `(cells, genes)` counts. `naive_dispersion(X)`, `binned_dispersion(X, n_bins=20)` and `residual_variance(X, theta=100.0)` return one score per gene; take the top N (`np.argsort(-score)[:N]`). `top_k_precision` and `auc` evaluate against a planted set. Estimate `theta` from the data rather than trusting the default. For large data use `scanpy.pp.highly_variable_genes` (flavours `seurat`, `seurat_v3`, `pearson_residuals`) or scran's `modelGeneVar`.

## Limits
One dispersion for all genes in the simulation and one subpopulation structure. Binning needs enough genes per bin and treats mean as the only confounder. The planted genes are variable between subpopulations; genes that vary only along a continuous trajectory behave differently and are not tested here. HVG choice also depends on batch structure, which is ignored.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
