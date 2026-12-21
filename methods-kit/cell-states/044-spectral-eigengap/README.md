# Methods Kit 044 — Spectral clustering with eigengap selection

**Area:** Clustering and annotation · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

This example clusters a kNN graph in the coordinates of its smallest Laplacian eigenvectors. A gap in the eigenvalues suggests a plausible number of communities.

**Background:** Normalised graph-Laplacian clustering, Ng, Jordan & Weiss, NeurIPS 2001. This example implements the core ideas in NumPy.

## Where it helps

Separate curved cell states whose coordinates overlap under Euclidean centroid clustering.

## How it works

For adjacency A and degree matrix D, form L = I - D^(-1/2) A D^(-1/2). Inspect the gap after each of the smallest eigenvalues, then cluster row-normalised eigenvectors with k-means.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/cell-states/044-spectral-eigengap/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "044-spectral-eigengap",
      "seed": 7,
      "blobs": {
        "planted_k": 5,
        "first_8_eigenvalues": [
          0.0,
          0.0027,
          0.00756,
          0.01257,
          0.03998,
          0.3549,
          0.40255,
          0.41664
        ],
        "k_from_eigengap": 5,
        "ARI_spectral": 1.0,
        "ARI_kmeans_same_k": 1.0
      },
      "two_rings": {
        "planted_k": 2,
        "k_from_eigengap": 6,
        "ARI_spectral": 1.0,
        "ARI_kmeans": -0.0017
      },
      "zero_eigenvalues_of_3_component_graph": 3
    }

</details>

## Reading the result

The eigengap gives five groups for the blob data and overestimates the number of rings for the selected neighbourhood graph. Clustering with the known two-ring count cleanly separates the rings.

## Use it in your own project

Construct `A = knn_graph(X, k)` for cell embeddings, then use `laplacian_spectrum(A)`, `eigengap_k(vals, k_max)`, and `spectral_cluster(A, k, rng)`. Use SciPy sparse solvers or scikit-learn for larger embeddings.

## Limits

The eigengap depends on the graph construction. Small neighbourhoods can split a continuum and disconnected components produce multiple zero eigenvalues.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
