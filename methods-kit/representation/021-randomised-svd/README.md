# Methods Kit 021 — Randomised SVD with an accuracy check against exact SVD

**Area:** representation · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A truncated SVD or PCA of a large cell-by-gene matrix only needs the top few singular triplets, yet an exact SVD costs the full matrix. Randomised SVD multiplies the matrix by a random test matrix to sketch its range, optionally sharpens the sketch with power iterations, and runs an exact SVD on the small projected matrix. This item implements the recipe and measures it against the exact SVD and against the best possible rank-k error.

**Background:** randomised range finder and randomised SVD; Halko, Martinsson & Tropp, SIAM Review 2011. A minimal NumPy implementation of the idea in that paper.

## Where it helps
- PCA of scRNA-seq matrices with 10^5 to 10^6 cells, where only 30 to 50 components are kept.
- Latent semantic indexing of ATAC peak matrices and any other tall, nearly low-rank matrix.
- Quick checks of how many components a dataset has before committing to a full decomposition.
- In your own project it is the engine under most "fast PCA" options; knowing the oversampling and power-iteration knobs tells you when a fast PCA is safe to trust.

## How it works
1. Draw a Gaussian matrix Omega (n x (k+p)); p is the oversampling (10 is a common default).
2. Form Y = A Omega, then q power iterations Y <- A (A^T Y), with a QR after each product so small directions survive rounding.
3. Q = orth(Y). Compute B = Q^T A (small), its exact SVD B = Ub S Vt, and return U = Q Ub.

With q = 0 the error is controlled by the tail of the spectrum: E ||A - QQ^T A||_F <= sqrt(1 + k/(p-1)) * sqrt(sum_{j>k} s_j^2). When the spectrum decays slowly, as it does for expression data, each power iteration raises the tail to a higher power and shrinks the effective noise. The floor for any rank-k approximation is s_{k+1} (spectral norm) by the Eckart-Young theorem.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/representation/021-randomised-svd/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "021-randomised-svd",
      "seed": 7,
      "shape": [
        2000,
        300
      ],
      "k": 10,
      "optimal_spectral_error_s_k_plus_1": 22.1227,
      "by_power_iterations": {
        "n_iter_0": {
          "max_rel_singular_value_error": 0.17245,
          "spectral_error_over_optimal": 1.4396,
          "frobenius_error_over_optimal": 1.1609,
          "subspace_cosine_min": 0.26797
        },
        "n_iter_1": {
          "max_rel_singular_value_error": 0.04551,
          "spectral_error_over_optimal": 1.0038,
          "frobenius_error_over_optimal": 1.0068,
          "subspace_cosine_min": 0.85148
        },
        "n_iter_2": {
          "max_rel_singular_value_error": 0.01055,
          "spectral_error_over_optimal": 1.0016,
          "frobenius_error_over_optimal": 1.0013,
          "subspace_cosine_min": 0.95032
        },
        "n_iter_4": {
          "max_rel_singular_value_error": 0.00088,
          "spectral_error_over_optimal": 1.0,
          "frobenius_error_over_optimal": 1.0001,
          "subspace_cosine_min": 0.99653
        }
      },
      "spectral_error_over_optimal_by_oversampling_n_iter_1": {
        "oversample_0": 1.4348,
        "oversample_5": 1.0366,
        "oversample_10": 1.0038,
        "oversample_20": 1.0001
      }
    }

## Reading the result
The matrix is 2000 x 300 with a slowly decaying spectrum, so s_11 = 22.12 is the best possible spectral error at k = 10. With no power iterations the spectral error is 1.44 times optimal and the weakest leading direction has cosine 0.27 with its exact counterpart: the sketch is not good enough. One power iteration brings the error to 1.004 times optimal, two to 1.002, four to 1.000 with a minimum subspace cosine of 0.997. Oversampling matters in the same way: with p = 0 the error is 1.43 times optimal, with p = 10 it is 1.004. Error in the singular values themselves falls from 17% to under 0.1%.

## Use it in your own project
`randomized_svd(A, k, oversample=10, n_iter=2, seed=0)` takes a dense (m, n) float array and returns `U (m,k)`, `s (k,)`, `Vt (k,n)`. For PCA, centre the columns first; for a sparse matrix, replace `A @ X` and `A.T @ X` with sparse products and apply the centring implicitly (see the implicit-centring item of this kit). Check quality with `spectral_norm_error` against a run with larger `n_iter` or `oversample`: if the answer does not move, it has converged. For large production runs use the randomised solver in scikit-learn (`PCA(svd_solver="randomized")`) or ARPACK-based Lanczos routines.

## Limits
The bound is on the expected error; a single run can be worse. Slowly decaying spectra need q of 2 to 4. Each power iteration is two passes over the data, which matters for out-of-core matrices. Singular vectors beyond the first few converge more slowly than the singular values.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
