# Toolkit 101 — Similarity alignment with a residual report, rotation uncertainty and a scale-bias check

**Area:** geometry · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Aligning one 3D cell cloud to another (a predicted heart to a reference, one section to the next) usually ends with a single rotation, scale and shift and no sign of how far to trust them. This item wraps a weighted Umeyama similarity fit in a report: residuals, the worst-matched points, bootstrap uncertainty of the rotation and scale, a robust reweighted fit for bad correspondences, and a check of the scale bias that noise in the source cloud causes.

## Why it matters for the next edition
Predicted 3D MERFISH hearts and embryos have to be compared in a common frame, and any alignment step sits in front of the geometry metrics. A wrong scale changes every distance-based score at once, and a handful of mismatched landmarks can tilt the rotation. This tool lets a participant or organiser see whether an alignment is well determined before reading anything into the downstream numbers. It uses only synthetic clouds, so nothing here relies on challenge data.

## What the tool does
Given corresponding points `X_i` (source) and `Y_i` (target) and weights `w_i`, the fit minimises

    sum_i w_i * || s R X_i + t - Y_i ||^2

with `R` a proper rotation (the determinant correction is applied in the SVD step). Steps:

1. `umeyama(X, Y, w)` returns `(s, R, t)` from the SVD of the weighted cross-covariance; `s = trace(D E) / var_x`.
2. `alignment_report(X, Y)` adds per-point residual norms (RMSD, median, 95th percentile, worst indices) and a bootstrap over correspondences giving the rotation spread (RMS angle between bootstrap and full-data rotation) and a 95% interval for the scale.
3. `robust_umeyama(X, Y)` iterates the fit with Tukey bisquare weights, cut-off `3 * 1.4826 * median residual`.
4. If the source points carry isotropic noise of sd `sigma_x`, least squares shrinks the scale by `V / (V + 3 sigma_x^2)`, where `V` is the clean mean squared distance to the centroid. `corrected_scale` divides this factor out when `sigma_x` is known.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/geometry/101-umeyama-alignment-report/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "101-umeyama-alignment-report",
      "seed": 7,
      "n_cells": 800,
      "clean_fit": {
        "rmsd_um": 8.634,
        "rmsd_expected_from_noise_um": 8.66,
        "scale_error": 0.00113,
        "rotation_error_deg": 0.1183,
        "boot_rotation_deg_rms": 0.1144,
        "boot_scale_ci95": [
          1.11944,
          1.12351
        ]
      },
      "with_6pct_bad_matches": {
        "n_bad": 48,
        "plain_rotation_error_deg": 0.321,
        "plain_scale_error": -0.0673,
        "robust_rotation_error_deg": 0.138,
        "robust_scale_error": 0.0013,
        "bad_points_downweighted_frac": 1.0,
        "worst5_residuals_are_bad_frac": 1.0
      },
      "source_noise_scale_bias": {
        "sigma_x_um": 40.0,
        "true_scale": 1.12,
        "fitted_scale": 0.9761,
        "predicted_fitted_scale": 0.9681,
        "corrected_scale": 1.1292,
        "reverse_fit_scale_inverted": 1.1176
      }
    }

## Reading the result
- Clean fit (800 cells, target noise sd 5 per axis): RMSD 8.634 um against the 8.66 um expected from noise alone (`sqrt(3) * 5`), so the residual is all noise. The scale error is 0.00113 and the rotation error 0.1183 degrees. The bootstrap rotation spread (0.1144 degrees) matches the actual error, and the scale interval [1.11944, 1.12351] contains the true 1.12.
- With 48 wrong correspondences (6%), the plain fit gets a scale error of -0.0673 and a rotation error of 0.321 degrees. The robust fit brings these to 0.0013 and 0.138 degrees. All 48 bad points end with weight below 0.05, and all of the 5 worst residuals are bad points. Note that the scale is hurt much more than the rotation here.
- Noise in the source cloud (sd 40 um per axis) pulls the fitted scale from the true 1.12 down to 0.9761. The attenuation formula predicts 0.9681, close but not exact because it uses the finite-sample variance. The corrected scale is 1.1292, which is 0.009 above truth: the correction removes most of the bias, not all of it. Fitting in the reverse direction and inverting gives 1.1176, closer here, but that direction has its own bias when the target is the noisy one.

## Use it on your own predictions
    from tool import umeyama, apply, alignment_report, robust_umeyama, corrected_scale
    s, R, t = umeyama(X, Y, w=None, with_scale=True)         # X, Y: (n, 3), row i matches row i
    rep = alignment_report(X, Y, n_boot=200, seed=0)         # dict: scale, rotation, rmsd, boot_*, worst_indices
    s, R, t, w = robust_umeyama(X, Y)                         # w: final bisquare weights, 0 = rejected
    s_fix = corrected_scale(s, X, sigma_x)                    # only if you know the source noise sd
    Y_hat = apply(X, s, R, t)

You must supply matched pairs. If you only have two unmatched clouds, match them first (see items 102 and 107).

## Limits
- Needs known one-to-one correspondences; the tool does not find them.
- The bootstrap resamples points as if independent. Spatially correlated errors make the reported spread too small.
- The scale correction assumes isotropic Gaussian noise with a known sd, independent of position. A wrong `sigma_x` gives a wrong correction.
- The bisquare cut-off assumes fewer than about half the matches are bad; it is not a global-optimum method.
- Illustrative implementation; not the challenge's alignment or scoring code.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
