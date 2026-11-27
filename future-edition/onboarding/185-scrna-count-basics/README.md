# Toolkit 185 — Reading a scRNA counts matrix: depth, detection and where the zeros come from

**Area:** onboarding · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

A single-cell RNA counts matrix is mostly zeros, and cells differ several-fold in total counts. Newcomers often read the zeros as "gene off" and the depth differences as biology. This item shows, on synthetic negative-binomial counts, that genes detected per cell tracks depth and that the zero fraction of each gene is largely predicted by sampling at that gene's mean.

## Why it matters for the next edition
Temporal scRNA and perturbation tasks ask for predicted count matrices. A prediction with the right gene means but the wrong depth distribution or the wrong zero pattern will look different to any distribution-level metric. Knowing what the zeros are lets you generate counts that look like the real thing instead of adding an ad hoc "dropout" step.

## What the tool does
Counts are simulated as `X_cg ~ Poisson(lambda)`, `lambda ~ Gamma(theta, s_c m_g / theta)`, which is a negative binomial (NB) with mean `s_c m_g` and variance `mu + mu^2 / theta`. Then `describe_counts(X)`:
- size factors `s_c = library_c / mean(library)`;
- one global dispersion by the method of moments: `E[X^2] - E[X] = (1 + 1/theta) E[s^2] m^2`, pooled over genes with mean above 0.05;
- predicted zero fraction per gene: Poisson `mean_c exp(-s_c m_g)`, NB `mean_c (1 + s_c m_g / theta)^(-theta)`;
- the mean absolute error of each prediction against the observed zero fraction.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/onboarding/185-scrna-count-basics/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "true_theta": 2.0,
      "n_cells": 2000,
      "n_genes": 400,
      "library_size_quantiles_5_50_95": [
        281.9,
        627.0,
        1480.1
      ],
      "genes_detected_quantiles_5_50_95": [
        113.0,
        168.0,
        234.0
      ],
      "corr_log_library_vs_genes_detected": 0.9698,
      "overall_fraction_zero": 0.5736,
      "fitted_theta": 2.103,
      "zero_fraction_mean_abs_error": {
        "poisson": 0.0412,
        "negative_binomial": 0.0047
      },
      "genes_by_mean": [
        {
          "gene": 311,
          "mean_count": 0.004,
          "observed_zero": 0.997,
          "poisson_pred": 0.997,
          "nb_pred": 0.997
        },
        {
          "gene": 145,
          "mean_count": 0.201,
          "observed_zero": 0.836,
          "poisson_pred": 0.823,
          "nb_pred": 0.831
        },
        {
          "gene": 319,
          "mean_count": 0.536,
          "observed_zero": 0.635,
          "poisson_pred": 0.607,
          "nb_pred": 0.641
        },
        {
          "gene": 220,
          "mean_count": 1.725,
          "observed_zero": 0.33,
          "poisson_pred": 0.239,
          "nb_pred": 0.329
        },
        {
          "gene": 356,
          "mean_count": 40.831,
          "observed_zero": 0.007,
          "poisson_pred": 0.0,
          "nb_pred": 0.004
        }
      ]
    }

## Reading the result
- Library sizes run from 281.9 to 1480.1 counts between the 5th and 95th percentiles. Genes detected per cell (113 to 234) follow depth closely: correlation 0.9698 with log library size.
- 57.4% of entries are zero, and the fitted dispersion is 2.103 (true 2.0).
- Zero fractions: Poisson sampling at each gene's mean is off by 0.0412 on average, NB by 0.0047. The table shows where Poisson fails. For a gene with mean 1.725, 33% of cells are zero; Poisson predicts 23.9% and NB 32.9%. For very rare (mean 0.004) or very common (mean 40.8) genes the models agree.
- In this synthetic data no extra "zero-inflation" is needed: depth plus overdispersion explain the zeros.

## Use it on your own predictions
    from tool import describe_counts
    d = describe_counts(X)     # X: cells x genes integer counts (numpy)
    d["fitted_theta"], d["zero_fraction_mean_abs_error"]
Run it on the training data and on your predicted counts. Similar library quantiles, detection quantiles and per-gene zero fractions are a cheap sanity check.

## Limits
- The data are NB by construction, so NB fitting well here is expected. The lesson is the check, not a claim about every real dataset.
- One global dispersion; real genes have gene-specific dispersion, and real data have ambient RNA, doublets and cell-type mixtures that add overdispersion.
- Size factors from library size are noisy for shallow cells.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
