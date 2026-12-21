# Methods Kit 025 — Diffusion maps with density normalisation

**Area:** representation · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

A diffusion map embeds cells with the leading eigenvectors of a random walk on a similarity graph. Whether those eigenvectors describe the shape of the trajectory or the uneven way cells were sampled along it depends on one parameter, the density normalisation alpha. This item implements the construction, and tests it on a curve sampled with a steep density gradient, where the correct first coordinate is known in closed form.

**Background:** diffusion maps; Coifman & Lafon, Applied and Computational Harmonic Analysis 2006. Use for single-cell trajectories and pseudotime: Haghverdi, Buettner & Theis, Bioinformatics 2015 (diffusion maps for single-cell data). A minimal NumPy implementation of the idea.

## Where it helps
- Ordering cells along a differentiation or developmental trajectory when some stages are heavily oversampled and others rare.
- Getting low-dimensional coordinates for branching processes that PCA bends.
- Deciding how much sampling density (a property of the experiment) should influence an embedding of cell states (a property of the biology).

## How it works
With a Gaussian kernel K(x, y) = exp(-|x - y|^2 / eps) and q(x) = sum_y K(x, y):

    K_alpha = K / (q(x)^alpha q(y)^alpha)
    P = D_alpha^-1 K_alpha          (row-stochastic random walk)
    coordinates: lambda_j^t psi_j,  j = 1, 2, ...

In the limit of many cells and small eps, alpha = 0 gives the operator of a diffusion with a drift set by the sampling density, alpha = 1/2 the Fokker-Planck operator, and alpha = 1 the Laplace-Beltrami operator of the manifold itself, independent of density. For a segment of length L the first nontrivial eigenfunction of the latter is cos(pi t / L). Here P is not diagonalised directly: the symmetric conjugate D^-1/2 K_alpha D^-1/2 is, which is numerically safer and gives the same eigenvalues.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/representation/025-diffusion-maps-density-normalised/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "025-diffusion-maps-density-normalised",
      "seed": 7,
      "n_cells": 500,
      "sampling": "density along the curve proportional to exp(-5 t / L)",
      "fraction_of_cells_in_first_tenth_of_curve": 0.372,
      "by_alpha": {
        "alpha_0.0": {
          "largest_eigenvalues": [
            1.0,
            0.83031,
            0.75043,
            0.55738
          ],
          "row_sums_of_P_max_error": 0.0,
          "abs_corr_psi1_with_cos_pi_t_over_L_uniform_in_arclength": 0.8107,
          "abs_spearman_psi1_with_arclength": 1.0,
          "psi1_fraction_of_range_reached_at_half_arclength": 0.047
        },
        "alpha_0.5": {
          "largest_eigenvalues": [
            1.0,
            0.92201,
            0.81571,
            0.60914
          ],
          "row_sums_of_P_max_error": 0.0,
          "abs_corr_psi1_with_cos_pi_t_over_L_uniform_in_arclength": 0.9221,
          "abs_spearman_psi1_with_arclength": 1.0,
          "psi1_fraction_of_range_reached_at_half_arclength": 0.163
        },
        "alpha_1.0": {
          "largest_eigenvalues": [
            1.0,
            0.96467,
            0.84505,
            0.63225
          ],
          "row_sums_of_P_max_error": 0.0,
          "abs_corr_psi1_with_cos_pi_t_over_L_uniform_in_arclength": 0.9965,
          "abs_spearman_psi1_with_arclength": 1.0,
          "psi1_fraction_of_range_reached_at_half_arclength": 0.425
        }
      }
    }

</details>

## Reading the result
500 cells lie on an arc with density proportional to exp(-5 t / L); 37% of them are in the first tenth of the arc. In every setting the first coordinate orders cells correctly (Spearman 1.0), so a pseudotime ordering survives any alpha. What changes is the geometry of the coordinate. Compared on a grid uniform in arclength, the first coordinate has correlation 0.811 with the true eigenfunction cos(pi t / L) for alpha = 0, 0.922 for alpha = 1/2 and 0.997 for alpha = 1. Half way along the arc the coordinate has travelled 4.7%, 16.3% and 42.5% of its range for the three settings (0.5 would be ideal): without normalisation almost all of the coordinate's range is spent crossing the sparse end of the arc. The eigenvalues also change: lambda_1 is 0.830, 0.922 and 0.965.

## Use it in your own project
`diffusion_map(X, eps, alpha=1.0, n_comp=3, t=1.0)` takes X of shape (n, d) (for example PCA scores) and returns `(coords, eigenvalues)`. Choose eps from the data, for example the squared median distance to the k-th neighbour, and check that the graph is connected: if the sparse end of a trajectory has spacing above sqrt(eps), the coordinates split there. With alpha = 1 the embedding is stable to resampling the same biology at different depths of coverage. For large data use a sparse kNN kernel and a Lanczos eigensolver (as in scanpy's diffusion map); this item uses a dense kernel for clarity.

## Limits
Dense n x n memory limits this code to a few thousand cells. alpha = 1 amplifies noise in the very sparsest regions, where q is estimated from few cells. The Laplace-Beltrami limit needs enough cells per eps-ball and a smooth manifold; branching points are not smooth.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
