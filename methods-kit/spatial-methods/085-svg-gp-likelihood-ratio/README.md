# Methods Kit 085 — Spatially variable genes by Gaussian-process likelihood ratio

**Area:** spatial-methods · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Model each gene's expression as a Gaussian process over space plus independent noise, and compare it with a model without the spatial part. The likelihood ratio ranks genes, the fitted length scale says how large the gene's pattern is, and the fraction of spatial variance says how much of the gene's variability is spatial. This item shows the eigen-decomposition trick that makes all genes and all variance ratios cheap, and why the textbook chi-square null is not enough after maximising over length scales.

**Background:** Gaussian-process test for spatially variable genes, SpatialDE (Svensson, Teichmann & Stegle, Nature Methods 2018); boundary-mixture null for a variance component, Self & Liang, JASA 1987. A minimal NumPy implementation of the idea in SpatialDE.

## Where it helps
Spatial transcriptomics and 3D cell-coordinate data where you want, per gene, an interpretable description: is there a pattern, at what spatial scale, and how strong is it relative to noise. The length scale separates genes that mark small structures (somites, a signalling centre) from tissue-scale gradients; the fraction of spatial variance is a natural feature for comparing a simulated tissue with a measured one.

## How it works
For one gene, y ~ N(mu 1, s^2 (delta K_l + I)) with K_l(i, j) = exp(−d_ij^2 / 2 l^2). Project out the mean with an orthonormal basis B of the space orthogonal to 1 (a restricted likelihood), and diagonalise B' K_l B = U diag(lam) U'. Then z = U' B' y has independent entries with var(z_i) = s^2 (delta lam_i + 1). Profiling out s^2,

    LLR(delta, l) = −m log(s^2(delta) / s^2(0)) − sum_i log(delta lam_i + 1),
    s^2(delta) = (1/m) sum_i z_i^2 / (delta lam_i + 1),  m = n − 1.

One eigen-decomposition per l serves every gene and every delta. The best LLR over a grid of (l, delta) ranks genes; FSV = delta / (1 + delta) is the fitted spatial share of variance (K has unit diagonal).

For a single l, the null distribution of the LLR is the boundary mixture 0.5 chi2_0 + 0.5 chi2_1, because delta = 0 lies on the edge of the parameter space. Maximising over several l inflates it, so the item also builds an empirical null from white-noise genes on the same coordinates: p = (1 + #{null LLR >= observed}) / (N + 1).

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/spatial-methods/085-svg-gp-likelihood-ratio/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "085-svg-gp-likelihood-ratio",
      "seed": 7,
      "n_spots": 300,
      "length_scale_grid": [
        0.04,
        0.06,
        0.09,
        0.134,
        0.201,
        0.301,
        0.45
      ],
      "n_null_genes_for_empirical_null": 400,
      "null_genes": {
        "rejection_rate_at_0.05_chi2_mixture": 0.1,
        "rejection_rate_at_0.05_empirical_null": 0.065,
        "median_best_llr": 0.203
      },
      "planted": {
        "field_l=0.07": {
          "median_llr": 78.0,
          "median_best_length_scale": 0.075,
          "median_fraction_spatial_variance": 0.51,
          "fraction_detected_empirical_p<0.05": 1.0
        },
        "field_l=0.15": {
          "median_llr": 139.5,
          "median_best_length_scale": 0.134,
          "median_fraction_spatial_variance": 0.554,
          "fraction_detected_empirical_p<0.05": 1.0
        },
        "field_l=0.3": {
          "median_llr": 163.3,
          "median_best_length_scale": 0.251,
          "median_fraction_spatial_variance": 0.51,
          "fraction_detected_empirical_p<0.05": 1.0
        },
        "sharp_two_domain_step": {
          "llr": 198.4,
          "best_length_scale": 0.201,
          "fraction_spatial_variance": 0.51,
          "empirical_p": 0.0025
        },
        "single_spot_outlier": {
          "llr": 2.2,
          "best_length_scale": 0.06,
          "fraction_spatial_variance": 0.056,
          "empirical_p": 0.1421
        }
      }
    }

## Reading the result
- **Null genes:** the chi-square mixture rejects 0.1 of 200 null genes at 0.05, twice the nominal rate, because of the maximisation over seven length scales; the empirical null gives 0.065.
- **Planted Gaussian-process fields** (equal spatial and noise variance, so the true FSV is 0.5): the median fitted length scales are 0.075, 0.134 and 0.251 for true 0.07, 0.15 and 0.3 (the last is the median of grid values 0.201 and 0.301), the median FSV is 0.51 to 0.554, and all 18 fields are detected.
- **Sharp two-domain step:** strongly detected (LLR 198.4, p = 0.0025, the smallest possible with 400 null genes), even though a step is not a smooth Gaussian process; the fitted length scale 0.201 is the model's best smooth approximation.
- **Single-spot outlier:** LLR 2.2, FSV 0.056 and p = 0.1421, so one extreme spot does not make a gene spatial.

## Use it in your own project
- `gp_lr_scan(Y, coords, lengths, deltas)`: `Y` `(n_spots, n_genes)` normalised and log- or variance-stabilised expression, `coords` `(n_spots, d)`. Returns LLR of shape `(n_lengths, n_deltas, n_genes)`.
- `best_fit(llr, lengths, deltas)` returns best LLR, length scale, delta and FSV per gene.
- `empirical_p(llr, null_llr)` and `chi2_p(llr)` give p-values; `random_field(coords, ell, rng)` simulates test genes.

Regress out covariates (depth, batch) before the scan, or extend the basis B to be orthogonal to them too. The eigen-decomposition is O(n^3), fine for up to about 3,000 spots; beyond that subsample or use inducing points. Production tools: SpatialDE / SpatialDE2, nnSVG (R, nearest-neighbour GPs) for large data.

## Limits
Gaussian noise and one stationary isotropic kernel per gene. The grid over l and delta is coarse; refine around the best point if the length scale matters. FSV depends on the kernel family. Spatial variation caused by cell-type composition is counted as spatial.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
