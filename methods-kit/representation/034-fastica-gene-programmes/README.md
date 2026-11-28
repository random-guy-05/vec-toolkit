# Methods Kit 034 — FastICA for gene programmes

**Area:** representation · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Independent component analysis (ICA) separates a genes x cells matrix into a few gene programmes whose gene weights are statistically independent and non-Gaussian: each programme has a small set of genes with large weights and many near zero. PCA finds the same subspace but returns an arbitrary rotation of it, so its components blend programmes. This item implements whitening and the FastICA fixed-point algorithm from scratch, recovers planted programmes and their per-cell activities, and shows the one case where ICA cannot work.

**Background:** FastICA; Hyvärinen, IEEE Transactions on Neural Networks 1999 (fixed-point algorithm and the log-cosh contrast); Hyvärinen & Oja, Neural Networks 2000 (review). ICA of expression data with genes as samples: Lee & Batzoglou, Genome Biology 2003. A minimal NumPy implementation of the idea in these papers.

## Where it helps
- Pulling sparse programmes (a signalling response, a stress or cell-cycle module, a lineage signature) out of bulk or pseudobulk time courses and perturbation series, where every sample is a mix.
- Single-cell matrices after pseudobulking or on highly variable genes, as a complement to NMF when programmes can push genes both up and down.
- Separating technical from biological sources when they act on different gene sets.
- In your own project, the cell-activity matrix A is a compact summary to regress on time, stage or genotype.

## How it works
- Orientation: genes are the samples and cells (or samples) are the variables, X (genes x cells) ~ S A + noise, with S (genes x k) the programmes and A (k x cells) their activities. Independence is asked of the gene weights.
- Whitening: centre each cell column, project on the top-k principal axes and scale them to unit variance, giving Z with Z^T Z / n = I. This removes all second-order structure; what is left to find is a rotation W.
- FastICA fixed point (symmetric version): for all rows at once, w <- E[z g(w^T z)] - E[g'(w^T z)] w with g = tanh, then W <- (W W^T)^{-1/2} W. This is an approximate Newton step on the negentropy approximation E[log cosh(w^T z)], and it converges in a handful of iterations.
- Signs and order are not identifiable. The code flips each component so its long tail is positive (member genes up) and matches components to planted ones by brute force over permutations.
- Identifiability needs non-Gaussian programmes: a rotation of independent Gaussians is again independent Gaussians, so there is nothing to choose between rotations.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/representation/034-fastica-gene-programmes/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "034-fastica-gene-programmes",
      "seed": 7,
      "data": "2000 genes x 60 cells; 4 sparse, heavy-tailed gene programmes (5% member genes each) mixed by random cell activities, noise sd 0.3",
      "whitening_max_abs_deviation_from_identity_covariance": 9.99e-16,
      "fastica_iterations_to_converge": 9,
      "planted_programme_excess_kurtosis": [
        38.22,
        40.57,
        45.67,
        37.85
      ],
      "ica": {
        "matched_abs_correlation": [
          0.999,
          0.999,
          0.998,
          0.999
        ],
        "amari_index": 0.01,
        "top_gene_precision": [
          0.894,
          0.91,
          0.848,
          0.899
        ],
        "component_excess_kurtosis": [
          45.47,
          40.4,
          38.11,
          37.74
        ]
      },
      "pca": {
        "matched_abs_correlation": [
          0.679,
          0.887,
          0.887,
          0.808
        ],
        "amari_index": 0.375,
        "top_gene_precision": [
          0.487,
          0.872,
          0.783,
          0.826
        ],
        "component_excess_kurtosis": [
          29.28,
          26.27,
          19.58,
          11.86
        ]
      },
      "cell_activity_matched_abs_correlation": [
        1.0,
        1.0,
        0.999,
        1.0
      ],
      "gaussian_programmes_amari_index_over_5_starts": {
        "min": 0.219,
        "max": 0.379
      }
    }

## Reading the result
Whitening leaves an identity covariance to rounding error (1e-15), and FastICA converges in 9 iterations. The planted programmes are strongly non-Gaussian (excess kurtosis 38 to 46). ICA recovers all four with |correlation| 0.998 to 0.999 and an Amari index of 0.01 (0 is perfect); 0.848 to 0.91 of the top genes of each component are planted members (the misses are members with small weights that sit inside the background). The cell activities are recovered with |correlation| 0.999 to 1.0.

PCA spans the same four-dimensional subspace but returns a rotation of it: its best-matched components correlate only 0.679 to 0.887 with the programmes, the Amari index is 0.375, and the worst programme has a top-gene precision of 0.487. Its components are also less heavy-tailed (excess kurtosis 11.86 to 29.28), which is the quantity ICA maximises. With Gaussian programmes the same algorithm lands on an arbitrary rotation: the Amari index is 0.219 to 0.379 over five starts.

## Use it in your own project
- `ica_programmes(X, k, seed=0)` takes a (genes, cells) array (log-normalised expression, or pseudobulk profiles; genes as rows) and returns `S (genes, k)` programmes with unit variance and `A (k, cells)` activities. Top genes of programme j: `np.argsort(S[:, j])[::-1][:30]`.
- `whiten(X, k)` and `fastica(Z, seed)` are the two steps if you want to change the contrast (`a` in tanh(a u)) or inspect convergence.
- Choose k from the PCA spectrum first (see the parallel-analysis item), then check that programmes are reproducible over seeds and over bootstrap resamples of genes; unstable components are noise.
- For larger work use scikit-learn's `FastICA` or the stabilised-ICA approaches that rerun ICA many times and cluster the components.

## Limits
k must be chosen beforehand, and components beyond the true number fit noise. ICA assumes a linear mix and at most one Gaussian source. Results can depend on the random start when sources are only weakly non-Gaussian, so rerun with several seeds. Brute-force matching to planted programmes is for evaluation only and scales as k!.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
