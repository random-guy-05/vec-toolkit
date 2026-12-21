# Methods Kit 026 — Laplacian eigenmaps (spectral embedding) of a cell graph

**Area:** representation · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Laplacian eigenmaps embed the nodes of a graph using the smallest nontrivial eigenvectors of its Laplacian, so that strongly connected cells land close together. The same eigenvectors split a graph in two (the Fiedler vector), and the number of zero eigenvalues counts its connected components. This item implements the normalised version and checks it against closed-form spectra of cycle and path graphs.

**Background:** Laplacian eigenmaps; Belkin & Niyogi, Neural Computation 2003. A minimal NumPy implementation of the idea. Spectral embedding of a kNN graph is the default initialisation of UMAP.

## Where it helps
- A graph-based embedding of cells that preserves connectivity, as a start point for UMAP- or t-SNE-style layouts.
- Splitting a population into two along its weakest connection (Fiedler vector) and checking whether a kNN graph is disconnected.
- Spatial data: embedding a graph of neighbouring cells in a tissue section.
- Cell-cycle and other closed trajectories, which appear as a ring in the first two coordinates.

## How it works
For a symmetric weight matrix W with degrees D, the Laplacian is L = D - W. The embedding Y minimises

    sum_ij W_ij |y_i - y_j|^2 = tr(Y^T L Y)   subject to   Y^T D Y = I,  Y^T D 1 = 0

which is the generalised eigenproblem L y = lambda D y. It is solved here through the symmetric matrix I - D^-1/2 W D^-1/2 and y = D^-1/2 v. The smallest eigenvalue is 0 with a constant eigenvector (one per connected component) and is dropped. For a cycle graph on n nodes the normalised eigenvalues are 1 - cos(2 pi j / n), each double; for a path they are 1 - cos(pi j / (n - 1)). The tests check both.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/representation/026-laplacian-eigenmaps/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "026-laplacian-eigenmaps",
      "seed": 7,
      "cycle_graph_40_nodes": {
        "computed": [
          0.0,
          0.012312,
          0.012312,
          0.048943,
          0.048943,
          0.108993
        ],
        "closed_form": [
          0.0,
          0.012312,
          0.012312,
          0.048943,
          0.048943,
          0.108993
        ]
      },
      "path_graph_40_nodes": {
        "computed": [
          0.0,
          0.003243,
          0.01295,
          0.029058,
          0.051464,
          0.080021
        ],
        "closed_form": [
          0.0,
          0.003243,
          0.01295,
          0.029058,
          0.051464,
          0.080021
        ]
      },
      "noisy_cycle_300_cells_knn_10": {
        "eigenvalues_1_and_2": [
          0.0035,
          0.00395
        ],
        "radius_coefficient_of_variation": 0.057,
        "angle_agreement_up_to_rotation_and_reflection": 0.9963
      },
      "two_communities": {
        "cross_population_edges": 76,
        "eigenvalue_1": 0.03394,
        "eigenvalue_2": 0.16839,
        "fiedler_sign_accuracy": 0.965,
        "zero_eigenvalues_when_the_populations_are_far_apart": 2
      }
    }

</details>

## Reading the result
The computed spectra of the 40-node cycle and path graphs match their closed forms to six decimals; the cycle's eigenvalues come in equal pairs (0.012312, 0.012312, 0.048943, ...), which is why a ring needs two coordinates. A noisy closed trajectory of 300 cells in 8 dimensions gives two near-equal small eigenvalues (0.0035 and 0.00395), a radius coefficient of variation of 0.057 in the first two coordinates, and angles that agree with the true phase to a resultant length of 0.996 (1 would be perfect, up to rotation and reflection). Two communities of 100 cells joined by 76 kNN edges have one small eigenvalue (0.034) followed by a gap to 0.168, and the sign of the Fiedler vector assigns 96.5% of cells to the right community. If the two populations are moved apart, the graph has exactly 2 zero eigenvalues.

## Use it in your own project
`knn_graph(X, k, sigma=None)` builds a symmetric kNN graph (binary or heat-kernel weights) from an (n, d) array; `laplacian_eigenmaps(W, n_comp=2, normalised=True)` returns `(Y, eigenvalues, n_zero)`. Always check `n_zero`: more than one means the embedding of the leading coordinates describes which component a cell belongs to, not its position. Pick k so the graph is connected. For large graphs use a sparse Laplacian and scipy.sparse.linalg.eigsh (or the spectral initialisation in your embedding library); dense eigh costs O(n^3).

## Limits
Dense eigendecomposition limits this code to about 2000 cells. Eigenvectors are defined up to sign, and up to rotation within degenerate eigenspaces. Spectral coordinates are not distance preserving: they emphasise the slow modes of the graph, so local detail beyond the first few components is lost.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
