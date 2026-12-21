# Methods Kit 189 — How many shared genes do you need to integrate two platforms?

**Area:** generalization · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Measure how the size and composition of a shared gene panel affect cell-type transfer between platforms. Synthetic panels contrast random selection with ranking genes on the labelled reference.

**Background:** Cross-dataset cell-type transfer, Stuart et al., Cell 2019. This example uses a nearest-centroid baseline and an empirical saturation curve.

## Where it helps

Estimate how many genes from an existing atlas might support annotation in a targeted spatial assay. Compare candidate sets with the same size when deciding which shared genes to prioritise.

## How it works

Simulate shared gene programs with platform-specific offsets and gains. Measure held-out transfer accuracy as random or source-ranked panels grow, optionally z-scoring each platform. Fit an empirical saturating curve to the random-panel result.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generalization/189-shared-genes-needed-platform-integration/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "189-shared-genes-needed-platform-integration",
      "seed": 7,
      "n_genes_total": 200,
      "n_cell_types": 6,
      "fraction_informative_genes": 0.285,
      "shared_panel_sizes": [
        1,
        2,
        4,
        8,
        16,
        32,
        64,
        128,
        200
      ],
      "accuracy_random_panels_standardised": [
        0.2233,
        0.3044,
        0.3967,
        0.5381,
        0.7107,
        0.9267,
        0.9924,
        0.9999,
        1.0
      ],
      "accuracy_f_ranked_panels_standardised": [
        0.5056,
        0.77,
        0.9389,
        1.0,
        1.0,
        1.0,
        1.0,
        1.0,
        1.0
      ],
      "accuracy_random_panels_not_standardised": [
        0.1986,
        0.2826,
        0.338,
        0.3064,
        0.5587,
        0.773,
        0.9505,
        0.9959,
        1.0
      ],
      "saturating_fit_random_panels": {
        "plateau": 1.0,
        "tau": 13.644,
        "m95": 40.875
      }
    }

</details>

## Reading the result

Source-ranked genes reach high accuracy with fewer features than random panels in the example. Standardisation helps transfer under the planted gain and offset model. The saturation fit estimates about 41 genes to reach 95% of the estimated improvement above chance.

## Use it in your own project

Supply aligned (cells, genes) source and target matrices and (cells,) type labels to `accuracy_curve`. Estimate marker rankings on the source and use independent target labels for evaluation. Scanpy provides marker ranking and integration tools for real datasets.

## Limits

The number of useful features depends on population diversity, marker effects, platform differences and model choice. A plateau fit is descriptive and sensitive to the tested panel sizes.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
