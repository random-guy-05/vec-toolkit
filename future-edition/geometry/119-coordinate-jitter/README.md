# Toolkit 119 — How much coordinate jitter can a 3D prediction take?

**Area:** geometry · **Kind:** teach · **Runtime:** ~3 s · **Dependencies:** NumPy

Cell positions in a predicted 3D embryo or heart are often noisy: they are resampled from a reference with added noise, interpolated between stages, or inherited from a noisy registration. Isotropic Gaussian jitter has exact, simple effects on some geometry summaries and erases structure below its own scale on others. This item measures both on a synthetic hollow organ and reports the largest jitter that stays inside a stated tolerance for each summary.

## Why it matters for the next edition
Spatial tasks score geometry in several ways at once: global shape (pair-distance distributions), occupancy overlap on a voxel grid, scale, and local neighbourhood similarity. The same jitter hurts these very differently, so a prediction can look fine on one and poor on another because of positional noise alone. Knowing the jitter budget of each summary lets a participant decide how precisely positions have to be placed before polishing expression, and lets an organiser pick voxel sizes and neighbourhood sizes with the position noise of real data in mind.

## What the tool does
Synthetic hollow organ: 6000 cells uniform in an ellipsoidal shell (wall at ellipsoidal radius 0.8 to 1.0, axes 250 x 180 x 150 um). Truth and a replicate are two independent draws of the same organ. Jitter is `N(0, sigma^2)` per axis, with sigma from 0 to 32 um.

- **Mean squared pair distance** (`mean_sq_pair_distance`, exact in O(n)): each pair difference gains variance `2 sigma^2` on 3 axes, so the mean rises by exactly `6 sigma^2` in expectation.
- **Layer thickness** (`layer_sd`, `deconvolve_thickness`): a uniform layer of thickness T has across-layer sd `sqrt(T^2/12 + sigma^2)`, so a known sigma can be removed: `T = sqrt(12 (sd^2 - sigma^2))`.
- **Cavity leakage:** the fraction of cells whose ellipsoidal radius falls below 0.8.
- **kNN retention** (`knn_retention`, k = 10): the mean share of each cell's 10 nearest neighbours that survive the jitter.
- **D2-style distance** (`d2_w1`): Wasserstein-1 between sampled pair-distance distributions of the jittered cloud and the truth.
- **Occupancy Dice** (`occupancy_dice`): on 10 um and 30 um voxels, jittered cloud against the truth.
- **Budget:** the largest tested sigma where each summary stays inside a tolerance: retention at least 0.8, D2 distance at most twice its value at sigma 0, Dice drop at most 0.02 (30 um voxels), cavity share at most 0.02. These tolerances are choices made for the demo, not recommendations.

The D2, Dice and kNN summaries are illustrative reimplementations; check veckit for the official definitions.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/geometry/119-coordinate-jitter/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "119-coordinate-jitter",
      "seed": 7,
      "n_cells": 6000,
      "median_nn_distance_um": 7.48,
      "by_sigma_um": {
        "0.0": {
          "msd_excess_um2_mean_of_40_draws": 0.0,
          "msd_excess_um2_sd_one_draw": 0.0,
          "msd_excess_predicted_6sigma2": 0.0,
          "frac_cells_in_cavity": 0.0,
          "knn10_retention": 1.0,
          "d2_w1_vs_truth_um": 0.555,
          "dice_voxel_10um": 0.3242,
          "dice_voxel_30um": 0.9387
        },
        "2.0": {
          "msd_excess_um2_mean_of_40_draws": 26.9,
          "msd_excess_um2_sd_one_draw": 17.8,
          "msd_excess_predicted_6sigma2": 24.0,
          "frac_cells_in_cavity": 0.0137,
          "knn10_retention": 0.8285,
          "d2_w1_vs_truth_um": 0.551,
          "dice_voxel_10um": 0.313,
          "dice_voxel_30um": 0.9364
        },
        "4.0": {
          "msd_excess_um2_mean_of_40_draws": 90.0,
          "msd_excess_um2_sd_one_draw": 34.8,
          "msd_excess_predicted_6sigma2": 96.0,
          "frac_cells_in_cavity": 0.0312,
          "knn10_retention": 0.6792,
          "d2_w1_vs_truth_um": 0.596,
          "dice_voxel_10um": 0.3081,
          "dice_voxel_30um": 0.9186
        },
        "8.0": {
          "msd_excess_um2_mean_of_40_draws": 373.5,
          "msd_excess_um2_sd_one_draw": 79.5,
          "msd_excess_predicted_6sigma2": 384.0,
          "frac_cells_in_cavity": 0.0722,
          "knn10_retention": 0.4204,
          "d2_w1_vs_truth_um": 0.728,
          "dice_voxel_10um": 0.2883,
          "dice_voxel_30um": 0.8948
        },
        "16.0": {
          "msd_excess_um2_mean_of_40_draws": 1552.5,
          "msd_excess_um2_sd_one_draw": 127.6,
          "msd_excess_predicted_6sigma2": 1536.0,
          "frac_cells_in_cavity": 0.1393,
          "knn10_retention": 0.1587,
          "d2_w1_vs_truth_um": 2.76,
          "dice_voxel_10um": 0.2355,
          "dice_voxel_30um": 0.7823
        },
        "32.0": {
          "msd_excess_um2_mean_of_40_draws": 6134.7,
          "msd_excess_um2_sd_one_draw": 309.6,
          "msd_excess_predicted_6sigma2": 6144.0,
          "frac_cells_in_cavity": 0.211,
          "knn10_retention": 0.049,
          "d2_w1_vs_truth_um": 11.166,
          "dice_voxel_10um": 0.1551,
          "dice_voxel_30um": 0.6063
        }
      },
      "tolerances": {
        "knn10_retention_min": 0.8,
        "d2_w1_max_um": 1.11,
        "dice_30um_max_drop": 0.02,
        "cavity_frac_max": 0.02
      },
      "largest_sigma_within_tolerance_um": {
        "knn10_retention": 2.0,
        "d2_w1": 8.0,
        "dice_voxel_30um": 2.0,
        "cavity_leak": 2.0
      },
      "thin_layer": {
        "true_thickness_um": 20.0,
        "sigma_um": 6.0,
        "naive_thickness_sqrt12_sd_um": 28.807,
        "predicted_naive_um": 28.844,
        "deconvolved_thickness_um": 19.946
      }
    }

## Reading the result
- **The pair-distance identity is exact on average.** At sigma 16 the mean excess is 1552.5 um^2 against 1536 predicted, and at sigma 32 it is 6134.7 against 6144. One draw scatters by 127.6 um^2 at sigma 16, and at sigma 2 the scatter (17.8) is nearly as large as the effect (24 predicted), so a single draw cannot confirm a small jitter this way.
- **Neighbourhoods go first.** The median nearest-neighbour distance is 7.48 um. kNN retention is 0.8285 at sigma 2, 0.6792 at 4, 0.4204 at 8 and 0.049 at 32. Nearly all of this happens before the shape summaries move.
- **Shape summaries are far more tolerant.** The D2 distance is 0.555 um at sigma 0 (the replicate-versus-truth floor) and still 0.728 um at sigma 8, then rises to 2.76 at 16 and 11.166 at 32. Dice on 30 um voxels falls from 0.9387 to 0.8948 at sigma 8.
- **Fine voxels are noise-limited before any jitter.** Dice on 10 um voxels is only 0.3242 at sigma 0, because two samples of 6000 cells fill different fine voxels. Jitter lowers it from there (0.2883 at sigma 8), but the floor means differences are small against the baseline.
- **Cavity leakage:** 1.37% of cells are inside the cavity at sigma 2, 7.22% at 8 and 21.1% at 32.
- **Budget:** `largest_sigma_within_tolerance_um` is 2.0 for kNN retention, Dice (30 um) and cavity leakage, and 8.0 for the D2 distance. The neighbourhood summary tolerates a quarter of the jitter that the D2 summary does.
- **Thin layers:** a 20 um layer with 6 um jitter reads as 28.807 um by the naive `sqrt(12) * sd` rule (28.844 predicted) and 19.946 um after deconvolving with the known sigma.

## Use it on your own predictions
    from tool import mean_sq_pair_distance, knn_retention, occupancy_dice, d2_w1, deconvolve_thickness
    # X: (n, 3) predicted cell positions; Y: a jittered or alternative version with rows in the same order
    ret = knn_retention(X, Y, k=10)
    dice = occupancy_dice(truth_xyz, X, voxel=30.0)
    d2 = d2_w1(truth_xyz, X, seed=0)
    thickness = deconvolve_thickness(observed_sd, sigma)   # nan if sd <= sigma
`knn_retention` needs matched cells (same rows). To explore a budget for your own geometry, jitter a copy of your cloud at several sigmas and read where each summary crosses your tolerance. Rescaling all coordinates, sigma and the voxel size together leaves Dice and retention unchanged, so read them as sigma relative to voxel size and cell spacing.

## Limits
- Isotropic Gaussian jitter on a synthetic shell. Real position error is often anisotropic (worse along the sectioning axis) and spatially correlated, and a rigid or smooth error does not behave like independent jitter.
- The deconvolution needs sigma to be known, and a layer whose observed sd is below sigma has no solution.
- Tolerances are demo choices, and all summaries are illustrative; none is the challenge's scorer.
- The Dice and D2 floors depend on cell count and shape; compute your own sigma-0 baseline before reading differences.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
