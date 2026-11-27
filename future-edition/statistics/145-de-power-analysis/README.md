# Toolkit 145 — How many cells does a "MWU + BH + mean-shift" DE rule need to call a real fold change?

**Area:** Statistics and experimental design · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A DE rule that combines a rank test, BH and a minimum mean difference on the log1p scale has a power that depends on cells per group, baseline expression and the true effect. For lowly expressed genes the mean threshold alone can make a real two-fold change uncallable at any sample size. This item simulates count data and tabulates power and false-call rate against cells per group.

## Why it matters for the next edition
When you plan how many cells a predicted perturbed or extrapolated embryo needs, or how many cells an organiser should require in a truth set, the question is "how many cells until a real change is called". The answer is not a single number. A two-fold change in a mid-expressed gene is called with about 50 cells per group. The same fold change in a gene with mean count 0.2 is not called with 400, and no number of cells will fix that, because the log1p mean difference is smaller than the threshold.

## What the tool does
`simulate_expression` draws gamma-Poisson (negative binomial) counts with a lognormal size factor and returns `log1p(count / size)`. The count mean is `size * mu * 2^log2fc` and the variance is `m + dispersion * m^2` (dispersion 0.5). `expected_delta(mu, log2fc)` is the population mean difference on the log1p scale by Monte Carlo, which is the quantity the threshold acts on.

`de_power(rng, n_cells, mu, log2fc, ...)` builds a panel of 48 null and 12 DE genes, runs the tie-corrected rank test per gene, applies BH over all 60 and keeps genes with `|mean diff| >= 0.25` and `q < 0.05`. It returns the fraction of DE genes called (`power`) and of null genes called (`null_call_rate`) over 10 replicates.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/statistics/145-de-power-analysis/tool.py --seed 7

## Reference output (seed 7)
    {
      "rule": "BH(MWU) q < 0.05 AND |mean log1p diff| >= 0.25",
      "panel": "48 null + 12 DE genes per replicate, 10 replicates per cell",
      "cells_per_group": [
        25,
        50,
        100,
        200,
        400
      ],
      "settings": {
        "mid_expr_lfc1": {
          "mean_count": 5.0,
          "log2fc": 1.0,
          "expected_delta_log1p": 0.5911,
          "power": [
            0.3917,
            0.9417,
            1.0,
            1.0,
            1.0
          ],
          "null_call_rate": [
            0.0062,
            0.0146,
            0.0104,
            0.0,
            0.0
          ]
        },
        "mid_expr_lfc0.5": {
          "mean_count": 5.0,
          "log2fc": 0.5,
          "expected_delta_log1p": 0.2861,
          "power": [
            0.0417,
            0.0833,
            0.475,
            0.7167,
            0.7833
          ],
          "null_call_rate": [
            0.0,
            0.0,
            0.0042,
            0.0042,
            0.0
          ]
        },
        "low_expr_lfc1": {
          "mean_count": 0.2,
          "log2fc": 1.0,
          "expected_delta_log1p": 0.1144,
          "power": [
            0.0167,
            0.0,
            0.0083,
            0.0,
            0.0
          ],
          "null_call_rate": [
            0.0,
            0.0,
            0.0,
            0.0,
            0.0
          ]
        }
      }
    }

## Reading the result
- Mean count 5, log2 fold change 1 (expected log1p delta 0.5911): power is 0.39 at 25 cells per group, 0.94 at 50 and 1.0 from 100 on.
- Mean count 5, log2 fold change 0.5 (expected delta 0.2861, just above the 0.25 threshold): power is 0.04, 0.08, 0.475, 0.717 and 0.783 at 25, 50, 100, 200 and 400 cells. It keeps rising slowly, because the observed mean difference scatters around 0.286 and must land above 0.25. With 400 cells it still misses about one in five real genes. A true delta close to the threshold needs many more cells than the rank test alone would suggest.
- Mean count 0.2, log2 fold change 1 (expected delta 0.1144, below the threshold): power is 0 or close to it at every size (at most 0.0167, one or two gene-calls out of 120). More cells do not help, since the true delta is below the cutoff.
- The null call rate stays at or below 0.015 in every cell, as expected from the BH control plus the threshold.
- Each power value comes from 10 replicates times 12 DE genes, so the standard error is up to about 0.045; read the pattern, not the third decimal.

## Use it on your own predictions
    from tool import de_power, expected_delta
    rng = np.random.default_rng(0)
    expected_delta(mu=1.0, log2fc=0.7)                      # does the true delta clear the threshold?
    de_power(rng, n_cells=150, mu=1.0, log2fc=0.7)           # {"power": ..., "null_call_rate": ...}
Replace `simulate_expression` with a resampler of your own reference cells to get power for your own genes. This is an illustrative rule in the style of the challenge's DE metric; check veckit for the official definition (log transform, normalisation and threshold units).

## Limits
- Counts follow a negative binomial with one dispersion for all genes and independent cells. Real data have gene-specific dispersion, batch effects and cells nested in specimens (item 147).
- The panel is 20% DE. BH power depends on the DE fraction.
- Normalisation is idealised: the size factor is known exactly.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
