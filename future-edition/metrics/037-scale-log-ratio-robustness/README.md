# Toolkit 037 — Scale log ratio: which size estimator, and how outliers move it

**Area:** Metric reimplementations and their behaviour · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

A scale log ratio compares the overall size of a predicted point cloud with the truth: `|log(s(pred) / s(truth))|`. Which size estimator `s` is used matters once the cloud has a few stray cells. This item compares four estimators on a pure enlargement, on outliers, and on a hollow shell.

This is an illustrative reimplementation; check veckit (github.com/aristoteleo/veckit) for the official definition.

## Why it matters for the next edition
In the 3D MERFISH tasks a predicted embryo may contain a few cells placed far from the rest. If the size estimator is the RMS radius, those cells can dominate and make a good prediction look badly sized; if it is a robust estimator, a real size error stays visible and outliers are tolerated. Whoever fixes the estimator decides how outliers are penalised, and a participant should know whether their local scorer matches.

## What the tool does
Four estimators: `rms_radius` (root mean square distance to the centroid), `median_radius` (median distance to the coordinate-wise median), `median_pair_distance` (median of all pairwise distances, subsampled to 800 cells) and `trimmed_rms` (RMS distance to the coordinate-wise median of the closest 95% of cells). All are scale-equivariant, so a pure enlargement by 1.2 gives `|log 1.2| = 0.1823` for all. The truth is a uniform unit ball of 800 cells. Predictions are a replicate, the replicate enlarged by 1.2, the replicate with 1% or 5% of its cells moved onto a shell at 5 radii, and a hollow shell with the same RMS radius as the ball (`sqrt(3/5)`).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/metrics/037-scale-log-ratio-robustness/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "037-scale-log-ratio-robustness",
      "seed": 7,
      "n_cells": 800,
      "scale_log_ratio": {
        "replicate": {
          "rms_radius": 0.0013,
          "median_radius": 0.0053,
          "median_pair_distance": 0.0005,
          "trimmed_rms_95": 0.0003
        },
        "enlarged_x1.2": {
          "rms_radius": 0.181,
          "median_radius": 0.1876,
          "median_pair_distance": 0.1818,
          "trimmed_rms_95": 0.182
        },
        "outliers_1pct_at_5R": {
          "rms_radius": 0.1688,
          "median_radius": 0.0072,
          "median_pair_distance": 0.0106,
          "trimmed_rms_95": 0.0036
        },
        "outliers_5pct_at_5R": {
          "rms_radius": 0.5523,
          "median_radius": 0.028,
          "median_pair_distance": 0.0553,
          "trimmed_rms_95": 0.0188
        },
        "hollow_shell_same_rms": {
          "rms_radius": 0.003,
          "median_radius": 0.0245,
          "median_pair_distance": 0.0559,
          "trimmed_rms_95": 0.0135
        }
      },
      "rms_outlier_approx_1pct": 0.1699,
      "log_1.2": 0.1823,
      "note": "illustrative reimplementation; check veckit for the official definition"
    }

## Reading the result
- A 1.2x enlargement gives 0.181 to 0.1876 for all four estimators against the exact `log 1.2 = 0.1823` (differences are sampling noise in the cloud). A true size error is seen by all.
- With 1% of cells moved to 5 radii out, the RMS radius moves from 0.0013 to 0.1688, nearly as large as the genuine 1.2x enlargement. The median radius moves to 0.0072, the median pair distance to 0.0106 and the trimmed RMS to 0.0036. An approximation from the outlier mass gives 0.1699 for the RMS (`rms_outlier_approx_1pct`).
- With 5% outliers, the RMS value is 0.5523, far larger than the enlargement, while the others are 0.028, 0.0553 and 0.0188. The RMS radius has no robustness to a small number of far cells.
- The hollow shell with the same RMS radius gets 0.003 on RMS, but 0.0245 (median radius), 0.0559 (median pair distance) and 0.0135 (trimmed). The RMS does not see a shape change that keeps the second moment, while the other estimators partially do.

## Use it on your own predictions
    from tool import scale_log_ratio, ESTIMATORS, rms_radius, median_radius
    for name, f in ESTIMATORS.items():
        print(name, scale_log_ratio(pred_xyz, truth_xyz, f))      # (cells, 3) arrays

Report the estimators side by side. A large gap between `rms_radius` and `median_radius` indicates stray cells in the prediction (or the truth). `median_pair_distance` subsamples with a fixed seed when there are more than 800 cells.

## Limits
- The outliers are a single kind, placed on a shell at 5 radii; closer outliers move things less.
- The log ratio is a single number, so it cannot show anisotropic errors (stretched along one axis); item 025 and 027 address shape.
- None of the estimators is "the official" one; this shows trade-offs, not what veckit does.
- The hollow-shell example is extreme.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
