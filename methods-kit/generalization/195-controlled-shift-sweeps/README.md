# Methods Kit 195 — Controlled shift sweeps for stress-testing your own model

**Area:** generalization · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Measure how a fixed cell-type classifier responds to controlled changes in expression data. Severity sweeps and reference comparisons reveal which shifts matter for an intended use.

**Background:** Controlled distribution-shift evaluation in a related setting, Hendrycks & Dietterich, ICLR 2019. This example applies the idea to synthetic gene gain, missing measurements, noise, offsets and composition changes.

## Where it helps

Check model sensitivity to realistic feature shifts from an instrument, sample quality or a change in population mixture. The same sweep can compare preprocessing choices on a held-out panel.

## How it works

Apply a selected shift to held-out cells over a specified severity grid while retaining common random draws within a repeat. Measure each cell set with the same trained model. Summarise the first tolerance crossing and average change over the sweep.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generalization/195-controlled-shift-sweeps/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "195-controlled-shift-sweeps",
      "seed": 7,
      "n_genes": 30,
      "n_types": 4,
      "tolerance_for_breakpoint": 0.05,
      "reps_per_severity": 5,
      "raw_centroids": {
        "clean_accuracy": 0.96,
        "offset": {
          "severities": [
            0.0,
            0.25,
            0.5,
            0.75,
            1.0,
            1.25,
            1.5,
            1.75,
            2.0
          ],
          "accuracy": [
            0.96,
            0.951,
            0.896,
            0.813,
            0.741,
            0.69,
            0.641,
            0.596,
            0.556
          ],
          "breakpoint": 0.438,
          "mean_loss_over_sweep": 0.1993
        },
        "gene_gain": {
          "severities": [
            0.0,
            0.1,
            0.2,
            0.3,
            0.4,
            0.5,
            0.6
          ],
          "accuracy": [
            0.96,
            0.947,
            0.879,
            0.777,
            0.674,
            0.595,
            0.532
          ],
          "breakpoint": 0.154,
          "mean_loss_over_sweep": 0.1903
        },
        "dropout": {
          "severities": [
            0.0,
            0.1,
            0.2,
            0.3,
            0.4,
            0.5,
            0.6
          ],
          "accuracy": [
            0.96,
            0.845,
            0.725,
            0.617,
            0.514,
            0.433,
            0.359
          ],
          "breakpoint": 0.043,
          "mean_loss_over_sweep": 0.3277
        },
        "noise": {
          "severities": [
            0.0,
            0.25,
            0.5,
            0.75,
            1.0,
            1.25,
            1.5,
            1.75,
            2.0
          ],
          "accuracy": [
            0.96,
            0.955,
            0.936,
            0.91,
            0.869,
            0.822,
            0.768,
            0.721,
            0.679
          ],
          "breakpoint": 0.75,
          "mean_loss_over_sweep": 0.11
        },
        "composition": {
          "severities": [
            0.0,
            0.2,
            0.4,
            0.6,
            0.8,
            1.0
          ],
          "accuracy": [
            0.96,
            0.962,
            0.963,
            0.966,
            0.969,
            0.972
          ],
          "breakpoint": null,
          "mean_loss_over_sweep": -0.0052
        }
      },
      "per_batch_standardised": {
        "clean_accuracy": 0.9592,
        "offset": {
          "severities": [
            0.0,
            0.25,
            0.5,
            0.75,
            1.0,
            1.25,
            1.5,
            1.75,
            2.0
          ],
          "accuracy": [
            0.959,
            0.959,
            0.959,
            0.959,
            0.959,
            0.959,
            0.959,
            0.959,
            0.959
          ],
          "breakpoint": null,
          "mean_loss_over_sweep": 0.0
        },
        "gene_gain": {
          "severities": [
            0.0,
            0.1,
            0.2,
            0.3,
            0.4,
            0.5,
            0.6
          ],
          "accuracy": [
            0.959,
            0.959,
            0.959,
            0.959,
            0.959,
            0.959,
            0.959
          ],
          "breakpoint": null,
          "mean_loss_over_sweep": 0.0
        },
        "dropout": {
          "severities": [
            0.0,
            0.1,
            0.2,
            0.3,
            0.4,
            0.5,
            0.6
          ],
          "accuracy": [
            0.959,
            0.851,
            0.754,
            0.68,
            0.603,
            0.542,
            0.493
          ],
          "breakpoint": 0.046,
          "mean_loss_over_sweep": 0.2663
        },
        "noise": {
          "severities": [
            0.0,
            0.25,
            0.5,
            0.75,
            1.0,
            1.25,
            1.5,
            1.75,
            2.0
          ],
          "accuracy": [
            0.959,
            0.952,
            0.935,
            0.906,
            0.864,
            0.816,
            0.762,
            0.716,
            0.675
          ],
          "breakpoint": 0.723,
          "mean_loss_over_sweep": 0.113
        },
        "composition": {
          "severities": [
            0.0,
            0.2,
            0.4,
            0.6,
            0.8,
            1.0
          ],
          "accuracy": [
            0.959,
            0.936,
            0.857,
            0.704,
            0.472,
            0.197
          ],
          "breakpoint": 0.268,
          "mean_loss_over_sweep": 0.2497
        }
      }
    }

</details>

## Reading the result

Per-batch standardisation absorbs shifts in gain and offset in the example. It loses accuracy when only the proportion of one type changes, since batch means and scales also reflect population composition.

## Use it in your own project

Call `shift_sweep(predict, X, y, kind, severities, reps=5, seed=0)` with held-out (cells, genes) features and labels. The predictor maps features to label indices. Add a custom metric for rare-cell or continuous outcomes, using scikit-learn metrics where appropriate.

## Limits

Interpret synthetic corruption levels against measured assay variation. Report performance on independent real data before drawing a transfer conclusion.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
