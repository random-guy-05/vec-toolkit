# Methods Kit 184 — Split-conformal prediction intervals for expression regression

**Area:** generalization · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Construct split-conformal intervals for a continuous expression prediction. The synthetic time course compares constant-width intervals with widths that adapt to changes in measurement variability.

**Background:** Inductive conformal prediction, Papadopoulos et al., ECML 2002. Split-conformal regression, Lei et al., JASA 2018.

## Where it helps

Attach empirical predictive ranges to a continuous phenotype or expression model using labelled observations held out from training.

## How it works

Measure absolute residuals on calibration cells, optionally divided by a fitted positive scale. Take the ceiling of (n + 1)(1 − α) as an order-statistic rank for the calibration quantile. Multiply that threshold by each query scale for the interval half-width.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generalization/184-split-conformal-regression-intervals/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "184-split-conformal-regression-intervals",
      "seed": 7,
      "alpha": 0.1,
      "n_calibration": 99,
      "expected_marginal_coverage_k_over_n_plus_1": 0.9,
      "plain": {
        "mean_coverage_60_repeats": 0.9058,
        "coverage_in_quiet_region_t_0_to_0.25": 1.0,
        "coverage_in_noisy_region_t_0.75_to_1": 0.7185
      },
      "normalised_by_noise_scale": {
        "mean_coverage_60_repeats": 0.9027,
        "coverage_in_quiet_region_t_0_to_0.25": 0.9008,
        "coverage_in_noisy_region_t_0.75_to_1": 0.8977
      },
      "plain_coverage_on_new_window_t_1_to_1.3": 0.3
    }

</details>

## Reading the result

Both approaches reach about 90% overall coverage on the sampled time window. Normalisation improves coverage in the noisy region. The example extrapolates the plain intervals to a new time window and coverage falls to 30%.

## Use it in your own project

Use `split_conformal(pred_cal, y_cal, pred_new, alpha=0.1)` on one-dimensional prediction and outcome arrays. For adaptive widths pass positive calibration and query scales learned independently of calibration data. MAPIE provides deployable conformal regression workflows.

## Limits

Marginal coverage relies on exchangeability of calibration and future observations. It does not ensure coverage at every time or cell state, and cells from the same specimen can be dependent.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
