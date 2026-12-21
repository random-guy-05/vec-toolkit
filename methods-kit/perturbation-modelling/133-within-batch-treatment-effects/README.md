# Methods Kit 133 — Estimating treatment effects with controls shared across batches

Compare pooled and within-batch treatment effects when existing control and treatment observations are unevenly distributed. The example uses synthetic readouts with a known effect.

**Background** Fisher, The Design of Experiments, 1935, developed blocking. Frisch & Waugh, Econometrica, 1933, described partial regression for a fixed-effect adjustment.

## Where it helps

Use overlap diagnostics when you inherit observations processed across plates, days or imaging sessions. Record which batches supply a usable paired comparison.

## How it works

Calculate the mean treatment-control contrast within each batch, then average using weight n1 n0 / (n1 + n0). This is equivalent to a least-squares adjustment with batch indicators under a common effect and equal observation variance.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/perturbation-modelling/133-within-batch-treatment-effects/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "133-within-batch-treatment-effects",
      "seed": 7,
      "setting": "4 batches, batch-effect sd 1, 600 perturbed and 600 control cells, true effect 0, noise sd 1 per cell",
      "designs": [
        {
          "design": "controls spread like perturbed cells",
          "naive_rmse": 0.0692,
          "within_batch_rmse": 0.0585,
          "predicted_naive_bias_sd": 0.0,
          "predicted_within_batch_se": 0.0577
        },
        {
          "design": "controls mostly in one batch (70/10/10/10)",
          "naive_rmse": 0.5316,
          "within_batch_rmse": 0.0639,
          "predicted_naive_bias_sd": 0.5196,
          "predicted_within_batch_se": 0.0647
        },
        {
          "design": "controls in one batch only",
          "naive_rmse": 0.8912,
          "within_batch_rmse": 0.0888,
          "predicted_naive_bias_sd": 0.866,
          "predicted_within_batch_se": 0.0913
        }
      ]
    }

</details>

## Reading the result

The saved run used Python 3.12 and NumPy 2.3.5. For the 70/10/10/10 split, the pooled RMSE was 0.5316. With Python 3.14 and NumPy 2.5.3, the same seed gave 0.5272. Both runs gave 0.0639 for the within-batch estimate. Use the original versions for an exact comparison.

The pooled estimate can absorb batch offsets when the batch distributions differ. The within-batch estimate uses the overlapping batches, and its uncertainty grows as overlap shrinks.

## Use it in your own project

`adjusted_effect(n1, n0, m1, m0)` accepts per-batch sample sizes and means for two arms. It returns NaN when no batch contains both arms. For covariates use statsmodels OLS with batch indicators. Match the independent unit to the study design.

## Limits

This example assumes additive batch offsets and a common treatment effect. Adjustment cannot recover a distinct treatment effect for a batch observed in a single arm.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
