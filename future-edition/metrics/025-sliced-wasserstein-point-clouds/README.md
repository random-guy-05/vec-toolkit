# Toolkit 025 — Sliced Wasserstein distance between 3D point clouds, and what it needs from the coordinate frame

**Area:** Metric reimplementations and their behaviour · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Pairwise-distance summaries ignore where a cloud sits and how it is oriented. A sliced Wasserstein distance does not. This item implements it for 3D cell coordinates, checks it against closed forms, and shows how it responds to translation, rotation, scale and different sample sizes.

This is an illustrative diagnostic and not an implementation of any official challenge metric; check veckit (github.com/aristoteleo/veckit) for the official definitions.

## Why it matters for the next edition
In the 3D MERFISH tasks, a predicted embryo or heart is a set of cell coordinates. Metrics based on pairwise distances (item 027) or on spatial statistics (item 026) are blind to rigid motion. A position-sensitive distance is a useful second view: it shows whether a prediction is in the right place with the right orientation, which matters if the coordinate frame is meant to be shared. It also shows how much of a gap is only a frame mismatch.

## What the tool does
Project both clouds onto `n_proj` random unit directions, sort the 1D projections, and average the matching cost:

`SW_p = ( mean over directions of W_p^p(proj_x, proj_y) )^(1/p)`, with p = 2.

Equal sample sizes use exact sorted matching. Unequal sizes compare quantiles on a common grid of `max(n, m)` levels. For a pure translation `t`, the value given the directions is `sqrt(mean((dirs @ t)^2))`, and with many directions this tends to `|t| / sqrt(3)` in 3D. The test cloud is an ellipsoid with axes (3, 1.5, 1); an isotropic sphere is used as a control for rotation.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/metrics/025-sliced-wasserstein-point-clouds/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "025-sliced-wasserstein-point-clouds",
      "seed": 7,
      "n_cells": 500,
      "n_directions": 256,
      "replicate_noise_floor": 0.0749,
      "translation_0.5": {
        "sw2": 0.2989,
        "closed_form_|t|/sqrt(3)": 0.2887,
        "exact_given_directions": 0.2989
      },
      "rotation_elongated_cloud": {
        "0deg": 0.0,
        "10deg": 0.0688,
        "30deg": 0.1929,
        "90deg": 0.4011
      },
      "rotation_isotropic_cloud": {
        "0deg": 0.0,
        "30deg": 0.0324,
        "90deg": 0.047
      },
      "scale_1.1_about_centre": 0.0932,
      "unequal_n_replicate_300_vs_500": 0.0905,
      "note": "sliced Wasserstein is a diagnostic here, not an official challenge metric"
    }

## Reading the result
- The noise floor between two independent samples of the same ellipsoid (500 cells each) is 0.0749. Differences of that size are sampling noise.
- A translation of 0.5 gives 0.2989, which equals the exact value given these 256 directions (0.2989) and sits near the large-sample closed form `0.5/sqrt(3) = 0.2887`.
- Rotating the elongated cloud about z by 10, 30 and 90 degrees gives 0.0688, 0.1929 and 0.4011. A 10 degree rotation is within the noise floor, a 90 degree rotation is about 5x above it.
- The same rotations on the sphere give only 0.0324 (30 degrees) and 0.047 (90 degrees), near the floor, because a sphere is nearly rotation invariant. The sensitivity belongs to the shape's asymmetry.
- A 10% scale-up gives 0.0932 and a replicate with 300 versus 500 cells gives 0.0905: both land at the level of the noise floor, so this setting cannot tell either one from sampling noise.

## Use it on your own predictions
    from tool import random_directions, sliced_wasserstein
    dirs = random_directions(np.random.default_rng(0), n_proj=512, d=3)
    d = sliced_wasserstein(pred_xyz, truth_xyz, dirs, p=2)    # (cells, 3) arrays; returns float

Use the same `dirs` for every comparison so values are comparable. Estimate a floor from two replicates or two halves of the truth, and read distances relative to it. Put both clouds in the same coordinate frame first (same centring and axes), or the result is mostly a frame mismatch.

## Limits
- Position and orientation are part of the score, so it is only meaningful if the frame is agreed; it is not a shape-only metric.
- Random directions add Monte Carlo error; the floor above also includes it for fixed directions.
- It uses cell coordinates only and no expression.
- One synthetic ellipsoid; the exact numbers are specific to it.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
