# Methods Kit 142 — Partial correlations with Ledoit–Wolf shrinkage

**Area:** Gene regulatory networks · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Partial correlation asks whether two genes are still related after accounting for every other gene, which removes many indirect links. It needs an inverse covariance matrix, which is unstable or impossible when cells are few compared with genes. This item implements the Ledoit–Wolf shrinkage intensity toward a scaled identity, partial correlations from the shrunk precision, and a planted-network comparison against the pseudo-inverse.

**Background:** Ledoit & Wolf, "A well-conditioned estimator for large-dimensional covariance matrices", Journal of Multivariate Analysis 2004. Partial correlation networks are the standard Gaussian graphical model idea. This is a minimal NumPy implementation of that shrinkage formula, not of any published package.

## Where it helps
- Co-expression networks from a few dozen to a few hundred cells of one cell type, with a few dozen to a few hundred genes.
- A direct-link filter on top of a plain correlation network, for example in a small perturbation screen with few replicates.
- Any covariance-based method (Mahalanobis distance, linear discriminants, Gaussian models of cell states) that needs a stable inverse.

## How it works
1. Sample covariance S (divide by n), target mu I with mu = trace(S)/p.
2. Estimate the sampling noise in S: b2 = (1/(n^2 p)) sum_k ||x_k x_k' - S||_F^2, capped at the total spread d2 = ||S - mu I||_F^2 / p.
3. Shrinkage intensity delta = b2 / d2, and the estimate is (1 - delta) S + delta mu I. When the data are noisy relative to their spread, delta is large; with many cells it goes toward zero.
4. Invert, then partial correlation r_ij = -P_ij / sqrt(P_ii P_jj).

The choice that matters is the target. An identity target assumes comparable gene variances, so standardise genes (z-score) first if their scales differ a lot.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/gene-networks/142-partial-correlation-ledoit-wolf/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "142-partial-correlation-ledoit-wolf",
      "seed": 7,
      "n_genes": 50,
      "true_edges": 60,
      "by_sample_size": {
        "n=30": {
          "shrinkage_delta": 0.743,
          "auc_edges_ledoit_wolf": 0.7931,
          "auc_edges_pinv_sample_cov": 0.5579,
          "rmse_partial_corr_ledoit_wolf": 0.0563,
          "rmse_partial_corr_pinv": 0.2494
        },
        "n=45": {
          "shrinkage_delta": 0.762,
          "auc_edges_ledoit_wolf": 0.8344,
          "auc_edges_pinv_sample_cov": 0.4796,
          "rmse_partial_corr_ledoit_wolf": 0.0529,
          "rmse_partial_corr_pinv": 0.4045
        },
        "n=100": {
          "shrinkage_delta": 0.593,
          "auc_edges_ledoit_wolf": 0.9458,
          "auc_edges_pinv_sample_cov": 0.829,
          "rmse_partial_corr_ledoit_wolf": 0.0477,
          "rmse_partial_corr_pinv": 0.136
        },
        "n=400": {
          "shrinkage_delta": 0.274,
          "auc_edges_ledoit_wolf": 0.9979,
          "auc_edges_pinv_sample_cov": 0.9986,
          "rmse_partial_corr_ledoit_wolf": 0.0367,
          "rmse_partial_corr_pinv": 0.0527
        }
      }
    }

## Reading the result
The network has 50 genes and 60 true edges. At n = 30 cells (fewer cells than genes) the shrinkage intensity is 0.743; the edge AUC is 0.7931 for Ledoit–Wolf against 0.5579 for the pseudo-inverse, and the RMSE of partial correlations is 0.0563 against 0.2494. At n = 45 the pseudo-inverse is at chance (AUC 0.4796, RMSE 0.4045) because the sample covariance is nearly singular, while Ledoit–Wolf reaches 0.8344. The delta falls as n grows (0.593 at n = 100, 0.274 at n = 400), and by n = 400 the two methods are about equal in AUC (0.9979 and 0.9986), with the shrunk estimate still lower in RMSE (0.0367 against 0.0527).

## Use it in your own project
`ledoit_wolf(X)` takes a (cells, genes) matrix and returns (covariance, delta); `partial_correlation(P)` turns any precision matrix into partial correlations; `pcor_ledoit_wolf(X)` does both and returns (matrix, delta). Standardise columns first. Rank gene pairs by absolute partial correlation, or threshold. For larger problems or sparse estimates, move to a graphical lasso (see item 143) or a library such as scikit-learn's covariance module.

## Limits
- Partial correlations are Gaussian-model quantities. Heavy-tailed or zero-inflated counts need a transform first (log or a normalisation).
- Shrinkage toward the identity biases all partial correlations toward zero, so use the ranking, not the absolute values, for edge calls.
- The result is an undirected, dense estimate; sparsity needs a threshold or a penalised method.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
