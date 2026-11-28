# Methods Kit 088 — Spot deconvolution with a Poisson likelihood and platform effects

**Area:** spatial-methods · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A spatial assay and a single-cell reference do not capture each gene equally well, so a reference profile is off by a gene-specific factor in the spatial data. Ignoring that factor biases the proportions toward types whose markers happen to be over-captured. This item fits cell-type proportions, spot depths and per-gene platform effects jointly under a Poisson model with EM and closed-form updates, and shows when the platform effects can and cannot be separated from composition.

**Background:** Poisson spot model with a per-gene platform effect, the idea behind RCTD (Cable et al., Nature Biotechnology 2022; RCTD also models lognormal overdispersion and restricts the types per spot) and related to cell2location (Kleshchevnikov et al., Nature Biotechnology 2022); EM for mixture weights, Dempster, Laird & Rubin, JRSS-B 1977. A minimal NumPy implementation of the idea.

## Where it helps
Deconvolving spot-based spatial data (or bulk samples of dissected regions) with a reference from a different technology, chemistry or lab: droplet scRNA-seq against probe-based spatial capture, nuclei against whole cells, or an atlas from a neighbouring stage. Platform effects of a factor of two per gene are common, which matters as much as the noise. The same model structure carries over to any problem of the form "counts = depth x gene factor x mixture".

## How it works
Counts at spot s and gene g:

    y_sg ~ Poisson( N_s * gamma_g * sum_t pi_st mu_gt )

mu (genes x types, columns sum to 1) is the reference, pi the proportions, N_s the spot depth and gamma_g the platform effect (geometric mean fixed to 1, since a global factor goes into N). One outer iteration:

1. **pi by EM.** Given gamma, the counts at a spot are multinomial over genes with probabilities sum_t w_t nu_gt, where nu_gt = gamma_g mu_gt / c_t, c_t = sum_g gamma_g mu_gt and w_t ∝ pi_t c_t. The EM update is w_t <- w_t * (1/y_s.) sum_g y_sg nu_gt / (sum_u w_u nu_gu); then pi_t ∝ w_t / c_t.
2. **Depth:** N_s = y_s. / sum_g gamma_g m_sg, with m = pi mu'.
3. **Platform effect:** gamma_g = (y_.g + r) / (sum_s N_s m_sg + r), with a small pseudo-count r so near-empty genes stay near 1; renormalise and profile N again.

With r = 0 each step maximises the Poisson likelihood in its block, so the likelihood never decreases.

**Identifiability.** gamma is learned from how genes vary across spots with different compositions. If every spot had the same mixture, any change of pi could be absorbed by gamma, so composition diversity across spots is what makes the platform effects estimable.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/spatial-methods/088-spot-deconvolution-poisson-platform/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "088-spot-deconvolution-poisson-platform",
      "seed": 7,
      "n_genes": 250,
      "n_types": 6,
      "n_spots": 500,
      "by_platform_effect_size": {
        "platform_sd=0.0": {
          "rmse_ignoring_gamma": 0.0158,
          "rmse_estimated_gamma": 0.0158,
          "rmse_oracle_gamma": 0.0158,
          "corr_log_gamma_est_vs_true": null,
          "loglik_increase_over_run": 10007.6,
          "loglik_ever_decreased": false
        },
        "platform_sd=0.4": {
          "rmse_ignoring_gamma": 0.0264,
          "rmse_estimated_gamma": 0.0154,
          "rmse_oracle_gamma": 0.0152,
          "corr_log_gamma_est_vs_true": 0.999,
          "loglik_increase_over_run": 10714.3,
          "loglik_ever_decreased": false
        },
        "platform_sd=0.8": {
          "rmse_ignoring_gamma": 0.0368,
          "rmse_estimated_gamma": 0.0148,
          "rmse_oracle_gamma": 0.0147,
          "corr_log_gamma_est_vs_true": 1.0,
          "loglik_increase_over_run": 15662.8,
          "loglik_ever_decreased": false
        }
      },
      "by_composition_diversity": {
        "dirichlet_concentration=0.4": {
          "rmse_estimated_gamma": 0.0132,
          "rmse_ignoring_gamma": 0.0281,
          "corr_log_gamma_est_vs_true": 0.999
        },
        "dirichlet_concentration=5": {
          "rmse_estimated_gamma": 0.0201,
          "rmse_ignoring_gamma": 0.0422,
          "corr_log_gamma_est_vs_true": 0.998
        },
        "dirichlet_concentration=200": {
          "rmse_estimated_gamma": 0.0433,
          "rmse_ignoring_gamma": 0.056,
          "corr_log_gamma_est_vs_true": 0.989
        }
      }
    }

## Reading the result
- **No platform effect:** all three fits give RMSE 0.0158, so estimating gamma costs nothing when it is not needed.
- **Platform effects with log-sd 0.4 and 0.8:** ignoring gamma gives RMSE 0.0264 and 0.0368; estimating it gives 0.0154 and 0.0148, essentially the oracle that knows the true gamma (0.0152 and 0.0147). The estimated log-gamma correlates 0.999 and 1.0 with the truth. The log-likelihood never decreased in any run.
- **Composition diversity** (platform log-sd 0.7): with diverse spots (Dirichlet concentration 0.4) estimating gamma halves the error (0.0132 against 0.0281), at concentration 5 it still does (0.0201 against 0.0422), but when spots are near-identical mixtures (concentration 200) the gain shrinks (0.0433 against 0.056), as the identifiability argument predicts.

## Use it in your own project
`fit(Y, Mu, estimate_gamma=True, gamma=None, n_outer=60, n_em=5, ridge=0.5)`: `Y` `(n_spots, n_genes)` raw counts, `Mu` `(n_genes, n_types)` reference mean profiles normalised to sum to 1 per type (from the same genes). Returns `pi`, `depth`, `gamma` and `loglik_trace`. Use a few hundred informative genes shared by both assays. If your section has little composition variation, estimate gamma on a more diverse section of the same platform and pass it in with `estimate_gamma=False`. For production use RCTD (spacexr, R) or cell2location (Python), which add overdispersion, priors and uncertainty.

## Limits
Poisson noise only (real counts are overdispersed, which makes these fits overconfident); no spatial smoothing of proportions; a complete reference is assumed. All types are allowed in every spot, so small spurious proportions appear; RCTD's restriction to a few types per spot addresses that.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
