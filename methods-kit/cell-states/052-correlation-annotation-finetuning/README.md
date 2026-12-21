# Methods Kit 052 — Correlation-to-reference annotation with fine-tuning

**Area:** Clustering and annotation · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

This example labels cells by Spearman correlation with reference profiles. Near-tied labels trigger additional rounds using genes that distinguish only the remaining candidate types.

**Background:** Reference correlation and fine-tuning, Aran et al., Nature Immunology 2019 (SingleR). This example implements the core ideas in NumPy.

## Where it helps

Improve discrimination among related subtypes after choosing a shared set of genes across reference and query.

## How it works

Select genes with the largest pairwise reference-profile differences. Score candidates by rank correlation, drop types well below the best score, and recompute the feature set over the remaining candidates until it stabilises.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/cell-states/052-correlation-annotation-finetuning/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "052-correlation-annotation-finetuning",
      "seed": 7,
      "types": 18,
      "families": 6,
      "query_cells": 360,
      "genes_used_first_round": 395,
      "genes_used_for_one_sibling_trio": 40,
      "first_round": {
        "accuracy": 0.75,
        "family_correct": 1.0
      },
      "after_fine_tuning": {
        "accuracy": 0.9,
        "family_correct": 1.0,
        "mean_rounds_used": 1.32
      },
      "by_reference_size": {
        "6_types": {
          "first_round_accuracy": 0.817,
          "fine_tuned_accuracy": 0.842
        },
        "12_types": {
          "first_round_accuracy": 0.887,
          "fine_tuned_accuracy": 0.929
        },
        "18_types": {
          "first_round_accuracy": 0.803,
          "fine_tuned_accuracy": 0.919
        },
        "24_types": {
          "first_round_accuracy": 0.81,
          "fine_tuned_accuracy": 0.921
        }
      }
    }

</details>

## Reading the result

Both passes identify the correct broad family in the demo. Fine-tuning improves exact subtype labels by focusing each ambiguous cell on its closest alternatives.

## Use it in your own project

Pass `Q` (cells, genes) and `R` (types, genes), using matching gene columns, to `annotate(Q, R, n_top, delta, max_rounds)`. SingleR supports real reference panels and annotation pruning.

## Limits

A poor initial candidate screen can remove the correct type before refinement. Reference coverage and reference quality constrain both passes.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
