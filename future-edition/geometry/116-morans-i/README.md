# Toolkit 116 — Moran's I per gene: exact null moments and a spatial-coherence check for predictions

**Area:** geometry · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A predicted 3D embryo can have the right expression distribution for every gene and still put that expression in the wrong places. A cell-level distribution metric does not see this. Moran's I measures, per gene, how similar the values of spatially neighbouring cells are. This item implements it vectorised over genes, with the exact permutation-null mean and variance, a permutation test and a distance-band correlogram. It then uses the per-gene I profile to diagnose two common prediction failures.

## Why it matters for the next edition
In 3D MERFISH tasks, predictions are often built by assigning expression to generated positions: copying cells onto a new geometry, sampling from a model, or smoothing over neighbours. Each of these can break or exaggerate spatial coherence. Comparing per-gene I between prediction and reference is a cheap check that needs no correspondence between cells and tells the two failures apart. Expression placed without regard to position gives I near 0. Over-smoothed expression gives I above the reference, even for genes that should be noise.

## What the tool does
With symmetric weights w_ij (here 1 for pairs within r = 30 µm), S0 = sum_ij w_ij and z = x - mean(x):

    I = (n / S0) * sum_ij w_ij z_i z_j / sum_i z_i^2

- `morans_i(X, i, j, w)`: one or many genes at once, from an edge list.
- `null_moments`: exact E[I] = -1/(n-1) and the variance under random relabelling of cells (Cliff and Ord randomisation formula with S1, S2 and the kurtosis b2). It is checked by enumerating all 7! permutations in the tests.
- `permutation_test`: one-sided p-value.
- Correlogram: I over distance bands (r_min, r_max].
- Exact special cases used in the tests: a checkerboard on a rook lattice gives I = -1, and a complete graph gives I = -1/(n-1) for any x.

Demo: 4000 cells in a toy organ and 30 genes. There are 6 each of smooth random fields with length scales 20, 40, 80 and 160 µm, and 6 noise genes. Counts are Poisson, transformed with log1p. Three predictions on an independent replicate cloud: a correct one (same fields), positions shuffled (rows permuted, so every marginal is perfect), and over-smoothed (two passes of neighbour averaging).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/geometry/116-morans-i/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "116-morans-i",
      "seed": 7,
      "n_cells": 4000,
      "radius_um": 30.0,
      "mean_degree": 10.99,
      "n_genes": 30,
      "mean_I_by_length_scale": {
        "l20": {
          "truth": 0.3768,
          "replicate": 0.3847,
          "positions_shuffled": -0.0018,
          "over_smoothed": 0.8375
        },
        "l40": {
          "truth": 0.6092,
          "replicate": 0.6236,
          "positions_shuffled": 0.0049,
          "over_smoothed": 0.9176
        },
        "l80": {
          "truth": 0.7106,
          "replicate": 0.6959,
          "positions_shuffled": 0.0055,
          "over_smoothed": 0.9421
        },
        "l160": {
          "truth": 0.7052,
          "replicate": 0.7039,
          "positions_shuffled": 0.0017,
          "over_smoothed": 0.9676
        },
        "noise": {
          "truth": 0.0053,
          "replicate": 0.0043,
          "positions_shuffled": -0.0063,
          "over_smoothed": 0.6941
        }
      },
      "prediction_diagnostic": {
        "replicate": {
          "mean_abs_diff_vs_truth": 0.0182,
          "mean_signed_diff_vs_truth": 0.0011,
          "max_abs_diff_vs_truth": 0.0775
        },
        "positions_shuffled": {
          "mean_abs_diff_vs_truth": 0.4826,
          "mean_signed_diff_vs_truth": -0.4806,
          "max_abs_diff_vs_truth": 0.7852
        },
        "over_smoothed": {
          "mean_abs_diff_vs_truth": 0.3904,
          "mean_signed_diff_vs_truth": 0.3904,
          "max_abs_diff_vs_truth": 0.723
        }
      },
      "null_tests": {
        "expected_I_null": -0.00025,
        "sd_I_null_analytic": 0.00673,
        "noise_gene": {
          "I": 0.0054,
          "z_analytic": 0.835,
          "p_permutation": 0.198,
          "perm_null_mean": -0.00013,
          "perm_null_sd": 0.00668,
          "analytic_null_sd": 0.00673
        },
        "l80_gene": {
          "I": 0.7045,
          "z_analytic": 104.653,
          "p_permutation": 0.002,
          "perm_null_mean": -0.00032,
          "perm_null_sd": 0.00646,
          "analytic_null_sd": 0.00673
        }
      },
      "correlogram_l40_genes": {
        "0-15_um": 0.6986,
        "15-30_um": 0.5957,
        "30-60_um": 0.359,
        "60-120_um": 0.0677,
        "120-240_um": -0.0277
      }
    }

## Reading the result
- In the truth, I rises with length scale: 0.38 (20 µm), 0.61 (40 µm), 0.71 (80 and 160 µm), and noise genes sit at 0.005. With a mean degree of 11 the null sd is only 0.0067, so even weak structure is detectable.
- The correct prediction matches per gene (mean |delta I| = 0.018, largest 0.078). The shuffled prediction has the right marginals but I around 0 for all genes (mean signed delta -0.48). The over-smoothed one is too coherent everywhere (+0.39), including noise genes, which reach 0.69.
- The null tests agree. For the noise gene, the analytic null sd is 0.00673 and the permutation sd 0.00668, with z = 0.84 and p = 0.20. For the 80 µm gene, z = 105 and p = 0.002, the smallest value 499 permutations can give.
- The correlogram of the 40 µm genes decays from 0.70 (0–15 µm) to 0.07 (60–120 µm) and -0.03 beyond 120 µm. I depends on the weight radius, so always compare prediction and reference with the same radius and similar cell density.

## Use it on your own predictions
    from tool import radius_edges, morans_i, null_moments
    i, j = radius_edges(xyz_ref, 30.0);   I_ref  = morans_i(expr_ref, i, j)     # (genes,)
    i, j = radius_edges(xyz_pred, 30.0);  I_pred = morans_i(expr_pred, i, j)
    delta = I_pred - I_ref     # << 0: expression ignores position; >> 0: over-smoothed
Use log-normalised expression with the genes in the same order. For more than about 2 x 10^4 cells, build the edges with the grid hash of item 115.

## Limits
- I depends on the weight definition (radius, binary or distance-weighted) and on cell density. A prediction with a different density has a different mean degree, so I values are comparable only at similar density, or with a fixed number of neighbours.
- I is a global average per gene. A gene can be right in one region and wrong in another and still give the same I. Use local indicators (per-cell z_i * sum_j w_ij z_j) for maps.
- The randomisation null assumes exchangeable cells. With strong cell-type composition structure, compare against the reference's I, not against the null.
- Matching I does not mean that expression is in the right place, only that it varies at the right spatial scale. I is distance-only, so it is also mirror-blind (see item 117).

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
