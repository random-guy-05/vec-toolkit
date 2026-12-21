# Methods Kit 188 — Fine-tuning toward source weights with few target samples

**Area:** generalization · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Adapt a linear prediction model to a small labelled target dataset by shrinking coefficients toward source weights. Exact leave-one-out calculations select the strength of that shrinkage.

**Background:** Ridge regression, Hoerl & Kennard, Technometrics 1970. Shrinkage toward an external coefficient vector follows by fitting ridge to residuals after the source prediction.

## Where it helps

Reuse a source atlas regression in a new tissue or assay where some labelled examples are available. This is a simple baseline before adapting a larger model.

## How it works

Subtract the source prediction from target outcomes and fit a ridge correction with an unpenalised intercept. The hat matrix gives exact leave-one-out residuals at each candidate strength without one refit per cell.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generalization/188-fine-tuning-toward-source-weights/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "188-fine-tuning-toward-source-weights",
      "seed": 7,
      "n_features": 20,
      "note": "test MSE on 3000 new target cells; noise variance is 0.25",
      "mean_over_30_repeats": {
        "shift_sd_0.0_n_target_10": {
          "source_only": 0.2535,
          "target_only": 13.0643,
          "fine_tuned": 0.334,
          "median_lambda": 10000000.0
        },
        "shift_sd_0.0_n_target_40": {
          "source_only": 0.2523,
          "target_only": 0.5471,
          "fine_tuned": 0.2703,
          "median_lambda": 5000000.0
        },
        "shift_sd_0.3_n_target_10": {
          "source_only": 2.0244,
          "target_only": 14.5334,
          "fine_tuned": 1.6461,
          "median_lambda": 0.001
        },
        "shift_sd_0.3_n_target_40": {
          "source_only": 2.0248,
          "target_only": 0.5471,
          "fine_tuned": 0.5033,
          "median_lambda": 3.16
        },
        "shift_sd_1.0_n_target_10": {
          "source_only": 19.9502,
          "target_only": 25.6625,
          "fine_tuned": 12.9459,
          "median_lambda": 0.001
        },
        "shift_sd_1.0_n_target_40": {
          "source_only": 19.9721,
          "target_only": 0.5471,
          "fine_tuned": 0.5551,
          "median_lambda": 0.178
        }
      }
    }

</details>

## Reading the result

Target-only fitting is unstable with ten observations and twenty features. Shrinkage helps when the source and target differ moderately. With forty target cells and a large coefficient change, the selected fit relies more on target data.

## Use it in your own project

Use `fine_tune(X, y, w_src, lam)` with an (n, d) target array, an (n,) outcome and d + 1 source coefficients with intercept first. Pick λ using `choose_lambda`. scikit-learn Ridge can fit the offset formulation.

## Limits

Use identical feature scales in both datasets. Leave-one-cell-out can look too optimistic within a donor, and a strongly mismatched source model can be harmful.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
