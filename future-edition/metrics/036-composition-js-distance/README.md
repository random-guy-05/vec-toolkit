# Toolkit 036 — Cell-state composition distance (Jensen-Shannon) and its resolution floor

**Area:** Metric reimplementations and their behaviour · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

Comparing predicted and true cell-state proportions with a Jensen-Shannon (JS) divergence has a floor: two finite samples from the same composition do not give zero, and the floor rises as states are split more finely. This item shows how the number of states K decides whether a real composition shift can be seen.

This is an illustrative reimplementation; check veckit (github.com/aristoteleo/veckit) for the official definition of any composition metric.

## Why it matters for the next edition
For temporal scRNA and 3D MERFISH tasks, cell-type composition at the target stage is something a prediction can get right or wrong. A composition score on fine cell-state labels can look worse for a perfect model just from sampling, and a coarse one can miss a real change in a rare population. The choice of K and the cell count decide the sensitivity, and a score should be read against its floor.

## What the tool does
Fit k-means (k-means++ seeding) on the truth cells, assign every cell of each sample to the nearest centroid, and compare proportions with JS in bits: `JS(p, q) = 0.5 KL(p||m) + 0.5 KL(q||m)`, `m = (p + q)/2`, bounded in [0, 1]. For two independent n-cell samples with the same composition, the expected JS is approximately `(K-1) / (4 n ln 2)` (`js_floor_bits`). The truth has 8 true states (unequal proportions 0.25 down to 0.04) with 600 cells. The "shifted" sample moves 8 percentage points of mass from the largest state to the smallest.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/metrics/036-composition-js-distance/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "036-composition-js-distance",
      "seed": 7,
      "n_cells": 600,
      "true_states": 8,
      "by_K": [
        {
          "K": 2,
          "js_replicate": 0.0,
          "js_shifted_8pct": 0.0,
          "floor_approx": 0.0006,
          "shift_over_floor": 0.0
        },
        {
          "K": 4,
          "js_replicate": 0.00123,
          "js_shifted_8pct": 0.01149,
          "floor_approx": 0.0018,
          "shift_over_floor": 6.37
        },
        {
          "K": 8,
          "js_replicate": 0.0047,
          "js_shifted_8pct": 0.03229,
          "floor_approx": 0.00421,
          "shift_over_floor": 7.67
        },
        {
          "K": 16,
          "js_replicate": 0.00762,
          "js_shifted_8pct": 0.03375,
          "floor_approx": 0.00902,
          "shift_over_floor": 3.74
        },
        {
          "K": 32,
          "js_replicate": 0.01911,
          "js_shifted_8pct": 0.03924,
          "floor_approx": 0.01863,
          "shift_over_floor": 2.11
        }
      ],
      "note": "illustrative reimplementation; check veckit for the official definition of any composition metric"
    }

## Reading the result
- The replicate's JS grows with K: 0.0 at K=2, 0.00123 at K=4, 0.0047 at K=8, 0.00762 at K=16 and 0.01911 at K=32. The approximate floor grows the same way (0.0006, 0.0018, 0.00421, 0.00902, 0.01863), and it is close to the measured replicate JS at K=8 and K=32.
- At K=2 the shift is invisible (0.0): the k-means states merge the two affected states, so the composition does not change. A coarse partition can hide a shift entirely.
- At K=8, which matches the true number of states, the shift scores 0.03229 against a replicate of 0.0047 (shift over approximate floor 7.67). At K=4 the ratio is 6.37.
- At K=16 and K=32 the ratio falls to 3.74 and 2.11 (0.03924 against 0.01863 at K=32): the same real shift is closer to the noise level. At K=32 the replicate alone (0.01911) is about half of the shifted value.
- A K that is too fine or too coarse both lose power; the best here is near the true number of states, which one does not know in practice.

## Use it on your own predictions
    from tool import kmeans, assign, proportions, js_bits, js_floor_bits
    c = kmeans(truth_expr, K, np.random.default_rng(0))             # (cells, features)
    pt = proportions(assign(truth_expr, c), K)
    pp = proportions(assign(pred_expr, c), K)
    score, floor = js_bits(pp, pt), js_floor_bits(K, min(len(truth_expr), len(pred_expr)))

Use the cell-type labels you trust, or cluster in a PCA space, and report JS for more than one K together with the floor. For samples of different sizes `js_floor_bits` is only a rough guide.

## Limits
- The floor formula is a small-sample approximation, and it fails when expected counts per state are small (for example K=2 here, where it overstates the floor).
- Nearest-centroid assignment means the states are those of the truth; a prediction in a different feature scale will be assigned unevenly.
- One composition and one kind of shift; the numbers depend on cluster separation (here well separated).
- A single draw per K, so the table has sampling noise itself.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
