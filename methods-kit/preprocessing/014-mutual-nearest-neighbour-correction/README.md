# Methods Kit 014 — Mutual-nearest-neighbour batch correction

**Area:** preprocessing · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Two batches that contain the same kinds of cells rarely contain them in the same proportions. Subtracting the batch means then removes the composition difference along with the batch effect. Mutual-nearest-neighbour (MNN) correction instead estimates the batch vector locally, from pairs of cells that look like the same state in both batches. This item implements pair finding, per-cell averaging and Gaussian smoothing of the correction, and measures it against known batch-free positions.

**Background:** MNN correction, Haghverdi, Lun, Morgan & Marioni, Nature Biotechnology 2018 (implemented in the batchelor package as `mnnCorrect`/`fastMNN`). This is a minimal NumPy implementation of the idea, not the published software (no PCA-space projection, orthogonalisation or multi-batch merge order).

## Where it helps
Merging scRNA-seq runs of the same embryonic stage processed on different days, chemistries or labs; joining a new time point to an existing atlas; aligning replicate specimens of an imaging panel before clustering. It is the right tool when batches share some cell states but in different amounts, and when a batch may contain a state that the other lacks. In your own project, correct in a shared low-dimensional space (PCs computed on both batches, cells cosine-normalised), and keep the uncorrected values for differential expression.

## How it works
Batch 1 is the reference `A` (`n1 x d`), batch 2 is `B` (`n2 x d`).

1. Pairs: `(i, j)` is an MNN pair if `B[j]` is among the k nearest batch-2 cells of `A[i]` and `A[i]` is among the k nearest batch-1 cells of `B[j]`.
2. Pair vectors: `v_ij = A[i] - B[j]`, averaged per paired batch-2 cell `j` to give `v_j`.
3. Smoothing: every batch-2 cell `c` gets `u_c = sum_j w_cj v_j / sum_j w_cj` with `w_cj = exp(-||B[c] - B[j]||^2 / (2 sigma^2))`, and is moved to `B[c] + u_c`. Cells far from any pair, including a batch-specific type, borrow the vectors of the nearest paired cells.

Choices that matter: k (more pairs, less noise, but pairs can start joining different types), sigma (smaller follows a varying batch effect, larger averages more noise), and the assumptions that the batch effect is roughly orthogonal to biology and smaller than the distances between types. A known side effect: MNN pairs sit on the facing surfaces of the two clouds, so each pair vector is shorter than the true shift; larger k reduces this.

The simulation has three shared types with compositions (0.6, 0.3, 0.1) in batch 1 and about (0.1, 0.25, 0.5) in batch 2, plus a type found only in batch 2. The batch effect is `b(x) = b0 + W x`, a shift that differs between types.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/preprocessing/014-mutual-nearest-neighbour-correction/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "014-mutual-nearest-neighbour-correction",
      "seed": 7,
      "cells": {
        "batch1": 600,
        "batch2": 600,
        "batch2_unique_type": 104
      },
      "mnn_pairs": 1705,
      "pairs_joining_same_type": 1.0,
      "pairs_touching_unique_type": 0,
      "mean_distance_to_true_position": {
        "uncorrected": {
          "shared_types": 6.647,
          "unique_type": 7.071
        },
        "global_mean_shift": {
          "shared_types": 8.551,
          "unique_type": 8.652
        },
        "mnn": {
          "shared_types": 1.259,
          "unique_type": 2.741
        }
      },
      "composition_term_of_mean_shift_error": 8.45,
      "unique_type_distance_to_nearest_shared_centre_after_mnn": 18.88,
      "constant_shift_fraction_recovered_by_k": {
        "5": 0.712,
        "20": 0.826,
        "50": 0.913
      }
    }

## Reading the result
With k = 20 there are 1705 MNN pairs; all of them join cells of the same type and none touches the 104 cells of the batch-2-only type. The mean distance between a corrected batch-2 cell and its true batch-free position falls from 6.647 (uncorrected) to 1.259 for shared types. Subtracting the global batch means makes it worse, 8.551, because the batch means differ by the composition term `(p1 - p2) · centres`, whose norm here is 8.45 and which swamps the batch shift. The batch-specific type gets a borrowed correction (error 2.741, larger because its batch vector is extrapolated from type-2 pairs) but it is not merged into a shared type: its mean stays 18.88 units from the nearest shared type centre. In the constant-shift case the mean correction recovers 71.2%, 82.6% and 91.3% of the true shift for k = 5, 20 and 50: the facing-surface bias of MNN pairs, shrinking as k grows.

## Use it in your own project
`find_mnn_pairs(A, B, k=20)` returns an `(m, 2)` array of index pairs; `mnn_correct(A, B, k=20, sigma=1.0, pairs=None)` returns `(B_corrected, pairs, correction)`; `cosine_normalise(Y)` scales rows to unit length. `A` and `B` are `(cells, features)` arrays in the same feature space, best the top 30–50 PCs of both batches log-normalised together. Set sigma relative to typical within-type distances (the demo uses `sqrt(d)` with unit-variance noise). For more than two batches, merge them one at a time into a growing reference, starting with the largest. Distances here are dense `O(n1 n2)`; for large data use batchelor's `fastMNN` (R) or a Python port such as `mnnpy`, or move to scVI or Harmony-style integration.

## Limits
Two batches only, Euclidean distances, brute-force neighbours. The correction is applied to batch 2 only, so batch 1 defines the coordinate frame. If the batch effect is not small relative to the gaps between types, pairs can join different types and merge them. Corrected values are for clustering and visualisation, not for testing differential expression.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
