# Toolkit 193 — Four modelling mistakes newcomers make, each with a check that catches it

**Area:** onboarding · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Some mistakes produce predictions that look fine on the obvious summary (the mean) and are badly wrong elsewhere. This catalogue plants four common ones in synthetic predictions, shows the symptom in numbers, and gives a small check function for each that you can run on your own arrays.

## Why it matters for the next edition
All task types ask for a population of cells, not a mean profile. Distribution-level metrics see spread, rare types and gene-gene structure; a quick look at means does not. These checks take seconds and catch the mistakes before a submission does. File-format mistakes are handled by the io area; these four are modelling mistakes.

## What the tool does
| Mistake | What happens | Check |
|---|---|---|
| mean collapse | averaging cells (type means, kNN smoothing, ensembling by averaging) keeps the mean, erases within-type spread | `check_spread(pred, truth)`: median per-feature SD ratio, well below 1 is a warning |
| in-sample scoring | scoring a resampling model on the cells it was built from rewards memorisation | `check_memorisation(pred, train)`: fraction of exact training copies; score only on unseen cells |
| rare-type loss | sharpening composition (`f^gamma`, argmax) removes small populations | `check_rare_types(pred_labels, truth_labels, k)`: TV distance and mass of types under 5% |
| independent genes | sampling each gene from its own marginal keeps every per-gene distribution, destroys cell identity | `check_correlation_structure(pred, truth)`: mean absolute difference of gene-gene correlations |

Data: 4 cell types with Gaussian expression around random centres, frequencies 55/30/12/3%.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/onboarding/193-modelling-mistakes-catalogue/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "catalogue": [
        {
          "mistake": "mean_collapse",
          "what_happens": "Averaging cells (type means, kNN smoothing, ensembling by averaging) keeps the mean and erases within-type spread.",
          "check": "check_spread(pred, truth) well below 1",
          "demo": {
            "good": {
              "mean_error": 0.0893,
              "spread_ratio": 1.0036
            },
            "collapsed": {
              "mean_error": 0.0893,
              "spread_ratio": 0.7533
            }
          }
        },
        {
          "mistake": "in_sample_scoring",
          "what_happens": "Scoring a model on the cells it was built from rewards memorisation.",
          "check": "score only against cells the model never saw; check_memorisation(pred, train)",
          "demo": {
            "nn_distance_vs_training_cells": 0.0,
            "nn_distance_vs_fresh_cells_same_stage": 4.7823,
            "fraction_exact_training_copies": 1.0
          }
        },
        {
          "mistake": "rare_type_loss",
          "what_happens": "Sharpening or argmax-style composition removes small populations.",
          "check": "check_rare_types(pred_labels, truth_labels, k)",
          "demo": {
            "honest_sampling": {
              "tv_distance": 0.0183,
              "rare_types": 1,
              "rare_mass_truth": 0.0292,
              "rare_mass_pred": 0.025
            },
            "over_confident_gamma3": {
              "tv_distance": 0.2908,
              "rare_types": 1,
              "rare_mass_truth": 0.0292,
              "rare_mass_pred": 0.0
            }
          }
        },
        {
          "mistake": "independent_genes",
          "what_happens": "Sampling each gene from its own marginal keeps every per-gene distribution but destroys cell identity.",
          "check": "check_correlation_structure(pred, truth)",
          "demo": {
            "good": {
              "corr_structure_error": 0.0475,
              "spread_ratio": 1.0108
            },
            "independent_genes": {
              "corr_structure_error": 0.304,
              "spread_ratio": 1.0108,
              "marginals_identical_to_good": true
            }
          }
        }
      ]
    }

## Reading the result
- **Mean collapse**: the mean error is the same, 0.0893, before and after collapsing, but the spread ratio drops from 1.0036 to 0.7533. It does not drop to 0 because differences between types remain; the within-type spread is what is gone.
- **In-sample scoring**: the resampled prediction is at nearest-neighbour distance 0.0 from its training cells (100% exact copies) but 4.7823 from fresh cells of the same population. Only the second number says anything about quality.
- **Rare-type loss**: honest sampling gives TV distance 0.0183 and keeps the rare type (0.025 against 0.0292 in truth). Sharpening with gamma 3 gives TV 0.2908 and removes the rare type completely (0.0).
- **Independent genes**: per-gene marginals are identical and the spread ratio is the same (1.0108), but the correlation-structure error rises from 0.0475 to 0.304.

## Use it on your own predictions
    from tool import check_spread, check_memorisation, check_rare_types, check_correlation_structure
    check_spread(P, T)                 # P, T: cells x features (e.g. log-normalised expression or PCs)
    check_memorisation(P, train)       # exact copies only
    check_rare_types(p_labels, t_labels, k)
    check_correlation_structure(P, T)  # use a few dozen informative genes or PCs
Compare against a held-out training stage when you do not have the truth.

## Limits
- Thresholds ("well below 1", "rare below 5%") are judgment calls.
- `check_memorisation` finds exact copies only; near-copies (copy plus small noise) need a nearest-neighbour distance comparison like the one in the demo.
- The nearest-neighbour and memorisation checks build a full distance matrix; subsample large arrays first (see item 194).

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
