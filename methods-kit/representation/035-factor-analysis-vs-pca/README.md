# Methods Kit 035 — Factor analysis versus PCA under gene-specific noise

**Area:** representation · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Genes differ widely in how noisy they are: lowly expressed genes, genes with bursty transcription and genes hit by measurement artefacts can carry far more variance than signal. PCA has no noise model and ranks directions by total variance, so a handful of noisy genes can pull components towards themselves. Factor analysis (FA) adds a separate noise variance per gene and estimates it. This item fits FA by EM from scratch and compares it with PCA and probabilistic PCA on data with planted factors and planted noisy genes.

**Background:** factor analysis fitted by EM; Rubin & Thayer, Psychometrika 1982. Probabilistic PCA and its closed-form solution; Tipping & Bishop, Journal of the Royal Statistical Society B 1999. A minimal NumPy implementation of these ideas.

## Where it helps
- Low-dimensional representations of scRNA-seq or imaging panels in which some genes are much noisier than others, so that components should follow shared co-variation, not single noisy genes.
- Comparing gene panels measured in different units or with different efficiencies (FA does not care about per-gene scale).
- Estimating each gene's unexplained variance, a useful per-gene quality measure.
- In your own project it is the linear-Gaussian ancestor of count-based factor models and of the decoder in single-cell variational autoencoders.

## How it works
- Model: x = L z + e with z ~ N(0, I_k) and e ~ N(0, diag(psi)), so cov(x) = L L^T + diag(psi). PPCA is the special case psi_j = sigma^2 for all genes; PCA is its limit as sigma^2 goes to 0.
- PPCA closed form: with eigenvalues lambda_1 >= ... of the sample covariance, sigma^2 = mean(lambda_{k+1..p}) and L = U_k (Lambda_k - sigma^2 I)^{1/2}. Its subspace is the PCA subspace.
- FA has no closed form. EM: E-step beta = L^T C^{-1} with C = L L^T + diag(psi), E[z z^T] = I - beta L + beta S beta^T; M-step L <- S beta^T E[z z^T]^{-1}, psi <- diag(S - L beta S). Each iteration does not decrease the likelihood. The code starts from the PPCA solution.
- Scale: if gene j is multiplied by d_j, the FA solution maps exactly (row j of L times d_j, psi_j times d_j^2), because the model is equivariant under diagonal rescaling. PCA's eigenvectors change, which is why PCA results depend on whether genes are standardised.
- The comparison measure is the largest principal angle between the estimated and the true loading subspace (0 degrees = same subspace).

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/representation/035-factor-analysis-vs-pca/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "035-factor-analysis-vs-pca",
      "seed": 7,
      "data": "500 cells x 40 genes, 3 factors; noise variance ~0.3 for 34 genes and 20.0 for 6 noisy genes",
      "em": {
        "iterations": 225,
        "loglik_first": -25783.75,
        "loglik_last": -25358.47,
        "largest_decrease_between_iterations": 0.0
      },
      "noise_variance_recovery": {
        "fa_psi_mean_noisy_genes": 19.679,
        "fa_psi_mean_other_genes": 0.286,
        "true_psi_mean_noisy_genes": 20.0,
        "true_psi_mean_other_genes": 0.293,
        "ppca_single_sigma2": 3.134
      },
      "heteroscedastic_max_angle_to_true_loading_subspace_deg": {
        "factor_analysis": 7.06,
        "pca": 31.91,
        "ppca": 31.91
      },
      "pca_loading_weight_on_6_noisy_genes": 0.36,
      "fa_loading_weight_on_6_noisy_genes": 0.087,
      "true_loading_weight_on_6_noisy_genes": 0.09,
      "isotropic_max_angle_to_true_loading_subspace_deg": {
        "factor_analysis": 3.03,
        "pca": 3.03,
        "ppca": 3.03
      },
      "after_rescaling_genes_by_factors_0.22_to_4.5": {
        "fa_angle_between_unscaled_back_fit_and_original_fit_deg": 0.0,
        "fa_psi_relative_change_after_unscaling": 1.54e-06,
        "pca_angle_between_unscaled_back_fit_and_original_fit_deg": 49.84
      }
    }

## Reading the result
EM runs 225 iterations, the log-likelihood rises from -25783.75 to -25358.47, and it never falls between iterations. FA recovers the noise structure: the six noisy genes get an estimated psi of 19.679 on average (true 20.0) and the others 0.286 (true 0.293). PPCA has to describe all genes with one noise variance, 3.134, which fits neither group.

With gene-specific noise the FA loading subspace is 7.06 degrees from the true one at worst, while PCA and PPCA (same subspace) are 31.91 degrees off. PCA puts 0.36 of its loading weight on the six noisy genes, against 0.09 in the true loadings; FA puts 0.087 there. With equal noise on every gene the three methods coincide (3.03 degrees each), so FA costs nothing when noise is homogeneous.

After multiplying each gene by a factor between 0.22 and 4.5 and fitting again, the FA solution maps back onto the original one (angle 0.0 degrees, psi within a relative 1.54e-06), whereas the PCA subspace moves by 49.84 degrees: PCA depends on gene units, FA does not.

## Use it in your own project
- `factor_analysis(X, k, n_iter=500, tol=1e-8)` takes (cells, genes) log-normalised expression and returns `L (genes, k)` and `psi (genes,)`. Factor scores for cells are the posterior means `(X - X.mean(0)) @ np.linalg.solve(L @ L.T + np.diag(psi), L)`.
- `ppca(X, k)` and `pca_loadings(X, k)` give the comparisons; `max_principal_angle(A, B)` compares any two loading subspaces, for example across batches or bootstrap resamples.
- Loadings are defined only up to rotation (L R for orthogonal R). Apply varimax if you want interpretable factors, and compare subspaces, not individual columns.
- The EM here inverts a genes x genes matrix; for thousands of genes use the Woodbury identity or scikit-learn's `FactorAnalysis`. For counts, move to a count likelihood (for example GLM-PCA or scVI).

## Limits
Gaussian noise on log-normalised data is an approximation for counts. FA can produce Heywood cases (psi_j near 0) when a gene is almost entirely explained by the factors; the code floors psi at 1e-6. k must be chosen separately. With few cells per gene the per-gene noise estimates are themselves noisy.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
