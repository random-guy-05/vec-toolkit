# Methods Kit 017 — PCA on sparse counts without densifying: implicit centring

**Area:** Preprocessing · **Kind:** build · **Runtime:** ~2 s · **Dependencies:** NumPy

Calculate centered principal components of a sparse cell-by-gene matrix by applying the centering correction inside matrix products. The example checks the leading singular values and subspace against a dense reference.

**Background** Implicit centering is a rank-one operator identity. Randomized subspace iteration follows Halko, Martinsson & Tropp, SIAM Review (2011).

## Where it helps

Estimate leading PCs on sparse transcript counts when materializing a fully centered matrix is expensive. Apply a zero-preserving transform such as log1p while keeping the compressed representation.

## How it works

For column means μ, Xc V = XV−1(μᵀV), and XcᵀU = XᵀU−μ(1ᵀU). The sparse operator applies these products in random subspace iteration, then the projected matrix yields approximate singular values and loadings.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/preprocessing/017-sparse-pca-implicit-centring/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "017-sparse-pca-implicit-centring",
      "seed": 7,
      "shape": [
        2000,
        1000
      ],
      "fraction_nonzero": 0.1387,
      "memory_MB": {
        "csr": 6.67,
        "dense_centred_float64": 16.0
      },
      "top_singular_values_dense_reference": [
        72.53,
        66.95,
        63.49,
        62.06,
        58.76
      ],
      "implicit_centring_by_power_iterations": {
        "0": {
          "max_rel_singular_value_error": 0.601,
          "max_principal_angle_deg": 61.214,
          "operator_products": 40
        },
        "1": {
          "max_rel_singular_value_error": 0.0468,
          "max_principal_angle_deg": 21.531,
          "operator_products": 80
        },
        "2": {
          "max_rel_singular_value_error": 0.00147,
          "max_principal_angle_deg": 1.746,
          "operator_products": 120
        },
        "4": {
          "max_rel_singular_value_error": 1.75e-06,
          "max_principal_angle_deg": 0.055,
          "operator_products": 200
        }
      },
      "without_centring": {
        "abs_cosine_first_component_with_gene_mean": 1.0,
        "max_principal_angle_deg_vs_true_pcs": 13.57
      }
    }

</details>

## Reading the result

More power iterations reduce the error relative to the centered dense reference at the cost of additional operator products. The first uncentered component is nearly aligned with the column means.

## Use it in your own project

Construct a CSR from data, column indices and row offsets, then pass a CentredOperator wrapping it to randomized_pca. Output scores are U multiplied columnwise by the singular values. For large data use a SciPy sparse LinearOperator and a sparse iterative SVD.

## Limits

The demo includes a dense reference calculation so it can measure numerical error. The teaching CSR stores a row-index cache included in the memory estimate. The low-rank sketch matrices are still dense.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
