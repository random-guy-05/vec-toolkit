# Toolkit 151 — Bootstrap interval for the score difference of two predictions on one truth

**Area:** Statistics and experimental design · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Two predictions scored against the same truth sample share that truth's sampling noise. The right interval for the difference resamples the truth cells once and recomputes both scores (a paired bootstrap). Bootstrapping each score separately and subtracting treats shared noise as independent and gives intervals that are far too wide. This item shows both, measures coverage on a problem with a known answer, and includes a version for metrics that do not decompose into per-cell losses.

## Why it matters for the next edition
Most day-to-day decisions are "is prediction B better than prediction A on this truth?" with a few hundred or thousand truth cells and an unknown amount of noise in the score. A paired interval says whether a gap is bigger than what the truth sample alone could produce. This applies to any metric computed against a fixed truth: per-cell losses, centroid distances, distribution distances. It does not account for variation in the prediction itself or across specimens.

## What the tool does
`paired_bootstrap_ci(loss_a, loss_b, rng, n_boot, level)` takes per-truth-cell losses for A and B (same cells), resamples cell indices once per replicate and returns the observed difference of means and a percentile interval. `independent_bootstrap_ci` does the wrong thing on purpose, with independent resamples for A and B. `paired_bootstrap_metric(metric_a, metric_b, n_truth, rng)` is generic: each metric is a function of an index array into the truth, and both are evaluated on the same resample.

The study uses a three-dimensional Gaussian truth. Prediction A is the truth shifted by 0.1 along one axis and prediction B by 0.4. The loss for a truth cell is its negative log density under a Gaussian KDE (bandwidth 0.5) of a prediction, so lower is better and the true difference B minus A is positive. 150 replicates of 300 truth cells and 500 bootstrap resamples are used.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/statistics/151-paired-bootstrap-score-difference/tool.py --seed 7

## Reference output (seed 7)
    {
      "metric": "mean negative log KDE density of truth cells under each prediction (bw 0.5, 3 dims, lower is better)",
      "truth_cells": 300,
      "replicates": 150,
      "bootstrap": 500,
      "true_difference_B_minus_A": 0.0993,
      "loss_correlation_A_B_one_sample": 0.8541,
      "paired": {
        "coverage_95": 0.9333,
        "mean_width": 0.1359,
        "fraction_excluding_zero": 0.7867
      },
      "independent": {
        "coverage_95": 1.0,
        "mean_width": 0.3708,
        "fraction_excluding_zero": 0.0
      },
      "width_ratio_independent_over_paired": 2.7293,
      "generic_metric_example": {
        "metric": "centroid distance",
        "diff_B_minus_A": 0.2898,
        "paired_ci95": [
          0.1103,
          0.417
        ]
      }
    }

## Reading the result
- The per-cell losses of A and B correlate at 0.8541 in one sample, which is what the pairing exploits.
- The paired interval covers the true difference (0.0993) in 93.3% of replicates (the nominal level is 95%; with 150 replicates the standard error is about 0.02). Its mean width is 0.1359 and it excludes zero in 78.7% of replicates, so it detects that B is worse that often.
- The independent version covers 100% of the time with a mean width of 0.3708 (2.73 times wider) and never excludes zero. Coverage of 100% is not a virtue: the interval is too wide to say anything.
- Generic example: for centroid distance to the truth centroid, the difference B minus A is 0.2898 with a paired 95% interval of 0.1103 to 0.417.
- When the two losses are independent the two intervals are about the same width; the tests check this.

## Use it on your own predictions
    from tool import paired_bootstrap_ci, paired_bootstrap_metric
    diff, (lo, hi) = paired_bootstrap_ci(loss_a, loss_b, rng, n_boot=2000)   # per-truth-cell losses
    diff, (lo, hi) = paired_bootstrap_metric(lambda ix: score(pred_a, truth[ix]),
                                             lambda ix: score(pred_b, truth[ix]), n_truth, rng)
Use the second form for metrics that need the whole sample (distances between distributions, correlations). Resample the unit that was replicated: if truth cells come from a few specimens, resample specimens (item 147).

## Limits
- It captures truth-sampling noise only. The predictions are held fixed; run-to-run variation of a method needs the seed-level analysis in item 150.
- Cells are resampled as independent. Cells within a specimen are not, so intervals are too narrow for specimen-level questions.
- The percentile bootstrap can be biased for non-smooth or biased metrics. Coverage here was 93.3%, a little below nominal.
- The KDE loss is a stand-in for a per-cell loss, not a challenge metric.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
