# Methods Kit 105 — Poisson PCA (GLM-PCA) for count data

**Area:** generative · **Kind:** build · **Runtime:** ~2 s · **Dependencies:** NumPy

PCA assumes Gaussian noise of constant size; counts are neither. GLM-PCA fits a low-rank model directly to the counts with a Poisson likelihood and a log link, with cell size factors as offsets. This item implements it with alternating damped Newton steps and compares it with PCA of normalised and of raw counts on sparse synthetic data with widely varying library sizes.

**Background:** Generalised PCA for exponential-family data (Collins, Dasgupta & Schapire, NIPS 2001) applied to single-cell counts as GLM-PCA (Townes, Hicks, Aryee & Irizarry, Genome Biology 2019). This is a minimal NumPy implementation of the Poisson case, not the published software.

## Where it helps
- Low-count data (imaging-based panels, shallow scRNA) where log transforms distort zeros and the first axis follows depth.
- A latent space for a count-based generative model: the factors are the model's own scores, and `U V^T` plus offsets is the fitted log mean.
- Fitting several specimens or stages at once with size factors as offsets, so that depth differences do not become principal axes.

## How it works
log mu_ij = log s_i + a_j + sum_k U_ik V_jk; l = sum (x eta - exp eta) - (lambda / 2)(|U|^2 + |V|^2).

- With V, a fixed, each cell's U_i is a Poisson regression: gradient V^T (x_i - mu_i) - lambda U_i, Hessian V^T diag(mu_i) V + lambda I. All cells are solved at once with batched K by K solves.
- With U fixed, each gene's (a_j, V_j) is a Poisson regression on the design [1, U].
- Each block step is halved until the penalised objective does not decrease, so the objective is monotone. The ridge lambda removes the scale ambiguity between U and V.
- After fitting, the centred product U V^T is orthogonalised by an SVD so the factors are uncorrelated and ordered.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generative/105-glm-pca-poisson/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "105-glm-pca-poisson",
      "seed": 7,
      "cells": 300,
      "genes": 80,
      "zero_fraction": 0.527,
      "library_size_range": [
        4,
        1181
      ],
      "newton_iterations": 100,
      "penalised_loglik_first_last": [
        -6285.5,
        12119.3
      ],
      "monotone_objective": true,
      "planted_factor_r2": {
        "glm_pca": 0.96,
        "pca_of_log1p_normalised": 0.933,
        "pca_of_raw_counts": 0.303
      },
      "corr_of_pc1_with_library_size": {
        "glm_pca": 0.002,
        "pca_of_raw_counts": 0.258
      }
    }

</details>

## Reading the result
The data have 300 cells, 80 genes, 52.7% zeros, and library sizes from 4 to 1181 counts, with two planted latent factors.

- The penalised log-likelihood rises monotonically from -6285.5 (SVD start) to 12119.3 over the 100-iteration budget. It is still creeping up at the end, as alternating block updates do, so treat the iteration count as a budget, not a convergence proof.
- `planted_factor_r2` is the mean R^2 of regressing each planted factor on the two recovered axes. GLM-PCA gets 0.960, PCA of log1p-normalised data 0.933, and PCA of raw counts only 0.303 because the raw axes follow depth.
- The correlation of the first GLM-PCA axis with log library size is 0.002, against 0.258 for raw-count PCA. The offset removes depth before the factors are fitted.
- The gain over log1p-PCA is real but small on this seed; it grows as counts get sparser: averaged over 4 seeds the R^2 is 0.971 against 0.952 at `mean_level` -0.5, 0.927 against 0.875 at -1.5 and 0.823 against 0.714 at -2.5 (lower `mean_level` in `simulate` to reproduce).

## Use it in your own project
`glmpca_fit(x, k, size, lam)` takes counts `x` (cells, genes) and size factors `size` (cells,) and returns `factors` (cells, k), `loadings` (genes, k), gene intercepts `a` and the log-likelihood trace. Use `factors` as input to neighbour graphs or clustering. Choose `k` by held-out likelihood (item 114). For tens of thousands of cells use the glmpca package (R or Python) or scVI-style amortised models; this file is the reference for the algorithm.

## Limits
- Poisson only; strongly over-dispersed genes are over-weighted. A negative-binomial version needs a size per gene and an adjusted weight in the Hessian.
- Newton steps cost O(n K^2 G); fine at a few thousand cells, slow beyond.
- Local optimum possible; the start comes from an SVD of log-normalised data.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
