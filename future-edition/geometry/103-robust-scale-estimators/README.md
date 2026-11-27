# Toolkit 103 — Choosing a size estimator for a cell cloud: robustness to debris and outliers

**Area:** geometry · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

"How big is this embryo?" has many answers: RMS radius, mean radius, bounding box, a quantile box, a covariance determinant. They agree on clean data and disagree sharply once a few debris cells are present. This item compares seven size summaries under three stresses (debris, one far cell, subsampling) and checks four of them against closed forms for a uniform ball.

## Why it matters for the next edition
Scale-style geometry comparisons between a predicted and a reference embryo or heart depend on which size summary is used, and real MERFISH segmentations contain stray cells. A participant who picks a bounding-box size for a stage-to-stage growth model, or rescales a prediction with it, can be off by a factor of several from a handful of cells. The numbers here show which estimators to avoid and what the robust ones cost in noise.

## What the tool does
All estimators are scale equivariant (multiplying coordinates by `c` multiplies the value by `c`). They are:

- `rms_radius`: `sqrt(mean ||x - mean||^2)`
- `mean_radius`: mean distance to the centroid
- `median_radius`: median distance to the geometric median (Weiszfeld iterations)
- `trimmed_rms_radius_90`: RMS of the closest 90% of distances to the geometric median
- `bbox_diagonal`: diagonal of the axis-aligned bounding box
- `quantile_box_5_95`: geometric mean of the 5th to 95th percentile spans along principal axes
- `cov_det_root`: `det(cov)^(1/6)`

`stress_table` reports the relative change `f(stressed) / f(clean) - 1` after replacing 1% or 5% of the cells by debris at 3 to 6 RMS radii, after moving one cell to 50 RMS radii, and the coefficient of variation over 40 random 10% subsamples. For a uniform unit ball the closed forms are `sqrt(3/5)` (RMS), `3/4` (mean), `0.5^(1/3)` (median) and `sqrt(1/5)` (`cov_det_root`).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/geometry/103-robust-scale-estimators/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "103-robust-scale-estimators",
      "seed": 7,
      "n_cells": 5000,
      "stress_relative_change": {
        "rms_radius": {
          "bias_1pct_debris": 0.0994,
          "bias_5pct_debris": 0.4176,
          "bias_one_far_cell": 0.2247,
          "cv_10pct_subsample": 0.013
        },
        "mean_radius": {
          "bias_1pct_debris": 0.038,
          "bias_5pct_debris": 0.1872,
          "bias_one_far_cell": 0.0104,
          "cv_10pct_subsample": 0.0142
        },
        "median_radius": {
          "bias_1pct_debris": 0.0036,
          "bias_5pct_debris": 0.024,
          "bias_one_far_cell": 0.0,
          "cv_10pct_subsample": 0.0194
        },
        "trimmed_rms_radius_90": {
          "bias_1pct_debris": 0.0054,
          "bias_5pct_debris": 0.0317,
          "bias_one_far_cell": 0.0002,
          "cv_10pct_subsample": 0.0155
        },
        "bbox_diagonal": {
          "bias_1pct_debris": 3.2012,
          "bias_5pct_debris": 3.294,
          "bias_one_far_cell": 10.7855,
          "cv_10pct_subsample": 0.0105
        },
        "quantile_box_5_95": {
          "bias_1pct_debris": 0.015,
          "bias_5pct_debris": 0.0889,
          "bias_one_far_cell": -0.0009,
          "cv_10pct_subsample": 0.014
        },
        "cov_det_root": {
          "bias_1pct_debris": 0.1281,
          "bias_5pct_debris": 0.5138,
          "bias_one_far_cell": 0.1074,
          "cv_10pct_subsample": 0.0099
        }
      },
      "unit_ball_check": {
        "rms_radius": {
          "closed_form": 0.7746,
          "sample": 0.7743
        },
        "mean_radius": {
          "closed_form": 0.75,
          "sample": 0.7495
        },
        "median_radius": {
          "closed_form": 0.7937,
          "sample": 0.7944
        },
        "cov_det_root": {
          "closed_form": 0.4472,
          "sample": 0.447
        }
      },
      "robust_to_debris_and_single_outlier": [
        "median_radius",
        "trimmed_rms_radius_90"
      ]
    }

## Reading the result
- 5% debris moves `rms_radius` by +0.4176 and `cov_det_root` by +0.5138, so a size read from either grows by about half. The bounding-box diagonal grows by a factor of 4.3 (+3.294) with only 1% debris (+3.2012), and a single far cell makes it 11.8 times larger (+10.7855).
- `median_radius` changes by 0.0036 with 1% debris and 0.024 with 5%, and by 0.0 with one far cell. `trimmed_rms_radius_90` gives 0.0054, 0.0317 and 0.0002. These two are the only estimators that pass the demo's robustness filter (|5% bias| < 0.05 and |far-cell bias| < 0.01), as listed in `robust_to_debris_and_single_outlier`. `quantile_box_5_95` is close but fails with +0.0889 at 5%.
- Robustness costs some noise: on 10% subsamples, `median_radius` has a CV of 0.0194 and the trimmed estimate 0.0155, against 0.013 for `rms_radius` and 0.0099 for `cov_det_root`. The difference is small next to the debris effects.
- The unit-ball check agrees with the closed forms to within 0.001 (for example RMS 0.7743 against 0.7746, median 0.7944 against 0.7937), which confirms the estimators are implemented as described.
- The estimators measure different things, so their absolute values differ (mean radius is not RMS radius). Compare ratios between clouds computed with the same estimator.

## Use it on your own predictions
    from tool import ESTIMATORS, stress_table, geometric_median
    X = coords                                   # (n, 3) float array
    sizes = {name: f(X) for name, f in ESTIMATORS.items()}
    ratio = ESTIMATORS["trimmed_rms_radius_90"](X_pred) / ESTIMATORS["trimmed_rms_radius_90"](X_ref)
    table = stress_table(X, np.random.default_rng(0))   # rerun the stresses on your own cloud

## Limits
- Debris is modelled as isotropic cells at 3 to 6 RMS radii. Real debris is clumpy and may sit near the surface, where trimming helps less.
- The trimmed and median estimators describe the bulk and ignore real far-out tissue (for example an outflow tract) along with the debris.
- The closed-form check applies to a uniform ball only; for elongated or hollow organs the relative values of the estimators change.
- The robustness filter in the demo uses fixed thresholds chosen for this table; they are not a standard.
- Illustrative; these are not the challenge's scale metric.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
