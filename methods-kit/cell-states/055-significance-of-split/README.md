# Methods Kit 055 — Detecting over-clustering with a significance-of-split test

**Area:** Clustering and annotation · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

A significance-of-split test asks whether two-means finds a stronger partition than expected from one Gaussian population. This example contrasts spherical and covariance-aware null distributions.

**Background:** SigClust, Liu et al., JASA 2008. This example implements the core ideas in NumPy.

## Where it helps

Check whether a split inside an elongated embedding warrants treating its two sides as candidate cell states.

## How it works

Use within-cluster sum of squares divided by total sum of squares as the cluster index. Fit a covariance spectrum, simulate one-Gaussian null datasets, and recluster each with the same procedure. Use the lower tail of the simulated index.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/cell-states/055-significance-of-split/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "055-significance-of-split",
      "seed": 7,
      "cells": 150,
      "genes": 10,
      "monte_carlo_draws": 100,
      "results": {
        "one_spherical_gaussian": {
          "observed_CI": 0.8974,
          "null_CI_median": 0.9024,
          "p_naive_t_test": 3.28e-74,
          "p_sigclust_spherical_null": 0.198,
          "p_sigclust_covariance_null": 0.198
        },
        "one_elongated_gaussian": {
          "observed_CI": 0.5796,
          "null_CI_median": 0.6002,
          "p_naive_t_test": 1.32e-63,
          "p_sigclust_spherical_null": 0.0099,
          "p_sigclust_covariance_null": 0.2079
        },
        "two_populations": {
          "observed_CI": 0.6035,
          "null_CI_median": 0.6998,
          "p_naive_t_test": 1e-172,
          "p_sigclust_spherical_null": 0.0099,
          "p_sigclust_covariance_null": 0.0099
        }
      },
      "closed_form_1d_gaussian_CI": 0.3634
    }

</details>

## Reading the result

An elongated single population crosses the spherical-null cutoff but stays consistent with the covariance-aware null. The two separated populations have unusually small indices under both nulls.

## Use it in your own project

Pass cells by embedding coordinates to `sigclust_pvalue(X, rng, n_sim=100, null="covariance")`. The R package sigclust provides high-dimensional covariance estimation.

## Limits

Rejection identifies departures from the fitted one-Gaussian null. Curved trajectories, heavy tails, and a genuine split can all cause such departures.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
