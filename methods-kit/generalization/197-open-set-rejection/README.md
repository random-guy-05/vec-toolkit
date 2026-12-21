# Methods Kit 197 — Open-set rejection: refusing to label cells of an unseen type

**Area:** generalization · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Give an atlas annotator an explicit unknown-type outcome. Two novelty scores illustrate complementary failure modes when a query class lies between known types or beyond them.

**Background:** Open-set recognition, Scheirer et al., IEEE TPAMI 2013. Mahalanobis novelty scoring, Lee et al., NeurIPS 2018. This example fits an LDA classifier and thresholds novelty on held-out known cells.

## Where it helps

Flag cells for review when a reference atlas may lack a type present in the query data. Flagged cells can be pooled for downstream inspection and marker analysis.

## How it works

Compute uncertainty as one minus the largest class probability or distance as the smallest class-conditional Mahalanobis distance. Choose each cutoff using a held-out known-class quantile. The combined rule splits the allowed known-type rejection rate across the two criteria.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generalization/197-open-set-rejection/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "197-open-set-rejection",
      "seed": 7,
      "alpha": 0.05,
      "repeats": 10,
      "known_types": [
        [
          0.0,
          0.0
        ],
        [
          4.0,
          0.0
        ],
        [
          0.0,
          4.0
        ],
        [
          4.0,
          4.0
        ]
      ],
      "unseen_types": {
        "between_types": [
          2.0,
          2.0
        ],
        "beyond_a_type": [
          9.0,
          0.0
        ]
      },
      "msp": {
        "known_cells_rejected": 0.0526,
        "accuracy_on_accepted_known_cells": 0.9738,
        "rejected_between_types": 0.3942,
        "auroc_between_types": 0.8848,
        "rejected_beyond_a_type": 0.0236,
        "auroc_beyond_a_type": 0.3222
      },
      "mahalanobis": {
        "known_cells_rejected": 0.0468,
        "accuracy_on_accepted_known_cells": 0.9565,
        "rejected_between_types": 0.0897,
        "auroc_between_types": 0.6865,
        "rejected_beyond_a_type": 0.9853,
        "auroc_beyond_a_type": 0.9969
      },
      "both": {
        "known_cells_rejected": 0.0485,
        "accuracy_on_accepted_known_cells": 0.9658,
        "rejected_between_types": 0.2739,
        "rejected_beyond_a_type": 0.972
      }
    }

</details>

## Reading the result

Low class certainty is more helpful for cells between familiar classes. Mahalanobis distance picks up almost all cells beyond the known type, which otherwise look confidently classifiable.

## Use it in your own project

Fit `OpenSetAnnotator(score='both').fit(X_train, y_train, X_cal)` with matched feature columns and separate known-class calibration cells. `predict(X)` returns type indices or −1 for unknown. scikit-learn supplies LDA and novelty detection baselines.

## Limits

The known-type rejection budget assumes exchangeable known cells. A new class that appears inside an established population may be impossible to identify from the selected features.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
