# Methods Kit 093 — Imputing unmeasured genes in spatial data from a single-cell reference

**Area:** spatial-methods · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Predict unmeasured spatial genes from a transcriptomic reference linked by shared panel genes. The example uses masked measured genes to check how much the panel supports.

**Background:** Reference-based transcript prediction, Abdelaal et al., Genome Research 2020. This example implements Gaussian-weighted nearest-neighbour regression in a shared expression space.

## Where it helps

Use a full single-cell reference to explore what might be learned from a targeted imaging panel. Holding out measured genes provides an assay-specific check before interpreting predictions for absent genes.

## How it works

Standardise shared genes with the reference means and scales. For each spatial cell, find its nearest reference cells and average their unmeasured-gene values with weights that decay with squared distance. Refit the neighbour search with one measured gene removed to assess a known target.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/spatial-methods/093-spatial-gene-imputation-reference/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "093-spatial-gene-imputation-reference",
      "seed": 7,
      "mse_two_missing_genes": {
        "reference_mean": [
          1.0475,
          0.4144
        ],
        "one_panel_gene": [
          0.2788,
          0.4167
        ],
        "four_panel_genes": [
          0.0261,
          0.017
        ]
      },
      "leave_one_panel_gene_out_mse": [
        0.03,
        0.032,
        0.049,
        0.023
      ]
    }

</details>

## Reading the result

The four shared genes yield low error for both missing genes. With one shared gene, the second target is about as hard to predict as using the reference mean.

## Use it in your own project

Call `impute(reference_panel, reference_genes, spatial_panel, neighbors=10, bandwidth=1.)` with aligned (cell, gene) arrays. The two panel matrices must share column order. Use scikit-learn neighbours for larger references or SpaGE for explicit domain adaptation.

## Limits

Predictions remain within the range of matched reference values. A spatial cell state missing from the reference or technical shifts between panels can invalidate expression matching.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
