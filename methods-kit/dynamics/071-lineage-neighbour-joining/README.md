# Methods Kit 071 — Reconstructing lineage trees from categorical readouts by neighbour joining

**Area:** Trajectories, velocity and fate · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

This example turns observed categorical readouts into pairwise dissimilarities and reconstructs an unrooted lineage tree. A synthetic clade matrix isolates the effect of missing observations on the recovered topology.

**Background:** Neighbour joining, Saitou & Nei, Molecular Biology and Evolution 1987. Tree comparison, Robinson & Foulds, Mathematical Biosciences 1981. This example implements the core ideas in NumPy.

## Where it helps

Analyse previously acquired categorical observations of sampled cells when shared feature states carry evidence about ancestry.

## How it works

For each pair of rows, compute the fraction of jointly observed features with different categories. Neighbour joining chooses the pair that minimises (m - 2)D(i,j) minus both row sums among m remaining nodes. Compare internal splits using normalised Robinson–Foulds distance.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/dynamics/071-lineage-neighbour-joining/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "cells": 24,
      "features": 46,
      "missing_fraction": 0.2563,
      "robinson_foulds_by_input": {
        "complete_calls": 0.0,
        "incomplete_calls": 0.3333,
        "unrelated_tree": 0.9048
      }
    }

</details>

## Reading the result

The complete matrix gives an exact reconstruction because its disagreements correspond to path lengths in the underlying tree. Masking entries distorts those distances, so some splits are lost.

## Use it in your own project

Pass an integer matrix (cells, features) to `categorical_distance(observations)`. Use the same encoding within each feature and -1 for missing calls. Then call `neighbour_joining(D)` and `splits_from_joins(joins, len(D))`. scikit-bio offers production neighbour joining.

## Limits

A pair with no shared features has undefined distance. Missing values or coincidental category matches can violate the tree-metric assumptions. The output has no inferred root, and the synthetic clade indicators describe a data-analysis idealisation.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
