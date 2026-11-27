# Toolkit 102 — Rigid ICP for cell clouds: multi-start, trimming for debris and a runner-up ambiguity check

**Area:** geometry · **Kind:** build · **Runtime:** ~5 s · **Dependencies:** NumPy

When two cell clouds have no shared cell identities, a rigid alignment has to come from nearest-neighbour matching, and plain ICP from the identity start can land half a turn away from the right answer. This item builds a trimmed point-to-point ICP with many starting rotations, and reports how close the second-best distinct pose comes, so a pose the data cannot pin down is flagged instead of silently returned.

## Why it matters for the next edition
Predicted hearts and embryos are different samples of a shape, with no cell-to-cell correspondence, and a participant may need to register one to another before comparing geometry. Real data also contains debris and cropped fields of view. Without a trim fraction and an ambiguity check, a registration can look converged and still be wrong by a large angle. The demo uses synthetic organs only.

## What the tool does
Point-to-point ICP alternates nearest-neighbour matching with a Kabsch fit that always returns a proper rotation. The pieces:

1. `icp(src, dst, trim)`: each round keeps only the closest `trim` fraction of matches before the Kabsch fit. `trim=1.0` is standard ICP. The returned `rmse` is over kept matches, and `history` is the per-round RMSE.
2. `start_rotations`: the identity, the 24 rotations of the cube group applied between the principal-axis frames of the two clouds (axis order and sign are both unreliable, especially for a cropped cloud), and random rotations.
3. `multi_start_icp`: coarse ICP on subsamples from every start, then full refinement of the best few poses that differ by more than 30 degrees.
4. Ambiguity: `rmse(best distinct alternative) / rmse(best)`. A value near 1 means the data does not tell the two poses apart.

The demo builds an asymmetric organ (ellipsoid body, side lobe, tube) and registers an independent sample of it, rotated by about 151 degrees, to a noisy copy.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/geometry/102-trimmed-icp/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "102-trimmed-icp",
      "seed": 7,
      "n_cells": 1600,
      "true_rotation_deg": 150.72,
      "A_full_vs_full": {
        "single_start_rotation_error_deg": 177.76,
        "multi_start_rotation_error_deg": 3.58,
        "multi_start_rmse_um": 6.055,
        "runner_up_rmse_ratio": 1.5018,
        "runner_up_angle_deg": 171.8
      },
      "B_15pct_debris_untrimmed": {
        "single_start_rotation_error_deg": 179.54,
        "multi_start_rotation_error_deg": 10.55,
        "multi_start_rmse_um": 31.061,
        "runner_up_rmse_ratio": 1.0062,
        "runner_up_angle_deg": 179.7
      },
      "B_15pct_debris_trimmed_0.85": {
        "single_start_rotation_error_deg": 169.13,
        "multi_start_rotation_error_deg": 2.77,
        "multi_start_rmse_um": 5.793,
        "runner_up_rmse_ratio": 1.3424,
        "runner_up_angle_deg": 178.1
      },
      "C_cropped_75pct_vs_full": {
        "single_start_rotation_error_deg": 172.13,
        "multi_start_rotation_error_deg": 6.54,
        "multi_start_rmse_um": 6.089,
        "runner_up_rmse_ratio": 1.0332,
        "runner_up_angle_deg": 43.1
      }
    }

## Reading the result
- The true rotation is 150.72 degrees. A single ICP run from the centroid-aligned identity start ends 177.76 degrees off in case A (and 169 to 180 degrees off in the other cases): it converges to a wrong basin. Multi-start brings case A to 3.58 degrees with RMSE 6.055 um; its runner-up pose (171.8 degrees away) has RMSE 1.5018 times higher, so the pose is clearly identified.
- With 15% uniform debris added to the source, untrimmed ICP ends 10.55 degrees off with RMSE 31.061 um, and the runner-up ratio is 1.0062, meaning two poses fit equally badly. Trimming at 0.85 gives 2.77 degrees and RMSE 5.793 um, with ratio 1.3424.
- Case C registers a source cropped to 75% of its extent to the full cloud. It ends 6.54 degrees off with a runner-up ratio of 1.0332, with the alternative only 43.1 degrees away. The low ratio is the warning: a cropped solid fits almost equally well at several poses, and the 6.54 degree answer should not be trusted on its own.
- The residual error of a few degrees in A and B is the noise floor of nearest-neighbour matching between two different samples, not a sign of a bug.

## Use it on your own predictions
    from tool import icp, multi_start_icp
    res = multi_start_icp(src, dst, trim=0.85, seed=0)   # src, dst: (n, 3) float arrays, any sizes
    R, t = res["R"], res["t"]                              # dst ~ src @ R.T + t
    res["rmse"], res["ambiguity"], res["runner_up_angle_deg"]
    res = icp(src, dst, R0, t0, trim=0.85)                 # refine from your own start

Choose `trim` as roughly one minus your expected debris fraction. Treat `ambiguity` below about 1.1 as "pose not identified".

## Limits
- Rigid only: no scale, shear or non-rigid deformation. Align scale first if the clouds differ in size (item 101).
- The ambiguity ratio is a heuristic with no calibrated threshold; the 1.1 guide above is a rule of thumb, not a tested cut-off.
- Cost is quadratic in cloud size; the coarse stage subsamples to 300 points, so fine features may not influence the choice of starting pose.
- Reflections are excluded by construction, so a mirrored prediction will register poorly rather than being flipped (see item 117).
- Synthetic organs only; real tissue density and noise will change the numbers.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
