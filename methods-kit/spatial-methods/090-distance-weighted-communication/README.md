# Methods Kit 090 — Distance-weighted cell–cell communication scores

**Area:** spatial-methods · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Estimate spatial co-expression between a ligand in one cell type and a receptor in another using distance-decaying weights. A synthetic tissue illustrates how an independently measured response can inform the distance scale.

**Background:** Spatial proximity in transcript-based communication analysis, Dries et al., Genome Biology 2021, and Cang et al., Nature Methods 2023. This example uses an exponential weighting rule and profile least squares.

## Where it helps

An imaging experiment can provide coordinates and expression for two cell groups as well as a response readout at individual cells. The distance scale offers a way to compare how local the measured response is in different sections.

## How it works

For distance d, weight each sender by exp(−d/ℓ), with zero weight on the same cell. Sum weighted ligand expression across the chosen senders, multiply by each receiver's receptor expression and average within receiver type. The range fit regresses the synthetic response on that weighted exposure for each candidate ℓ and chooses the best explained variance.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/spatial-methods/090-distance-weighted-communication/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "090-distance-weighted-communication",
      "seed": 7,
      "n_cells": 1500,
      "n_senders": 69,
      "n_receivers": 905,
      "true_decay_length": 0.06,
      "range_fit": {
        "length_grid": [
          0.01,
          0.0125,
          0.0157,
          0.0197,
          0.0248,
          0.0311,
          0.039,
          0.0489,
          0.0613,
          0.077,
          0.0965,
          0.1211,
          0.1519,
          0.1906,
          0.2391,
          0.3
        ],
        "exp_kernel_best_length": 0.0613,
        "exp_kernel_best_R2": 0.921,
        "step_kernel_best_radius": 0.1211,
        "step_kernel_best_R2": 0.846,
        "exp_kernel_R2_at_length_0.01": 0.264
      },
      "mean_received_Lig1_by_distance_to_nearest_sender": {
        "0.00-0.03": 41.988,
        "0.03-0.06": 28.108,
        "0.06-0.12": 14.791,
        "0.12-0.24": 3.811,
        "0.24-1.50": 0.394
      },
      "type0_to_type1": {
        "Lig1-Rec1 (planted, type 0 -> type 1)": {
          "score": 18.399,
          "p": 0.005
        },
        "Lig2-Rec2": {
          "score": 1.447,
          "p": 0.045
        },
        "Lig3-Rec3": {
          "score": 1.155,
          "p": 0.975
        },
        "Lig4-Rec4": {
          "score": 1.177,
          "p": 0.97
        }
      },
      "Lig1-Rec1_type0_to_type2_bystanders": {
        "score": 6.09,
        "p": 0.005
      },
      "unstructured_pairs_fraction_p_below_0.05": 0.074,
      "n_permutations": 199
    }

## Reading the result

The planted length is 0.06 and the best fitted exponential length is 0.0613. Bystander cells also show an elevated co-expression statistic because the spatial signal reaches them in the simulation. The permutation values describe a co-expression null.

## Use it in your own project

Call `pairwise_distances(coords)` with an (n, 2) coordinate matrix in physical units. Supply (n, p) ligand and receptor matrices aligned by cell and pair to `communication_scores(W, L, R, types, n_types)`. For large tissues, use a radius graph or an established spatial framework such as Giotto.

## Limits

Spatial gradients, cell density and transcript abundance can produce high co-expression without a measured interaction. Use a restricted null when cells are exchangeable only within tissue regions. The exponential kernel is a phenomenological weighting model. Treat each fitted range as conditional on that choice.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
