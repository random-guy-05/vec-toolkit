# Toolkit 135 — Predicting for a spread of stages instead of a single stage

**Area:** baselines · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A target "stage" in a benchmark is usually a pool of specimens whose true developmental stages scatter around the nominal one. Even a perfect predictor evaluated at the nominal stage then has the right means but too little spread. This item integrates a stage-conditional sampler over a stage distribution, gives the exact extra variance under a linear drift, and measures when a distribution metric can tell the two apart.

## Why it matters for the next edition
Extrapolated and interpolated targets (a later scRNA stage, an interpolated MERFISH embryo) are built from several embryos. Distribution-level metrics compare whole cell clouds, so a prediction that collapses every cell onto one stage is too narrow along each type's direction of change. Any temporal baseline that can sample cells at an arbitrary stage can be wrapped this way at no extra modelling cost.

## What the tool does
- Truth: `n_specimens` specimens at `t_j ~ N(t*, s^2)`, cells pooled.
- **Point prediction:** all cells sampled at `t*` (here from the true simulator, so it is the best possible point prediction).
- **Integrated prediction:** cells sampled at 64 stratified stages `t* + s z_q`, with `z_q` the normal quantiles at `(q + 0.5)/64`.
- Closed form (linear drift `mu_k(t) = a_k + b_k t`): the integrated within-type covariance is `Sigma_k + s^2 b_k b_k^T`, so each gene's variance rises by `s^2 b_kg^2`, and the population spreads with sd `s ||b_k||` along `b_k`. Means are unchanged to first order (a small composition-tilt term remains when composition drifts).
- Over 12 repeats per spread: V-statistic energy distance and pseudobulk RMSE to the pooled truth (illustrative metrics, not the challenge's).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/baselines/135-stage-jitter-integration/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "135-stage-jitter-integration",
      "seed": 7,
      "t_star": 3.0,
      "n_specimens_in_truth": 40,
      "repeats": 12,
      "main_type": 1,
      "results": {
        "s=0.0": {
          "mean_energy_to_pooled_truth": {
            "point": 0.0172,
            "integrated": 0.0172
          },
          "integrated_wins_fraction": 0.5,
          "energy_gap_point_minus_integrated": {
            "mean": 0.0,
            "standard_error": 0.0024
          },
          "mean_pseudobulk_rmse_to_pooled_truth": {
            "point": 0.0465,
            "integrated": 0.0461
          },
          "main_type_mean_gene_variance": {
            "truth_pooled": 0.2763,
            "point": 0.2785,
            "integrated": 0.2769,
            "closed_form_point": 0.2768,
            "closed_form_integrated": 0.2768,
            "integrated_30k_cells": 0.2763
          },
          "spread_sd_along_b": 0.0
        },
        "s=0.5": {
          "mean_energy_to_pooled_truth": {
            "point": 0.0161,
            "integrated": 0.0165
          },
          "integrated_wins_fraction": 0.5,
          "energy_gap_point_minus_integrated": {
            "mean": -0.0004,
            "standard_error": 0.002
          },
          "mean_pseudobulk_rmse_to_pooled_truth": {
            "point": 0.043,
            "integrated": 0.0447
          },
          "main_type_mean_gene_variance": {
            "truth_pooled": 0.2854,
            "point": 0.2761,
            "integrated": 0.2892,
            "closed_form_point": 0.2768,
            "closed_form_integrated": 0.2884,
            "integrated_30k_cells": 0.2893
          },
          "spread_sd_along_b": 0.589
        },
        "s=1.0": {
          "mean_energy_to_pooled_truth": {
            "point": 0.0331,
            "integrated": 0.0216
          },
          "integrated_wins_fraction": 1.0,
          "energy_gap_point_minus_integrated": {
            "mean": 0.0115,
            "standard_error": 0.0028
          },
          "mean_pseudobulk_rmse_to_pooled_truth": {
            "point": 0.058,
            "integrated": 0.0518
          },
          "main_type_mean_gene_variance": {
            "truth_pooled": 0.32,
            "point": 0.2791,
            "integrated": 0.3174,
            "closed_form_point": 0.2768,
            "closed_form_integrated": 0.3231,
            "integrated_30k_cells": 0.3231
          },
          "spread_sd_along_b": 1.1779
        }
      }
    }

## Reading the result
- `main_type_mean_gene_variance`: the integrated sample (and a 30,000-cell check) matches `closed_form_integrated`; the point prediction stays at `closed_form_point`; the pooled truth sits with the integrated prediction.
- `energy_gap_point_minus_integrated` is clearly positive at s=1.0 (several standard errors) and indistinguishable from zero at s=0 and s=0.5. With 30 genes, a modest spread along one direction is diluted, so the energy distance only sees the missing spread once `s ||b||` is comparable to the within-type sd.
- `mean_pseudobulk_rmse_to_pooled_truth` is about the same for both: a mean-based check cannot tell a point prediction from an integrated one.

## Use it on your own predictions
    from tool import integrated_prediction
    labels, X = integrated_prediction(sampler, t_star, s, n_cells, rng)
`sampler(t, n, rng) -> (labels, X)` is any baseline that can produce cells at stage t (an interpolator, a trend model, a transport model). `s` is your estimate of the stage spread among target specimens, for example from calibrated training specimen times (item 127).

## Limits
- Assumes the spread of the target's specimens is known or estimable; with s=0 the wrapper returns the point prediction.
- The closed form is for linear drift; curvature adds a mean shift `c s^2` and makes the extra spread non-Gaussian.
- A finite number of target specimens makes the truth's realised stage spread random; small pools can be narrower or wider than `s` suggests.
- Integrating over stage helps only distribution-level comparisons; it neither helps nor hurts mean-based ones.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
