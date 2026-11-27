# Toolkit 026 — Variogram distance: separating amplitude (sill) from spatial scale (range)

**Area:** Metric reimplementations and their behaviour · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

A variogram summarises how similar a gene's expression is between cells at a given distance. A raw difference between two variograms mixes how large the variation is (amplitude, the sill) with how far it correlates (the range). This item computes empirical semivariograms in 3D and shows that dividing by the sample variance separates the two.

This is an illustrative reimplementation; check veckit (github.com/aristoteleo/veckit) for the official definition.

## Why it matters for the next edition
For the 3D MERFISH tasks, spatial expression structure is something a model can get right or wrong separately from its expression levels. A prediction with the right pattern at the wrong amplitude, or the right amplitude with no pattern (cells shuffled), should be diagnosed differently. A decomposition tells a participant which fault they have.

## What the tool does
`gamma(h) = 1/(2 N(h)) * sum over pairs at distance ~h of (z_i - z_j)^2`, binned over 12 distance bins from 0 to 0.6 (`semivariogram`). Over all pairs the pair-weighted mean of gamma equals the unbiased sample variance, so the variance is the sill. `variogram_distance` takes the mean absolute difference over non-empty bins, each bin weighted equally, so the many long-distance pairs near the sill do not dominate. The normalised version divides each variogram by its own sample variance. `practical_range` is the first bin centre where the normalised variogram reaches 0.95 of the sill.

The truth is a Gaussian random field (random Fourier features, length 0.2) plus a nugget (white noise, variance 0.2), at 600 random points in the unit cube. Four predictions: an independent replicate of the same process, the truth amplified x1.5, the truth shuffled across cells, and an independent field with length 0.4.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/metrics/026-variogram-sill-and-range/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "026-variogram-sill-and-range",
      "seed": 7,
      "truth": {
        "variance": 0.834,
        "gamma_over_all_pairs": 0.834,
        "practical_range": 0.425,
        "gamma_by_bin": [
          0.3081,
          0.2796,
          0.3308,
          0.4478,
          0.5608,
          0.6595,
          0.7225,
          0.782,
          0.8184,
          0.8289,
          0.8369,
          0.8186
        ]
      },
      "bin_centres": [
        0.025,
        0.075,
        0.125,
        0.175,
        0.225,
        0.275,
        0.325,
        0.375,
        0.425,
        0.475,
        0.525,
        0.575
      ],
      "predictions": {
        "replicate_same_process": {
          "raw_distance": 0.1204,
          "normalised_distance": 0.0536,
          "practical_range": 0.425
        },
        "amplitude_x1.5": {
          "raw_distance": 0.7702,
          "normalised_distance": 0.0,
          "practical_range": 0.425
        },
        "shuffled_across_cells": {
          "raw_distance": 0.2191,
          "normalised_distance": 0.2628,
          "practical_range": 0.025
        },
        "longer_range_0.4": {
          "raw_distance": 0.1208,
          "normalised_distance": 0.1793,
          "practical_range": null
        }
      },
      "note": "illustrative reimplementation; check veckit for the official definition"
    }

## Reading the result
- The truth's variance is 0.834 and the pair-weighted gamma over all pairs is also 0.834, so the sill identity holds. The practical range is 0.425.
- Amplitude x1.5 has the largest raw distance (0.7702) and a normalised distance of exactly 0.0: the entire gap is amplitude, with the same range (0.425).
- The shuffled prediction has a raw distance of 0.2191 and a normalised distance of 0.2628, the largest of the four. Its practical range is 0.025, the first bin, because there is no spatial structure to build up to the sill.
- The longer-range field (0.4) has a raw distance of 0.1208, about the same as the replicate's 0.1204, but a normalised distance of 0.1793 against 0.0536, and its practical range is `null` (never reaches 0.95 of the sill inside the 0.6 window). The raw distance misses this scale error and the normalised one finds it.
- The replicate's normalised distance of 0.0536 is the sampling floor in this setting.

## Use it on your own predictions
    from tool import semivariogram, variogram_distance, practical_range
    edges = np.linspace(0, 0.6, 13)                       # in your coordinate units
    gt, ct = semivariogram(xyz_truth, z_truth, edges)     # xyz: (cells, 3), z: (cells,) one gene
    gp, _ = semivariogram(xyz_pred, z_pred, edges)
    raw = variogram_distance(gp, gt, ct)
    norm = variogram_distance(gp / z_pred.var(ddof=1), gt / z_truth.var(ddof=1), ct)

`semivariogram(xyz, z, edges)` returns `(gamma, counts)`. Choose the edges from your cloud's extent, and apply it per gene or per principal component. Report the raw and normalised distances together.

## Limits
- The distance computation is O(n^2) in cells; fine for a few thousand cells, not for a whole embryo.
- A single field with one scale; real tissue has several scales and anisotropy.
- A variogram is a second-order summary and does not see which cells are where, so it cannot tell a pattern from its mirror image.
- The shuffled row shows equal weighting of bins helps; other bin choices will change the numbers.
- The official metric may bin, weight or normalise differently.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
