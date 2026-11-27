# Toolkit 113 — Estimate a local strain field from matched cell positions

**Area:** geometry · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Growth between two stages is rarely uniform: one chamber can expand while another barely changes. A single global affine fit between matched positions averages that away. This item estimates the deformation gradient around every cell, splits it into rotation, principal stretches and volume change, and flags places where a displacement field folds over itself.

## Why it matters for the next edition
Interpolation and extrapolation of 3D hearts and embryos usually go through some correspondence between stages: OT matching, a displacement model, or landmarks. The local strain field implied by that correspondence is a plausibility check you can run before scoring anything. Does the region that should grow actually grow? Is growth anisotropic in the right direction? Does the map turn tissue inside out (J <= 0)? It also gives you a per-region growth rate that can be extrapolated, which a global similarity or affine fit cannot.

## What the tool does
For each cell i with k nearest neighbours j in the source cloud X, with Gaussian weights w_ij (bandwidth = the cell's median neighbour distance):

    F_i = (sum_j w_ij dy_ij dx_ij^T) (sum_j w_ij dx_ij dx_ij^T)^-1,   dx_ij = X_j - X_i, dy_ij = Y_j - Y_i

For an affine map Y = A X + t every F_i equals A exactly. From F (`strain_summary`):
- volume change J = det F, reported as log J;
- polar decomposition F = R U (SVD; R proper), principal stretches = singular values, with the smallest one made negative when det F < 0, so folds stay visible;
- log anisotropy log(lambda_max / lambda_min), rotation angle of R, Green-Lagrange strain E = (F^T F - I) / 2.

The demo uses a toy organ (ellipsoid, 2500 cells). The x > 0 half (a "ventricle") stretches by 1.45 / 1.10 / 1.10 along the three axes, the other half does not grow, and a 15 µm sigmoid joins them. A random global rotation, a translation and 2 µm position noise are added. The analytic F is known. The demo also sweeps k and mirrors the matches inside a 60 µm ball to create a fold.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/geometry/113-local-strain-field/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "113-local-strain-field",
      "seed": 7,
      "n_cells": 2500,
      "position_noise_um": 2.0,
      "global_affine": {
        "log_J": 0.2915,
        "stretches": [
          1.2179,
          1.049,
          1.0477
        ],
        "true_mean_log_J_ventricle": 0.5641,
        "true_mean_log_J_other": -0.0027
      },
      "local_field": {
        "k": 32,
        "est_mean_log_J_ventricle": 0.5618,
        "est_mean_log_J_other": -0.0018,
        "median_abs_err_log_J": 0.0331,
        "corr_log_J_vs_truth": 0.9781,
        "est_max_stretch_ventricle": 1.4581,
        "true_max_stretch_ventricle": 1.4503,
        "est_rotation_deg_median": 172.89,
        "true_global_rotation_deg": 172.87
      },
      "neighbourhood_size_sweep": {
        "8": {
          "median_abs_err_log_J_interior": 0.0889,
          "median_abs_err_log_J_transition_band": 0.0957
        },
        "16": {
          "median_abs_err_log_J_interior": 0.0489,
          "median_abs_err_log_J_transition_band": 0.0625
        },
        "32": {
          "median_abs_err_log_J_interior": 0.0289,
          "median_abs_err_log_J_transition_band": 0.0527
        },
        "64": {
          "median_abs_err_log_J_interior": 0.0189,
          "median_abs_err_log_J_transition_band": 0.0688
        },
        "128": {
          "median_abs_err_log_J_interior": 0.0139,
          "median_abs_err_log_J_transition_band": 0.083
        },
        "320": {
          "median_abs_err_log_J_interior": 0.0125,
          "median_abs_err_log_J_transition_band": 0.1033
        }
      },
      "fold_detection": {
        "n_mirrored_matches": 56,
        "frac_folded_within_40um_of_centre": 0.6667,
        "frac_folded_60_to_90um": 0.0,
        "frac_folded_beyond_120um": 0.0,
        "clean_field_frac_J_le_0": 0.0
      }
    }

## Reading the result
- The global affine fit reports log J = 0.29, roughly the average of the true ventricle (0.564) and other-half (-0.003) values. It describes neither region. The local field recovers both: 0.562 and -0.002, correlation 0.978 with the true per-cell log J, and median error 0.033.
- The local field also recovers the anisotropy: the ventricle's median largest stretch is 1.458 against the true 1.450. The median rotation angle (172.89°) matches the applied global rotation (172.87°), so rotation and stretch are separated correctly.
- The k sweep shows the bias-variance trade-off. In the interior, error falls from 0.089 (k = 8) to 0.0125 (k = 320). In the 50 µm transition band it is lowest at k = 32 (0.053) and rises again to 0.103 at k = 320, because large neighbourhoods smear the boundary between regions.
- The mirrored matches give J <= 0 for 67% of cells within 40 µm of the fold centre, for none of the cells at 60–90 µm or beyond 120 µm from it, and for none in the clean field.

## Use it on your own predictions
    from tool import local_deformation_gradient, strain_summary, global_affine
    F = local_deformation_gradient(X_stage_a, Y_stage_b, k=32)    # (n, 3, 3); rows of X and Y are matched cells
    s = strain_summary(F)                                         # s["logJ"], s["stretches"], s["rotation_deg"], ...
    folds = s["J"] <= 0
X and Y must be matched one to one: from an OT plan (take each source cell's barycentric target), from a displacement model, or from landmarks. Choose k so that a neighbourhood is smaller than the regions you want to resolve. The k sweep in `run_demo` is a template for that choice.

## Limits
- It needs correspondences. The strain field is only as good as the matching; a wrong matching gives a confident but wrong field.
- Brute-force kNN is O(n^2) memory per 1024-row chunk. For more than about 10^5 cells, swap in a grid-hash neighbour search (item 115).
- Weighted least squares assumes the map is close to affine inside each neighbourhood. At sharp boundaries this is false, and the transition band is always smoothed.
- At boundary cells the neighbourhood is one-sided, so F is extrapolated there and noisier.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
