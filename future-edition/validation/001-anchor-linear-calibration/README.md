# Toolkit 001 — Calibrating a local proxy score onto board scores with leave-one-out error

**Area:** Local validation and score prediction · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A team builds a local scorer, but its numbers are not on the board's scale. If a few files have known board scores ("anchors"), the proxy can be mapped onto the board scale with a line per metric. The open question is how wrong that map will be for a new file. This item fits the line and reports the leave-one-out (LOO) error, which is the honest answer to that question.

## Why it matters for the next edition
Every task type (temporal scRNA, 3D MERFISH heart and embryo interpolation/extrapolation, perturbation) has several metrics, and the board gives only a limited number of scored submissions. A participant who can predict a file's board score within a known error can spend those submissions on the files that matter. Per-metric skill scores run from 50 (floor) to 100 (split-half ceiling), so each metric has its own offset and slope against a local proxy.

## What the tool does
For each metric, with proxy `x` and board score `y` on `n` anchors:

1. Fit `y = a + b x` by least squares.
2. LOO prediction for anchor `i`: refit without `i`, predict `i`. `loo_mae` is the mean absolute LOO error. The closed form `e_i / (1 - h_ii)` (PRESS) gives the same residuals and is included as a check.
3. Report `raw_mae` (using the proxy as if it were the board score), `in_sample_mae`, `loo_mae` and the worst LOO error.

The CLI simulates four metrics whose proxies are `a + b * real + file-specific mismatch`, uses 8 anchors, and predicts 3 held-out candidate files. Illustrative only: no official metric is implemented here (see veckit, github.com/aristoteleo/veckit, for the official definitions).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/validation/001-anchor-linear-calibration/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_anchors": 8,
      "metrics": {
        "de_score": {
          "n_anchors": 8,
          "intercept": -60.7049,
          "slope": 1.9212,
          "raw_mae": 5.1182,
          "in_sample_mae": 1.5695,
          "loo_mae": 2.0939,
          "loo_max_abs_error": 3.4833,
          "candidate_abs_error_mean": 1.6642,
          "candidate_raw_abs_error_mean": 3.7373
        },
        "mmd": {
          "n_anchors": 8,
          "intercept": 16.5243,
          "slope": 0.7216,
          "raw_mae": 4.2978,
          "in_sample_mae": 1.1101,
          "loo_mae": 1.6602,
          "loo_max_abs_error": 3.779,
          "candidate_abs_error_mean": 0.8764,
          "candidate_raw_abs_error_mean": 3.4802
        },
        "variogram": {
          "n_anchors": 8,
          "intercept": -15.6978,
          "slope": 1.2565,
          "raw_mae": 2.1609,
          "in_sample_mae": 0.6939,
          "loo_mae": 0.9597,
          "loo_max_abs_error": 1.7737,
          "candidate_abs_error_mean": 0.9821,
          "candidate_raw_abs_error_mean": 1.6008
        },
        "neighbourhood": {
          "n_anchors": 8,
          "intercept": -129.5217,
          "slope": 2.8704,
          "raw_mae": 5.3651,
          "in_sample_mae": 1.0674,
          "loo_mae": 1.4156,
          "loo_max_abs_error": 4.1873,
          "candidate_abs_error_mean": 1.0253,
          "candidate_raw_abs_error_mean": 7.9439
        }
      }
    }

## Reading the result
- The raw proxy is far off the board scale: `raw_mae` is 5.12 (de_score), 4.30 (mmd), 2.16 (variogram) and 5.37 (neighbourhood). After the per-metric line the LOO error is 2.09, 1.66, 0.96 and 1.42.
- `in_sample_mae` (1.57, 1.11, 0.69, 1.07) is always smaller than `loo_mae`. Quoting the in-sample number would understate the error by a quarter to a third.
- `loo_max_abs_error` is 1.8 to 4.2, about twice the LOO MAE. Plan for the worst anchor, not the average.
- The three held-out candidates have mean absolute errors of 1.66, 0.88, 0.98 and 1.03 points, against 3.74, 3.48, 1.60 and 7.94 for the raw proxy. With only 3 candidates per metric this is a sanity check, not a second estimate of the error.
- The fitted slopes (1.92, 0.72, 1.26, 2.87) differ strongly between metrics, which is why one shared correction would not work.

## Use it on your own predictions
    from tool import calibrate, loo_predictions, press_residuals, fit_linear
    cal = calibrate(x_anchor, y_anchor, x_new=None)   # x = local proxy, y = real board score, >= 3 anchors
    # dict: n_anchors, intercept, slope, raw_mae, in_sample_mae, loo_mae, loo_max_abs_error, predictions (if x_new)
    loo = loo_predictions(x, y)     # explicit LOO refits
    res = press_residuals(x, y)     # closed form; equals y - loo
Run `calibrate` once per metric, with the anchors' proxy values for that metric and their exact board values. Quote `loo_mae` and `loo_max_abs_error`, not `in_sample_mae`.

## Limits
- Only a straight line. If the proxy saturates, see item 002.
- LOO error assumes the new file resembles the anchors. A file outside the anchor range, or built differently, can be wrong by far more.
- The mismatch is simulated as Gaussian and independent per file. Real proxy errors are often shared between files from the same family.
- Needs board scores that are exactly known for the anchors; approximate anchors add their own error.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
