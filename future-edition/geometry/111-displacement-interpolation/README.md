# Toolkit 111 — Interpolating a 3D shape between stages without shrinking it

**Area:** geometry · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

The textbook way to interpolate a 3D shape between two stages is to move every cell on a straight line to its match. When the tissue also rotates, as a looping heart tube or a turning embryo does, straight lines cut the corner and the midpoint shape comes out too small. This item compares straight-line interpolation with a rotation-aware (polar) interpolant, and with pooling cells from both stages, on a synthetic organ that grows, rotates, bends and drifts.

## Why it matters for the next edition
Interpolation tasks ask for a predicted embryo or heart at a stage between two measured ones. Specimens at the two stages are different animals with no cell correspondence, so a participant has to build matches first and then move cells. A move that shrinks the midpoint by a predictable factor, or pooling that doubles the shape, can cost geometry scores in a way that has nothing to do with expression. The tool shows how large the effect is and how a similarity fit avoids it.

## What the tool does
- Straight line: `x_t = (1 - t) x_A + t x_C`. For a pure rotation by `theta` in a plane, the midpoint is shrunk by `cos(theta / 2)`.
- Polar (`polar_interp`): fit a similarity `(s, R, t)` by Umeyama between matched clouds, then move along `x_t = c(t) + s^t R^t (x - c_A) + t d`, where `R^t` is the rotation by `t * theta` about the same axis, `c(t)` is the interpolated centroid and `d` is the residual displacement of each cell from the similarity. It is exact at `t = 0` and `1`.
- Mixture (`mixture_interp`): a `(1 - t)` share of A cells pooled with a `t` share of C cells.
- Untracked specimens: `ot_similarity_registration` alternates entropic-OT matching with a rotation fit (OT-ICP), with the scale fixed at the RMS-radius ratio because barycentric targets are shrunk toward the mean. `polar_interp_from_similarity` then moves A cells along the similarity path only.
- Errors are distribution-level (`shape_errors`): relative error of the gyration tensor, ratio of radii of gyration and centroid error, plus per-cell RMS error when the cells are tracked.

The synthetic organ (ellipsoid body, side lobe, tube) grows by a factor of 1.3 between A and C, rotates by 70 degrees about a fixed axis, bends and drifts; the target is the midpoint t = 0.5.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/geometry/111-displacement-interpolation/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "111-displacement-interpolation",
      "seed": 7,
      "n_cells": 400,
      "motion": {
        "rotation_deg": 70.0,
        "growth": 1.3,
        "target_t": 0.5
      },
      "straight_line_shrink_theory_cos_half_theta": 0.8192,
      "tracked_cells": {
        "copy_A": {
          "gyration_rel_err": 0.4861,
          "rg_ratio": 0.8763,
          "centroid_err_um": 36.56
        },
        "copy_C": {
          "gyration_rel_err": 0.6313,
          "rg_ratio": 1.1423,
          "centroid_err_um": 39.72
        },
        "mixture": {
          "gyration_rel_err": 0.5579,
          "rg_ratio": 1.132,
          "centroid_err_um": 5.07
        },
        "linear_displacement": {
          "gyration_rel_err": 0.3009,
          "rg_ratio": 0.8691,
          "centroid_err_um": 1.65,
          "per_cell_rms_err_um": 14.54
        },
        "polar": {
          "gyration_rel_err": 0.0015,
          "rg_ratio": 1.0004,
          "centroid_err_um": 1.65,
          "per_cell_rms_err_um": 1.8
        }
      },
      "untracked_specimens": {
        "registration": {
          "scale": 1.3439,
          "true_scale": 1.3,
          "rotation_angle_deg": 67.9,
          "rotation_error_deg": 9.51
        },
        "mixture": {
          "gyration_rel_err": 0.4642,
          "rg_ratio": 1.0785,
          "centroid_err_um": 3.84
        },
        "linear_on_ot_matches": {
          "gyration_rel_err": 0.3658,
          "rg_ratio": 0.8152,
          "centroid_err_um": 2.7
        },
        "polar_on_ot_similarity": {
          "gyration_rel_err": 0.1124,
          "rg_ratio": 0.9632,
          "centroid_err_um": 2.7
        }
      }
    }

## Reading the result
- Theory for a 70 degree turn gives a shrink factor of 0.8192 for straight lines in the rotation plane. In the tracked case the straight-line midpoint has a radius-of-gyration ratio of 0.8691 against the truth (a bit larger than 0.8192 because growth, bending and the axis direction are also present), a gyration error of 0.3009 and a per-cell error of 14.54 um.
- With matched cells the polar interpolant gets a gyration error of 0.0015, a ratio of 1.0004 and a per-cell error of 1.8 um. Part of this is because the synthetic motion is itself a similarity plus a small bend, so a similarity path is close to exact by construction. Do not read the 1.8 um as typical for real tissue.
- Copying A, copying C and pooling all fail: gyration errors 0.4861, 0.6313 and 0.5579, with radius ratios of 0.8763, 1.1423 and 1.132. Pooling gets the centroid nearly right (5.07 um) but puts two poses in one shape.
- Untracked specimens (independent cells at A and C): the OT registration finds a rotation of 67.9 degrees against the true 70 (error 9.51 degrees, because the axis is also slightly off) and a scale of 1.3439 against 1.3. The polar interpolant on that registration has a gyration error of 0.1124 and a radius ratio of 0.9632, against 0.3658 and 0.8152 for straight lines on the OT matches and 0.4642 and 1.0785 for pooling. The polar path is the best of the three, but much worse than with tracked cells, and the registration quality limits it.

## Use it on your own predictions
    from tool import polar_interp, linear_interp, ot_similarity_registration, polar_interp_from_similarity, shape_errors
    X_mid = polar_interp(X_a, X_c, 0.5)              # matched cells: row i of X_a pairs with row i of X_c
    s, R, tr, T = ot_similarity_registration(X_a, X_c)    # unmatched clouds, similar sizes
    X_mid = polar_interp_from_similarity(X_a, s, R, tr, t, X_c.mean(0))
    shape_errors(X_mid, X_truth)                     # when a held-out truth is available

For a predicted stage at fraction `t` of the way between two specimens, use the stage labels (or calibrated stages, see item 127) to choose `t`.

## Limits
- The rotation is a single global axis and angle. Different regions turning differently (a looping tube) are only partly captured; the residual displacement `d` carries them linearly.
- Fitting by OT-ICP can land on a wrong rotation for large angles; the demo starts from the identity and the 9.51 degree error shows how much accuracy is lost even in a favourable case.
- Matched-cell results assume the cells are tracked; for independent specimens the per-cell error cannot be defined and only distribution-level scores are shown.
- The scale term `s^t` assumes smooth exponential growth.
- Synthetic motion built from a similarity and a mild bend; real morphogenesis is less regular.
- Illustrative; the error measures are not the challenge's metrics.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
