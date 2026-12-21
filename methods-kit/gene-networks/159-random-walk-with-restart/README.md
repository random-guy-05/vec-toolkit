# Methods Kit 159 — Random walk with restart for gene prioritisation

**Area** Gene networks · **Kind** build · **Dependencies** NumPy

Rank nodes by stationary proximity to a supplied set of seed nodes in a developmental co-expression graph. A restart step keeps probability centred on the supplied seeds.

**Background** Page et al., Stanford InfoLab technical report, 1999, described PageRank with teleportation. Köhler et al., American Journal of Human Genetics, 2008, used network walks for gene prioritization.

## Where it helps

Use a fixed, curated expression graph to explore neighbours of markers for an annotated developmental state. Compare rankings across independent graph builds.

## How it works

Normalize adjacency rows to transition probabilities. Update p ← (1 − r)Pᵀp + r p0, with p0 the supplied distribution on seed nodes. Isolated nodes retain probability visited there.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/gene-networks/159-random-walk-with-restart/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "stationary_mass": [
        0.44243,
        0.18547,
        0.19475,
        0.14581,
        0.03154,
        0.0,
        0.0
      ],
      "ordered_nodes": [
        0,
        2,
        1,
        3,
        4,
        5,
        6
      ],
      "total_mass": 1.0
    }

</details>

## Reading the result

Nodes in the component with seeds receive mass according to network proximity. The disconnected component stays at zero. The result sums to one.

## Use it in your own project

`walk(adjacency, seed_weights, restart=0.3)` accepts a square nonnegative weighted graph and a matching nonnegative vector. Use scipy.sparse or NetworkX for larger graphs.

## Limits

Graph hubs may dominate some rankings. Results depend on edge weights and the seed set. Stationary proximity describes the provided graph and does not establish biological regulation.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
