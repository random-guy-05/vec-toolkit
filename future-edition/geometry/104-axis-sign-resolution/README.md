# Toolkit 104 — Resolving the sign of principal axes: shape skewness versus a marker gene

**Area:** geometry · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Principal axes of a cell cloud are defined only up to sign, and a frame built from them can be rotated by 180 degrees or mirrored depending on arbitrary eigenvector signs. This item builds an oriented, proper-rotation frame two ways (third-moment skewness of the shape, or correlation with a marker gene) and reports a z-score that says how much evidence supports each sign.

## Why it matters for the next edition
Comparing predicted and reference embryos or hearts in a common frame needs axis directions to be consistent, and the head-to-tail or dorsal-to-ventral direction cannot be read from a PCA. If one specimen's frame is flipped, every direction-dependent geometry comparison downstream is wrong, and the failure is silent. This tool shows when shape alone is enough, when it is not, and how to flag the ambiguous cases.

## What the tool does
1. `principal_axes(X)` gives the centroid, variances and axes, ordered by variance.
2. `skew_signs`: project onto each axis, standardise, and compute the sample skewness `g`. Each axis is oriented toward the bulky end (negative third moment). The standard error comes from the plug-in influence function of the skewness, `u^3 - 3u - 1.5 g (u^2 - 1)`, and `z = -g / SE`. This is used instead of the normal-theory `sqrt(6/n)` because that is too large for flat, bounded shapes.
3. `marker_signs`: sign and Fisher-z score (`arctanh(r) * sqrt(n - 3)`) of the correlation between each projected axis and a marker gene.
4. `oriented_frame(X, method, markers, z_min=3)` flips axes 1 and 2 by the chosen signs, sets axis 3 to the cross product (so the determinant is +1), and returns `(frame, z, ambiguous)`, where `ambiguous` is true when either axis has `|z| < z_min`.

The demo uses an egg-shaped synthetic embryo whose cross-section widens toward +x and whose -y side is thinly stretched, with strength `asym`. A marker rises with x and another with y, plus noise. A frame counts as recovered when it is within 20 degrees of the true rotation.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/geometry/104-axis-sign-resolution/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "104-axis-sign-resolution",
      "seed": 7,
      "n_cells": 1500,
      "trials_per_row": 40,
      "success_tolerance_deg": 20.0,
      "by_shape_asymmetry": {
        "asym_0.0": {
          "frame_recovered_frac": {
            "none": 0.2,
            "skew": 0.3,
            "marker": 1.0
          },
          "flagged_ambiguous_frac": {
            "skew": 1.0,
            "marker": 0.0
          }
        },
        "asym_0.1": {
          "frame_recovered_frac": {
            "none": 0.3,
            "skew": 0.7,
            "marker": 1.0
          },
          "flagged_ambiguous_frac": {
            "skew": 1.0,
            "marker": 0.0
          }
        },
        "asym_0.3": {
          "frame_recovered_frac": {
            "none": 0.25,
            "skew": 0.975,
            "marker": 1.0
          },
          "flagged_ambiguous_frac": {
            "skew": 0.9,
            "marker": 0.0
          }
        },
        "asym_0.6": {
          "frame_recovered_frac": {
            "none": 0.25,
            "skew": 1.0,
            "marker": 1.0
          },
          "flagged_ambiguous_frac": {
            "skew": 0.25,
            "marker": 0.0
          }
        }
      },
      "example_asym_0.3": {
        "skew_z_axis1_axis2": [
          4.3,
          0.41
        ],
        "marker_z_axis1_axis2": [
          29.07,
          34.69
        ],
        "frame_det": 1.0
      }
    }

## Reading the result
- Taking the eigenvector signs as they come (`none`) recovers the frame in 20% to 30% of trials, near the 25% expected by chance for four sign combinations.
- The marker method recovers the frame in 100% of trials at every asymmetry, with z-scores around 29 and 35 in the example. It needs a marker with a known direction.
- The skew method depends on the shape: 0.3 at `asym_0.0` (a symmetric shape has no preferred end, so this is close to chance), 0.7 at 0.1, 0.975 at 0.3 and 1.0 at 0.6.
- The ambiguity flag is conservative. At `asym_0.0` and 0.1 it fires in 100% of trials, matching the low success. At 0.3 it fires in 90% of trials although the frame was recovered in 97.5%, because the weaker axis does not reach z = 3: in the example axis 1 has z = 4.3 and axis 2 only 0.41. At 0.6 it fires in 25% of trials.
- The frame determinant in the example is 1.0, a proper rotation, never a mirror.

## Use it on your own predictions
    from tool import oriented_frame, frame_error_deg
    F, z, ambiguous = oriented_frame(X, "skew")                        # X: (n, 3)
    F, z, ambiguous = oriented_frame(X, "marker", (gene_ap, gene_dv))  # per-cell expression vectors, length n
    err = frame_error_deg(F_pred, F_ref)                               # angle between two frames, degrees

`F[:, k]` is axis k+1 in world coordinates. Use the same method on both clouds, and if `ambiguous` is true on either one, use a marker or other external information instead.

## Limits
- Only axes 1 and 2 are oriented independently; axis 3 follows from the cross product, so an error in either axis passes into the third.
- Principal axes themselves are unstable when the two largest variances are close, and then no sign rule can help.
- Skewness assumes the shape has a bulky and a thin end along the axis; it fails on symmetric shapes (see the `asym_0.0` row) and the flag is the only protection.
- The marker method assumes a monotonic expression gradient along the axis and a known direction; real markers are patchy, and noise in the demo (sd 0.5 on a unit-range gradient) is an assumption.
- Synthetic egg shape only.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
