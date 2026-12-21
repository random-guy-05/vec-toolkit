# Methods Kit 100 — Cell-type assortativity on a spatial graph

**Area:** spatial-methods · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Measure whether cells of the same type share spatial edges more often than expected from the types found at edge ends. Compare local enrichment with shuffles that preserve how often each type occurs at each node degree.

**Background:** Categorical assortativity on networks, Newman, Physical Review Letters 2002. Spatial neighbourhood enrichment by label permutation, Palla et al., Nature Methods 2022.

## Where it helps

Summarise like-type clustering in a segmented tissue graph before inspecting the individual type pairs. Use the same edge construction when comparing samples.

## How it works

Count each undirected edge in both directions and normalise the mixing matrix to sum to one. The baseline for identical types is the squared norm of the edge-end frequencies. Divide observed excess agreement by the possible excess. Shuffle labels only among cells with the same number of neighbours for a one-sided test that holds the edge-end frequencies fixed.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/spatial-methods/100-cell-type-assortativity/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "100-cell-type-assortativity",
      "seed": 7,
      "patterns": {
        "regional": {
          "assortativity": 0.9412,
          "permutation_p_for_positive_assortativity": 0.005,
          "permutation_mean": -0.0019
        },
        "mixed": {
          "assortativity": 0.0229,
          "permutation_p_for_positive_assortativity": 0.22,
          "permutation_mean": -0.0055
        },
        "checkerboard": {
          "assortativity": -1.0,
          "permutation_p_for_positive_assortativity": 1.0,
          "permutation_mean": -0.0005
        }
      }
    }

</details>

## Reading the result

Regional labels produce assortativity 0.9412. The shuffled pattern is close to zero and the balanced checkerboard equals −1. The one-sided permutation test identifies the regional pattern as the positive case.

## Use it in your own project

Call `mixing_matrix(labels, edges)` with an (n,) label vector and integer (e, 2) edge indices. Use `permutation_test` when labels are exchangeable within node degree. NetworkX and Squidpy provide graph statistics and type-specific enrichment.

## Limits

A single coefficient can conceal opposing trends across label pairs. If few nodes share each degree, shuffling may leave most labels unchanged. Further restrictions may be needed when cell-type prevalence varies across anatomical compartments.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
