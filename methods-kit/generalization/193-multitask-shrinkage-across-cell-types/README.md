# Methods Kit 193 — Multi-task shrinkage across cell types

**Area:** generalization · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Fit separate cell-type regressions while shrinking coefficients toward a shared model. Synthetic rare and common populations show how partial pooling changes prediction error.

**Background:** Multi-task learning with shared regularisation, Evgeniou & Pontil, KDD 2004. This example uses a joint design for common coefficients plus penalised type deviations.

## Where it helps

Share information when predicting a phenotype from the same features in several cell types, including a few populations with small labelled samples.

## How it works

Give type k coefficients w₀ + δₖ and penalise the sum of squared deviations δₖ. Fit the joint ridge system and tune the penalty using the diagonal of the hat matrix to compute leave-one-out residuals.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generalization/193-multitask-shrinkage-across-cell-types/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "193-multitask-shrinkage-across-cell-types",
      "seed": 7,
      "cells_per_type": [
        6,
        8,
        12,
        20,
        30,
        50,
        80,
        120
      ],
      "n_features": 10,
      "note": "mean test MSE over 20 repeats; noise variance is 0.25; rare = the 4 types with <= 20 cells",
      "deviation_sd_0.0": {
        "median_lambda": 4390.0,
        "separate_rare_types": 4.1012,
        "separate_common_types": 0.3184,
        "pooled_rare_types": 0.2599,
        "pooled_common_types": 0.2585,
        "shrunk_rare_types": 0.2612,
        "shrunk_common_types": 0.2604
      },
      "deviation_sd_0.3": {
        "median_lambda": 3.16,
        "separate_rare_types": 4.492,
        "separate_common_types": 0.3191,
        "pooled_rare_types": 1.406,
        "pooled_common_types": 1.1111,
        "shrunk_rare_types": 0.7888,
        "shrunk_common_types": 0.317
      },
      "deviation_sd_1.5": {
        "median_lambda": 0.0439,
        "separate_rare_types": 11.9212,
        "separate_common_types": 0.32,
        "pooled_rare_types": 29.0138,
        "pooled_common_types": 21.5048,
        "shrunk_rare_types": 6.7631,
        "shrunk_common_types": 0.3212
      }
    }

## Reading the result

With moderate type differences, rare-cell prediction error drops under shrinkage compared with both separate fits and complete pooling. The chosen penalty is much larger when the population coefficients are identical.

## Use it in your own project

Call `fit_multitask(Xs, ys, lam)` with lists of (n_type, d) design matrices and (n_type,) outcome vectors sharing the same features. Apply the returned type coefficients with an intercept column. Hierarchical models in PyMC can also share information across groups.

## Limits

Partial pooling may wash out distinctive effects for rare types. The example tunes by individual cells, so use specimen-level validation when measurements are dependent within samples.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
