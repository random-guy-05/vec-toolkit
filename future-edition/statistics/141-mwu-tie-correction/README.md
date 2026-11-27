# Toolkit 141 — Mann–Whitney U on zero-heavy expression needs the tie-corrected variance

**Area:** Statistics and experimental design · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Single-cell expression is mostly exact zeros, so a gene's pooled values fall into a few huge tie groups. The textbook normal approximation to the Mann–Whitney U test ignores ties and uses a variance that is too large, so the test rejects far less often than its nominal level. This item implements the tie-corrected variance from scratch, checks it against exhaustive enumeration of relabellings, and measures how much type I error and power the uncorrected version throws away.

## Why it matters for the next edition
The challenge's differential-expression metrics rank genes with a Mann–Whitney U test followed by Benjamini–Hochberg. For perturbation tasks and for stage-to-stage DE in the temporal scRNA and MERFISH tasks, most genes are lowly expressed and mostly zero. Anyone who builds a local scorer, a power calculation or a DE-based proxy has to use the same tie handling as the real test, or the number of genes that pass will be off by a large factor. If an organiser's reference implementation does not correct for ties, the DE gene lists are shorter than they should be, and this item shows by how much on a typical zero-heavy gene.

## What the tool does
With `n = n1 + n2` pooled values and tie groups of sizes `t_k`, the null mean of U is `n1 n2 / 2` and the permutation variance of U (given the observed tie pattern) is

    Var(U) = n1 n2 / 12 * [ (n + 1) - sum_k (t_k^3 - t_k) / (n (n - 1)) ]

The no-ties formula is the same expression without the sum. `rankdata` returns average ranks and the tie-group sizes; `mann_whitney_u` returns U, the AUC `U/(n1 n2) = P(X>Y) + 0.5 P(X=Y)`, a z score (with continuity correction) and a two-sided normal p-value; `exact_permutation_u` enumerates all `C(n, n1)` relabellings of a small sample and returns the true permutation mean, variance and exact p.

The simulation draws log1p of `Poisson(0.8)` counts masked by a detection probability, 60 cells per group and 1500 replicates. Type I error uses equal detection (0.3 vs 0.3). Power uses detection 0.3 vs 0.5.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/statistics/141-mwu-tie-correction/tool.py --seed 7

## Reference output (seed 7)
    {
      "setting": {
        "cells_per_group": 60,
        "replicates": 1500,
        "alpha": 0.05
      },
      "mean_zero_fraction": 0.8349,
      "type1_error": {
        "tie_corrected": 0.0447,
        "naive": 0.0027
      },
      "power_detection_0.3_vs_0.5": {
        "tie_corrected": 0.3233,
        "naive": 0.11
      },
      "small_sample_exact_check": {
        "x": [
          0.0,
          0.0,
          0.0,
          1.0986,
          1.3863,
          0.6931,
          0.0
        ],
        "y": [
          0.0,
          0.6931,
          0.0,
          0.0,
          0.0,
          0.0,
          0.6931
        ],
        "permutation_var_u": 44.5577,
        "tie_corrected_var_u": 44.5577,
        "naive_var_u": 61.25,
        "exact_p": 0.486,
        "tie_corrected_normal_p": 0.4538,
        "naive_normal_p": 0.5229
      }
    }

## Reading the result
- The simulated genes are 83.5% zeros (`mean_zero_fraction` 0.8349). At nominal 5%, the tie-corrected test rejects 4.5% of null genes (`type1_error.tie_corrected` 0.0447); the uncorrected version rejects 0.27% (`naive` 0.0027). The uncorrected test is not "safer": its p-values are not uniform, and it detects far fewer true changes (next bullet).
- Power for detection 0.3 vs 0.5 is 32.3% with the correction and 11.0% without it, about three times lower.
- In the 7 vs 7 example, `permutation_var_u` equals `tie_corrected_var_u` (44.5577), which is the identity the tests check across seeds. The naive variance is 61.25. The exact permutation p is 0.486, the tie-corrected normal p is 0.4538 and the naive normal p is 0.5229. At this tiny size the normal approximation is still off from the exact p, but the corrected one is closer.
- Rejection rates here are Monte Carlo estimates from 1500 replicates, so the standard error of a rate near 0.05 is about 0.006.

## Use it on your own predictions
    from tool import mann_whitney_u, exact_permutation_u
    res = mann_whitney_u(x, y, tie_correction=True, continuity=True)   # x, y: 1-D arrays of one gene's values
    res["u"], res["auc"], res["z"], res["p"], res["var"]
    exact = exact_permutation_u(x, y)   # only for small samples (<= 200000 relabellings)
Loop over genes to build a p-value vector, then adjust it (see item 143). This is an illustrative reimplementation of the test's normal approximation; check veckit for the official definition, which may differ in continuity correction, exact-test switching or handling of all-tied genes.

## Limits
- The correction makes the normal approximation use the right variance. It does not make the approximation exact when one group has very few cells or when almost all values are tied; use `exact_permutation_u` to check those cases.
- The simulation treats cells as independent. Cells from the same specimen are not, which is a separate problem (see item 147).
- Rejection rates are for one mixture of zeros and small counts. Other detection rates and depths will move the numbers, not the direction.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
