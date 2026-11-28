# Methods Kit 061 — Diffusion pseudotime from a root cell

**Area:** Trajectories, velocity and fate · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Diffusion pseudotime assigns every cell a number that grows with how far a random walk on the cell graph has to go to reach it from a root cell. Because the walk follows the data manifold, it orders cells along curved trajectories where a straight-line distance would fold back. This item gives you the kernel, the eigendecomposition and the DPT distance, and checks the closed spectral form against the definition as a sum of random-walk powers.

**Background:** Diffusion pseudotime; Haghverdi, Büttner, Wolf, Buettner & Theis, Nature Methods 2016, building on diffusion maps (Coifman & Lafon 2006) and the adaptive kernel of Haghverdi et al., Bioinformatics 2015. This is a minimal NumPy implementation of the idea, not the published software.

## Where it helps
- scRNA or imaging-derived time courses where cells lie on a curved one-dimensional manifold (embryonic lineages, differentiation).
- Ordering cells of one lineage before fitting gene trends, velocity or growth models along that axis.
- A cheap, deterministic baseline to compare other pseudotime methods against; it needs only a feature matrix and a root.

## How it works
Build a symmetric kernel `K` on cells (here a locally scaled Gaussian, `K_ij = sqrt(2 s_i s_j/(s_i^2+s_j^2)) exp(-d_ij^2/(s_i^2+s_j^2))` with `s_i` the distance to the k-th neighbour), optionally divide by `q_i q_j` with `q` the row sums to remove density effects. With degrees `d`, the random walk is `P = D^-1 K`; its eigenvalues `lambda_k` and right eigenvectors `psi_k` come from the symmetric matrix `D^-1/2 K D^-1/2`.

The DPT distance sums over all walk lengths:

    dpt(x, y)^2 = sum_{k>=1} (lambda_k / (1 - lambda_k))^2 (psi_k(x) - psi_k(y))^2

which equals the norm of `sum_{t>=1}(P^t - 1 pi^T)` differences. Choices that matter: the neighbour count `k` (it sets the kernel width), whether to density-normalise, and the root. Pseudotime is the distance from the root.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/dynamics/061-diffusion-pseudotime/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "061-diffusion-pseudotime",
      "seed": 7,
      "n_cells": 400,
      "spearman_with_true_arc_position": {
        "dpt_from_end_root": 0.9994,
        "euclidean_distance_from_end_root": 0.721
      },
      "root_in_the_middle": {
        "spearman_dpt_vs_abs_offset_from_root": 0.9914
      },
      "spectral_vs_matrix_definition_max_rel_diff": 0.0,
      "top_eigenvalues": [
        1.0,
        0.9933,
        0.9727,
        0.9366,
        0.8897
      ]
    }

## Reading the result
The demo places 400 cells on a 270-degree arc with noise and uses the cell at one end as root. DPT correlates with true arc position at Spearman 0.9994, while straight-line distance from the root gives only 0.721, because the far end of the arc comes back towards the root. With the root in the middle, DPT tracks the absolute offset from the root (0.9914), as it should. The spectral formula agrees with the matrix definition (maximum relative difference 0.0 at 10 decimals). The top eigenvalue is 1.0 and the next ones are 0.9933, 0.9727, 0.9366, 0.8897: slow modes along the arc.

## Use it in your own project
    from tool import adaptive_kernel, dpt_from_root
    K = adaptive_kernel(X, k=10)          # X: (n_cells, n_features), e.g. top PCs
    pt = dpt_from_root(K, root=root_idx)  # (n_cells,)

Use 20 to 50 principal components rather than raw genes. The dense `n x n` matrices limit this to a few thousand cells; for larger data use a sparse kNN kernel and a sparse eigensolver, as in scanpy's `dpt` or `destiny`. Pick the root from biology (earliest stage, a progenitor marker), not from the data alone.

## Limits
The graph must be connected (otherwise eigenvalues of 1 appear and distances blow up). DPT assumes one dominant path from the root; with branches, distances along different branches are not comparable without extra steps (see item 063). Pseudotime has arbitrary units and is not real time (see item 075).

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
