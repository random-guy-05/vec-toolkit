# Methods Kit 047 — Comparing clusterings with ARI, NMI and AMI

**Area:** Clustering and annotation · **Kind:** teach · **Runtime:** <10 s · **Dependencies:** NumPy

This example compares partitions of the same cells by pair agreement and mutual information. The simulations show how adjusting for chance changes the interpretation as the candidate partition gets finer.

**Background:** Adjusted Rand index, Hubert & Arabie, Journal of Classification 1985. Adjusted mutual information, Vinh, Epps & Bailey, JMLR 2010. This example implements the core ideas in NumPy.

## Where it helps

Compare an annotation with a graph partition or assess stability over preprocessing settings.

## How it works

A contingency table counts co-occurring labels. ARI adjusts pair agreement for chance, and AMI subtracts expected mutual information under fixed marginals. NMI divides mutual information by the mean label entropy.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/cell-states/047-ari-nmi-ami/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "047-ari-nmi-ami",
      "seed": 7,
      "n_cells": 200,
      "true_classes": 5,
      "random_labels_vs_truth_mean_of_15": {
        "2_random_clusters": {
          "Rand": 0.4995,
          "NMI": 0.0077,
          "ARI": -0.001,
          "AMI": -0.0012
        },
        "5_random_clusters": {
          "Rand": 0.6829,
          "NMI": 0.0258,
          "ARI": 0.0002,
          "AMI": 0.0
        },
        "10_random_clusters": {
          "Rand": 0.7428,
          "NMI": 0.0463,
          "ARI": -0.0019,
          "AMI": -0.004
        },
        "20_random_clusters": {
          "Rand": 0.774,
          "NMI": 0.101,
          "ARI": 0.0012,
          "AMI": 0.003
        },
        "40_random_clusters": {
          "Rand": 0.7887,
          "NMI": 0.1764,
          "ARI": -0.0002,
          "AMI": -0.0017
        },
        "80_random_clusters": {
          "Rand": 0.7965,
          "NMI": 0.2704,
          "ARI": -0.0002,
          "AMI": -0.001
        }
      },
      "structured_disagreements": {
        "identical": {
          "ARI": 1.0,
          "NMI": 1.0,
          "AMI": 1.0
        },
        "each_class_split_in_two": {
          "ARI": 0.6044,
          "NMI": 0.8228,
          "AMI": 0.8136
        },
        "two_classes_merged": {
          "ARI": 0.7791,
          "NMI": 0.9057,
          "AMI": 0.9037
        },
        "20pct_labels_scrambled": {
          "ARI": 0.5647,
          "NMI": 0.5504,
          "AMI": 0.5385
        }
      }
    }

</details>

## Reading the result

For independent labels, raw Rand and NMI rise as the random partition gets finer. The adjusted indices stay near zero. Splitting each class and merging classes have different effects on agreement.

## Use it in your own project

Use `ari(a, b)`, `nmi(a, b)` and `ami(a, b)` on label vectors for the same cells in the same order. scikit-learn has production implementations of all three metrics.

## Limits

A single agreement value can obscure rare-class mismatches. Review the contingency table alongside the index.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
