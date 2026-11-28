# Methods Kit 131 — Guides as instruments: instrumental-variable estimation of a gene's effect

**Area:** Perturbation modelling · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Across unperturbed cells the correlation of two genes mixes causation, shared cell state and measurement noise. A guide that lowers A is assigned by the experiment, so using it as an instrument isolates the part of A's variation that is not confounded. This item shows the estimator, its standard error and the first-stage F diagnostic for weak instruments.

**Background:** instrumental variables and two-stage least squares (Angrist and Imbens, Journal of the American Statistical Association 1995 and 1996, for the causal interpretation), applied to perturbation screens by analogy with Mendelian randomisation. A minimal NumPy implementation for one scalar exposure.

## Where it helps
Estimating how strongly one gene drives another when the regulator's expression varies across cells and part of that variation is confounded, for example by cell cycle or differentiation state; converting guide effects on target expression into per-unit effects of the target on a downstream gene.

## How it works
First stage: regress the measured A on the guide indicators. Second stage: regress B on the fitted values of A; the slope is the 2SLS estimate. The standard error uses residuals computed with the observed A, not the fitted values. With one binary guide the estimate equals the Wald ratio (mean B in guide cells minus mean B in non-guide cells) divided by the same difference in A. The first-stage F statistic measures instrument strength: below about 10 the estimate is unreliable and biased towards the naive regression. Validity requires that the guide changes B only through A and that it is unrelated to cell state.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/perturbation-modelling/131-guides-as-instruments-iv/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "131-guides-as-instruments-iv",
      "seed": 7,
      "cells": 6000,
      "true_effect": 0.5,
      "naive_regression_slope": 0.7926,
      "two_stage_ls": {
        "estimate": 0.4819,
        "se": 0.0736,
        "interval_95": [
          0.338,
          0.626
        ],
        "first_stage_F": 52.6
      },
      "wald_per_guide": [
        {
          "guide": 0,
          "estimate": 0.4593
        },
        {
          "guide": 1,
          "estimate": 0.553
        },
        {
          "guide": 2,
          "estimate": -0.1212
        }
      ],
      "weak_instrument_efficiency_0.05": {
        "median_estimate_over_30_runs": 0.7278,
        "spread_iqr": 1.1213,
        "mean_first_stage_F": 1.49
      }
    }

## Reading the result
The true effect is 0.5. The naive regression of B on measured A gives 0.7926, biased upwards by the shared cell state and downwards in part by measurement noise. 2SLS gives 0.4819 with standard error 0.0736 (95% interval 0.338 to 0.626) and a first-stage F of 52.6. The single-guide Wald estimates are 0.4593, 0.553 and -0.1212, noisier because each uses one guide and the weakest guide (efficiency 0.3) contributes little. With a very weak guide (efficiency 0.05) the first-stage F averages 1.49 and the estimates become unstable: median 0.7278 with an interquartile range of 1.12.

## Use it in your own project
    from tool import two_stage_ls, wald
    beta, se, F = two_stage_ls(y_B, x_A, Z)   # Z: (cells, guides) indicator matrix

Use the same normalised expression for A in both stages, include guide-carrying and control cells together, and report F. Check that guides against A do not change B through off-target or cis effects (see item 130); in that case the exclusion restriction fails. For several exposures or covariates, use a full 2SLS routine (linearmodels in Python, AER in R).

## Limits
The method assumes a linear effect, one exposure and valid instruments, and the demo's strong guides make the assumptions easy to meet. The estimate is a local effect of the knockdown range the guides produce, not of arbitrary changes in A. Heavy-tailed estimates with weak instruments mean confidence intervals from the normal formula are unreliable below F of 10.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
