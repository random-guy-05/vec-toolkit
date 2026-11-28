# Methods Kit 015 — Iterative soft-cluster batch integration

**Area:** preprocessing · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

When batches have different cell-type compositions, one shift per batch cannot be right for every type, and estimating it from batch means mixes composition into the correction. The Harmony approach estimates batch effects inside soft clusters of a PC embedding, and nudges clustering towards clusters that contain every batch. This item implements the two alternating steps, checks the regression step against its closed form, and shows both what the diversity penalty buys and where it starts to mix cell types.

**Background:** Harmony, Korsunsky et al., Nature Methods 2019. This is a minimal NumPy implementation of the idea, not the published software (no convergence on the full objective, no per-batch sigma or theta, simpler initialisation).

## Where it helps
Integrating several scRNA-seq samples, donors or embryos of the same stage before clustering and annotation; combining specimens of an imaging-based spatial panel into one embedding for joint cell typing; joining an atlas built from several labs. The output is a corrected embedding, which is what clustering, neighbour graphs and label transfer need; it does not give corrected gene expression. In your own project, run it on 20–50 PCs of the log-normalised data from all batches together.

## How it works
Inputs: embedding `Z` (`N x d`) and batch labels, coded as one-hot `Phi` (`B x N`).

1. Cluster on unit-normalised cells `z_i`. Soft assignments of cell `i` (batch `b`) to cluster `k`:
   `R_ki ∝ exp(-2 (1 - y_k · z_i) / sigma) * ((E_kb + 1) / (O_kb + 1))^theta`,
   where `O_kb` is the soft count of batch-`b` cells in cluster `k` and `E_kb = N_k Pr(b)` is the count expected if the cluster had the global batch mix. `theta = 0` is plain soft k-means; larger theta pushes cells away from clusters already over-full of their own batch. As in Harmony, cells are updated in small random blocks, with each block's own contribution taken out of `O` and `E` before its update (updating all cells at once makes the assignments oscillate).
2. Correct. For each cluster, a weighted ridge regression of `Z` on `[1; Phi]` with weights `R_k` and penalty `lambda` on the batch terms only:
   `W_k = (Phi1 diag(R_k) Phi1^T + diag(0, lambda, ..., lambda))^-1 Phi1 diag(R_k) Z`.
   The intercept is kept; `Z_corr = Z - sum_k (W_k[batch rows]^T Phi diag(R_k))^T`. The correction is always applied to the original `Z`.
3. Re-normalise `Z_corr`, cluster again, and repeat until the embedding stops moving.

With one cluster the ridge solution has a closed form: `beta_b = N_b (m_b - a) / (N_b + lambda)` with `a` the mean of batch means weighted by `N_b lambda / (N_b + lambda)`; the tests check this. Defaults: `sigma = 0.1`, `theta = 2`, `lambda = 1`, `K = N/30` capped at 100.

The demo has four types in three batches with compositions from 5% to 55%, and a batch shift that is part shared, part type-specific. `type_batch_gap` is the mean distance between a type's centroids in different batches; `knn_batch_entropy` is the batch entropy of each cell's 15 nearest neighbours relative to its type's own batch mix (1 = fully mixed).

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/preprocessing/015-iterative-soft-cluster-integration/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "015-iterative-soft-cluster-integration",
      "seed": 7,
      "cells": 1200,
      "batches": 3,
      "types": 4,
      "batch_free_truth_type_batch_gap": 0.349,
      "moderate_batch_effect": {
        "uncorrected": {
          "type_batch_gap": 6.794,
          "knn_type_purity": 1.0,
          "knn_batch_entropy": 0.001
        },
        "batch_mean_centring": {
          "type_batch_gap": 3.046,
          "knn_type_purity": 0.999,
          "knn_batch_entropy": 0.259
        },
        "harmony_theta0": {
          "type_batch_gap": 1.925,
          "knn_type_purity": 1.0,
          "knn_batch_entropy": 0.73
        },
        "harmony_theta2": {
          "type_batch_gap": 1.286,
          "knn_type_purity": 0.992,
          "knn_batch_entropy": 0.869
        }
      },
      "large_batch_effect": {
        "uncorrected": {
          "type_batch_gap": 10.859,
          "knn_type_purity": 1.0,
          "knn_batch_entropy": 0.0
        },
        "harmony_theta2": {
          "type_batch_gap": 5.293,
          "knn_type_purity": 0.884,
          "knn_batch_entropy": 0.616
        }
      }
    }

## Reading the result
Without batch effects the type-wise batch gap would be 0.349 (sampling noise only). With the moderate effect it is 6.794 and neighbourhoods are almost single-batch (entropy 0.001). Moving each batch to the overall mean leaves a gap of 3.046: the batch means differ partly because the compositions differ, so the shift is wrong for every type. Soft-cluster integration without the diversity penalty (theta 0) brings the gap to 1.925 with entropy 0.73; with theta 2 the gap is 1.286 and entropy 0.869, with kNN type purity still 0.992. When the batch effect is large (gap 10.859 before correction), clusters start out batch-specific; the penalty forces batches together, the gap halves to 5.293, but type purity drops to 0.884, meaning some cells were pulled into the wrong type. Check type purity (or marker consistency) after integration, not only batch mixing.

## Use it in your own project
`harmony(Z, batch, K=None, theta=2.0, sigma=0.1, lam=1.0, n_rounds=10, seed=0)` returns the corrected `(N, d)` embedding; `batch` is an integer array of length `N`. The pieces are separate: `kmeans_init`, `soft_cluster(Zc, Y, Phi, R=None, theta, sigma)` and `moe_correct(Z, R, Phi, lam)`, so you can, for example, pass hard cluster labels to `moe_correct` or add a second covariate by stacking another one-hot block into `Phi`. `batch_gap` and `knn_stats` are the diagnostics used above. Neighbour search here is dense; for real data use harmonypy or the R package harmony, or scVI when you need corrected counts.

## Limits
One categorical covariate, a fixed number of rounds, dense distances (a few thousand cells). The diversity penalty assumes every cluster should contain every batch in proportion; a cell type truly absent from a batch, or very unequal compositions, can be pulled towards other types, as the large-effect case shows. Corrected embeddings are for clustering and visualisation, not for differential expression.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
