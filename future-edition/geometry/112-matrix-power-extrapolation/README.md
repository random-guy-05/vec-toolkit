# Toolkit 112 — Extrapolating a shape past the last stage with a fractional matrix power

**Area:** geometry · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Extending a shape past the last measured stage by continuing each cell along its last displacement works for a pure push and fails for a turn, where it inflates the rotation plane. This item fits a linear map between two stages and extrapolates with a fractional power of that map, which continues a rotation as a rotation and growth as growth, and flags the cases where the power is not a real deformation.

## Why it matters for the next edition
The extrapolation tasks ask for a heart or embryo at a stage beyond the training stages. A participant has at most a few specimens, and the last-stage copy and straight-line continuation are the first baselines anyone tries. Both have large, predictable, geometry errors when the tissue rotates while growing. A principled shape extrapolation gives a stronger baseline for the geometry part of the task, before any expression is predicted.

## What the tool does
1. `centred_linear_fit(X1, X2)` fits `A` in `x2 - c2 ~ A (x1 - c1)` by least squares on matched cells.
2. Straight-line extrapolation `x3 = x2 + h (x2 - x1)` multiplies the radius in the rotation plane by `|(1 + h) e^{i theta} - h|`, which is `sqrt(5 - 4 cos theta)` at `h = 1`.
3. `matrix_power(A, h)` computes `A^h = V diag(lambda^h) V^-1`, exact when the tissue deforms under a constant velocity gradient, `x(t) = expm(t G) x0`. It returns `ok = False` when an eigenvalue is real and non-positive (a reflection or half-turn) or the result is not real.
4. `polar_power(A, h)` is `R^h S^h` from the polar decomposition, the fallback used by `predict` when `ok` is false.
5. `predict(X1, X2, h, method)` puts the new centroid at `c2 + h (c2 - c1)` and compares five methods: `copy_last`, `linear_per_cell`, `isotropic_growth`, `polar_power` and `matrix_power`.

The demo motion per step has a 35 degree rotation about a tilted axis and anisotropic log growth of (0.25, 0.05, -0.10) plus drift, applied to 500 noisy cells (noise sd 3 um). The truth at `h` steps past the last stage comes from the same flow.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/geometry/112-matrix-power-extrapolation/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "112-matrix-power-extrapolation",
      "seed": 7,
      "n_cells": 500,
      "noise_sd_um": 3.0,
      "motion_per_step": {
        "rotation_deg": 35.0,
        "log_growth_rates": [
          0.25,
          0.05,
          -0.1
        ]
      },
      "fitted_step_map_rel_err": 0.02032,
      "extrapolation_vs_truth": {
        "h_1": {
          "copy_last": {
            "per_cell_rms_um": 58.65,
            "gyration_rel_err": 0.435,
            "volume_ratio": 0.8304
          },
          "linear_per_cell": {
            "per_cell_rms_um": 25.49,
            "gyration_rel_err": 0.497,
            "volume_ratio": 1.5331
          },
          "isotropic_growth": {
            "per_cell_rms_um": 40.88,
            "gyration_rel_err": 0.4328,
            "volume_ratio": 1.3097
          },
          "polar_power": {
            "per_cell_rms_um": 5.73,
            "gyration_rel_err": 0.017,
            "volume_ratio": 0.9643
          },
          "matrix_power": {
            "per_cell_rms_um": 5.73,
            "gyration_rel_err": 0.017,
            "volume_ratio": 0.9643
          }
        },
        "h_2": {
          "copy_last": {
            "per_cell_rms_um": 118.28,
            "gyration_rel_err": 0.7056,
            "volume_ratio": 0.6799
          },
          "linear_per_cell": {
            "per_cell_rms_um": 72.34,
            "gyration_rel_err": 1.4104,
            "volume_ratio": 2.353
          },
          "isotropic_growth": {
            "per_cell_rms_um": 90.78,
            "gyration_rel_err": 0.8703,
            "volume_ratio": 1.6913
          },
          "polar_power": {
            "per_cell_rms_um": 11.33,
            "gyration_rel_err": 0.2202,
            "volume_ratio": 0.9169
          },
          "matrix_power": {
            "per_cell_rms_um": 6.62,
            "gyration_rel_err": 0.0304,
            "volume_ratio": 0.9169
          }
        }
      },
      "closed_form_checks": {
        "rotation_35deg_linear_inflation": 1.31278,
        "theory_sqrt(5-4cos)": 1.31278,
        "matrix_power_of_step_equals_expm_hG_err": 0.0,
        "reflection_flagged_not_ok": true
      }
    }

## Reading the result
- One step ahead (`h_1`): copy-last has per-cell RMS error 58.65 um, straight-line 25.49 um, isotropic growth 40.88 um, and the matrix power 5.73 um with gyration error 0.017. At `h = 1` the polar and matrix powers are the same map, so their numbers are identical.
- Two steps ahead (`h_2`): the errors of the baselines grow (copy-last 118.28 um, straight-line 72.34 um with volume ratio 2.353, isotropic 90.78 um). The matrix power gives 6.62 um and gyration error 0.0304, and the polar power gives 11.33 um and 0.2202. The polar split R^h S^h differs from the true flow when rotation and stretch do not commute, as here, so it drifts while the matrix power stays exact on this flow.
- Volume ratios are 0.9643 (`h_1`) and 0.9169 (`h_2`) for both power methods, so the extrapolated volume is 4% and 8% low. The fit of the step map has a relative error of 0.02032 under noise. Noise in the matched positions shrinks the fitted map slightly, so growth is underestimated, and errors compound with `h`.
- Closed forms: a 35 degree rotation inflates under straight-line extrapolation by 1.31278, matching `sqrt(5 - 4 cos 35 deg) = 1.31278`. The power of the exact step map matches `expm(2G)` to 1e-10 (printed as 0.0), and a reflection is flagged as not ok.
- The test data are an exact constant-gradient flow plus noise, which is what the matrix power assumes. Real tissue is not like that, so these margins are an upper bound.

## Use it on your own predictions
    from tool import predict, matrix_power, centred_linear_fit, errors
    X_next = predict(X_stage1, X_stage2, h=1.0, method="matrix_power")   # matched cells, (n, 3) each
    A, c1, c2 = centred_linear_fit(X_stage1, X_stage2)
    M, ok = matrix_power(A, h)                                           # check ok before using M
    errors(X_next, X_truth)                                              # when a truth exists

`h` counts steps in units of the stage1 to stage2 interval; scale it by the stage labels if the target is not one interval away. Matched cells are required; for unmatched specimens, build matches first (items 107 and 111).

## Limits
- Needs matched cells between the two stages, and needs `det(A) > 0`.
- Assumes a time-constant velocity gradient. If growth speeds up or the tissue starts turning the other way, the extrapolation will be wrong, increasingly so with `h`.
- A purely linear (affine) map cannot extrapolate local shape change such as tube looping or chamber formation.
- With two stages only, the rate cannot be checked; three stages would allow a test of constancy.
- Synthetic, tracked cells with small noise; only the geometry is predicted.
- Illustrative; not the challenge's metrics.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
