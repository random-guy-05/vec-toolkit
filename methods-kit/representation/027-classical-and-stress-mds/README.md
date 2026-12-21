# Methods Kit 027 — Classical and stress-majorisation MDS

**Area:** representation · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Multidimensional scaling turns a matrix of dissimilarities between cells, samples or states into coordinates whose distances approximate them. Two solutions are standard: classical MDS, a single eigendecomposition that is exact for Euclidean input, and stress majorisation (SMACOF), an iteration that directly minimises the mismatch of distances and handles input that is not Euclidean. This item implements both and shows when the iteration is worth its cost.

**Background:** classical scaling, Torgerson, Psychometrika 1952 (and Gower, Biometrika 1966); stress majorisation (SMACOF), de Leeuw, 1977, with the Guttman transform. A minimal NumPy implementation of these ideas.

## Where it helps
- Embedding a distance matrix that did not come from coordinates: graph geodesics, optimal-transport costs, pseudobulk distances between stages or perturbations, edit distances between lineage barcodes.
- Producing a start configuration for a layout, or checking how much of a distance structure fits in two dimensions.
- In your own project: when a quantity is natively a dissimilarity (not a feature vector), MDS is the first thing to try before a neighbour-embedding method.

## How it works
- Classical MDS: B = -1/2 J D^2 J with J = I - 11^T / n; coordinates are the top eigenvectors of B scaled by the square roots of their eigenvalues. For Euclidean D, B is positive semi-definite and the solution reproduces D exactly in as many dimensions as B has positive eigenvalues. It is equivalent to PCA scores when D is the Euclidean distance between feature vectors.
- Stress: sum_{i<j} (d_ij(Y) - delta_ij)^2. SMACOF repeats the Guttman transform Y <- (1/n) B(Y) Y, with B_ij = -delta_ij / d_ij and B_ii the negative row sum. The stress never increases from one iteration to the next, but the iteration can end in a local minimum, so start from the classical solution or from several random starts.
- If delta is not Euclidean, B has negative eigenvalues; classical MDS then drops them silently, and SMACOF can do better because it targets distances directly.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/representation/027-classical-and-stress-mds/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "027-classical-and-stress-mds",
      "seed": 7,
      "exactly_euclidean_input": {
        "classical_procrustes_error": 0.0,
        "classical_stress": 0.0,
        "negative_eigenvalues": 0
      },
      "euclidean_6d_squeezed_into_2d": {
        "classical_normalised_stress": 0.2097,
        "smacof_normalised_stress": 0.1563,
        "smacof_iterations": 219,
        "smacof_never_increased_stress": true
      },
      "rolled_sheet_geodesic_dissimilarities": {
        "negative_eigenvalue_share_of_total_absolute_eigenvalue_mass": 0.1329,
        "variance_share_of_first_two_coordinates": 0.8808,
        "classical_normalised_stress": 0.0767,
        "smacof_normalised_stress": 0.0587,
        "smacof_iterations": 89,
        "smacof_start_stress_equals_classical": true
      }
    }

</details>

## Reading the result
For 150 points in a plane the classical solution recovers the configuration up to rotation (Procrustes error 0, stress 0, no negative eigenvalues). For a 6D point cloud squeezed into 2D no exact solution exists: classical MDS reaches a normalised stress of 0.210, SMACOF started from it reaches 0.156 after 219 iterations, and the stress never increased. For shortest-path distances on a kNN graph of a rolled-up sheet, which are not Euclidean, the double-centred matrix has negative eigenvalues carrying 13.3% of its absolute eigenvalue mass, and the first two coordinates carry 88.1% of the positive variance. Classical stress is 0.077 and SMACOF reduces it to 0.059.

## Use it in your own project
`classical_mds(D, n_comp)` takes a symmetric (n, n) dissimilarity matrix and returns `(Y, eigenvalues)`; look at the eigenvalues before choosing n_comp, and at the negative ones as a measure of non-Euclideanness. `smacof(D, n_comp, init=None)` starts from classical MDS by default and returns `(Y, stress history)`. `procrustes_error` aligns two configurations. For n above a few thousand use landmark MDS (classical MDS on a subset, then project the rest) or a sparse stress model; dense n x n matrices and the O(n^2) cost per SMACOF iteration limit this code.

## Limits
Unit weights only; no missing entries; no non-metric (rank-based) variant. Stress minimisation has local minima. Distances in 2D cannot represent a high-dimensional structure; check the normalised stress and the eigenvalue spectrum before reading cluster shapes in the plot.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
