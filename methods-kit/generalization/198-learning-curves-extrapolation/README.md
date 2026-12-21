# Methods Kit 198 — Learning curves: fitting and extrapolating performance versus data size

**Area:** generalization · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Estimate how prediction error changes with the number of labelled observations. Two examples compare power-law fits with and without an irreducible error floor.

**Background:** Learning-curve models in practice, Viering & Loog, IEEE TPAMI 2023. The irreducible floor is illustrated with analytically characterised ordinary least squares and two-class Gaussian classification.

## Where it helps

Plan the size of a new cohort or labelling effort by measuring error across repeated subsamples. Validate the extrapolation against the largest existing sample when possible.

## How it works

At each sample size, repeat training and independent evaluation. Fit a + b n^(−c) by searching the exponent and solving a weighted least-squares fit for the remaining coefficients. Use the fitted curve to find a sample size for a target error.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generalization/198-learning-curves-extrapolation/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "198-learning-curves-extrapolation",
      "seed": 7,
      "fit_sizes": [
        30,
        40,
        60,
        80,
        120,
        160
      ],
      "check_sizes": [
        320,
        640,
        1280
      ],
      "ols_regression_10_features": {
        "measured_error_at_fit_sizes": [
          1.5319,
          1.4314,
          1.245,
          1.1507,
          1.099,
          1.0725
        ],
        "fit": {
          "a": 1.0128,
          "b": 50.0916,
          "c": 1.3291
        },
        "true_error_floor": 1.0,
        "fit_without_asymptote": {
          "b": 2.4272,
          "c": 0.1627
        },
        "measured_error_at_check_sizes": [
          1.0374,
          1.0233,
          1.005
        ],
        "predicted_with_asymptote": [
          1.0363,
          1.0221,
          1.0165
        ],
        "predicted_without_asymptote": [
          0.9497,
          0.8484,
          0.758
        ],
        "samples_needed_for_error_floor_plus_10pct": 119.0,
        "exact_expected_error_at_check_sizes": [
          1.0357,
          1.0175,
          1.0087
        ]
      },
      "lda_two_types_20_genes": {
        "measured_error_at_fit_sizes": [
          0.3364,
          0.2781,
          0.2324,
          0.2211,
          0.1986,
          0.1882
        ],
        "fit": {
          "a": 0.1688,
          "b": 10.9646,
          "c": 1.24
        },
        "true_error_floor": 0.1587,
        "fit_without_asymptote": {
          "b": 0.8007,
          "c": 0.2887
        },
        "measured_error_at_check_sizes": [
          0.1742,
          0.1642,
          0.1608
        ],
        "predicted_with_asymptote": [
          0.1773,
          0.1724,
          0.1703
        ],
        "predicted_without_asymptote": [
          0.1514,
          0.1239,
          0.1015
        ],
        "samples_needed_for_error_floor_plus_10pct": 441.0
      }
    }

</details>

## Reading the result

In both examples, forcing the asymptote to zero predicts errors below the known lower bound. Adding a floor gives more plausible forecasts at the larger sample sizes.

## Use it in your own project

Use `learning_curve(train_and_eval, sizes, reps, seed)` to build an empirical curve, then `fit_power_law(n, err)` and `samples_needed(fit, target)`. Use scikit-learn learning_curve with donor-grouped splits to generate input measurements for cohort data.

## Limits

Apparent rates can change with the model, class proportions and how future samples are acquired. Error floors are difficult to estimate from small datasets, and long extrapolations are sensitive to the chosen formula.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
