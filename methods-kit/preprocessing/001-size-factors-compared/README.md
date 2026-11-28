# Methods Kit 001 — Size factors compared: library size, median-of-ratios and pooled deconvolution

**Area:** preprocessing · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A size factor says how deeply one cell was sampled relative to the others; dividing counts by it puts cells on a common scale. The simplest choice, total counts, assumes the cells differ only in depth. If one cell type expresses a large block of genes more strongly, its total goes up for biological reasons and the factor mistakes that for depth. This item implements library size, DESeq-style median-of-ratios and pooled deconvolution, and measures all three against known true factors.

**Background:** Library-size scaling; median-of-ratios, Anders & Huber, Genome Biology 2010 (DESeq); pooled deconvolution, Lun, Bach & Marioni, Genome Biology 2016 (scran). This is a minimal NumPy implementation of the idea in each, not the published software (scran also clusters cells first).

## Where it helps
scRNA-seq time courses and atlases where cell-type composition changes with stage: a late stage that gains a highly expressing type will look "deeper" under library-size scaling and every other gene will look down-regulated. The same check applies to pseudobulk profiles, perturbation screens in which a knockout shifts many genes at once, and any model that compares expression across conditions. Run `evaluate`-style checks on a simulation that mimics your own composition change before choosing the scaling.

## How it works
Model: counts of gene g in cell c have mean `s_c * mu_g(type)`; the aim is to estimate `s_c` up to a common constant.

- Library size: `s_c` proportional to `sum_g x_cg`. Its expected log error between two types is `log(sum mu_B / sum mu_A)`, so it is biased whenever total expression differs between types.
- Median-of-ratios: `s_c = median_g x_cg / (geometric mean over cells of x_g)`, using genes positive in every cell. The median ignores a minority of changed genes, so the bias is much smaller, but it needs dense counts.
- Pooled deconvolution: cells are ordered by library size and placed on a ring so that sliding windows mix small and large cells. For each window the pooled counts divided by a reference profile give, via the median over genes, an estimate of `sum_{c in window} s_c`. Pooling removes most zeros. With windows of several sizes the equations `sum_{c in window} s_c = estimate` form an overdetermined linear system solved by least squares (with a very small pull towards library size to fix the scale).

The demo reports the between-type bias (zero is unbiased) and the within-type log error (noise).

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/preprocessing/001-size-factors-compared/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "001-size-factors-compared",
      "seed": 7,
      "dense": {
        "mean_counts_per_cell": 24073.4,
        "genes_positive_in_all_cells": 290,
        "predicted_library_size_bias_log": 0.6402,
        "library_size": {
          "type_bias_log": 0.6477,
          "within_type_log_sd": 0.0443
        },
        "median_of_ratios": {
          "type_bias_log": 0.1767,
          "within_type_log_sd": 0.036
        },
        "deconvolution": {
          "type_bias_log": 0.035,
          "within_type_log_sd": 0.0586
        }
      },
      "sparse": {
        "mean_counts_per_cell": 1198.9,
        "genes_positive_in_all_cells": 4,
        "predicted_library_size_bias_log": 0.6402,
        "library_size": {
          "type_bias_log": 0.6503,
          "within_type_log_sd": 0.0559
        },
        "median_of_ratios": "not computable: fewer than 5 genes are positive in every cell; use pooled deconvolution",
        "deconvolution": {
          "type_bias_log": 0.0545,
          "within_type_log_sd": 0.1021
        }
      }
    }

## Reading the result
Type B raises 12% of genes 8-fold, so the closed-form library-size bias is 0.640 in log units (a factor of 1.9). In the dense regime library size shows 0.648 as predicted. Median-of-ratios still leaves a bias of 0.177, because the changed genes are not a negligible minority among the genes positive in every cell. Deconvolution leaves 0.035, at the price of a higher within-type error (0.059 against 0.036 and 0.044) because it uses pooled information. In the sparse regime only 4 genes are positive in every cell, so median-of-ratios cannot be computed; library size is again biased by 0.650 while deconvolution gives 0.055.

## Use it in your own project
All functions take a dense `(cells, genes)` count array and return a mean-1 vector of length `cells`: `library_size_factors(X)`, `median_of_ratios_factors(X)` and `deconvolution_factors(X, sizes=(21, 41, 61, 81), min_mean=0.5)`. Divide counts by the factors, then log-transform. Pool sizes must be smaller than the number of cells; on large data pass cluster-wise subsets (cells of broadly similar type) and rescale the clusters to each other, as scran does. For real projects use scran's `computeSumFactors` or DESeq2's `estimateSizeFactors`.

## Limits
The simulation has one composition change and negative-binomial noise with known dispersion. Deconvolution assumes most genes are unchanged within a pool, which fails if a pool is dominated by one very different type. Pooling lowers the bias but raises variance for individual cells. The ring ordering and window sizes are simple choices, not tuned.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
