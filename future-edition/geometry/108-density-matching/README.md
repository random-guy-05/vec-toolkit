# Toolkit 108 — Filling a predicted shape with the local cell density of a reference specimen

**Area:** geometry · **Kind:** build · **Runtime:** ~3 s · **Dependencies:** NumPy

A predicted organ with the right outline but cells scattered uniformly has the wrong density field when real tissue is denser in some regions. That changes the spacing between nearest neighbours and the number of neighbours within a radius, both of which neighbourhood-style metrics can see. This item estimates density from a reference specimen with k-nearest neighbours and thins a uniform candidate pool to match it, and shows a boundary bias that makes the obvious version of this fail.

## Why it matters for the next edition
In the 3D MERFISH tasks, a participant often has a predicted outline and a number of cells but must still decide where the cells go. Uniform filling is the default and ignores density structure, such as a denser core or a compact outer layer. A density-matched fill is a cheap improvement whose pitfalls (surface depletion) are not obvious until measured.

## What the tool does
1. `knn_density(Q, X, k)`: `rho_hat = (k - 1) / (4/3 pi r_k^3)`, unbiased for the interior of a Poisson cloud. Near the surface the k-th neighbour ball sticks out of the tissue, so `rho_hat` is biased low there.
2. `thin_to_density(rng, pool, weights, n)`: keep each candidate with probability `w / max(w)` (independent thinning, so the kept density is proportional to `w`), then draw `n` of the kept cells.
3. `density_matched_fill(rng, sample_shape, reference, n, ratio=True)`: build a uniform candidate pool inside the shape and use weight `w = rho_ref / rho_pool`, with `rho_pool` estimated from a pool subsample of the same size as the reference. Both estimates carry the same boundary bias, which cancels in the ratio. With `ratio=False`, `w = rho_ref` alone, which depletes the surface.
4. `diagnostics(P, T)`: compares a fill `P` with the truth `T` by the total variation distance of equal-volume radial shell histograms, outer shell share ratio, a KS statistic on nearest-neighbour distances, mean nearest-neighbour distance and mean neighbours within 20 um.

The synthetic organ is an ellipsoid with a 4x denser core and a 2x denser outer layer. The reference is another specimen of the same organ.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/geometry/108-density-matching/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "108-density-matching",
      "seed": 7,
      "n_cells": 3000,
      "vs_truth": {
        "uniform_fill": {
          "radial_shell_tv": 0.1493,
          "outer_shell_share_ratio": 0.718,
          "nn_distance_ks": 0.039,
          "mean_nn_distance_um": 9.24,
          "neighbours_within_20um": 7.101
        },
        "matched_rho_ref_only": {
          "radial_shell_tv": 0.1917,
          "outer_shell_share_ratio": 0.419,
          "nn_distance_ks": 0.0297,
          "mean_nn_distance_um": 9.07,
          "neighbours_within_20um": 8.401
        },
        "matched_ratio_rho_ref_over_rho_pool": {
          "radial_shell_tv": 0.0797,
          "outer_shell_share_ratio": 0.889,
          "nn_distance_ks": 0.027,
          "mean_nn_distance_um": 9.12,
          "neighbours_within_20um": 7.551
        },
        "oracle_new_truth_sample": {
          "radial_shell_tv": 0.0343,
          "outer_shell_share_ratio": 0.945,
          "nn_distance_ks": 0.0253,
          "mean_nn_distance_um": 9.03,
          "neighbours_within_20um": 7.435
        },
        "truth_itself": {
          "mean_nn_distance_um": 9.08,
          "neighbours_within_20um": 7.107
        }
      },
      "closed_form_checks_uniform_ball": {
        "mean_nn_distance_um": 3.276,
        "poisson_formula_um": 3.29,
        "knn_density_over_true": 1.0061
      }
    }

## Reading the result
- Radial shell total variation (lower is closer): uniform 0.1493, `rho_ref` alone 0.1917, ratio method 0.0797, and a fresh sample of the truth (the floor from sampling noise) 0.0343.
- `rho_ref` alone is worse than uniform. Its outer shell share ratio is 0.419, so it keeps well under half of the cells that should be at the surface. The ratio method gives 0.889 (uniform: 0.718, oracle: 0.945).
- Nearest-neighbour distance KS: uniform 0.039, ratio 0.027, oracle 0.0253. The neighbour count within 20 um is 7.101 for uniform, 7.551 for the ratio method and 7.435 for the oracle, against 7.107 for the truth itself. Differences of a few tenths between fills are within sampling noise here, and the uniform fill's near-agreement on the count is not evidence that its density field is right: its shell histogram is clearly off.
- Closed-form check on a separate uniform ball (20000 cells, radius 100 um): the interior mean nearest-neighbour distance is 3.276 um against 3.29 um from the Poisson formula, and the kNN density estimate is 1.0061 times the truth. These are not comparable to the 9 um spacings above, which come from the 3000-cell organ.

## Use it on your own predictions
    from tool import knn_density, density_matched_fill, thin_to_density, diagnostics
    def sample_shape(rng, n): ...                       # your uniform sampler inside the predicted shape, (n, 3)
    cells = density_matched_fill(rng, sample_shape, reference_xyz, n_cells, k=30)   # reference_xyz: (m, 3)
    rho = knn_density(query_points, reference_xyz, k=30)

The reference should be in the same frame and scale as the shape. If it is a different stage, rescale it first.

## Limits
- The method transfers a density field in position, so it needs the reference and the predicted shape to be registered and similar in size.
- The kNN estimate with `k = 30` smooths over a neighbourhood of about 30 cells; features smaller than that are lost.
- Thinning needs a candidate pool at least `max(w) / mean(w)` times larger than `n`; the function raises an error if the pool is too small.
- The ratio only cancels boundary bias when the reference and pool are estimated at the same cell count and in similar shapes.
- Cell positions only; it says nothing about which gene expression sits at which position.
- Synthetic shape and density profile.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
