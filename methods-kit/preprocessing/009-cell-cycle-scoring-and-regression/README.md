# Methods Kit 009 — Cell-cycle scoring and what regressing it out removes

**Area:** Preprocessing · **Kind:** build · **Runtime:** < 1 s · **Dependencies:** NumPy

Summarize cell-cycle expression with abundance-matched controls, then remove the measured linear association with those scores. The simulation exposes when cell-type differences also change.

**Background** Marker-based cell-cycle scoring with expression-matched control genes follows Tirosh et al., Science (2016).

## Where it helps

Compare variation driven by cycling to variation associated with cell identity in single-cell atlases. Fit and inspect the cycle effect before using corrected expression for an embedding.

## How it works

A module score subtracts mean expression over selected control genes from the mean over markers in each cell. Controls are sampled from equal-sized abundance bins. Least squares on the centered score covariates removes the fitted linear component while preserving each gene's original overall mean.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/preprocessing/009-cell-cycle-scoring-and-regression/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "009-cell-cycle-scoring-and-regression",
      "seed": 7,
      "depth_effect_corr_with_score": {
        "raw_set_mean_S": 0.652,
        "control_subtracted_S": -0.026
      },
      "phase_call_accuracy": 0.763,
      "phase_call_accuracy_by_true_phase": {
        "G1": 0.638,
        "S": 1.0,
        "G2M": 1.0
      },
      "variance_removed_by_regression": {
        "S_markers": 0.179,
        "G2M_markers": 0.191,
        "typeB_genes": 0.038
      },
      "type_A_minus_B_gap_before_after": {
        "typeA_genes_no_cycle_link": [
          0.987,
          0.907
        ],
        "typeA_genes_with_cycle_link": [
          1.414,
          1.129
        ]
      },
      "mean_score_A_minus_B": {
        "S": 0.149,
        "G2M": 0.239
      }
    }

</details>

## Reading the result

Control subtraction reduces the association with the simulated cell-wide expression offset. Cycle regression removes more cycling-marker variance than pure type-marker variance, and it attenuates part of the biology shared with the cycle.

## Use it in your own project

Supply a normalized expression matrix (cells, genes), marker column indices for each phase and a seed to module_score. Give regress_out one score vector per row of its covariate array. Seurat and Scanpy provide full cell-cycle scoring workflows.

## Limits

Marker performance is tissue dependent. A phase call is a heuristic, and removing the score can remove relevant differences when cell type, cell state or growth are associated with phase.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
