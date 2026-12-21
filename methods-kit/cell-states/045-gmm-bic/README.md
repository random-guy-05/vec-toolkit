# Methods Kit 045 — Gaussian mixture models for cell states with BIC

**Area:** Clustering and annotation · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

This example fits Gaussian mixtures with spherical, diagonal and full covariance. The BIC scan shows how the chosen number of components depends on covariance assumptions.

**Background:** Mixture fitting by EM, Dempster, Laird & Rubin, JRSS B 1977. BIC, Schwarz, Annals of Statistics 1978. This example implements the core ideas in NumPy.

## Where it helps

Explore probabilistic state memberships in a reduced-dimensional embedding when populations overlap and have different shapes.

## How it works

EM alternates posterior memberships and weighted parameter updates. BIC is the negative twice log likelihood plus the free parameter count multiplied by log(number of cells). Fit multiple restarts at each candidate k.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/cell-states/045-gmm-bic/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "045-gmm-bic",
      "seed": 7,
      "planted_k": 3,
      "n_cells": 300,
      "gaussian_states": {
        "spherical": {
          "BIC_by_k": {
            "1": 9139.1,
            "2": 7916.9,
            "3": 6621.9,
            "4": 6609.9,
            "5": 6602.6,
            "6": 6471.7
          },
          "best_k_by_BIC": 6,
          "best_k_by_AIC": 6
        },
        "diag": {
          "BIC_by_k": {
            "1": 8508.9,
            "2": 7676.2,
            "3": 6571.1,
            "4": 6553.3,
            "5": 6542.3,
            "6": 6457.8
          },
          "best_k_by_BIC": 6,
          "best_k_by_AIC": 6
        },
        "full": {
          "BIC_by_k": {
            "1": 7412.5,
            "2": 6503.0,
            "3": 5086.9,
            "4": 5177.9,
            "5": 5239.7,
            "6": 5308.2
          },
          "best_k_by_BIC": 3,
          "best_k_by_AIC": 6
        }
      },
      "full_cov_k3": {
        "ARI_vs_planted": 1.0,
        "mean_max_posterior": 1.0,
        "EM_loglik_monotone": true
      },
      "lognormal_single_population": {
        "true_states": 1,
        "best_k_by_BIC": 6
      }
    }

</details>

## Reading the result

Full covariance BIC recovers the three elliptical groups. Restricted covariance can over-split them, and BIC uses several Gaussians to approximate the one skewed population.

## Use it in your own project

Call `fit_gmm(X, k, cov="full", rng=rng)` on a cells-by-features matrix or use `scan_k(X, ks, cov, seed)`. See scikit-learn GaussianMixture for extra regularisation and diagnostics.

## Limits

Components can approximate a distribution without representing a distinct state. Full covariance needs enough samples per component and stable covariance estimates.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
