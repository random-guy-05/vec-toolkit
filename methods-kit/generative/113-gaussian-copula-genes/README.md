# Methods Kit 113 — Gaussian-copula simulation of gene–gene dependence

**Area:** generative · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A simulator that draws every gene from its own count distribution reproduces each gene's mean, variance and zero fraction, and produces cells with no co-expression at all. A Gaussian copula adds gene–gene dependence without touching the per-gene distributions. This item fits negative-binomial marginals, estimates the copula correlation from counts and simulates new cells, all in NumPy.

**Background:** Copulas and the split of a joint distribution into marginals plus a copula (Sklar, 1959, Publications de l'Institut de Statistique de l'Université de Paris); Gaussian-copula simulation of single-cell counts as in scDesign2 (Sun, Song, Li & Li, Genome Biology 2021). This is a minimal NumPy implementation of the idea, with moment-fitted NB marginals and a single cell population.

## Where it helps
- Simulating realistic count matrices for benchmarking methods that depend on co-expression: network inference (gene-networks area), gene-module scoring, or clustering on correlated genes.
- Building null data that keep every gene's distribution but either keep or remove gene–gene dependence, to test whether a finding comes from correlation structure.
- Generating more cells for one cell type or stage after fitting on observed cells of that type; fit one copula per type or stage.

## How it works
1. Marginals. Each gene gets an NB with mean mu and size r from moments: mu = mean, r = mu^2 / (var - mu) (a very large r, i.e. Poisson, if there is no overdispersion).
2. Normal scores. Counts are discrete, so the CDF value of a count is a step. The randomised probability integral transform draws u uniformly between F(y-1) and F(y), which is exactly U(0,1) when the marginal is right, then sets z = Phi^-1(u).
3. Copula correlation. R = correlation matrix of the normal scores, with eigenvalues clipped so it can be sampled from.
4. Simulation. z ~ N(0, R), u = Phi(z), y = smallest k with F(k) >= u for each gene.
- Phi uses `math.erfc` (accurate in the lower tail); Phi^-1 uses Acklam's rational approximation plus one Newton step; NB CDFs come from the pmf recurrence p(k+1) = p(k) (k + r)/(k + 1) · mu/(mu + r).

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generative/113-gaussian-copula-genes/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "113-gaussian-copula-genes",
      "seed": 7,
      "cells": 2000,
      "genes": 20,
      "planted_module_genes": 6,
      "planted_latent_correlation": 0.7,
      "estimated_latent_correlation_within_module": 0.664,
      "max_abs_error_latent_R_off_module": 0.052,
      "observed": {
        "mean_count_corr_within_module": 0.678,
        "mean_abs_count_corr_other_pairs": 0.017
      },
      "copula_simulation": {
        "mean_count_corr_within_module": 0.63,
        "mean_abs_count_corr_other_pairs": 0.023,
        "max_rel_error_gene_means": 0.041,
        "max_rel_error_gene_variances": 0.136,
        "max_abs_error_zero_fraction": 0.019
      },
      "independent_simulation": {
        "mean_count_corr_within_module": 0.005,
        "mean_abs_count_corr_other_pairs": 0.017,
        "max_rel_error_gene_means": 0.046,
        "max_rel_error_gene_variances": 0.118,
        "max_abs_error_zero_fraction": 0.027
      }
    }

## Reading the result
The observed data are 2000 cells and 20 genes with NB marginals (means 1–30, sizes 1–8). Genes 0–5 form a module with latent correlation 0.7; the other genes are independent. Both simulations generate 2000 cells from the fitted model.

- The fitted copula finds the module: estimated latent correlation 0.664 within it (planted 0.7), and at most 0.052 away from the truth for any pair involving a non-module gene.
- Count correlation within the module is 0.678 in the observed data, 0.63 in the copula simulation and 0.005 in the independent simulation. Pairs outside the module stay near zero in all three (0.017, 0.023, 0.017).
- Per-gene distributions are kept by both simulators to within sampling error: worst gene mean off by 4.1% (copula) and 4.6% (independent), worst variance by 13.6% and 11.8%, worst zero fraction by 0.019 and 0.027. Variances are noisier because some genes have NB size near 1 (heavy tails) and only 2000 cells are drawn.
- The copula undershoots the observed module correlation (0.63 against 0.678) because the randomised transform adds noise to the normal scores of discrete counts, which pulls the estimated R towards zero (0.664 rather than 0.7). The effect shrinks as counts grow.

## Use it in your own project
- `fit_copula(Y, rng)` takes a count matrix `Y` (cells, genes) of one population and returns per-gene `mu`, `size` and the copula correlation `R`.
- `simulate(n, mu, size, R, rng)` returns an (n, genes) integer matrix; pass `np.eye(G)` for the independent baseline.
- `counts_to_normal_scores(Y, mu, size, rng)`, `norm_cdf`, `norm_ppf` and `nb_cdf_table` can be reused on their own.
- Fit on a few hundred to a few thousand variable genes; the correlation matrix is genes × genes. For tens of thousands of genes, or for spatial and multi-condition designs, use the scDesign2/scDesign3 R packages, or keep this approach but estimate a low-rank-plus-diagonal or shrunk R (as in the gene-networks area) instead of the full sample correlation.

## Limits
- One population. Mixed cell types induce correlations through composition; fit one copula per type, or use a mixture.
- Moment NB fits are cruder than maximum likelihood (item 101) and ignore library size; scale mu by size factors if depth varies.
- The randomised transform slightly lowers estimated correlations for low-count genes, and the Gaussian copula cannot represent tail dependence or nonlinear (for example switch-like) relationships.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
