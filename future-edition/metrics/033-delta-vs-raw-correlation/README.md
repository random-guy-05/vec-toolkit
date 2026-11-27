# Toolkit 033 — Correlating perturbation changes, not raw profiles

**Area:** Metric reimplementations and their behaviour · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

Correlation between a predicted and a true mean expression profile is dominated by how much baseline expression varies across genes. A prediction that does nothing to the control can correlate at about 0.98 with the perturbed truth. This item shows the raw correlation staying high for every prediction, and the correlation of the change relative to control (delta) separating them.

This is an illustrative reimplementation of the idea, not of any official metric; check veckit (github.com/aristoteleo/veckit) for the official definitions.

## Why it matters for the next edition
In the perturbation task, only a small fraction of genes change on knockout. A metric on raw profiles gives a no-change baseline nearly full marks, so it cannot rank submissions, and a participant using it to select a model learns nothing. Computing the correlation on changes relative to the control is the standard fix, and the same reasoning applies to any metric whose score is dominated by baseline expression.

## What the tool does
`pearson`, `rankdata` and `spearman` (average ranks for ties) are implemented in NumPy. For a control profile `c`, a true perturbed profile `t` and a prediction `p`, the raw score is `corr(p, t)` and the delta score is `corr(p - c, t - c)`. The simulation has 500 genes, 50 with a true change (SD 0.7), a control profile with SD 1.0 across genes and measurement noise of 0.05. The delta score is `None` (undefined) for an exact copy of the control since the predicted change has zero variance. For a prediction with independent additive error, raw correlation is about `sqrt(var_base / (var_base + var_err))` (`raw_corr_bound`).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/metrics/033-delta-vs-raw-correlation/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "033-delta-vs-raw-correlation",
      "seed": 7,
      "n_genes": 500,
      "n_true_changed": 50,
      "results": {
        "exact_copy_of_control": {
          "pearson_raw": 0.9751,
          "spearman_raw": 0.9808,
          "pearson_delta": null
        },
        "copy_control_plus_noise": {
          "pearson_raw": 0.9734,
          "spearman_raw": 0.979,
          "pearson_delta": 0.0044
        },
        "good_0.8x_delta_plus_noise": {
          "pearson_raw": 0.9919,
          "spearman_raw": 0.9913,
          "pearson_delta": 0.8255
        },
        "wrong_sign_delta": {
          "pearson_raw": 0.9046,
          "spearman_raw": 0.9304,
          "pearson_delta": -0.9697
        },
        "delta_on_wrong_genes": {
          "pearson_raw": 0.9516,
          "spearman_raw": 0.96,
          "pearson_delta": 0.0016
        }
      },
      "raw_corr_approx_for_wrong_sign": 0.9175,
      "note": "delta is taken against the same control profile for prediction and truth"
    }

## Reading the result
- An exact copy of the control scores Pearson 0.9751 and Spearman 0.9808 on raw profiles. A copy with a little noise scores 0.9734.
- The prediction that gets the sign of every change wrong still scores 0.9046 raw (Spearman 0.9304). The prediction that places the changes on the wrong genes scores 0.9516. The good prediction (80% of the effect plus noise) scores 0.9919. All five lie within 0.09 of each other on raw Pearson.
- On delta, the picture is clear: 0.8255 for the good prediction, 0.0044 for the control plus noise, 0.0016 for the changes on wrong genes, and -0.9697 for the wrong sign. The exact control copy is `null` (undefined).
- The approximate formula `raw_corr_approx_for_wrong_sign` gives 0.9175 against the measured 0.9046, which explains the raw score from variances alone.

## Use it on your own predictions
    from tool import pearson, spearman
    s = pearson(pred_mean - control_mean, true_mean - control_mean)   # 1D arrays over genes

Use the same control profile for prediction and truth. `pearson` returns `None` when either input has zero variance, so handle that case: a no-change prediction has an undefined delta correlation, and a scorer should assign it a floor value instead of crashing or returning NaN.

## Limits
- Uses the true control as the reference. If the control is noisy or differs between prediction and truth, the delta carries that noise.
- Delta correlation is dominated by the genes with the biggest changes; it says nothing about magnitude (see item 032).
- A single simulated perturbation with 10% of genes changed; real perturbations differ.
- Pearson on a heavy-tailed delta can be controlled by a few genes; compare with Spearman.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
