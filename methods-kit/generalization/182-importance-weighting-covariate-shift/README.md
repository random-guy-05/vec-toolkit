# Methods Kit 182 — Importance weighting for covariate shift with a logistic density ratio

**Area:** generalization · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Fit a model for a target dataset by weighting labelled source cells according to their density in the target. The example reports both target prediction error and the effective size of the weighted source sample.

**Background:** Importance weighting under covariate shift, Shimodaira, Journal of Statistical Planning and Inference 2000. Density ratios from probabilistic classification are an application of Bayes' rule.

## Where it helps

Use labelled reference cells and unlabelled query cells to model a target with a different distribution of measured features. This is useful when a model has limited flexibility and needs to fit the most relevant portion of the source.

## How it works

Fit a source-versus-target logistic classifier. Convert its target-to-source odds to a density ratio by adjusting for sample sizes. Normalise the weights to mean one and fit weighted ridge regression. Effective sample size is (sum of weights)² divided by the sum of squared weights.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generalization/182-importance-weighting-covariate-shift/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "182-importance-weighting-covariate-shift",
      "seed": 7,
      "source": {
        "mean": 0.0,
        "sd": 1.0
      },
      "target": {
        "mean": 1.0,
        "sd": 0.6
      },
      "correlation_estimated_vs_true_weights": 0.9994,
      "source_mean_before_weighting": -0.0558,
      "source_mean_after_weighting": 0.9984,
      "target_mean": 0.9959,
      "effective_sample_size_of_1500": 562.7,
      "linear_fit_target_mse_unweighted": 0.2629,
      "linear_fit_target_mse_weighted": 0.1577,
      "no_shift_weight_sd": 0.0869
    }

</details>

## Reading the result

Weighting moves the source mean close to the target mean and lowers target MSE in the example. Although 1,500 source cells are available, the weights yield an effective sample size of about 563.

## Use it in your own project

Pass source and target arrays sharing (cells, features) columns to `density_ratio(Xs, Xt)` and use the resulting (n_source,) weights with `weighted_ridge(Xs, y, w)`. scikit-learn estimators support sample weights for many model families.

## Limits

The target must overlap source support and the outcome relationship given the features must stay stable. Poor probability estimates and extreme weights can dominate the fit. Clipping can trade bias for lower variance.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
