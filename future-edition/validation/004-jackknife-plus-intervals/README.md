# Toolkit 004 — Jackknife+ prediction intervals for a calibrated score

**Area:** Local validation and score prediction · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

With 5 to 10 anchors, the residuals of a fitted line are smaller than the error on a new file, so an interval built from in-sample residuals is too narrow. This item builds a jackknife+ interval from the LOO fits, checks its coverage by simulation against the naive interval, and writes a one-paragraph claim that can be pasted into a write-up.

## Why it matters for the next edition
A statement like "this file should score 78.6, between 75.9 and 81.5" lets a team decide whether a candidate is worth a scored submission, and whether two candidates differ at all. It also makes validation claims checkable by others.

## What the tool does
For a new proxy value `x_new`, with anchors `(x_i, y_i)` and `n` anchors:
- For each `i`, fit without `i`, compute `r_i = |y_i - mu_{-i}(x_i)|` and the prediction `mu_{-i}(x_new)`.
- Lower end: the `floor(alpha (n+1))`-th smallest of `mu_{-i}(x_new) - r_i`. Upper end: the `ceil((1-alpha)(n+1))`-th smallest of `mu_{-i}(x_new) + r_i`.
- `guarantee_valid` is False when `n` is too small for those ranks to exist; the ends are then clamped and the guarantee does not hold.
- Theory (Barber, Candes, Ramdas, Tibshirani 2021) gives coverage of at least `1 - 2 alpha` under exchangeability.
- `naive_interval`: the point prediction plus or minus the `1 - alpha` quantile of in-sample absolute residuals.
- `claim_report` returns LOO MAE, LOO max error, the interval, and a text claim.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/validation/004-jackknife-plus-intervals/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "coverage": [
        {
          "n_anchors": 6,
          "nominal": 0.8,
          "coverage_jackknife_plus": 0.86,
          "coverage_naive": 0.56,
          "mean_width_jackknife_plus": 9.3841,
          "mean_width_naive": 3.8062
        },
        {
          "n_anchors": 8,
          "nominal": 0.8,
          "coverage_jackknife_plus": 0.9,
          "coverage_naive": 0.61,
          "mean_width_jackknife_plus": 8.8558,
          "mean_width_naive": 4.2115
        },
        {
          "n_anchors": 12,
          "nominal": 0.8,
          "coverage_jackknife_plus": 0.8475,
          "coverage_naive": 0.6925,
          "mean_width_jackknife_plus": 6.4444,
          "mean_width_naive": 4.3104
        }
      ],
      "example": {
        "loo_mae": 0.894,
        "loo_max": 2.6956,
        "interval": {
          "point": 78.6236,
          "lo": 75.8739,
          "hi": 81.4646,
          "guarantee_valid": true
        },
        "claim": "Linear calibration on 8 exactly known anchors; LOO MAE 0.89, LOO max error 2.70. Predicted real score 78.62, 80% jackknife+ interval [75.87, 81.46] (theory guarantees >= 60% coverage if anchors and file are exchangeable; simulated coverage 90%). Not valid for a file unlike every anchor.",
        "hidden_true_score": 77.8033
      }
    }

## Reading the result
- Nominal coverage is 0.80. The naive interval covers 0.56 (6 anchors), 0.61 (8) and 0.69 (12). Jackknife+ covers 0.86, 0.90 and 0.85, so it is conservative here, as the method is allowed to be.
- The price is width: jackknife+ intervals are 9.38, 8.86 and 6.44 wide, against 3.81, 4.21 and 4.31 for the naive ones. Width shrinks quickly with more anchors, the naive width does not.
- In the single example (8 anchors): LOO MAE 0.89, max 2.70, point 78.62, interval [75.87, 81.46], and the hidden true score 77.80 falls inside. One hit is not evidence; the coverage table is.
- The claim text states the weaker theoretical guarantee (60%) alongside the simulated coverage (90%) and the sentence "Not valid for a file unlike every anchor".

## Use it on your own predictions
    from tool import jackknife_plus, naive_interval, claim_report
    iv = jackknife_plus(x_anchor, y_anchor, x_new, alpha=0.2)   # dict: point, lo, hi, guarantee_valid
    rep = claim_report(x_anchor, y_anchor, x_new, alpha=0.2, simulated_coverage=None)
    print(rep["claim"])
`x_new` is a single proxy value. Check `guarantee_valid` before quoting the interval as guaranteed.

## Limits
- One metric, one straight line, Gaussian simulated errors with constant variance.
- The guarantee needs the new file to be exchangeable with the anchors. A file built differently from all anchors breaks it, and then neither interval is reliable.
- With very few anchors the interval is wide; that is the honest result, not a flaw.
- The simulated coverage uses 400 draws, so its own error is a few percentage points.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
