# Methods Kit 101 — Negative-binomial maximum likelihood per gene, with a moments start

**Area:** generative · **Kind:** build · **Runtime:** ~3 s · **Dependencies:** NumPy

Counts for one gene across cells of one population are over-dispersed relative to a Poisson, and the negative binomial (NB) is the standard fix. This item fits the NB mean and size for one gene with per-cell size factors, from scratch. It starts at the method-of-moments estimate and then runs Newton steps on the exact likelihood, with hand-written digamma and trigamma.

**Background:** Negative-binomial gene-wise dispersion estimation as used in count-based expression models (for example Robinson & Smyth, Bioinformatics 2007; Anders & Huber, Genome Biology 2010). This is a minimal NumPy implementation of the idea, not a copy of any of those packages.

## Where it helps
- Any generative model of counts (simulators, VAE decoders, ZINB tests) needs per-gene sizes that are not wildly off. Rough moments estimates can be far off for sparse genes, and the size is hard to pin down at all when the mean is low.
- scRNA time courses and imaging-based panels: fit one NB per gene and stage to describe how noise changes with developmental time.
- Held-out likelihoods (items 102, 114) compare models only if each model is fitted well.

## How it works
Model: x_i ~ NB(mu_i = s_i m, theta), Var = mu + mu^2 / theta.

- Moments start: m = sum x / sum s, then phi = 1/theta = sum((x - mu)^2 - mu) / sum(mu^2). If phi is not positive the gene looks Poisson and theta starts large.
- For fixed theta the log-likelihood is concave in log m, so Newton steps on log m converge fast: the gradient is sum (x - mu) theta / (theta + mu).
- For theta: dl/dtheta = sum [psi(x + theta) - psi(theta) + log theta + 1 - log(theta + mu) - (x + theta)/(theta + mu)], with the second derivative from trigamma. The step is taken on log theta, damped, and halved until the likelihood does not decrease.
- Weights are supported, so the same fitter is the M-step of a zero-inflated model (item 102).

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generative/101-nb-mle-moments-start/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "101-nb-mle-moments-start",
      "seed": 7,
      "cells": 500,
      "genes": [
        {
          "true_mean": 0.3,
          "true_theta": 0.5,
          "median_abs_log_error_theta_mle": 0.215,
          "median_abs_log_error_theta_moments_start": 0.187,
          "median_abs_log_error_theta_naive_mean_var": 0.153,
          "median_loglik_gain_over_moments": 0.102,
          "median_iterations": 3
        },
        {
          "true_mean": 0.3,
          "true_theta": 5.0,
          "median_abs_log_error_theta_mle": 0.995,
          "median_abs_log_error_theta_moments_start": 0.891,
          "median_abs_log_error_theta_naive_mean_var": 0.99,
          "median_loglik_gain_over_moments": 0.002,
          "median_iterations": 3
        },
        {
          "true_mean": 2.0,
          "true_theta": 0.5,
          "median_abs_log_error_theta_mle": 0.073,
          "median_abs_log_error_theta_moments_start": 0.139,
          "median_abs_log_error_theta_naive_mean_var": 0.116,
          "median_loglik_gain_over_moments": 0.41,
          "median_iterations": 3
        },
        {
          "true_mean": 2.0,
          "true_theta": 5.0,
          "median_abs_log_error_theta_mle": 0.119,
          "median_abs_log_error_theta_moments_start": 0.113,
          "median_abs_log_error_theta_naive_mean_var": 0.465,
          "median_loglik_gain_over_moments": 0.034,
          "median_iterations": 3
        },
        {
          "true_mean": 10.0,
          "true_theta": 1.0,
          "median_abs_log_error_theta_mle": 0.041,
          "median_abs_log_error_theta_moments_start": 0.103,
          "median_abs_log_error_theta_naive_mean_var": 0.118,
          "median_loglik_gain_over_moments": 0.575,
          "median_iterations": 3
        },
        {
          "true_mean": 10.0,
          "true_theta": 20.0,
          "median_abs_log_error_theta_mle": 0.119,
          "median_abs_log_error_theta_moments_start": 0.141,
          "median_abs_log_error_theta_naive_mean_var": 0.969,
          "median_loglik_gain_over_moments": 0.02,
          "median_iterations": 3
        }
      ],
      "poisson_gene": {
        "fitted_mean": 2.893,
        "fitted_theta": 115.0,
        "loglik_gain_over_poisson": 0.09
      }
    }

</details>

## Reading the result
Three estimates of the size theta are compared over 20 simulated genes per row: the maximum-likelihood fit, the moments start (which already uses the size factors), and the textbook mean/variance formula that ignores them. The table lists the median absolute error on the log scale.

- In both rows with mean 2 or more and true size 1 or below, the maximum-likelihood fit has the smallest error (for example 0.041 against 0.103 for the moments start at mean 10, theta 1).
- The textbook formula that ignores size factors is clearly worse when the gene is close to Poisson (0.465 at mean 2, theta 5; 0.969 at mean 10, theta 20), because size-factor spread looks like extra variance.
- The moments start is already close to the maximum, which is why Newton needs only about 3 outer iterations, and the likelihood gain over it is small (0.002 to 0.6 log-units per gene).
- At mean 0.3 with theta 5 every estimator misses by a factor of about 2.5 (log error near 1): with mostly zeros the size is nearly unidentifiable, so do not interpret it gene by gene there.
- The gene simulated as Poisson gets a large fitted theta (115) and gains only 0.09 log-units over the Poisson model, so it is not called over-dispersed.

## Use it in your own project
`nb_fit(x, s=None, w=None, start=None)` takes `x` of shape (cells,) and size factors `s` of shape (cells,), and returns a dict with `m`, `theta`, `loglik`, `n_iter`. Loop over genes (columns of a counts matrix) and keep `s` the same for all genes, for example total counts divided by their mean. Add covariates by replacing `mu = s * m` with the output of a log-link regression. For tens of thousands of genes use a production implementation (for example glmGamPoi in R, or statsmodels' NB GLM) and keep this file as the reference for what they compute.

## Limits
- One gene, one population, no covariates. A gene with two sub-populations will look very over-dispersed.
- Size is bounded to [1e-3, 1e6]; a fitted theta at the upper bound means "Poisson is enough".
- Size factors are taken as given; their estimation is a separate step.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
