# Methods Kit 053 — Hierarchical annotation with fallback to parent cell types

**Area:** Clustering and annotation · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

Hierarchical annotation represents cell identity at multiple levels of specificity. This example stops at a parent label when the posterior among its children is too diffuse.

**Background:** Hierarchical reference classification, Lin et al., Molecular Systems Biology 2020 (scClassify). This example implements the core ideas in NumPy.

## Where it helps

Assign a broad lineage label when the atlas contains several known sibling types and the query may include a novel subtype.

## How it works

Fit reference profiles on the leaves of a user-supplied tree. At each node compute conditional support among children, move down the highest-supported branch above threshold, and otherwise return the current node.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/cell-states/053-hierarchical-annotation/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "053-hierarchical-annotation",
      "seed": 7,
      "query_cells": 280,
      "novel_cells": 40,
      "novel_leaf_parent": "cardiac",
      "flat_leaf_classifier": {
        "consistent": 0.857,
        "exact_leaf": 0.857,
        "novel_cells_called_atrial_or_ventricular": 1.0
      },
      "hierarchical_by_threshold": {
        "tau_0": {
          "consistent": 0.857,
          "exact_leaf_known_cells": 1.0,
          "mean_depth": 2.71,
          "novel_cells_stopped_at_cardiac": 0.0
        },
        "tau_0.9": {
          "consistent": 0.9,
          "exact_leaf_known_cells": 0.996,
          "mean_depth": 2.67,
          "novel_cells_stopped_at_cardiac": 0.3
        },
        "tau_0.99": {
          "consistent": 0.932,
          "exact_leaf_known_cells": 0.996,
          "mean_depth": 2.64,
          "novel_cells_stopped_at_cardiac": 0.525
        },
        "tau_0.999": {
          "consistent": 0.961,
          "exact_leaf_known_cells": 0.988,
          "mean_depth": 2.6,
          "novel_cells_stopped_at_cardiac": 0.725
        }
      }
    }

</details>

## Reading the result

Higher thresholds move more unseen cardiac subtypes to their correct parent. The highest threshold also reduces a few exact calls on known leaves.

## Use it in your own project

Use `fit_tree(Xref, yref, tree, sd2=None)` with cells by features, leaf identifiers and a parent map, then `annotate(model, X, tau)`. scClassify provides a production hierarchy and classifiers.

## Limits

The threshold needs independent validation. A novel population far from every reference can still receive a narrow confident label under a relative posterior.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
