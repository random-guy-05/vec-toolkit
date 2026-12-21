# Methods Kit 011 — kNN diffusion imputation and the false gene–gene correlations it creates

**Area:** preprocessing · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Diffusion imputation replaces each cell's expression by a weighted average over its neighbours in a kNN graph, repeated `t` times. It removes much of the sampling noise in sparse counts, and genes that follow the cell state come out cleaner. It also makes every gene a smooth function on the same graph, and smooth functions correlate with each other by chance. This item implements MAGIC-style imputation, gives a formula for the false correlation between independent genes, and measures signal recovery and false correlation side by side.

**Background:** Markov affinity-based graph imputation of cells (MAGIC), van Dijk et al., Cell 2018. The diffusion operator follows diffusion maps (Coifman & Lafon, Applied and Computational Harmonic Analysis 2006). This is a minimal NumPy implementation of the idea in MAGIC, not the published software.

## Where it helps
Visualising marker genes along a developmental trajectory, recovering gradients in sparse scRNA-seq or imaging data, and denoising before plotting expression in 3D. The same caution applies to any neighbourhood smoothing: spatial smoothing of imaging data, kNN averaging before gene-network inference, or "metacells". Use imputed values for display and for questions about one gene at a time; compute gene–gene correlations, networks and differential tests on unimputed data, or compare them with the null level given here.

## How it works
1. Log-normalise counts and take the top principal components (10 here).
2. Adaptive kernel: `sigma_i` is the distance from cell `i` to its k-th neighbour (k = 5), `K_ij = exp(-(d_ij / sigma_i)^decay)` with decay 10, symmetrised `(K + K')/2`.
3. Markov matrix `M = D^-1 K` (rows sum to 1). Imputed data are `M^t Y`.

For two independent genes with iid noise across cells, the smoothed vectors are `u = S x`, `v = S y` with `S = M^t`. With `H` the centring matrix and `A = S' H S`, `E[(u'Hv)^2] = sigma^4 tr(A^2)` and `E[u'Hu] = sigma^2 tr(A)`, so

    E[r^2] ~= tr(A^2) / tr(A)^2 = 1 / n_eff

Without smoothing this is `1/(n-1)`. Diffusion reduces the effective number of independent cells, so correlations of a size that would be very unusual in raw data become common. The ratio form is a first-order approximation; it slightly overstates `E[r^2]` when the value is large.

The demo has 600 cells on a 1D trajectory with Poisson counts: 60 signal genes (sigmoids of latent time), 60 null genes with the same mean in every cell, and 200 iid Gaussian genes that are independent of the graph and check the formula.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/preprocessing/011-knn-diffusion-imputation/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "011-knn-diffusion-imputation",
      "seed": 7,
      "n_cells": 600,
      "genes": {
        "signal_along_trajectory": 60,
        "null_constant_mean": 60,
        "iid_gaussian_noise": 200
      },
      "by_diffusion_time": [
        {
          "t": 0,
          "signal_gene_corr_with_truth": 0.826,
          "expected_r2_formula": 0.0017,
          "iid_noise_pairs_mean_r2": 0.0017,
          "null_gene_pairs_mean_r2": 0.0024,
          "null_pairs_frac_abs_r_gt_0.3": 0.0,
          "signal_null_pairs_frac_abs_r_gt_0.3": 0.0
        },
        {
          "t": 1,
          "signal_gene_corr_with_truth": 0.956,
          "expected_r2_formula": 0.0059,
          "iid_noise_pairs_mean_r2": 0.0059,
          "null_gene_pairs_mean_r2": 0.0129,
          "null_pairs_frac_abs_r_gt_0.3": 0.011,
          "signal_null_pairs_frac_abs_r_gt_0.3": 0.012
        },
        {
          "t": 3,
          "signal_gene_corr_with_truth": 0.98,
          "expected_r2_formula": 0.0258,
          "iid_noise_pairs_mean_r2": 0.0243,
          "null_gene_pairs_mean_r2": 0.0407,
          "null_pairs_frac_abs_r_gt_0.3": 0.142,
          "signal_null_pairs_frac_abs_r_gt_0.3": 0.223
        },
        {
          "t": 9,
          "signal_gene_corr_with_truth": 0.985,
          "expected_r2_formula": 0.1759,
          "iid_noise_pairs_mean_r2": 0.1396,
          "null_gene_pairs_mean_r2": 0.1638,
          "null_pairs_frac_abs_r_gt_0.3": 0.518,
          "signal_null_pairs_frac_abs_r_gt_0.3": 0.579
        },
        {
          "t": 27,
          "signal_gene_corr_with_truth": 0.976,
          "expected_r2_formula": 0.4153,
          "iid_noise_pairs_mean_r2": 0.34,
          "null_gene_pairs_mean_r2": 0.3749,
          "null_pairs_frac_abs_r_gt_0.3": 0.767,
          "signal_null_pairs_frac_abs_r_gt_0.3": 0.761
        }
      ]
    }

</details>

## Reading the result
Signal recovery improves quickly: the mean correlation of a signal gene with its true expression rises from 0.826 in raw data to 0.956 at t = 1 and 0.98 at t = 3, peaks at 0.985 at t = 9 and falls to 0.976 at t = 27 as the steep transitions blur. At the same time the false correlation grows. For iid genes the formula and the simulation agree (0.0017 and 0.0017 raw, 0.0059 and 0.0059 at t = 1, 0.0258 and 0.0243 at t = 3; at t = 9 and 27 the approximation overstates, 0.1759 against 0.1396). The constant-mean null genes are a little higher than the iid genes at every t (0.0024 raw, 0.0129 at t = 1) because log-normalised low counts share a cell-depth component. No null pair has `|r| > 0.3` in raw data, but 14.2% do at t = 3 and 51.8% at t = 9, and 57.9% of signal–null pairs exceed that level at t = 9. The setting that gives the best-looking genes is also the one where most correlations are artefacts.

## Use it in your own project
`log_normalise(X)` takes `(cells, genes)` counts; `pca(Y, n_comp)` returns scores; `diffusion_operator(P, knn=5, decay=10.0)` builds the dense `(cells, cells)` Markov matrix from any coordinates (PCs, a batch-corrected embedding, or 3D positions for spatial smoothing); `diffuse(M, Y, t)` imputes. `expected_null_r2(M, t)` gives the chance level of `r^2` for your own graph and `t`; compare observed correlations with it, or with correlations between genes shuffled across cells before imputing. The dense kernel is O(n^2) memory and works to a few thousand cells; for larger data use the `magic-impute` package (sparse kNN kernel, PCA-space diffusion) or `scanpy.external.pp.magic`.

## Limits
One trajectory, Poisson noise and a fixed graph. Real data have clusters, and diffusion leaks expression across nearby clusters, which this demo does not measure. The null formula assumes iid noise independent of the graph; genes that helped build the graph, or share a depth component, sit above it. The number of steps here is fixed by hand; MAGIC's own heuristic picks `t` from the change of the imputed data between steps.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
