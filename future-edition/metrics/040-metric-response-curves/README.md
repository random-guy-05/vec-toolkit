# Toolkit 040 — Metric response curves: which metric can see which error

**Area:** Metric reimplementations and their behaviour · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

This item degrades a synthetic 3D embryo along one axis at a time (expression noise, wrong composition, spatial shuffling of expression, coordinate scaling) and records how six metrics respond, in units of their replicate-to-replicate noise. The result is a map of which metric can see which kind of error, and which ones cannot.

The metrics are illustrative reimplementations; check veckit (github.com/aristoteleo/veckit) for the official definitions.

## Why it matters for the next edition
A metric panel is only useful if each kind of error is caught by at least one metric. Participants with limited submission chances need to know which errors a score can and cannot reveal, and organisers can use the same map to check that a proposed metric set has no blind spot.

## What the tool does
A synthetic embryo of 400 cells in an ellipsoid with three anterior-posterior cell types; expression is a type programme plus a smooth spatial field plus noise (10 genes). Six metrics: MMD on expression (median bandwidth), normalised variogram distance, normalised D2 total variation, occupancy Dice (voxel 0.4), neighbourhood composition similarity (radius 0.35), and scale log ratio. Four degradation axes at strengths 0, 0.25, 0.5 and 1: add expression noise; relabel a share of cells and regenerate their expression; shuffle expression and labels among a share of cells; scale the coordinates by up to 1.3. The "shift in replicate SD" is the change from strength 0 to 1 divided by the SD of each metric across 5 independent replicates.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/metrics/040-metric-response-curves/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "040-metric-response-curves",
      "seed": 7,
      "strengths": [
        0.0,
        0.25,
        0.5,
        1.0
      ],
      "replicate_mean": {
        "mmd_expr": 0.0001,
        "variogram_norm": 0.0332,
        "d2_tv": 0.0152,
        "dice": 0.9023,
        "nbhd_sim": 0.9863,
        "scale_log_ratio": 0.0052
      },
      "replicate_sd": {
        "mmd_expr": 0.0012,
        "variogram_norm": 0.0047,
        "d2_tv": 0.0033,
        "dice": 0.0238,
        "nbhd_sim": 0.0033,
        "scale_log_ratio": 0.0035
      },
      "curves": {
        "expression_noise": {
          "mmd_expr": [
            -0.0009,
            -0.0009,
            0.0003,
            0.0141
          ],
          "variogram_norm": [
            0.0283,
            0.0443,
            0.1052,
            0.2387
          ],
          "d2_tv": [
            0.0208,
            0.0208,
            0.0208,
            0.0208
          ],
          "dice": [
            0.9076,
            0.9076,
            0.9076,
            0.9076
          ],
          "nbhd_sim": [
            0.991,
            0.991,
            0.991,
            0.991
          ],
          "scale_log_ratio": [
            0.0011,
            0.0011,
            0.0011,
            0.0011
          ]
        },
        "composition_relabel": {
          "mmd_expr": [
            -0.001,
            0.0002,
            0.0003,
            0.0022
          ],
          "variogram_norm": [
            0.0257,
            0.0894,
            0.1479,
            0.2598
          ],
          "d2_tv": [
            0.0208,
            0.0208,
            0.0208,
            0.0208
          ],
          "dice": [
            0.9076,
            0.9076,
            0.9076,
            0.9076
          ],
          "nbhd_sim": [
            0.991,
            0.8576,
            0.7219,
            0.5111
          ],
          "scale_log_ratio": [
            0.0011,
            0.0011,
            0.0011,
            0.0011
          ]
        },
        "spatial_shuffle": {
          "mmd_expr": [
            -0.0009,
            -0.0009,
            -0.0009,
            -0.0009
          ],
          "variogram_norm": [
            0.0283,
            0.1912,
            0.3553,
            0.4707
          ],
          "d2_tv": [
            0.0208,
            0.0208,
            0.0208,
            0.0208
          ],
          "dice": [
            0.9076,
            0.9076,
            0.9076,
            0.9076
          ],
          "nbhd_sim": [
            0.991,
            0.7813,
            0.5812,
            0.4751
          ],
          "scale_log_ratio": [
            0.0011,
            0.0011,
            0.0011,
            0.0011
          ]
        },
        "coordinate_scale": {
          "mmd_expr": [
            -0.0009,
            -0.0009,
            -0.0009,
            -0.0009
          ],
          "variogram_norm": [
            0.0283,
            0.0447,
            0.069,
            0.1161
          ],
          "d2_tv": [
            0.0208,
            0.0208,
            0.0208,
            0.0208
          ],
          "dice": [
            0.9076,
            0.8726,
            0.8333,
            0.6753
          ],
          "nbhd_sim": [
            0.991,
            0.9956,
            0.9966,
            0.9887
          ],
          "scale_log_ratio": [
            0.0011,
            0.0712,
            0.1387,
            0.2613
          ]
        }
      },
      "shift_at_full_strength_in_replicate_sd": {
        "expression_noise": {
          "mmd_expr": 12.3,
          "variogram_norm": 44.6,
          "d2_tv": 0.0,
          "dice": 0.0,
          "nbhd_sim": 0.0,
          "scale_log_ratio": 0.0
        },
        "composition_relabel": {
          "mmd_expr": 2.6,
          "variogram_norm": 49.7,
          "d2_tv": 0.0,
          "dice": 0.0,
          "nbhd_sim": 147.1,
          "scale_log_ratio": 0.0
        },
        "spatial_shuffle": {
          "mmd_expr": 0.0,
          "variogram_norm": 93.8,
          "d2_tv": 0.0,
          "dice": 0.0,
          "nbhd_sim": 158.2,
          "scale_log_ratio": 0.0
        },
        "coordinate_scale": {
          "mmd_expr": 0.0,
          "variogram_norm": 18.6,
          "d2_tv": 0.0,
          "dice": 9.8,
          "nbhd_sim": 0.7,
          "scale_log_ratio": 75.4
        }
      },
      "note": "illustrative reimplementations; check veckit for the official definitions"
    }

## Reading the result
- Expression noise is seen by MMD (12.3 replicate SDs) and the variogram (44.6), and is invisible to the four metrics that do not read expression (D2, Dice, neighbourhood, scale), which stay exactly at their base values in `curves`.
- Composition relabelling is seen strongly by neighbourhood similarity (147.1 SDs; 0.991 falls to 0.5111 at strength 1) and the variogram (49.7), and only weakly by MMD (2.6 SDs, raw values -0.001 to 0.0022).
- Spatial shuffling of expression is seen by the variogram (93.8) and neighbourhood similarity (158.2) and not at all by MMD (0.0 SDs; the multiset of cells is unchanged). A distribution metric on expression alone cannot see where cells are.
- Coordinate scaling is seen by the scale log ratio (75.4), Dice (9.8) and the variogram (18.6); normalised D2 does not move (0.0) and MMD does not move. Neighbourhood similarity hardly changes (0.7 SD) because it uses a fixed radius.
- The variogram responds to all four axes, since it uses both coordinates and expression; Dice and D2 respond only to coordinates, and MMD only to the expression distribution. Only the variogram covers all four axes on its own, and it is the one metric here whose response is hard to attribute to a single cause.

## Use it on your own predictions
    from tool import all_metrics, degrade, Embryo, AXES
    scores = all_metrics((pred_xyz, pred_expr, pred_labels), (truth_xyz, truth_expr, truth_labels))

`all_metrics(p, t)` takes `(xyz, expr, labels)` tuples with integer labels in 0..2 (`K_TYPES = 3`; change the constant for more types) and returns six values. To check your own metric, write it as a function of the two samples, add it to `all_metrics`, and look at its row in the z-map. The SD from replicates is the denominator: use independent replicates of your own data where you can.

## Limits
- The replicate SD comes from only 5 replicates, so the SD (and so the ratios, which reach 150) is itself noisy. Read the ratios as "far above noise" or "not at all", not as precise values.
- The degradations are simple, one at a time; real errors combine.
- Dice and neighbourhood similarity depend on the voxel size and radius chosen (items 028 and 029).
- Six metrics on one synthetic embryo; it says nothing about the official panel.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
