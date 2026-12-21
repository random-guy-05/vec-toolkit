# Methods Kit 036 — Canonical correlation analysis to integrate two datasets

**Area:** representation · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Canonical correlation analysis (CCA) finds directions in two datasets whose projections are maximally correlated. It keeps what the datasets share and down-weights what only one of them has, which makes it a natural first step for putting two batches, two technologies or two modalities into one space. This item implements classical CCA for paired measurements and the "diagonal" CCA used to integrate single-cell datasets that share genes but not cells, with a check that tells real shared components apart from a programme that only one dataset carries.

**Background:** canonical correlation analysis, Hotelling, Biometrika 1936. Diagonal CCA on shared genes for single-cell integration: Butler et al., Nature Biotechnology 2018. A minimal NumPy implementation of these ideas, without the neighbour-matching and correction steps that follow CCA in published integration pipelines.

## Where it helps
- Two scRNA-seq datasets of the same tissue or stage from different labs, protocols or batches: embed both in a shared space before clustering or label transfer.
- Paired measurements of the same cells (RNA and protein, RNA and chromatin, expression and imaging features): find the axes on which both modalities agree.
- Mapping an imaging-based spatial panel onto a dissociated reference using their shared genes, then carrying cell-type labels across.
- In your own project: the component-support check (`component_support`) is a cheap guard against a batch-only signal entering the "shared" space.

## How it works
**Classical CCA (paired views).** With centred X (n, p), Y (n, q) and covariances Sxx, Syy, Sxy, the canonical directions maximise corr(Xa, Yb). Whitening reduces this to an SVD:

    Sxx^{-1/2} Sxy Syy^{-1/2} = U diag(rho) V^T,   a_j = Sxx^{-1/2} u_j,   b_j = Syy^{-1/2} v_j.

The rho_j are the canonical correlations; the variates Xa_j and Yb_j have unit variance, are uncorrelated within each view and correlated rho_j across views. Equivalent form: rho_j^2 are the eigenvalues of Sxx^{-1} Sxy Syy^{-1} Syx (used here as a brute-force check). The rho_j do not change under any invertible linear map of either view. When p or q approaches n, add ridge `reg * I` to Sxx and Syy.

**Diagonal CCA (shared genes, different cells).** Standardise every gene within each dataset (removing gene-wise scale and offset differences between technologies) to get Z1 (n1, g), Z2 (n2, g). Treat genes as observations and cells as variables, and replace the within-dataset covariances by the identity, which is unavoidable when cells far outnumber genes. The CCA becomes the SVD of Z1 Z2^T (n1, n2) = U S V^T; rows of U[:, :k] and V[:, :k], L2-normalised, are the shared embedding.

**Component support.** Without whitening, a strong programme present in only one dataset can still produce a large singular value, because the other dataset always has some noise variance along any gene direction. For each component j, form the gene loading w_j proportional to Z1^T u_j + Z2^T v_j and measure var(Z1 w_j) and var(Z2 w_j) in units of the average per-gene variance (1 after standardising). Real shared structure is well above 1 in both datasets; a one-sided programme sits near 1 in the dataset that lacks it. `select_shared_components` keeps components above a threshold (3 here) in both.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/representation/036-cca-integration/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "036-cca-integration",
      "seed": 7,
      "paired_views": {
        "n_cells": 2000,
        "dims_x_y": [
          10,
          8
        ],
        "canonical_correlations_sample": [
          0.882,
          0.498,
          0.095
        ],
        "canonical_correlations_population": [
          0.885,
          0.471,
          0.0
        ],
        "max_abs_diff_svd_vs_eigen_reference": 4.4e-16,
        "variates_unit_variance_max_error": 6.7e-15,
        "shared_latent_r2_from_first_2_canonical_variates": [
          0.817,
          0.635
        ],
        "shared_latent_r2_from_top_2_pcs_of_pooled_features": [
          0.018,
          0.007
        ]
      },
      "two_batches": {
        "n_cells": [
          240,
          240
        ],
        "genes": 150,
        "type_fractions": {
          "batch1": [
            0.5,
            0.3,
            0.2
          ],
          "batch2": [
            0.2,
            0.3,
            0.5
          ]
        },
        "diagonal_cca_components": [
          {
            "singular_value": 3475.0,
            "variance_along_component_batch1": 12.58,
            "variance_along_component_batch2": 19.73,
            "abs_corr_with_batch_only_programme": 0.22
          },
          {
            "singular_value": 2701.0,
            "variance_along_component_batch1": 13.99,
            "variance_along_component_batch2": 9.96,
            "abs_corr_with_batch_only_programme": 0.079
          },
          {
            "singular_value": 1660.0,
            "variance_along_component_batch1": 1.33,
            "variance_along_component_batch2": 44.54,
            "abs_corr_with_batch_only_programme": 0.967
          },
          {
            "singular_value": 397.0,
            "variance_along_component_batch1": 1.99,
            "variance_along_component_batch2": 1.68,
            "abs_corr_with_batch_only_programme": 0.01
          },
          {
            "singular_value": 380.0,
            "variance_along_component_batch1": 1.88,
            "variance_along_component_batch2": 1.63,
            "abs_corr_with_batch_only_programme": 0.012
          }
        ],
        "components_kept_variance_at_least_3_in_both": [
          0,
          1
        ],
        "methods": {
          "pooled_pca_2": {
            "label_transfer_accuracy_10nn": 0.404,
            "batch_mixing_20nn": 0.759,
            "max_abs_corr_batch2_axes_with_batch_only_programme": 0.879
          },
          "pooled_pca_5": {
            "label_transfer_accuracy_10nn": 0.938,
            "batch_mixing_20nn": 0.327,
            "max_abs_corr_batch2_axes_with_batch_only_programme": 0.917
          },
          "diagonal_cca_5": {
            "label_transfer_accuracy_10nn": 0.892,
            "batch_mixing_20nn": 0.781,
            "max_abs_corr_batch2_axes_with_batch_only_programme": 0.926
          },
          "diagonal_cca_selected": {
            "label_transfer_accuracy_10nn": 0.996,
            "batch_mixing_20nn": 0.52,
            "max_abs_corr_batch2_axes_with_batch_only_programme": 0.172
          }
        }
      }
    }

</details>

## Reading the result
**Paired views.** 2000 cells measured in two views (10 and 8 features). Each view has a strong private factor (sd 4 loadings) and a weaker 2D factor shared with the other view. The sample canonical correlations (0.882, 0.498, 0.095) sit close to the exact population values (0.885, 0.471, 0.0); the third is pure sampling noise around zero. The SVD solver and the eigenvalue reference agree to 4e-16, and the variates have unit variance to 7e-15. The first two canonical variates explain 0.817 and 0.635 of the variance of the two shared latent factors, while the top two PCs of the pooled 18 features explain 0.018 and 0.007: PCA follows the large private factors, CCA follows what the views share.

**Two batches.** 240 + 240 cells, 150 genes, three cell types in different proportions; batch 2 has gene-wise scale and offset differences and a strong programme of its own on 50 genes. Diagonal CCA gives two large components (singular values 3475 and 2701) with variance well above 1 in both batches (12.58/19.73 and 13.99/9.96): these are the cell-type axes. The third component (1660) is also large, but its variance is 1.33 in batch 1 and 44.54 in batch 2 and it correlates 0.967 with the batch-only programme score; the support check drops it, and components 4 and 5 are noise (variance under 2 in both). Results by embedding:
- Pooled PCA with 2 PCs: label transfer 0.404, because one of the two PCs is the batch-2 programme (correlation 0.879).
- Pooled PCA with 5 PCs: transfer recovers (0.938) but the batches stay apart (mixing 0.327), because the programme axis separates batch-2 cells from batch-1 cells.
- Diagonal CCA with all 5 components: transfer 0.892 and the programme is still present (0.926).
- Diagonal CCA with the two supported components: transfer 0.996, programme correlation 0.172, mixing 0.52.

Mixing is below 1 even for the good embedding because the cell-type proportions differ between batches (50 % vs 20 % of type 0), so a perfectly integrated space is not expected to mix uniformly.

## Use it in your own project
- `cca(X, Y, k, reg=0.0)` with paired X (n, p), Y (n, q) returns `(A, B, rho)`; project with `(X - X.mean(0)) @ A`. Reduce each view to 20–50 PCs first, or use `reg > 0`.
- `diagonal_cca(X1, X2, k, keep=None)` takes log-normalised expression of two datasets on the same genes (cells x genes, e.g. 2000 shared variable genes) and returns per-cell embeddings `(E1, E2, singular_values, Vt)`.
- `component_support(X1, X2, k)` and `select_shared_components(X1, X2, k, min_var=3.0)` check each component before you use it.
- `label_transfer_accuracy` and `batch_mixing` are simple diagnostics; pass your own labels.

For large data use the CCA-based integration in Seurat (R), or move to scanpy-based tools; for paired multimodal data, scikit-learn's `CCA` or a ridge/sparse CCA package. The n1 x n2 matrix here needs a truncated or randomised SVD once each dataset has more than a few thousand cells.

## Limits
Diagonal CCA ignores within-dataset gene covariance, so it is not the CCA optimum and a strong one-sided programme can enter its top components; the support threshold is a heuristic. Classical CCA overfits badly when p or q is not much smaller than n. CCA only aligns linear structure; it does not correct expression values, and a cell type present in one dataset only has no partner and will be forced onto the nearest shared axis.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
