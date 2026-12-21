# Methods Kit 104 — Gaussian mixture in PCA space, decoded back to genes

**Area:** generative · **Kind:** build · **Runtime:** ~2 s · **Dependencies:** NumPy

A population of cells is often well described by a few clusters, each roughly Gaussian in a low-dimensional PCA space. This item fits a full-covariance Gaussian mixture there with EM, samples new points, decodes them back to gene-level expected expression through the PCA loadings, and draws counts with a per-gene negative-binomial size. It keeps gene-gene correlation, which an independent per-gene model loses.

**Background:** Gaussian mixture models fitted by EM (Dempster, Laird & Rubin, Journal of the Royal Statistical Society B 1977) on principal components (Pearson 1901; Hotelling 1933). This is a minimal NumPy implementation of the classical recipe, not a copy of any package.

## Where it helps
- A quick generative baseline for any cell population: it shows how much a deep model has to beat.
- Making extra cells for a stage or specimen that was sampled sparsely (for example filling out a rare cell state in a developmental time course), with covariance between genes preserved.
- Choosing the number of clusters by BIC in latent space.
- Imaging-based spatial panels with a few hundred genes: the same recipe applies per tissue region.

## How it works
1. y = log(1 + x / s); PCA with k components via SVD of the centred matrix: z = (y - mean) V^T.
2. Mixture: p(z) = sum_j w_j N(z | m_j, S_j). EM alternates responsibilities r_ij and weighted updates of w, m, S; a small ridge on S keeps it invertible. Initialisation is k-means++ followed by a few Lloyd steps. The log-likelihood never decreases.
3. Decode: y_hat = z V + mean, expected counts mu = c_g s (exp(max(y_hat, 0)) - 1). The per-gene factor c_g makes the decoded training means add up to the observed totals; without it the low-rank decode, being smoother than the data, loses mass through the convex exp.
4. Per-gene size theta from moments on the training fit, then x ~ NB(mu, theta) as a gamma-Poisson draw.
BIC = -2 log L + (number of parameters) log n picks the number of components.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generative/104-gmm-pca-decode/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "104-gmm-pca-decode",
      "seed": 7,
      "cells": 600,
      "genes": 60,
      "pca_variance_fraction_in_6_pcs": 0.586,
      "em_iterations": 5,
      "em_loglik_first_last": [
        -6402.7,
        -4998.2
      ],
      "bic_by_components": {
        "1": 12944.6,
        "2": 11236.7,
        "3": 10527.4,
        "4": 10558.7,
        "5": 10626.3
      },
      "mixture_weights": [
        0.33,
        0.318,
        0.352
      ],
      "component_vs_planted_cluster_mean_correlation": [
        0.997,
        0.996,
        0.995
      ],
      "mean_normalised_count_ratio_generated_over_real": 1.0,
      "gene_correlation_structure_match": {
        "gmm_pca_generator": 0.977,
        "independent_genes": -0.034
      }
    }

</details>

## Reading the result
- Six principal components hold 58.6% of the variance of the 60-gene log expression; the rest is mostly count noise.
- EM raised the log-likelihood from -6402.7 (after k-means start) to -4998.2 in 5 iterations. BIC is lowest at 3 components (10527.4, against 10558.7 for 4 and 12944.6 for 1), which is the planted number.
- Each fitted component matches one planted cluster in mean expression with correlation 0.995 to 0.997 (weights 0.33, 0.32, 0.35).
- The mean normalised count of generated cells over real cells is 1.0, by the per-gene mean rescale.
- The gene-gene correlation matrix of generated cells correlates 0.977 with the real one, against about 0 for independent genes with the same marginal means and sizes. The independent model produces no clusters and therefore no structure in the correlation between genes.

## Use it in your own project
`fit_generator(x, size, n_pc, k, rng)` takes counts `x` (cells, genes) and size factors (cells,) and returns the fitted model; `generate(model, n, rng, size=None)` returns `(counts, component)`. Use the log of normalised counts of your own data, choose `n_pc` by a scree plot, and choose `k` by BIC or by prior knowledge of cell types. Fit one mixture per stage if you want stage-specific generators. For large data move to scikit-learn's `GaussianMixture` and `PCA` and keep the decoding steps.

## Limits
- Gaussian clusters in PCA space; continuous trajectories and sharp boundaries are only approximated by many components.
- Decoding through a linear map can give small negative values (clipped to zero) and loses structure outside the kept PCs.
- Full covariances need enough cells per component: about 10 times the number of covariance parameters is comfortable.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
