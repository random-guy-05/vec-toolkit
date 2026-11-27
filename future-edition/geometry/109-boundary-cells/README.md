# Toolkit 109 — Finding surface cells and cell depth without a mesh

**Area:** geometry · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Many geometry questions need to know which cells are on the surface of an organ or embryo, and how deep the others are. A surface mesh is not available for a cell cloud, and the shortcut of "highest Mahalanobis radius" assumes an ellipsoid. This item scores each cell by the offset of its neighbours' centroid, derives a hop-count depth from it, and compares both with exact depth on an ellipsoid and a bent tube.

## Why it matters for the next edition
Surface cells have different neighbourhoods from interior cells (half the neighbours are missing), and they matter for neighbourhood-style comparisons and for thinning, density and registration steps. Hearts are curved tubes and chambers, not ellipsoids, so a surface detector that fails off ellipsoids is a hidden hazard. The depth proxy also gives a way to stratify cells by position when only coordinates exist.

## What the tool does
For each cell, find its `k` nearest neighbours (default 30), take the centroid of those neighbours, and compute `v = (centroid - cell) / r_k`, with `r_k` the distance to the k-th neighbour. The boundary score is `|v|`.

- Deep in uniform tissue the offset is noise with `E|v|^2` about `3 / (5k)`.
- On a flat surface the neighbourhood is a half ball, so the offset points inward with a mean component of about `((k - 1) * 3/8 + 1/2) / k`.
- `hop_depth` runs a breadth-first search over the symmetrised kNN graph (8 neighbours) from the cells with score above 0.25, giving a hop count to the surface.
- Truth is exact depth: the distance to the surface of an ellipsoid (found by bisection), and for the 270 degree bent tube the smaller of the wall distance and the arc distance to the end caps (approximate off the centre line). Boundary truth means depth below 1.5 mean nearest-neighbour spacings.
- `top_m_f1` calls the `m` highest scores boundary, where `m` is the true count, and `mahalanobis_radius` is the shortcut baseline.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/geometry/109-boundary-cells/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "109-boundary-cells",
      "seed": 7,
      "k": 30,
      "ellipsoid": {
        "n_cells": 4000,
        "mean_nn_spacing_um": 8.39,
        "boundary_band_um": 12.59,
        "true_boundary_frac": 0.2557,
        "frac_within_20um_of_surface": 0.3777,
        "top_m_f1": {
          "centroid_offset": 0.8221,
          "mahalanobis_radius": 0.9179
        },
        "score_mean": {
          "boundary": 0.3259,
          "deep_interior": 0.1333
        },
        "threshold_0.25": {
          "called_frac": 0.2452,
          "precision": 0.8461,
          "recall": 0.8113
        },
        "hop_depth_spearman_vs_true_depth": 0.7609
      },
      "bent_tube_270deg": {
        "n_cells": 4000,
        "mean_nn_spacing_um": 3.94,
        "boundary_band_um": 5.91,
        "true_boundary_frac": 0.3628,
        "frac_within_20um_of_surface": 0.8992,
        "top_m_f1": {
          "centroid_offset": 0.8828,
          "mahalanobis_radius": 0.6161
        },
        "score_mean": {
          "boundary": 0.3469,
          "deep_interior": 0.1304
        },
        "threshold_0.25": {
          "called_frac": 0.3553,
          "precision": 0.8916,
          "recall": 0.8732
        },
        "hop_depth_spearman_vs_true_depth": 0.8186
      },
      "closed_form_checks": {
        "flat_surface_inward_offset": 0.3763,
        "flat_surface_theory_(k-1)*3/8+1/2_over_k": 0.3792,
        "interior_mean_sq_offset_times_k": 0.579,
        "interior_theory_approx": 0.6
      }
    }

## Reading the result
- Closed forms: the inward offset on a flat surface is 0.3763 against 0.3792 predicted, and `k` times the mean squared interior offset is 0.579 against about 0.6.
- Ellipsoid: the centroid score reaches F1 0.8221 and the Mahalanobis shortcut 0.9179. The shortcut wins here: for an ellipsoid it is a good surface proxy, and the local score is a general tool, not a better one for this shape.
- Bent tube: the centroid score reaches F1 0.8828 and Mahalanobis only 0.6161, since the tube's surface is not at a large Mahalanobis radius. The local score does not depend on shape, which is the reason to use it.
- Mean score is 0.3259 on ellipsoid boundary cells against 0.1333 deep inside (0.3469 and 0.1304 for the tube). At the fixed 0.25 threshold, precision and recall are 0.8461 and 0.8113 on the ellipsoid and 0.8916 and 0.8732 on the tube.
- Hop depth correlates with the true depth with Spearman 0.7609 (ellipsoid) and 0.8186 (tube). The tube cells are packed more finely (spacing 3.94 um against 8.39 um), so 89.9% of them lie within 20 um of the surface against 37.8% for the ellipsoid: "deep" means very little depth there.

## Use it on your own predictions
    from tool import boundary_score, hop_depth, centroid_offset, top_m_f1
    s = boundary_score(X, k=30)                    # X: (n, 3), one score per cell
    is_surface = s > 0.25                          # threshold from the demo, not a universal value
    depth = hop_depth(X, is_surface, k=8)          # hops to the nearest surface cell

Choose `k` so that the neighbourhood is small compared with the organ's thinnest part. Check the result on a shape with a known surface, as `evaluate` does, before relying on the threshold.

## Limits
- The 0.25 threshold and the 1.5-spacing band were tuned for these synthetic shapes with uniform density; density gradients create false surface scores.
- Thin parts (thinner than the `k`-neighbour radius) look like surface everywhere.
- Hop depth is a graph distance; it is only a monotone proxy of true depth and its scale depends on cell spacing.
- The bent-tube depth near the end caps is an approximation, so the tube F1 values have a small truth error.
- Cavities inside the tissue (such as heart chambers) are also detected as surface, which may or may not be wanted.
- Illustrative; no relation to any challenge metric.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
