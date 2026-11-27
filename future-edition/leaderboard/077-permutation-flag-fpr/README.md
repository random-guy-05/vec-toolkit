# Toolkit 077 — Set the flag threshold from a permutation null, not by intuition

**Area:** Leaderboard analytics and integrity · **Kind:** build · **Runtime:** ~10 s · **Dependencies:** NumPy

The flag statistic for a pair of rows from different teams is the tie evidence in bits (the sum of `log2(N / multiplicity)` over metrics where they tie exactly). What threshold is "high"? This item sets it from a permutation null: shuffle the metric columns, recompute the maximum pair score, and take the 95th percentile of that maximum as a threshold with about a 5% family-wise false-flag rate for the whole board. Teams are invented.

## Why it matters for the next edition
A threshold picked by feel gives a false-flag count nobody knows. When lattice and capped columns are included, analytic base rates are awkward, and a permutation null handles them without extra assumptions. It also exposes a subtlety: metrics are correlated through team quality, so a plain column shuffle underestimates how often two similar-quality rows tie on several columns. Flags are evidence for review, not proof; public numbers cannot separate a shared recipe from a shared account.

## What the tool does
- `pair_scores(vals, team, cols)`: bits for every cross-team pair with at least one exact tie in `cols`.
- `permute_columns(vals, rng, strata)`: permute every column independently, within strata of the row mean (10 quantile strata by default) to keep the quality dependence. `n_strata=0` gives the plain column shuffle.
- `null_max(vals, team, cols, n_perm, rng)`: the maximum pair score on each permuted board.
- The threshold is the 95th percentile of those maxima (`method="higher"`), compared with a naive fixed threshold of 8 bits. The demo reports it for `continuous_only` columns and for `all_metrics` (with lattice and capped columns), on a 300-row board with three planted pairs.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/leaderboard/077-permutation-flag-fpr/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_rows": 300,
      "n_perm": 200,
      "alpha": 0.05,
      "planted": [
        [
          113,
          206
        ],
        [
          211,
          218
        ],
        [
          41,
          90
        ]
      ],
      "continuous_only": {
        "null_max_quantiles": {
          "0.5": 7.23,
          "0.95": 7.23,
          "0.99": 14.46
        },
        "calibrated_threshold_bits": 7.23,
        "unstratified_threshold_bits": 7.23,
        "flagged_pairs": [
          {
            "rows": [
              41,
              90
            ],
            "bits": 28.92
          },
          {
            "rows": [
              113,
              206
            ],
            "bits": 14.46
          },
          {
            "rows": [
              211,
              218
            ],
            "bits": 14.46
          }
        ],
        "planted_flagged": 3,
        "naive_threshold_bits": 8.0,
        "naive_flags_on_one_null_board": 0
      },
      "all_metrics": {
        "null_max_quantiles": {
          "0.5": 11.84,
          "0.95": 14.46,
          "0.99": 15.48
        },
        "calibrated_threshold_bits": 14.53,
        "unstratified_threshold_bits": 13.36,
        "flagged_pairs": [
          {
            "rows": [
              41,
              90
            ],
            "bits": 42.84
          },
          {
            "rows": [
              113,
              206
            ],
            "bits": 17.29
          }
        ],
        "planted_flagged": 2,
        "naive_threshold_bits": 8.0,
        "naive_flags_on_one_null_board": 22
      }
    }

## Reading the result
- Continuous columns only: the null maximum has median and 95th percentile 7.23 bits, which is one chance tie. The calibrated threshold is 7.23, so a pair needs more than a single tie to be flagged. All 3 planted pairs are flagged (28.92, 14.46 and 14.46 bits), and a fixed 8-bit threshold gives 0 flags on one permuted board.
- All metrics: the null maximum has a median of 11.84 and a 95th percentile of 14.46 bits, so lattice columns raise the bar. The calibrated threshold is 14.53 bits; the stratified null is stricter than the unstratified one (13.36), as expected when quality induces dependence.
- Of the three planted pairs, 2 are flagged with all metrics; the pair that shares only two continuous metrics (14.46 bits in the continuous-only analysis) does not clear 14.53 when lattice columns are in the family. More columns in the family means a higher threshold and less power for partial copies.
- With the naive 8-bit threshold on one permuted all-metrics board, 22 pairs are flagged although no row is related to any other. That is what a threshold by intuition costs.

## Use it on your own predictions
    import numpy as np
    from tool import pair_scores, null_max
    # vals: rows x metrics board values; team: integer team id per row
    cols = [1, 2, 3, 6]                       # the eligible (continuous) columns
    nm = null_max(vals, team, cols, 200, np.random.default_rng(0))
    thr = float(np.quantile(nm, 0.95, method="higher"))
    flagged = [p for p, b in pair_scores(vals, team, cols).items() if b > thr]

Pick the column set and alpha before looking at flagged pairs, and report both. `METRICS` and `CONTINUOUS` at the top of `tool.py` are the demo's.

## Limits
- The threshold is calibrated for "any false flag on this board" at the chosen alpha, and it depends on the permutation scheme. Strata of the row mean capture quality dependence only; other dependence (a shared public starter file) is not captured.
- Permutation breaks genuine ties between rows from related-but-legitimate sources. The null describes unrelated rows, not a shared public baseline.
- The threshold is estimated from 200 permutations; its 95th percentile is itself noisy and jumps in steps of about 7.2 bits (single-tie units).
- A flag is evidence for a human to review. Shared recipes and shared accounts give the same ties.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
