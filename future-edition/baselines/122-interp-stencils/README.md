# Toolkit 122 — Choosing an interpolation stencil for an unseen middle stage

**Area:** baselines · **Kind:** build · **Runtime:** ~0.3 s · **Dependencies:** NumPy

To predict a stage that falls between measured stages, the usual baseline is the straight line between the two bracketing stages. That line is biased wherever expression curves, and a higher-order stencil (quadratic or cubic through more stages) removes the bias but amplifies the sampling noise of every stage mean it uses. Both effects have closed forms. This item computes them and chooses a stencil per gene from the data.

## Why it matters for the next edition
Interpolation tasks (a held-out temporal scRNA stage, a missing 3D MERFISH stage between two measured ones) are usually built on per-type mean expression at the neighbouring stages. Whether to use two neighbours or four depends on how many cells a stage has and how strongly genes curve. With few cells per type the linear stencil usually wins; with many cells and curved genes the quadratic or cubic does. A participant can check which regime they are in before building on one.

## What the tool does
- **Stencils as weights.** Each stencil is a set of Lagrange weights `l_i` over the stage means `M_i`, so the prediction is `sum_i l_i M_i`. Linear uses the two bracketing stages, quadratic the three nearest, cubic the four nearest. A stencil of degree d satisfies `sum_i l_i s_i^p = t^p` for `p <= d`, so it is exact for polynomials up to degree d.
- **Bias.** For a gene with `mu(t) = a + b t + c t^2`, the chord between `t0` and `t1` misses by `c (t - t0)(t1 - t)` (0.25 c at the midpoint of unit-spaced stages). For any stencil, `bias = c (sum_i l_i s_i^2 - t^2)`; quadratic and cubic stencils have zero bias here.
- **Variance.** With independent stage-mean noise of variance `v_i`, the prediction variance is `sum_i l_i^2 v_i`. `sum l_i^2` is the noise amplification: 0.5 for the linear midpoint, about 0.72 for the quadratic and 0.64 for the cubic at t = 1.5.
- **Expected MSE** = `bias^2 + sum_i l_i^2 v_i`, per type and gene.
- **Per-gene choice.** Estimate `c` from a least-squares quadratic through all stages and `v_i` from the within-type variance divided by the type's cell count, then pick, gene by gene, the stencil with the lowest estimated MSE.

The run uses stages 0, 1, 2, 3, target 1.5, three curvature levels (0, 0.05, 0.15) and 80 or 1500 cells per stage, with 40 replicates each.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/baselines/122-interp-stencils/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "122-interp-stencils",
      "seed": 7,
      "target_stage": 1.5,
      "stages": [
        0,
        1,
        2,
        3
      ],
      "weights": {
        "linear": [
          0.0,
          0.5,
          0.5,
          0.0
        ],
        "quadratic": [
          -0.125,
          0.75,
          0.375,
          0.0
        ],
        "cubic": [
          -0.0625,
          0.5625,
          0.5625,
          -0.0625
        ]
      },
      "noise_amplification_sum_l2": {
        "linear": 0.5,
        "quadratic": 0.7188,
        "cubic": 0.6406
      },
      "scenarios": [
        {
          "curvature_sd": 0.0,
          "cells_per_stage": 80,
          "empirical_mse": {
            "linear": 0.01538,
            "quadratic": 0.01872,
            "cubic": 0.02012,
            "per_gene_choice": 0.01622
          },
          "closed_form_mse": {
            "linear": 0.01587,
            "quadratic": 0.01892,
            "cubic": 0.02061
          },
          "noiseless_max_abs_error": {
            "linear": 0.0,
            "quadratic": 0.0,
            "cubic": 0.0
          },
          "best_fixed": "linear"
        },
        {
          "curvature_sd": 0.0,
          "cells_per_stage": 1500,
          "empirical_mse": {
            "linear": 0.00075,
            "quadratic": 0.00089,
            "cubic": 0.00097,
            "per_gene_choice": 0.00077
          },
          "closed_form_mse": {
            "linear": 0.00072,
            "quadratic": 0.00089,
            "cubic": 0.00092
          },
          "noiseless_max_abs_error": {
            "linear": 0.0,
            "quadratic": 0.0,
            "cubic": 0.0
          },
          "best_fixed": "linear"
        },
        {
          "curvature_sd": 0.05,
          "cells_per_stage": 80,
          "empirical_mse": {
            "linear": 0.01655,
            "quadratic": 0.02077,
            "cubic": 0.02139,
            "per_gene_choice": 0.01786
          },
          "closed_form_mse": {
            "linear": 0.01706,
            "quadratic": 0.01915,
            "cubic": 0.02194
          },
          "noiseless_max_abs_error": {
            "linear": 0.040643,
            "quadratic": 0.0,
            "cubic": 0.0
          },
          "best_fixed": "linear"
        },
        {
          "curvature_sd": 0.05,
          "cells_per_stage": 1500,
          "empirical_mse": {
            "linear": 0.00078,
            "quadratic": 0.00078,
            "cubic": 0.00084,
            "per_gene_choice": 0.00078
          },
          "closed_form_mse": {
            "linear": 0.00086,
            "quadratic": 0.00089,
            "cubic": 0.00093
          },
          "noiseless_max_abs_error": {
            "linear": 0.040643,
            "quadratic": 0.0,
            "cubic": 0.0
          },
          "best_fixed": "quadratic"
        },
        {
          "curvature_sd": 0.15,
          "cells_per_stage": 80,
          "empirical_mse": {
            "linear": 0.01651,
            "quadratic": 0.01806,
            "cubic": 0.01993,
            "per_gene_choice": 0.01732
          },
          "closed_form_mse": {
            "linear": 0.01597,
            "quadratic": 0.01798,
            "cubic": 0.01912
          },
          "noiseless_max_abs_error": {
            "linear": 0.121929,
            "quadratic": 0.0,
            "cubic": 0.0
          },
          "best_fixed": "linear"
        },
        {
          "curvature_sd": 0.15,
          "cells_per_stage": 1500,
          "empirical_mse": {
            "linear": 0.00199,
            "quadratic": 0.00092,
            "cubic": 0.00097,
            "per_gene_choice": 0.00092
          },
          "closed_form_mse": {
            "linear": 0.00196,
            "quadratic": 0.00089,
            "cubic": 0.00093
          },
          "noiseless_max_abs_error": {
            "linear": 0.121929,
            "quadratic": 0.0,
            "cubic": 0.0
          },
          "best_fixed": "quadratic"
        }
      ]
    }

## Reading the result
- `noiseless_max_abs_error`: the linear stencil misses by 0.0406 at curvature 0.05 and 0.1219 at curvature 0.15 (0.25 times the largest curvature coefficient), while quadratic and cubic are exact (0.0) because the simulator is quadratic in time.
- `closed_form_mse` tracks `empirical_mse` to within about 15% (for example 0.01587 vs 0.01538 for linear, flat world, 80 cells), so the closed form can be used to choose the stencil without simulation.
- With 80 cells per stage the linear stencil is best at every curvature level (0.01538, 0.01655, 0.01651): its lower noise amplification outweighs the bias. With 1500 cells and curvature 0.15 the quadratic stencil halves the error (0.00092 vs 0.00199 for linear). At curvature 0.05 and 1500 cells they tie (0.00078).
- `per_gene_choice` stays close to the best fixed stencil in every scenario (for example 0.01622 vs 0.01538, and 0.00092 vs 0.00092) without knowing the regime in advance. It is not better than the best fixed choice here, because the plug-in curvature estimate is itself noisy.

## Use it on your own predictions
    from tool import stencils, measure, select_per_gene, interpolate, expected_mse
    W = stencils(t_target, stages)                    # {"linear": l, "quadratic": l, "cubic": l}
    # M: (S, K, G) per-type stage means; V: (S, K, G) their variances (within-type var / n_k)
    pred_linear = interpolate(M, W["linear"])         # (K, G)
    pred, pick = select_per_gene(W, M, V, stages, t_target)   # pick: index into list(W) per (k, g)
`measure(world, stages, n, rng)` shows how M and V are built from cells. Work in the same expression space (for example log1p of normalised counts) that you will interpolate in.

## Limits
- The bias formula assumes a quadratic trajectory between the stages used; genes that switch on sharply between two stages are not polynomial and every stencil misses them.
- Stage-mean noise is treated as independent across stages. Batch effects shared by stages, or specimens collected together, break that.
- The curvature estimate uses all stages, so a gene whose curvature changes across the time range gets a poor estimate.
- Errors are illustrative type-mean MSE, not the challenge's metrics.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
