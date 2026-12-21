# Methods Kit 191 — Bootstrap ensembles and uncertainty under shift

**Area:** generalization · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Use bootstrap model ensembles to compare predictive spread inside and outside the training range. Polynomial and radial-basis models illustrate how their extrapolation assumptions affect the spread.

**Background:** Nonparametric bootstrap, Efron, Annals of Statistics 1979. This example resamples training rows to estimate prediction variability.

## Where it helps

Compare uncertainty when interpolating a measured developmental window and when projecting past it. Use this example to check whether ensemble members retain shared extrapolation assumptions.

## How it works

Resample training cells with replacement, refit each ridge model and measure the standard deviation of its predictions across fits. Add measurement noise in quadrature for a wider observation band.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generalization/191-bootstrap-ensembles-uncertainty-under-shift/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "191-bootstrap-ensembles-uncertainty-under-shift",
      "seed": 7,
      "note": "80 training cells on [-1, 1]; 30 bootstrap models; repeated over 20 data sets",
      "polynomial_degree_5": {
        "inside_range": {
          "mean_spread": 0.0279,
          "mean_abs_error": 0.0841,
          "coverage_1.96_spread": 0.3855,
          "coverage_spread_plus_noise": 0.9468
        },
        "just_outside": {
          "mean_spread": 0.686,
          "mean_abs_error": 0.5141,
          "coverage_1.96_spread": 0.9347,
          "coverage_spread_plus_noise": 0.9539
        },
        "far_outside": {
          "mean_spread": 13.3925,
          "mean_abs_error": 10.295,
          "coverage_1.96_spread": 0.9616,
          "coverage_spread_plus_noise": 0.9616
        }
      },
      "rbf_12_centres": {
        "inside_range": {
          "mean_spread": 0.0289,
          "mean_abs_error": 0.0844,
          "coverage_1.96_spread": 0.4041,
          "coverage_spread_plus_noise": 0.945
        },
        "just_outside": {
          "mean_spread": 0.1767,
          "mean_abs_error": 0.2022,
          "coverage_1.96_spread": 0.8262,
          "coverage_spread_plus_noise": 0.9071
        },
        "far_outside": {
          "mean_spread": 0.3038,
          "mean_abs_error": 0.853,
          "coverage_1.96_spread": 0.2511,
          "coverage_spread_plus_noise": 0.2757
        }
      }
    }

</details>

## Reading the result

Polynomial ensemble spread grows sharply far from training data. The radial-basis models have much less spread there while their bands cover only about 28% of held-out observations. Both groups of fits can agree for structural reasons.

## Use it in your own project

Call `bootstrap_ensemble(x, y, features, B, rng)` with aligned one-dimensional arrays and a function that maps new values to a two-dimensional design. Replace row resampling with cluster resampling for repeated specimens. scikit-learn BaggingRegressor provides an ensemble baseline.

## Limits

Spread tracks sensitivity to the sampled training rows under a fixed model class. It can understate error when every member shares the same misspecification, and the bands have no general coverage guarantee.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
