# Methods Kit 102 — Zero inflation: a likelihood-ratio test of ZINB against NB

**Area:** generative · **Kind:** build · **Runtime:** ~6 s · **Dependencies:** NumPy

Single-cell and spot-based counts contain many zeros, and a common question is whether a gene needs a zero-inflation term. This item fits a zero-inflated negative binomial (ZINB) by EM, compares it with the plain NB by a likelihood-ratio test, and uses the correct boundary null distribution. The point is to tell "many zeros because the mean is low" from "more zeros than any NB can give".

**Background:** Zero-inflated count models (Lambert, Technometrics 1992) and the likelihood-ratio test for a parameter on the boundary (Self & Liang, JASA 1987). This is a minimal NumPy implementation of those ideas; it is not the model of any single-cell package.

## Where it helps
- Deciding whether a generative model (simulator, VAE decoder, mixture) needs a dropout term at all. For many droplet datasets the NB alone is enough.
- Imaging-based spatial panels with low per-cell counts: checking whether a gene is truly absent in some cells or just sparsely detected.
- Any dataset where a fraction of cells are technical failures that read zero for a whole gene set; a per-gene test shows whether inflation exists.

## How it works
- NB: x_i ~ NB(s_i m, theta). ZINB: with probability pi the count is a structural zero; otherwise NB. P(0) = pi + (1 - pi) NB(0).
- EM: E-step, for zeros the responsibility of the structural zero is z_i = pi / (pi + (1 - pi) NB(0)); M-step, pi = mean z and a weighted NB fit with weights 1 - z (the weighted fitter from item 101).
- LRT = 2 (l_ZINB - l_NB). pi = 0 lies on the boundary of [0, 1), so under the null the statistic is 0 with probability one half and chi-square with 1 degree of freedom otherwise. The p-value is 0.5 P(chi2_1 > LRT), which equals 0.5 erfc(sqrt(LRT / 2)). Using the plain chi2_1 would make the test conservative.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generative/102-zinb-vs-nb-lrt/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "102-zinb-vs-nb-lrt",
      "seed": 7,
      "cells": 300,
      "zero_rich_nb_gene": {
        "observed_zero_fraction": 0.72,
        "nb_expected_zero_fraction": 0.722,
        "fitted_pi": 0.049,
        "lrt": 0.0,
        "p": 0.494
      },
      "inflated_gene": {
        "true_pi": 0.3,
        "observed_zero_fraction": 0.417,
        "fitted_pi": 0.372,
        "lrt": 40.11,
        "p": 1.2e-10
      },
      "calibration": {
        "null_genes": 60,
        "fraction_p_below_0.05": 0.017,
        "fraction_p_below_0.20": 0.1
      },
      "power_pi_0.15": {
        "genes": 20,
        "fraction_p_below_0.05": 0.75
      }
    }

</details>

## Reading the result
- `zero_rich_nb_gene`: 72% of cells read zero, which looks like dropout, but a plain NB with a small size already predicts 72.2% zeros. The statistic is 0.0 and p = 0.494, so no inflation term is justified. The fitted pi of 0.049 is just the EM start value hardly moving: pi is weakly identified here, which is why the test, not the fitted pi, is the thing to read.
- `inflated_gene`: a planted 30% structural-zero fraction gives an observed zero fraction of 0.417, a fitted pi of 0.372 (sampling error with 300 cells and size factors) and LRT 40.1, p about 1e-10.
- `calibration`: over 60 genes simulated without inflation, 1.7% have p below 0.05 and 10% below 0.20. Both are below the nominal level, so the test is conservative with this EM budget, which is the safe direction for a screen.
- `power_pi_0.15`: with a smaller inflation of 0.15 at mean 3, 75% of 20 genes are detected at p < 0.05.

## Use it in your own project
`lrt_zinb_vs_nb(x, s)` takes counts `x` of shape (cells,) and size factors `s`, and returns the NB fit, the ZINB fit, the statistic and p. Loop over genes and correct p-values for the number of genes tested. Use it within one cell type or one specimen group; a mixture of cell types looks like zero inflation for markers. For large panels use a vectorised implementation (for example glmmTMB or pscl in R).

## Limits
- One constant pi per gene; it does not depend on the mean or on covariates.
- Zero inflation and a very small NB size are hard to separate when the mean is low and cell numbers are small.
- The EM converges to a local maximum, started at the NB fit with pi = 0.05, and is slow when pi is near zero. It stops after 80 iterations, which makes the test slightly conservative.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
