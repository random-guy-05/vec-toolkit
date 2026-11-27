# Toolkit 189 — Reading per-metric leaderboard columns: which defect moves which column

**Area:** onboarding · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

A leaderboard row often shows several metric columns, such as expression distribution, composition, spatial organisation and differential expression. When one column is low, newcomers usually assume the matching part of their model is broken. This item plants one known defect at a time in a synthetic spatial prediction and measures how far each of four toy metrics moves. The resulting fingerprint shows that some defects stay in one column and others spill into several.

## Why it matters for the next edition
Per-metric scores are often the main feedback a leaderboard gives you, and every reading costs a submission. Reading them well saves submissions. On 3D tasks, spatial columns respond to geometry and neighbourhoods; on perturbation tasks, DE columns respond to the direction of change, but also to composition errors. The fingerprint table gives you hypotheses to test locally before you submit again.

## What the tool does
Cells of 3 types fill x-bands in a 100³ box; counts are Poisson around type profiles plus a shared "change" vector (the stage or condition effect). Four toy distances (larger is worse):
- **expression**: mean over genes of a quantile-based 1-Wasserstein distance on `log1p` counts;
- **composition**: total-variation distance between type fractions after nearest-centroid labelling;
- **spatial**: difference in homophily (share of each cell's 10 nearest neighbours with its own label);
- **de_direction**: `1 − corr(pred − ref, truth − ref)` on mean `log1p` profiles, with ref = the population without the change.

Twelve clean predictions give each metric's mean and seed-to-seed SD. Each defect is then reported as `z = (metric − clean mean) / clean SD`; a column "moves" when z > 8. Defects: spatial shuffle of coordinates, wrong composition, mean collapse within types, flipped change direction.

These are illustrative stand-ins, not the official metrics; check veckit for the official definitions.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/onboarding/189-reading-per-metric-columns/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "clean_mean_distance": {
        "expression": 0.0494,
        "composition": 0.0322,
        "spatial": 0.0103,
        "de_direction": 0.0029
      },
      "clean_seed_sd": {
        "expression": 0.0082,
        "composition": 0.0099,
        "spatial": 0.0054,
        "de_direction": 0.0015
      },
      "defect_fingerprints": {
        "shuffled_space": {
          "z_by_metric": {
            "expression": -0.7,
            "composition": -0.6,
            "spatial": 98.9,
            "de_direction": -0.9
          },
          "columns_that_move": [
            "spatial"
          ],
          "expected_columns": [
            "spatial"
          ]
        },
        "wrong_composition": {
          "z_by_metric": {
            "expression": 21.2,
            "composition": 18.5,
            "spatial": -1.4,
            "de_direction": 67.4
          },
          "columns_that_move": [
            "composition",
            "de_direction",
            "expression"
          ],
          "expected_columns": [
            "composition",
            "de_direction",
            "expression"
          ]
        },
        "mean_collapse": {
          "z_by_metric": {
            "expression": 28.8,
            "composition": 1.2,
            "spatial": 0.6,
            "de_direction": 2.0
          },
          "columns_that_move": [
            "expression"
          ],
          "expected_columns": [
            "expression"
          ]
        },
        "de_flipped": {
          "z_by_metric": {
            "expression": 136.6,
            "composition": -2.3,
            "spatial": -1.7,
            "de_direction": 1299.0
          },
          "columns_that_move": [
            "de_direction",
            "expression"
          ],
          "expected_columns": [
            "de_direction",
            "expression"
          ]
        }
      },
      "patterns_match_expected": true,
      "patterns_all_distinct": true
    }

## Reading the result
- **Shuffled space** moves only the spatial column (z = 98.9); the other three stay within ±1. A spatial-only drop points at geometry, not expression.
- **Wrong composition** moves three columns: composition z = 18.5, expression z = 21.2 and DE z = 67.4. A low DE column can come from a composition error, because a different mix of types changes the mean profile.
- **Mean collapse** moves only expression (z = 28.8). Composition, spatial and DE barely notice (z ≤ 2.0), because type means are kept.
- **Flipped DE** moves DE enormously (z = 1299.0) and expression too (z = 136.6).
- All four fingerprints match the expected pattern and are distinct from each other.

## Use it on your own predictions
    from tool import toy_metrics, pattern
    m = toy_metrics(pred, truth, ref, centroids)  # dicts with "X" (cells x genes), "xyz"; centroids: types x genes (log1p)
Use this on a local held-out stage: plant the defect you suspect in a copy of your prediction and see whether the column profile you observe on the board matches.

## Limits
- Toy metrics on a toy world. Official metrics, their noise and their correlations differ.
- The z threshold and the 12 clean draws are arbitrary; with fewer draws the SD estimate is rough.
- Real predictions usually have several defects at once, and their fingerprints add up in ways that can hide each other.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
