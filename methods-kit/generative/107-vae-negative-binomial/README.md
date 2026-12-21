# Methods Kit 107 — A tiny variational autoencoder with a negative-binomial decoder

**Area:** generative · **Kind:** build · **Runtime:** ~6 s · **Dependencies:** NumPy

A variational autoencoder (VAE) gives the autoencoder of item 106 a probabilistic latent space, so that new cells can be sampled from the prior. For counts the decoder outputs a negative-binomial mean with a learned per-gene size, and the size factor of each cell is an offset. This item writes the whole model and its backward pass by hand, including the digamma term of the NB size gradient, and checks them against finite differences.

**Background:** Variational autoencoders (Kingma & Welling, ICLR 2014) with a negative-binomial likelihood for single-cell counts, as in scVI (Lopez et al., Nature Methods 2018). This is a minimal NumPy implementation of those ideas; it has no batch covariates or library-size model, and is not equivalent to scVI.

## Where it helps
- A generative model of a specimen or stage: sample plausible new cells with realistic sparsity.
- A smooth latent space for interpolation between conditions (items 108 and 117) and for density estimation.
- Understanding which parts of a published single-cell VAE come from the likelihood and which from the architecture.

## How it works
- Encoder: log(1 + x / s) -> tanh layer -> (m, log v) for a k-dimensional Gaussian q(z | x). Reparameterise z = m + sqrt(v) eps with eps ~ N(0, I).
- Decoder: z -> tanh layer -> f in R^genes; mean mu = s exp(f); size theta_g = exp(log_theta_g) is a free parameter per gene.
- Loss (negative ELBO per cell) = -sum_g log NB(x_g | mu_g, theta_g) + beta KL(q || N(0, I)), with KL = 0.5 sum (m^2 + v - 1 - log v). Training starts with beta ramping from 0 to 1 over 100 epochs.
- Gradients: d(-log NB)/d(log mu) = -theta (x - mu) / (theta + mu); d(-log NB)/d(log theta) = -theta [psi(x + theta) - psi(theta) + log theta + 1 - log(theta + mu) - (x + theta)/(theta + mu)]. These feed the hand-written MLP backward pass; the reparameterisation adds eps sqrt(v)/2 for the variance branch.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generative/107-vae-negative-binomial/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "107-vae-negative-binomial",
      "seed": 7,
      "cells": 300,
      "genes": 20,
      "negative_elbo_per_cell": {
        "before_training": 36.16,
        "after_training": 26.77
      },
      "learned_theta_median": 5.07,
      "planted_theta": 6.0,
      "latent_cluster_separation_score": 0.679,
      "prior_samples_vs_real": {
        "gene_mean_correlation": 0.991,
        "gene_variance_correlation": 0.991
      }
    }

</details>

## Reading the result
The data are 300 cells and 20 genes from three planted cell types with NB noise (size 6) and varying depth.

- The negative ELBO per cell falls from 36.16 (random weights) to 26.77 after 400 full-batch epochs.
- The learned per-gene size has a median of 5.07 against the planted 6.0, which is the right order and shows the NB size is being learned from the likelihood, not fixed.
- The latent means separate the three planted types: the cluster-separation score (nearest other-centroid distance minus own, divided by the larger, averaged over cells) is 0.679, where 1 is perfect and 0 means overlapping.
- Cells drawn from the N(0, I) prior reproduce the real per-gene mean and variance of log-normalised expression with correlations of 0.991 and 0.991.

## Use it in your own project
`NBVAE(genes, latent, hidden, rng)`, `train(vae, x, size, rng)`, `vae.encode(x, size)`, `vae.sample(n, rng, size)`. `x` is a raw count matrix (cells, genes) and `size` the per-cell size factor (cells,). Add batch labels by concatenating a one-hot vector to the decoder input. For real data use scVI (PyTorch) or a JAX/PyTorch re-implementation; keep the gradient check for any custom likelihood.

## Limits
- Full-batch training, one hidden layer, no batch covariates and no learned library-size prior.
- With strong decoders the KL can collapse, leaving unused latent dimensions; the warm-up helps but does not remove this.
- Sample quality is judged here only on marginal gene means and variances; check joint structure on your own data.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
