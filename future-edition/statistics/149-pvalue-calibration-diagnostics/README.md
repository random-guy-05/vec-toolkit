# Toolkit 149 — Is your test calibrated? Diagnostics for a vector of null p-values

**Area:** Statistics and experimental design · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Before trusting a DE pipeline or a custom test, run it on data where nothing changed (label shuffles, split halves of one condition) and look at the p-values. They should be uniform. This item reports the genomic-control inflation factor, a Kolmogorov–Smirnov test against Uniform(0, 1), observed-over-expected tail ratios and quantile points, and a one-word verdict, and demonstrates each on a generator with a known fault.

## Why it matters for the next edition
Every DE-based number in the challenge depends on its p-values being calibrated: a rank test on zero-heavy data (item 141), cell-level tests on pooled specimens (item 147), a permutation test with too few shuffles (item 148). A participant or organiser who builds a local scorer can check it on shuffled labels in a few seconds. Inflated p-values create false DE genes, deflated ones hide real genes, and a discrete p-value with a coarse floor can never pass a BH threshold over many genes.

## What the tool does
`calibration_report(p)` returns:
- `lambda_gc`: the median of `z^2` implied by the two-sided p-values (`z = norm_ppf(p/2)`) divided by the null median of a chi-square with 1 degree of freedom, 0.4549. It is 1 for uniform p, above 1 for too many small p-values, below 1 for too few.
- `ks_d`, `ks_p`: the one-sample KS statistic against Uniform(0, 1) and its p-value (Kolmogorov distribution with Stephens' small-n correction).
- `observed_over_expected_tail`: the share of p-values at or below 0.05, 0.01 and 0.001, divided by that threshold.
- `quantiles`: p-value quantiles at 0.5, 0.1, 0.01 and 0.001.
- `verdict`: inflated if `lambda_gc > 1.1`, deflated if `< 0.9`, else non-uniform if `ks_p < 0.001`, else calibrated. This is a heuristic summary of the other numbers.

`norm_ppf` is Acklam's approximation with one refinement step, in NumPy only.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/statistics/149-pvalue-calibration-diagnostics/tool.py --seed 7

## Reference output (seed 7)
    {
      "calibrated_null": {
        "lambda_gc": 1.0146,
        "ks_d": 0.01,
        "ks_p": 0.693102,
        "observed_over_expected_tail": {
          "0.05": 1.048,
          "0.01": 0.82,
          "0.001": 0.8
        },
        "quantiles": {
          "0.5": 0.4969,
          "0.1": 0.10158,
          "0.01": 0.01118,
          "0.001": 0.00141
        },
        "verdict": "calibrated"
      },
      "inflated_sd_1.4": {
        "lambda_gc": 1.9726,
        "ks_d": 0.1602,
        "ks_p": 0.0,
        "observed_over_expected_tail": {
          "0.05": 3.1,
          "0.01": 5.8,
          "0.001": 18.4
        },
        "quantiles": {
          "0.5": 0.34348,
          "0.1": 0.02475,
          "0.01": 0.00033,
          "0.001": 1e-05
        },
        "verdict": "inflated"
      },
      "deflated_sd_0.7": {
        "lambda_gc": 0.481,
        "ks_d": 0.1764,
        "ks_p": 0.0,
        "observed_over_expected_tail": {
          "0.05": 0.124,
          "0.01": 0.0,
          "0.001": 0.0
        },
        "quantiles": {
          "0.5": 0.63994,
          "0.1": 0.24923,
          "0.01": 0.06306,
          "0.001": 0.02363
        },
        "verdict": "deflated"
      },
      "discrete_perm_B19": {
        "lambda_gc": 0.7854,
        "ks_d": 0.063,
        "ks_p": 0.0,
        "observed_over_expected_tail": {
          "0.05": 1.0,
          "0.01": 0.0,
          "0.001": 0.0
        },
        "quantiles": {
          "0.5": 0.55,
          "0.1": 0.1,
          "0.01": 0.05,
          "0.001": 0.05
        },
        "verdict": "deflated"
      },
      "null_plus_5pct_signal": {
        "lambda_gc": 1.133,
        "ks_d": 0.0424,
        "ks_p": 0.0,
        "observed_over_expected_tail": {
          "0.05": 1.836,
          "0.01": 3.9,
          "0.001": 15.8
        },
        "quantiles": {
          "0.5": 0.4728,
          "0.1": 0.0593,
          "0.01": 0.00023,
          "0.001": 1e-05
        },
        "verdict": "inflated"
      }
    }

## Reading the result
Each generator makes 5000 p-values.
- `calibrated_null`: `lambda_gc` 1.0146, KS p 0.69, tail ratios 1.048, 0.82 and 0.8, verdict calibrated. The ratios at 0.01 and 0.001 rest on 50 and 5 expected hits, so values like 0.8 are noise.
- `inflated_sd_1.4`: test statistics with 1.4 times the nominal sd. `lambda_gc` is 1.9726, close to `1.4^2 = 1.96`, the tail ratio at 0.001 is 18.4, and the verdict is inflated.
- `deflated_sd_0.7`: `lambda_gc` 0.481 (close to `0.7^2 = 0.49`) and no p-values at or below 0.01.
- `discrete_perm_B19`: valid p-values from 19 permutations, which can only take the values 0.05, 0.10, ..., 1. The tail ratio at 0.05 is exactly 1.0, so the test is valid, yet `lambda_gc` is 0.7854, the KS test rejects, and the verdict says deflated. The p-value floor of 0.05 means nothing here can survive BH over many genes. Read the tail ratios and quantiles, not only the verdict.
- `null_plus_5pct_signal`: 5% of genes shifted by 3 standard deviations. `lambda_gc` is only 1.133 but the tail ratio at 0.001 is 15.8. The verdict says inflated: a real signal and a miscalibrated test look the same here, which is why the input must come from data where the null is true.

## Use it on your own predictions
    from tool import calibration_report, lambda_gc, ks_uniform
    rep = calibration_report(p_null)       # p_null: p-values from shuffled labels or split halves
Generate `p_null` by running your whole pipeline (normalisation, test, aggregation) on data with randomly assigned labels, ideally many times, and pool the p-values. Calibrate the pipeline before the effect-size threshold is applied.

## Limits
- `lambda_gc` uses the median, so it ignores the tails. A test can be well calibrated near the middle and miscalibrated at p < 0.001. Use the tail ratios for that.
- The KS test assumes independent p-values. Correlated genes make p-values from one dataset dependent, and the KS p is then too small.
- The thresholds 0.9 and 1.1 are conventions, not tests.
- `ks_p` is rounded to six decimals; 0.0 means below 5e-7.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
