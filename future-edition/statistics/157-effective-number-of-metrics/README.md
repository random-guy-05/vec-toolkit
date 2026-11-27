# Toolkit 157 — How many independent tests are seven correlated metrics? The effective number of tests

**Area:** Statistics and experimental design · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Asking "did my change improve any of the per-metric scores?" is a multiple-testing question. Bonferroni over all metrics overcorrects when the metrics move together. The effective number of independent tests, computed from the eigenvalues of the metric correlation matrix, gives a Šidák correction that is much closer to exact. This item implements the Nyholt and Li–Ji estimators and checks them against a Monte Carlo reference on a correlation matrix with known structure.

## Why it matters for the next edition
The challenge scores a prediction with several metrics (the demo labels seven of them: DE, direction, MMD, variogram, d2, Dice and neighbourhood), and participants compare variants of a method on each. Reading seven comparisons and reporting the one that improved is a forking-paths problem (item 155). How strict to be depends on how correlated the metrics are, and a first approximation to that is an effective number of tests between 1 and 7.

## What the tool does
For a correlation matrix with eigenvalues `lambda_1..lambda_M`:

    Nyholt (2004):  M_eff = 1 + (M - 1) (1 - Var(lambda) / M)            (Var with ddof = 1)
    Li and Ji (2005):  M_eff = sum_i [ 1(|lambda_i| >= 1) + (|lambda_i| - floor|lambda_i|) ]

The corrected per-test level is the Šidák `alpha_1 = 1 - (1 - alpha)^(1/M_eff)`, and the two-sided z threshold is `z_upper(alpha_1 / 2)`. The exact reference, `maxz_threshold`, draws `z ~ N(0, corr)` and takes the `1 - alpha` quantile of `max |z|`.

The correlation matrix is invented, not measured: `two_factor_corr` makes three "expression" metrics loading 0.85 on one factor and four "geometry" metrics loading 0.75 on another, with the factors correlated at 0.3.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/statistics/157-effective-number-of-metrics/tool.py --seed 7

## Reference output (seed 7)
    {
      "metrics": [
        "de",
        "direction",
        "mmd",
        "variogram",
        "d2",
        "dice",
        "neighbourhood"
      ],
      "mean_offdiag_corr": 0.3732,
      "eigenvalues": [
        3.2398,
        1.8927,
        0.4375,
        0.4375,
        0.4375,
        0.2775,
        0.2775
      ],
      "meff_nyholt": 5.8848,
      "meff_li_ji": 5.0,
      "z_thresholds": {
        "uncorrected": 1.96,
        "bonferroni_7": 2.6901,
        "sidak_meff_nyholt": 2.6245,
        "sidak_meff_li_ji": 2.5688,
        "exact_maxz": 2.6238
      },
      "fwer_at_threshold": {
        "uncorrected": 0.2355,
        "bonferroni_7": 0.0401,
        "sidak_meff_nyholt": 0.0479,
        "sidak_meff_li_ji": 0.0561,
        "exact_maxz": 0.048
      },
      "meff_from_12_noisy_score_vectors": {
        "nyholt": 5.6543,
        "li_ji": 5.0
      }
    }

## Reading the result
- The mean off-diagonal correlation is 0.3732 and the largest eigenvalue is 3.24, so the seven metrics behave like fewer than seven tests: `meff_nyholt` is 5.8848 and `meff_li_ji` is 5.0.
- The exact two-sided threshold for max |z| is 2.6238. Bonferroni over 7 gives 2.6901, Šidák with the Nyholt `M_eff` gives 2.6245 (almost the exact value) and Šidák with the Li–Ji `M_eff` gives 2.5688.
- Family-wise error at those thresholds (100,000 simulated draws): uncorrected 0.2355, Bonferroni 0.0401, Nyholt 0.0479, exact 0.0480, Li–Ji 0.0561. Bonferroni is too strict by about a fifth; Li–Ji here is above 5%, so it is slightly anti-conservative for this matrix.
- The gain from using `M_eff` over Bonferroni is a z threshold difference of about 0.07 with 7 metrics. It matters more when there are many highly correlated metrics.
- The last field estimates `M_eff` from only 12 simulated score vectors: 5.6543 (Nyholt) and 5.0 (Li–Ji). The correlation matrix itself needs enough runs to be estimated, and few runs add error.

## Use it on your own predictions
    from tool import nyholt_meff, li_ji_meff, sidak_alpha, z_upper, maxz_threshold
    corr = np.corrcoef(score_matrix, rowvar=False)     # (runs, metrics): scores of many variants or seeds
    m_eff = nyholt_meff(corr)
    alpha_each = sidak_alpha(0.05, m_eff)
    threshold = maxz_threshold(corr, 0.05, np.random.default_rng(0))   # the exact reference
The correlation should be that of the test statistics under the null (for example, differences between two methods across paired seeds), not of the raw scores of one method across stages, which mixes in difficulty.

## Limits
- The correlation matrix here is synthetic. Nothing in this item says how correlated the challenge's real metrics are.
- Assumes jointly normal z statistics. Metric differences with few seeds are not normal; use a permutation max-T (item 155) when that matters.
- `M_eff` formulas are approximations; Li–Ji can fall on either side of exact, as the table shows. Use the Monte Carlo threshold when it is affordable.
- The correlation estimated from a small number of runs is noisy.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
