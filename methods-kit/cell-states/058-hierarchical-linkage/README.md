# Methods Kit 058 — Hierarchical clustering by linkage and tree cuts

**Area:** Clustering and annotation · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

This example constructs agglomerative trees by single, complete and average linkage. A chain between two dense groups illustrates how linkage changes the cut.

**Background:** Hierarchical linkage updates, Lance & Williams, The Computer Journal 1967. This example implements the core ideas in NumPy.

## Where it helps

See how the grouping of reference profiles depends on whether assembly requires every pair to be close or only a connecting bridge.

## How it works

Agglomeration repeatedly merges the closest pair of groups. Update distances with the minimum for single linkage, maximum for complete linkage, or the size-weighted mean for average linkage. A fixed-count cut stops at the corresponding merge.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/cell-states/058-hierarchical-linkage/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "by_linkage": {
        "single": {
          "two_cluster_sizes": [
            14,
            15
          ],
          "final_height": 0.4
        },
        "complete": {
          "two_cluster_sizes": [
            12,
            17
          ],
          "final_height": 4.135
        },
        "average": {
          "two_cluster_sizes": [
            14,
            15
          ],
          "final_height": 3.3
        }
      }
    }

</details>

## Reading the result

The methods produce different final heights and a different split for the chain-connected data. Inspect both cluster sizes and the gap in merge heights before choosing a cut.

## Use it in your own project

Pass a cells-by-features matrix to `linkage(features, method)` and feed the merge array to `cut(merges, n_clusters)`. SciPy linkage and fcluster provide production APIs.

## Limits

Dense distance matrices grow quadratically. Feature scaling affects all three linkage choices and tied merges can give more than one equivalent tree.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
