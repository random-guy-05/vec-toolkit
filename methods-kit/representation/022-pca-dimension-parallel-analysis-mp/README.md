# Methods Kit 022 — How many principal components: parallel analysis versus the Marchenko–Pastur edge

**Area:** representation · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Choosing the number of PCs by eye from an elbow plot is a common source of unstable downstream clusters and embeddings. This item implements two data-driven rules side by side: Horn's parallel analysis, which uses column-permuted copies of the data as the noise reference, and the Marchenko–Pastur (MP) upper edge from random matrix theory, with an estimate of the noise variance. It shows where each is right and where each is misled.

**Background:** parallel analysis, Horn, Psychometrika 1965; Marchenko–Pastur law, Marchenko & Pastur, Mathematics of the USSR-Sbornik 1967; spiked-covariance detection threshold, Baik, Ben Arous & Péché, Annals of Probability 2005. A minimal NumPy implementation of these ideas.

## Where it helps
- Setting the number of PCs for neighbour graphs, UMAP/t-SNE and clustering of scRNA-seq or spatial expression matrices.
- Deciding how many programmes a low-rank model (NMF, factor analysis, a temporal low-rank model) should have.
- Checking whether a normalisation step changed how much structure is left in the data.

## How it works
- For n cells and p genes, pure noise with variance sigma^2 has covariance eigenvalues up to sigma^2 (1 + sqrt(p/n))^2 (the MP edge). Signal eigenvalues above the edge are separable from noise.
- A planted factor with variance ell (in units of sigma^2) only rises above the edge if ell > sqrt(p/n); below that no method can see it.
- sigma^2 is estimated by a fixed point: average the eigenvalues that lie below the edge implied by the current sigma^2, repeat.
- Parallel analysis shuffles each gene independently across cells, recomputes the eigenvalues many times, and keeps the leading components whose eigenvalue exceeds the 95th percentile of the same-rank null eigenvalue.
- MP assumes one noise variance for all genes. With gene-specific noise, scale genes to unit variance first; then both rules behave.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/representation/022-pca-dimension-parallel-analysis-mp/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "022-pca-dimension-parallel-analysis-mp",
      "seed": 7,
      "n_cells": 500,
      "n_genes": 200,
      "planted_spike_variances": [
        4.0,
        3.0,
        2.0,
        1.5,
        1.2,
        0.3
      ],
      "detectability_threshold_sqrt_p_over_n": 0.632,
      "n_planted_above_threshold": 5,
      "pure_noise": {
        "top_eigenvalue": 2.5735,
        "mp_edge": 2.6649,
        "k_parallel_analysis": 0
      },
      "same_noise_variance_for_all_genes_sigma2_6.25": {
        "estimated_sigma2": 6.164,
        "k_marchenko_pastur_estimated_sigma2": 5,
        "k_marchenko_pastur_if_sigma2_assumed_1": 156,
        "k_parallel_analysis": 6
      },
      "gene_specific_noise_variance": {
        "noise_variance_min_max": [
          0.092,
          6.646
        ],
        "k_marchenko_pastur_one_sigma2": 57,
        "k_parallel_analysis": 25,
        "k_marchenko_pastur_after_unit_variance_scaling": 5,
        "k_parallel_analysis_after_unit_variance_scaling": 5
      }
    }

## Reading the result
Six factors are planted with variances 4, 3, 2, 1.5, 1.2 and 0.3 in noise units; with n = 500 and p = 200 the detectability threshold is 0.632, so five are detectable. On pure noise the top eigenvalue is 2.57 against an MP edge of 2.66, and parallel analysis returns 0. With equal noise variance of 6.25 for every gene, the estimated variance is 6.16 and the MP rule returns 5. Assuming sigma^2 = 1 instead would call 156 components. Parallel analysis returns 6 here: it is slightly liberal, because it compares the first noise eigenvalue after the real ones with the sixth null eigenvalue, which is lower than the top null eigenvalue. With gene-specific noise variances spanning 0.09 to 6.6, a single-sigma^2 MP edge calls 57 components and parallel analysis 25, because the noisiest genes form their own large eigenvalues. After scaling each gene to unit variance both rules return 5.

## Use it in your own project
`n_components_mp(X, sigma2=None)` returns `(k, sigma2, eigenvalues)`; `parallel_analysis(X, n_perm=30, quantile=0.95, seed=0)` returns `(k, eigenvalues, thresholds)`. X is cells x genes after normalisation and log transform; scale genes to unit variance first if you will run PCA on scaled data (and use the same scaling here). Use the result as a starting point, then check the stability of your downstream clusters at k-2, k and k+2. For large matrices compute only the top 50 eigenvalues with a randomised SVD (item 021) and take the null from the same routine.

## Limits
Both rules assume cells are roughly independent and noise is roughly Gaussian with no correlation between genes; count data with strong mean-variance relations or batch structure add eigenvalues that neither rule calls noise. Factors weaker than sqrt(p/n) cannot be recovered by any rule. Parallel analysis is slightly liberal on strong-signal data.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
