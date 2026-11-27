# Toolkit 192 — Anatomy of the three task types on toy data: what you get, what you predict

**Area:** onboarding · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

The challenge has three task families: temporal scRNA, 3D spatial (heart and whole embryo) and perturbation. Each gives you different arrays and asks for a different kind of prediction. This item builds tiny toy stand-ins, prints what is given and what is asked with array shapes, classifies each target (interpolation, forward or backward extrapolation, perturbation transfer), and proposes local validation splits of the same kind using only training data.

## Why it matters for the next edition
The type of target decides what local validation is honest. An interpolation target should be validated by holding out an interior training stage; a forward extrapolation by holding out the last stage; a perturbation by predicting a known perturbation from control alone. Comparing the split's horizon (distance in days to the nearest training stage) with the target's tells you whether your local error is likely to be optimistic or pessimistic. The real stages, panels and formats are on the official site; these toys are invented.

## What the tool does
- `classify_target(train_stages, target)` returns the kind, the horizon (for interpolation, the distance to the nearer neighbour) and the bracketing stages.
- `mimic_splits(train_stages, target)` lists splits of the same kind: each interior stage held out for interpolation; the last stage (and the last two, if at least two stages remain) for forward extrapolation; the first stage for backward extrapolation. Each split reports its own horizon.
- `toy_tasks` builds the three toy task descriptions (shapes only).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/onboarding/192-task-anatomy/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "tasks": [
        {
          "family": "temporal scRNA (T1-like)",
          "given": {
            "E7.0": {
              "X": "583 x 300"
            },
            "E7.5": {
              "X": "487 x 300"
            },
            "E8.0": {
              "X": "417 x 300"
            }
          },
          "asked": {
            "stage": 8.5,
            "output": "cells x genes counts, same gene order as training"
          },
          "classification": {
            "kind": "extrapolation_forward",
            "horizon": 0.5,
            "bracket": [
              8.0,
              null
            ]
          },
          "mimic_local_splits": [
            {
              "train": [
                7.0,
                7.5
              ],
              "held_out": 8.0,
              "horizon": 0.5
            }
          ]
        },
        {
          "family": "3D spatial (T2-like)",
          "given": {
            "E7.0": {
              "X": "800 x 50",
              "xyz": "800 x 3"
            },
            "E7.5": {
              "X": "900 x 50",
              "xyz": "900 x 3"
            },
            "E8.0": {
              "X": "1000 x 50",
              "xyz": "1000 x 3"
            }
          },
          "asked": {
            "stage": 7.75,
            "output": "cells x panel genes + cells x 3 coordinates"
          },
          "classification": {
            "kind": "interpolation",
            "horizon": 0.25,
            "bracket": [
              7.5,
              8.0
            ]
          },
          "mimic_local_splits": [
            {
              "train": [
                7.0,
                8.0
              ],
              "held_out": 7.5,
              "horizon": 0.5
            }
          ]
        },
        {
          "family": "perturbation (T3-like)",
          "given": {
            "control": {
              "X": "700 x 300"
            },
            "knockout_A": {
              "X": "650 x 300"
            }
          },
          "asked": {
            "condition": "knockout_B",
            "output": "cells x genes counts for the unseen knockout"
          },
          "classification": {
            "kind": "perturbation_transfer",
            "note": "no held-out perturbation exists locally; one honest proxy is to predict knockout_A from control alone and compare with the real knockout_A"
          }
        }
      ],
      "reminder": "real stages, panels, cell limits and formats: see the official site"
    }

## Reading the result
- **Temporal (T1-like)**: three stages (583, 487 and 417 cells × 300 genes) and a target at E8.5, which is forward extrapolation with horizon 0.5. The only like-for-like split trains on E7.0 and E7.5 and holds out E8.0, also horizon 0.5. Holding out two stages would leave a single training stage, so it is not offered.
- **3D spatial (T2-like)**: each stage gives a cells × 50 expression table and a cells × 3 coordinate table with matching row counts. The target E7.75 is interpolation between E7.5 and E8.0 with horizon 0.25. The only interior split (hold out E7.5) has horizon 0.5, twice the target's, so local error will likely overstate how hard the target is.
- **Perturbation (T3-like)**: no held-out perturbation exists locally. The suggested proxy is to predict knockout_A from control alone and compare with the real knockout_A.

## Use it on your own predictions
    from tool import classify_target, mimic_splits
    classify_target([7.0, 7.5, 8.0, 8.5], 7.75)
    for split in mimic_splits(stages, target):
        train_on(split["train"]); score_on(split["held_out"])   # compare split["horizon"] with the target's
If the split horizons differ a lot from the target's, report that next to your local scores.

## Limits
- Stages, cell counts and panel sizes are invented; shapes are placeholders.
- Real tasks may have several specimens per stage and modalities with different gene panels; splits should hold out whole specimens.
- With few training stages there may be only one honest split, which gives a single, noisy error estimate.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
