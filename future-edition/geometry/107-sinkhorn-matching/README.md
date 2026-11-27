# Toolkit 107 — Entropic optimal transport between cell clouds: choosing epsilon and debiasing the cost

**Area:** geometry · **Kind:** build · **Runtime:** ~3 s · **Dependencies:** NumPy

Two specimens never share cells, so a cell-level displacement from one stage to the next has to come from a matching, and entropic optimal transport (Sinkhorn) is the common choice. Its smoothing parameter epsilon decides whether the matching is noisy or blurred, and the raw transport cost is positive even between two samples of the same shape. This item provides a log-domain Sinkhorn solver, a barycentric displacement map, and the debiased Sinkhorn divergence, and shows how epsilon trades noise against shrinkage.

## Why it matters for the next edition
Interpolation and extrapolation tasks in 3D MERFISH need a displacement field between stages, and the specimens at the two stages are different embryos. A matching with too small an epsilon latches onto individual cells; too large, and the predicted positions collapse toward the centre, which understates growth. The same entropic cost also tends to be reported as a distance between shapes, where its built-in bias hides real differences.

## What the tool does
`sinkhorn(X, Y, eps)` solves the entropic problem with cost `|x - y|^2` in the log domain, with epsilon annealing, and returns the plan `P`, its cost `<P, C>`, the dual value `ot = <a, f> + <b, g>` and the marginal error.

- `barycentric_map(X, Y, eps)`: `T(x_i) = sum_j P_ij y_j / a_i`, the matched position of each source cell.
- `sinkhorn_divergence(X, Y, eps)`: `S = OT(X, Y) - OT(X, X)/2 - OT(Y, Y)/2`, which is zero for identical clouds and equals `|v|^2` for a translation by `v`.

The demo draws two independent ellipsoid samples (300 cells each), maps the second through a known smooth deformation (anisotropic growth, a bend and a shift), and measures the error of `T` against the known map across epsilon. A second experiment compares raw and debiased costs.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/geometry/107-sinkhorn-matching/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "107-sinkhorn-matching",
      "seed": 7,
      "matching_independent_samples": {
        "n_cells": 300,
        "mean_nn_spacing_um": 15.29,
        "by_eps_um2": {
          "eps_20": {
            "eps_over_spacing_sq": 0.085,
            "rms_map_error_um": 27.35,
            "spread_ratio_T_over_Y": 0.995,
            "marginal_err": 0.000521
          },
          "eps_80": {
            "eps_over_spacing_sq": 0.342,
            "rms_map_error_um": 25.79,
            "spread_ratio_T_over_Y": 0.9893,
            "marginal_err": 9.62e-06
          },
          "eps_320": {
            "eps_over_spacing_sq": 1.368,
            "rms_map_error_um": 23.78,
            "spread_ratio_T_over_Y": 0.9733,
            "marginal_err": 8.31e-06
          },
          "eps_1280": {
            "eps_over_spacing_sq": 5.472,
            "rms_map_error_um": 23.24,
            "spread_ratio_T_over_Y": 0.9143,
            "marginal_err": 8.4e-06
          },
          "eps_5120": {
            "eps_over_spacing_sq": 21.888,
            "rms_map_error_um": 35.57,
            "spread_ratio_T_over_Y": 0.7358,
            "marginal_err": 8.65e-07
          },
          "eps_20480": {
            "eps_over_spacing_sq": 87.551,
            "rms_map_error_um": 66.06,
            "spread_ratio_T_over_Y": 0.3904,
            "marginal_err": 1.78e-10
          }
        },
        "best": "eps_1280"
      },
      "debiasing": {
        "eps_um2": 400.0,
        "same_shape_raw_entropic_ot": 2174.47,
        "same_shape_sinkhorn_divergence": 339.03,
        "translated_copy_sinkhorn_divergence": 400.0,
        "translation_sq_norm_um2": 400.0,
        "translated_copy_raw_entropic_ot": 2240.51
      }
    }

## Reading the result
- The map error is U-shaped in epsilon: 27.35 um at `eps = 20` (0.085 of the squared cell spacing, 15.29 um), 23.24 um at `eps = 1280` (best, 5.47 spacings squared), then 35.57 um at 5120 and 66.06 um at 20480.
- The shrinkage is visible in `spread_ratio_T_over_Y`, the spread of the mapped cloud relative to the target cloud: 0.995 at the smallest epsilon, 0.9143 at the best one and 0.3904 at the largest. The best epsilon already shrinks the cloud by about 9%, so even the best choice understates the extent of the target.
- The gap between the smallest and best epsilon is modest (27.35 against 23.24) because the two clouds are independent samples: even a perfect plan cannot match individual cells, and noise sets a floor.
- Debiasing: for two independent samples of the same shape at `eps = 400`, the raw entropic cost is 2174.47, and the Sinkhorn divergence is 339.03. The raw cost is mostly the entropic bias; the divergence also contains some sampling noise (300 cells each). A translated copy of 20 um gives a divergence of exactly 400.0, the squared translation, while its raw cost is 2240.51.

## Use it on your own predictions
    from tool import sinkhorn, barycentric_map, sinkhorn_divergence
    T, res = barycentric_map(X_a, X_b, eps)          # X_a: (n, 3), X_b: (m, 3); T: (n, 3)
    disp = T - X_a                                    # per-cell displacement estimate
    S = sinkhorn_divergence(X_a, X_b, eps)            # shape distance in squared coordinate units
    res = sinkhorn(X_a, X_b, eps, a=weights_a)        # optional per-cell weights summing to 1

Pick `eps` on a grid, as in `matching_experiment`, ideally on a held-out check where the answer is known. Start near a few cell spacings squared.

## Limits
- The dense `n x m` plan limits this to a few thousand cells per cloud.
- Barycentric projection averages over matches, so it always shrinks; the best epsilon depends on cell density, noise and the true deformation.
- The U-shape and the "5 spacings squared" optimum are for this synthetic deformation. Do not treat that value as general.
- Uniform cell weights are assumed unless you supply `a` and `b`; real cell-size or density differences between stages change the plan.
- With very small epsilon, convergence slows and the marginal error rises (0.000521 at `eps = 20` in the output above).
- Illustrative; not a challenge metric.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
