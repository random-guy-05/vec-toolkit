# Toolkit 138 — Filling a target 3D geometry with types and expression from a reference stage

**Area:** baselines · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

For a spatial task you often have, or have predicted, the cell positions of the target stage, plus a measured spatial reference at a nearby stage. The simplest useful baseline fills each target position with the type and expression of nearby reference cells. This item does that by kNN in normalised coordinates, shows what goes wrong in raw coordinates once the tissue has grown, and shows the trade-off in the number of neighbours.

## Why it matters for the next edition
3D MERFISH heart and embryo tasks at an interpolated or extrapolated stage need expression at every predicted position. Geometry and expression are often built separately; this is the join between them. The join can lose a lot if the coordinate frames are not matched, or if the neighbourhood is too small (noisy) or too large (spatial gradients wiped out).

## What the tool does
Simulator: an ellipsoidal tissue whose size grows as `R(t) = exp(growth * t)`; cell type is set by the normalised anterior-posterior coordinate `u = x / (2R)` (four bands), and expression has a type mean plus a spatial gradient `grad_g * u`.

- **Normalisation:** centre each cloud on its centroid, then divide by its RMS radius (`rms`, default) or per-axis sd (`axis`). `raw` uses coordinates as they are.
- **kNN transfer:** for each target cell take the k nearest reference cells; the label is the majority vote, expression is the neighbours' mean.
- **Temporal shift (optional):** add a per-type shift `m_k(t1) - m_k(t0)`, for example from a scRNA type-mean trend. Here the true shift is used to show what the step is worth.
- **Floor:** type-blind random reference cells.

Evaluation against the truth at t1: label accuracy, per-cell expression RMSE against the true cells, and RMSE against the noise-free mean (type mean plus gradient), which isolates the predictable part. These are illustrative checks, not challenge metrics.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/baselines/138-spatial-expression-transfer/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "138-spatial-expression-transfer",
      "seed": 7,
      "main_scenario_growth_0.25": {
        "rms_k1": {
          "label_accuracy": 0.921,
          "expr_rmse_vs_cells": 0.8625,
          "expr_rmse_vs_noise_free_mean": 0.6753
        },
        "rms_k10": {
          "label_accuracy": 0.924,
          "expr_rmse_vs_cells": 0.6849,
          "expr_rmse_vs_noise_free_mean": 0.4131
        },
        "rms_k300": {
          "label_accuracy": 0.877,
          "expr_rmse_vs_cells": 0.7621,
          "expr_rmse_vs_noise_free_mean": 0.5357
        },
        "raw_k10": {
          "label_accuracy": 0.865,
          "expr_rmse_vs_cells": 0.7452,
          "expr_rmse_vs_noise_free_mean": 0.5125
        },
        "rms_k10_plus_type_shift": {
          "label_accuracy": 0.924,
          "expr_rmse_vs_cells": 0.6489,
          "expr_rmse_vs_noise_free_mean": 0.3502
        },
        "random_type_blind": {
          "label_accuracy": 0.268,
          "expr_rmse_vs_cells": 1.3988,
          "expr_rmse_vs_noise_free_mean": 1.2862
        }
      },
      "growth_sweep": {
        "growth=0.0": {
          "size_ratio_t1_over_t0": 1.0,
          "rms_k10_accuracy": 0.924,
          "raw_k10_accuracy": 0.963
        },
        "growth=0.25": {
          "size_ratio_t1_over_t0": 1.284,
          "rms_k10_accuracy": 0.924,
          "raw_k10_accuracy": 0.865
        },
        "growth=0.5": {
          "size_ratio_t1_over_t0": 1.649,
          "rms_k10_accuracy": 0.924,
          "raw_k10_accuracy": 0.784
        },
        "growth=1.0": {
          "size_ratio_t1_over_t0": 2.718,
          "rms_k10_accuracy": 0.924,
          "raw_k10_accuracy": 0.66
        }
      }
    }

## Reading the result
- Normalised kNN keeps about 92% label accuracy whatever the growth, because positions only rescale. Raw coordinates fall from about 96% (no growth) to 66% when the tissue is 2.7x larger.
- With no growth, raw coordinates are slightly better: centring on a sampled centroid adds a small offset (here about 0.08 units in x) that shifts the band boundaries. Normalisation costs a little when frames already match and saves a lot when they do not.
- k=10 beats k=1 on expression (it averages away the reference cells' own noise) and beats k=300 (which blurs the spatial gradient and lowers label accuracy).
- Adding the per-type temporal shift lowers the noise-free RMSE further; the remaining error is the gradient blur plus boundary mislabels.
- RMSE against real cells cannot fall below the cells' own noise; compare methods on the same column.

## Use it on your own predictions
    from tool import knn_transfer, normalise
    labels, X = knn_transfer(ref_pos, ref_labels, ref_X, tgt_pos, k=10, mode="rms", K=n_types, shift=None)
    # ref_pos (n, 3), ref_labels (n,) ints, ref_X (n, G); tgt_pos (m, 3); shift: optional (K, G)
Align orientation first (axis direction and handedness); this tool only removes translation and isotropic or per-axis scale. Pick k by holding out part of the reference and transferring onto its own positions.

## Limits
- The simulated tissue grows isotropically and its pattern scales with size. Real growth is anisotropic and regions grow at different rates; then a global normalisation leaves local misregistration.
- Centroid and RMS radius are estimated from the cells you have. A cropped or partially sectioned target shifts both and moves every boundary.
- The type is a deterministic function of position here, so label accuracy is a clean measure. Real tissues have mixed neighbourhoods and the majority vote loses rare types.
- Brute-force distances are O(n m) memory; for large data, tile the target cells.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
