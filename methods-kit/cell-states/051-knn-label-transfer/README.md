# Methods Kit 051 — kNN label transfer with confidence and rejection

**Area:** Clustering and annotation · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

A neighbour vote transfers cell labels from a reference embedding. This example compares rejection by vote share, reference distance and their combination.

**Background:** Nearest-neighbour classification, Cover & Hart, IEEE Transactions on Information Theory 1967. Classification with rejection, Chow, IEEE Transactions on Information Theory 1970. This example implements the core ideas in NumPy.

## Where it helps

Transfer reference annotations while surfacing query cells that lack nearby support.

## How it works

Find k reference neighbours per query, assign their weighted majority label, and retain the winning label only when vote share and distance meet the chosen thresholds. Estimate the reference distance threshold by excluding self-neighbours.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/cell-states/051-knn-label-transfer/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "051-knn-label-transfer",
      "seed": 7,
      "reference_cells": 240,
      "query_cells": 200,
      "novel_query_cells": 40,
      "distance_cutoff_99th_pct_of_reference": 4.526,
      "median_vote_share_known_vs_novel": [
        1.0,
        0.799
      ],
      "rules": {
        "plain_vote_no_rejection": {
          "known_cells_kept": 1.0,
          "accuracy_on_kept_known": 0.994,
          "novel_cells_rejected": 0.0
        },
        "vote_share_ge_0.6_only": {
          "known_cells_kept": 0.988,
          "accuracy_on_kept_known": 0.994,
          "novel_cells_rejected": 0.175
        },
        "vote_share_ge_0.9_only": {
          "known_cells_kept": 0.938,
          "accuracy_on_kept_known": 1.0,
          "novel_cells_rejected": 0.775
        },
        "distance_cutoff_only": {
          "known_cells_kept": 0.994,
          "accuracy_on_kept_known": 0.994,
          "novel_cells_rejected": 1.0
        },
        "both": {
          "known_cells_kept": 0.981,
          "accuracy_on_kept_known": 0.994,
          "novel_cells_rejected": 1.0
        }
      }
    }

</details>

## Reading the result

The vote-only rule accepts many novel query cells. Reference distance detects the well-separated novel group in this particular simulation.

## Use it in your own project

Provide aligned reference and query matrices and a 1D label vector to `annotate(Xref, yref, Xq, k, min_conf, dist_cut)`. For large references use scikit-learn or PyNNDescent for neighbour search.

## Limits

A new state can overlap a known state. Hold out whole specimens and examine rejection by class and technology before fixing cutoffs.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
