# Methods Kit 038 — Intrinsic dimension: maximum-likelihood and two-nearest-neighbour estimators

**Area:** Representation · **Kind:** build · **Runtime:** < 1 s · **Dependencies:** NumPy

Estimate how many local coordinates describe a sampled manifold using nearest-neighbour distance ratios. Examples compare the effect of noise, neighbourhood size and finite sampling.

**Background** Levina & Bickel, Advances in Neural Information Processing Systems (2004), and TwoNN from Facco et al., Scientific Reports (2017).

## Where it helps

Check whether a cell-state representation supports a local curve, surface or higher-dimensional model. Compare estimates over neighbourhood sizes before choosing a latent representation.

## How it works

The k-neighbour estimate pools log distance ratios log(Tₖ/Tⱼ) and inverts the average. TwoNN uses μ=T₂/T₁, whose model tail is P(μ>m)=m⁻ᵈ, so the likelihood estimate is n/Σ log μ. The demo also fits the empirical log-tail slope.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/representation/038-intrinsic-dimension-mle-twonn/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "038-intrinsic-dimension-mle-twonn",
      "seed": 7,
      "n_cells": 1000,
      "genes": 50,
      "noise_free_manifolds": {
        "trajectory_curve": {
          "true_dimension": 1,
          "mle_k10": 1.0,
          "mle_k20": 1.0,
          "twonn_mle": 1.05,
          "twonn_fit": 1.07
        },
        "cycle_ring": {
          "true_dimension": 1,
          "mle_k10": 1.03,
          "mle_k20": 1.0,
          "twonn_mle": 1.01,
          "twonn_fit": 1.0
        },
        "swiss_roll_sheet": {
          "true_dimension": 2,
          "mle_k10": 1.93,
          "mle_k20": 1.92,
          "twonn_mle": 1.88,
          "twonn_fit": 1.91
        },
        "gaussian_3": {
          "true_dimension": 3,
          "mle_k10": 3.13,
          "mle_k20": 3.1,
          "twonn_mle": 3.04,
          "twonn_fit": 3.07
        },
        "cube_5": {
          "true_dimension": 5,
          "mle_k10": 4.38,
          "mle_k20": 4.34,
          "twonn_mle": 4.53,
          "twonn_fit": 4.49
        },
        "cube_10": {
          "true_dimension": 10,
          "mle_k10": 7.94,
          "mle_k20": 7.83,
          "twonn_mle": 8.24,
          "twonn_fit": 8.26
        },
        "cube_20": {
          "true_dimension": 20,
          "mle_k10": 14.48,
          "mle_k20": 14.04,
          "twonn_mle": 14.5,
          "twonn_fit": 14.13
        }
      },
      "swiss_roll_with_noise_sd_0.02_per_gene": {
        "mle_by_k": {
          "k5": 4.99,
          "k10": 3.58,
          "k20": 2.84,
          "k40": 2.37,
          "k80": 2.16
        },
        "twonn_mle": 8.59
      },
      "twonn_on_pareto_ratios_d4_n1000_200_reps": {
        "mean_estimate": 4.006,
        "closed_form_mean_d_n_over_n_minus_1": 4.004,
        "sd_estimate": 0.132,
        "closed_form_sd_approx_d_over_sqrt_n": 0.126
      }
    }

</details>

## Reading the result

Smooth low-dimensional examples are close to their planted dimensions. High-dimensional bounded samples show downward bias. Noise inflates fine-scale estimates on the curled surface, especially with very local neighbours.

## Use it in your own project

Supply a continuous, scaled (samples, features) matrix to mle_dimension or twonn_dimension. Remove genuine duplicates or analyze ties explicitly, and compare a range of neighbour counts. scikit-dimension contains maintained estimators.

## Limits

Both estimates rely on local sampling assumptions. Curvature, varying density, replicate ties, boundaries and measurement noise can change the values. Full pairwise distances use quadratic memory.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
