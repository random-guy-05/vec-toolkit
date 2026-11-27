# Toolkit 106 — Tissue volume from a cell cloud: convex hull, Efron correction and what a bent organ does to it

**Area:** geometry · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

Volume is an obvious summary of an embryo or heart cloud, and a convex hull is the obvious way to compute it. The hull is biased low for small samples, and it measures the space an organ spans rather than the tissue when the organ is curved. This item includes a NumPy-only 3D convex hull, a vertex-count correction, a k-nearest-neighbour volume and a voxel count, and compares them on a ball and on a bent tube of known volume.

## Why it matters for the next edition
Predicted hearts and embryos at later stages are bigger, and also change shape, for example a heart tube that loops. A volume-based growth check, or a scale term in a geometry score, gets a spurious growth factor if the estimator responds to bending. Knowing which estimators are blind to shape change and which are not helps participants sanity-check their own predictions and organisers choose a robust size measure.

## What the tool does
- `convex_hull(P)`: incremental 3D hull returning outward-oriented triangles and the hull vertices; `hull_volume(P, F)` sums signed tetrahedra.
- Efron correction: for `n` uniform points in a convex body, `E[N_{n+1}] = (n + 1)(1 - E[V(hull_n)] / V(K))` with `N` the number of hull vertices, so `V(hull) / (1 - N / n)` removes the small-sample shrinkage (`efron_corrected_volume`).
- `knn_volume(P, k=6)`: mean volume of the ball reaching the k-th neighbour, divided by `k`, times `n - 1`. It tracks local density, not the outline, but cells near the surface inflate it.
- `voxel_volume(P, h)`: count of occupied voxels times `h^3`.
- The bent tube is a uniform tube of radius 25 around a 270 degree arc of radius 90, with exact volume `pi r^2 Rc span` (Pappus). It is compared with a straight cylinder of the same length and radius, so the true volume ratio is 1.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/geometry/106-hull-volume/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "106-hull-volume",
      "seed": 7,
      "uniform_ball_R100": {
        "by_n": {
          "n_250": {
            "hull_ratio": 0.7414,
            "efron_corrected_ratio": 1.0011,
            "mean_hull_vertices": 64.5
          },
          "n_1000": {
            "hull_ratio": 0.869,
            "efron_corrected_ratio": 1.0165,
            "mean_hull_vertices": 145.0
          },
          "n_4000": {
            "hull_ratio": 0.9307,
            "efron_corrected_ratio": 0.9993,
            "mean_hull_vertices": 274.8
          },
          "n_16000": {
            "hull_ratio": 0.9655,
            "efron_corrected_ratio": 1.0006,
            "mean_hull_vertices": 561.2
          }
        },
        "deficit_log_slope": -0.482,
        "deficit_slope_theory": -0.5
      },
      "tube_same_length_and_radius": {
        "n_cells": 4000,
        "true_volume_ratio_bent_over_straight": 1.0,
        "straight_estimate_over_true": {
          "hull": 0.9655,
          "hull_efron_corrected": 1.0018,
          "hull_vertices": 145,
          "knn_k6": 1.1931,
          "voxel_h_2x_spacing": 1.316
        },
        "bent_270deg_estimate_over_true": {
          "hull": 1.9535,
          "hull_efron_corrected": 2.0887,
          "hull_vertices": 259,
          "knn_k6": 1.1971,
          "voxel_h_2x_spacing": 1.376
        },
        "apparent_growth_bent_over_straight": {
          "hull": 2.023,
          "hull_efron_corrected": 2.085,
          "knn_k6": 1.003,
          "voxel_h_2x_spacing": 1.046
        }
      }
    }

## Reading the result
- On a uniform ball, the raw hull volume is 0.7414 of the true volume at n = 250 and 0.9655 at n = 16000. The deficit shrinks as `n^-0.482` (theory for a ball: about -0.5), so the hull is biased low for small clouds. The Efron-corrected ratio is between 0.9993 and 1.0165 at every n.
- On a straight tube the corrected hull is accurate (1.0018), while the 6-NN volume is 1.1931 times the truth and the voxel count at twice the cell spacing is 1.316 times the truth: both are biased high by boundary cells and voxel size, by roughly constant factors.
- On the bent tube (same true volume as the straight one), the hull reports 1.9535 times the truth and the corrected hull 2.0887, so the correction makes it worse here. The apparent growth bent over straight is 2.023 for the hull and 2.085 for the corrected hull, although the tissue volume did not change.
- The 6-NN volume (1.003) and voxel count (1.046) are close to blind to the bend. Their absolute bias is large, but it is the same in both shapes, so ratios between stages stay meaningful.

## Use it on your own predictions
    from tool import convex_hull, hull_volume, efron_corrected_volume, knn_volume, voxel_volume
    corrected, raw, n_vertices = efron_corrected_volume(P)   # P: (n, 3) float array, not coplanar
    v_knn = knn_volume(P, k=6)
    v_vox = voxel_volume(P, h)                               # choose h from the cell spacing

Compare stages with the same estimator and report ratios. Use the hull only for roughly convex organs (the whole embryo at early stages, for example).

## Limits
- The hull is a pure NumPy incremental implementation, tested for validity but quadratic in the worst case; it is fine for thousands of cells, not millions.
- The Efron correction assumes cells are uniform in a convex body. Density gradients and non-convexity violate this.
- The k-NN volume and voxel counts carry absolute biases that depend on `k`, `h` and cell density; the tool does not correct them.
- The ball and tube are synthetic, uniform and clean, with no debris. Debris inflates a hull a lot (see item 103).
- Illustrative; not the challenge's volume or scale metric.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
