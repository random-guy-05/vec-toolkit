# Methods Kit 037 — Kernel PCA with an RBF kernel

**Area:** representation · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Kernel PCA is PCA in a feature space that is never built explicitly: everything is computed from the n x n matrix of kernel values between cells. With a Gaussian (RBF) kernel it can represent curved or nested structure that linear PCA flattens onto overlapping axes. This item implements kernel PCA with correct feature-space centring and out-of-sample projection, verifies it against two exact references, and shows how strongly the result depends on the RBF bandwidth.

**Background:** kernel principal component analysis; Schölkopf, Smola & Müller, Neural Computation 1998. A minimal NumPy implementation of the method in that paper.

## Where it helps
- Cell states that differ in spread or in a nonlinear combination of genes rather than in mean expression (a compact progenitor population inside a more variable differentiated one, ring-like cycling programmes).
- A nonlinear feature map that, unlike t-SNE or UMAP, gives a deterministic projection of new cells, for example cells from a later time point projected onto components fitted at an earlier one.
- Understanding the eigenproblem shared by spectral clustering, diffusion maps and Gaussian-process methods, all of which start from a kernel matrix.

## How it works
- Kernel matrix K_ij = k(x_i, x_j). RBF: k(a, b) = exp(-gamma |a - b|^2); linear: a.b; polynomial: (a.b + c)^d.
- Centre in feature space: K_c = H K H, H = I - 11^T / n. This equals the Gram matrix of the feature vectors after subtracting their mean, so it is PCA of centred features.
- Eigendecompose K_c = sum lambda_j alpha_j alpha_j^T (unit alpha_j). Training scores are sqrt(lambda_j) alpha_j; the variance of component j is lambda_j / n.
- New cell x: centre its kernel row against the training mean, kc_i = k(x, x_i) - mean_i' k(x, x_i') - mean_j K_ij + mean(K), then score_j = kc . alpha_j / sqrt(lambda_j). Applied to a training cell this returns its training score exactly.
- Bandwidth: the median heuristic sets gamma = 1 / median squared pairwise distance. Very small gamma makes the kernel close to a low-order polynomial (exp(-g d^2) ~ 1 - g d^2 + ...), so kernel PCA behaves like PCA plus quadratic features; very large gamma makes K close to the identity, the spectrum flat and the components local.
- Checks: with a linear kernel the scores equal ordinary PCA scores; with the degree-2 polynomial kernel they equal PCA scores of the explicit feature map phi(x) = (c, sqrt(2c) x_i, x_i^2, sqrt(2) x_i x_j).

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/representation/037-kernel-pca-rbf/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "037-kernel-pca-rbf",
      "seed": 7,
      "checks": {
        "linear_kernel_vs_pca_min_abs_corr_top3": 1.0,
        "poly2_kernel_vs_explicit_feature_pca_min_abs_corr_top3": 1.0,
        "poly2_eigenvalues_vs_explicit_max_rel_error": 7e-16,
        "out_of_sample_transform_of_training_cells_max_abs_error": 6.2e-15
      },
      "nested_populations": {
        "n_cells": 300,
        "median_heuristic_gamma": 0.0629,
        "linear_pca_pc1_threshold_accuracy": 0.673,
        "linear_pca_pc2_threshold_accuracy": 0.647,
        "rbf_by_gamma_multiple_of_median": {
          "gamma_x0.01": {
            "kpc1_threshold_accuracy": 0.673,
            "best_of_top5_threshold_accuracy": 0.673,
            "top5_share_of_feature_space_variance": 0.982
          },
          "gamma_x0.1": {
            "kpc1_threshold_accuracy": 0.67,
            "best_of_top5_threshold_accuracy": 1.0,
            "top5_share_of_feature_space_variance": 0.925
          },
          "gamma_x1": {
            "kpc1_threshold_accuracy": 0.737,
            "best_of_top5_threshold_accuracy": 0.943,
            "top5_share_of_feature_space_variance": 0.651
          },
          "gamma_x10": {
            "kpc1_threshold_accuracy": 1.0,
            "best_of_top5_threshold_accuracy": 1.0,
            "top5_share_of_feature_space_variance": 0.21
          },
          "gamma_x100": {
            "kpc1_threshold_accuracy": 0.773,
            "best_of_top5_threshold_accuracy": 0.847,
            "top5_share_of_feature_space_variance": 0.031
          }
        },
        "gamma_x10_out_of_sample": {
          "transform_of_training_cells_equals_fit_scores": true,
          "held_out_best_threshold_accuracy": 1.0,
          "held_out_accuracy_with_threshold_from_training": 0.867,
          "shell_cells_median_score_training": -0.2128,
          "shell_cells_median_score_held_out": -0.183
        }
      }
    }

</details>

## Reading the result
**Checks.** Linear-kernel scores correlate 1.0 with PCA scores on the top three components, and degree-2 polynomial-kernel scores correlate 1.0 with PCA of the explicit 15-dimensional feature map; eigenvalues agree to 7e-16 relative error. Projecting the training cells with `transform` reproduces their fitted scores to 6e-15.

**Nested populations.** 300 cells in 6 dimensions: 150 in a compact core and 150 on a shell of radius 4 around it. Both populations have the same mean, so the best single threshold on linear PC1 or PC2 classifies only 0.673 and 0.647 of cells (0.5 is chance). The median heuristic gives gamma = 0.0629, and it is not the best choice here: the median distance is set by the shell, and kernel PC1 reaches only 0.737 (best of the top five components 0.943). By bandwidth (multiples of the median heuristic):
- x0.01: the kernel is nearly linear; nothing separates (0.673) and the top five components hold 0.982 of the feature-space variance.
- x0.1: PC1 still does not separate (0.67), but one of the top five components does (1.0); it is the radius-squared feature that the near-quadratic kernel contains.
- x10: kernel PC1 alone separates the populations (1.0), with the top five components holding 0.21 of the variance.
- x100: the kernel is too local, the spectrum flattens (0.031 in the top five) and separation drops (PC1 0.773, best 0.847).

**Out of sample** (gamma x10, fitted on half the cells): the held-out half is still separable by a threshold on its projected scores (1.0), but the threshold learned on the training scores classifies only 0.867 of held-out cells. Projected held-out shell cells sit higher (median -0.183) than the same population's training scores (-0.2128). With a local kernel, each training cell's score contains its own kernel value k(x_i, x_i) = 1, which a new cell never has; set thresholds or train classifiers on projected held-out cells, not on in-sample scores.

## Use it in your own project
`KernelPCA(n_components, kind="rbf", gamma=None).fit(X)` takes (n, d) features, ideally 20–50 PCs of log-normalised expression rather than raw genes; `gamma=None` uses the median heuristic. Read `.scores_` (n, k), `.explained_variance_` and `.eigenvalues_`, and project new cells with `.transform(Xnew)`. Scan gamma over a factor of 100 around the median heuristic and check the result against a structure you can verify (known populations, a held-out time point). For more than a few thousand cells the n x n kernel matrix is the limit: use scikit-learn's `KernelPCA` with a randomised eigensolver, or a Nyström or random-Fourier-feature approximation.

## Limits
O(n^2) memory and O(n^3) time for the eigendecomposition. Components are not gene programmes: there is no loading vector per gene, and mapping back to expression (the pre-image problem) needs a separate approximation. The bandwidth decides what you see and has no universally correct value. The out-of-sample formula is exact, but in-sample scores of a local kernel are biased relative to it, as shown above.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
