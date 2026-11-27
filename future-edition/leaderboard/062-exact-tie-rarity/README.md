# Toolkit 062 — How rare is an exact metric tie? Evidence bits and a birthday bound

**Area:** Leaderboard analytics and integrity · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Two rows on a leaderboard that share the same value to four decimals in one metric can be a coincidence, and sharing several metrics is much less likely to be one. This item measures how much evidence a tie carries, and which columns can carry it at all. Teams here are invented.

## Why it matters for the next edition
Boards print metrics to four decimals. Whether a tie means anything depends on the column: a lattice-valued metric (such as a score that is a count out of 46, divided and scaled) ties constantly, a capped metric piles up at its maximum, and only continuous columns tie rarely. A reviewer who looks at all columns together will see "many ties" that mean nothing. Matching rows can also come from a shared recipe or a shared account, and public data cannot tell which; a tie is evidence of relatedness, not proof.

## What the tool does
- `classify(col)`: `lattice` (few distinct values), `capped` (mass at the maximum) or `continuous`.
- `expected_tie_pairs(col)`: a birthday bound. The expected number of chance tie pairs is `C(N,2) * res * E[f(X)]`, where `res = 1e-4` is the printed resolution and `f` a leave-one-out histogram density. `poisson_sf` converts this to a p-value for the observed count (continuous columns only).
- `pair_bits(vals, cols)`: a pair that shares a value `v` held by `mult` rows gains `log2(N / mult)` bits; bits add over metrics.
- The synthetic board has 60 invented teams with 5 submissions each (300 rows), a planted full-row copy and a planted three-metric partial copy.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/leaderboard/062-exact-tie-rarity/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_rows": 300,
      "bits_per_shared_unique_value": 7.229,
      "columns": [
        {
          "kind": "lattice",
          "distinct_frac": 0.0667,
          "mass_at_max": 0.01,
          "metric": "de",
          "observed_tie_pairs": 3249
        },
        {
          "kind": "continuous",
          "distinct_frac": 0.9933,
          "mass_at_max": 0.0033,
          "metric": "dir",
          "observed_tie_pairs": 2,
          "expected_chance_tie_pairs": 0.214,
          "p_observed_or_more": 0.019919
        },
        {
          "kind": "continuous",
          "distinct_frac": 0.9933,
          "mass_at_max": 0.0033,
          "metric": "mmd",
          "observed_tie_pairs": 2,
          "expected_chance_tie_pairs": 0.231,
          "p_observed_or_more": 0.022861
        },
        {
          "kind": "continuous",
          "distinct_frac": 0.9933,
          "mass_at_max": 0.0033,
          "metric": "vario",
          "observed_tie_pairs": 2,
          "expected_chance_tie_pairs": 0.217,
          "p_observed_or_more": 0.020378
        },
        {
          "kind": "capped",
          "distinct_frac": 0.9267,
          "mass_at_max": 0.07,
          "metric": "d2",
          "observed_tie_pairs": 212
        },
        {
          "kind": "continuous",
          "distinct_frac": 0.9933,
          "mass_at_max": 0.0033,
          "metric": "dice",
          "observed_tie_pairs": 2,
          "expected_chance_tie_pairs": 0.209,
          "p_observed_or_more": 0.019013
        },
        {
          "kind": "continuous",
          "distinct_frac": 0.9967,
          "mass_at_max": 0.0033,
          "metric": "nbhd",
          "observed_tie_pairs": 1,
          "expected_chance_tie_pairs": 0.204,
          "p_observed_or_more": 0.184146
        }
      ],
      "eligible_metrics": [
        "dir",
        "mmd",
        "vario",
        "dice",
        "nbhd"
      ],
      "top_pairs": [
        {
          "rows": [
            23,
            133
          ],
          "teams": [
            "Elm1",
            "Copy-sim"
          ],
          "bits": 36.14,
          "shared": [
            "dir",
            "mmd",
            "vario",
            "dice",
            "nbhd"
          ]
        },
        {
          "rows": [
            142,
            213
          ],
          "teams": [
            "Partial-sim",
            "Sorrel2"
          ],
          "bits": 21.69,
          "shared": [
            "dir",
            "mmd",
            "vario"
          ]
        },
        {
          "rows": [
            69,
            204
          ],
          "teams": [
            "Nettle1",
            "Quince2"
          ],
          "bits": 7.23,
          "shared": [
            "dice"
          ]
        }
      ],
      "planted_pairs": [
        [
          23,
          133
        ],
        [
          142,
          213
        ]
      ]
    }

## Reading the result
- `de` is `lattice` (distinct fraction 0.0667) with 3249 tie pairs, and `d2` is `capped` (7% of rows at the maximum) with 212. Both are excluded from the evidence calculation.
- The five continuous columns have 0.204 to 0.231 expected chance tie pairs each. The observed counts are 2, 2, 2, 2 and 1, which is more than chance (single-column p-values 0.019 to 0.023, and 0.184 for `nbhd`). Some of those ties are the two planted pairs; one is a chance tie.
- Each shared unique value is worth `log2(300/2) = 7.229` bits. The planted full copy (rows 23 and 133) shares five metrics and scores 36.14 bits. The planted partial copy (rows 142 and 213) shares three and scores 21.69. Both are the top two pairs and match `planted_pairs`.
- The third pair (rows 69 and 204, `Nettle1` and `Quince2`) shares only `dice`, 7.23 bits. It is a chance tie: one tie in one column is within what 300 rows produce.

## Use it on your own predictions
    import numpy as np
    from tool import classify, expected_tie_pairs, pair_bits
    # vals: rows x metrics array of board values rounded to 4 decimals
    kinds = [classify(vals[:, m])["kind"] for m in range(vals.shape[1])]
    eligible = [m for m, k in enumerate(kinds) if k == "continuous"]
    bits = pair_bits(vals, eligible)

Build `vals` from a public board or your own copy of one. `pair_bits` uses the module's `METRICS` names for labels, so extend that tuple if your board has other columns.

## Limits
- It cannot tell why two rows match. Shared code, a shared account, a copied file and a coincidence are not separated by public numbers. Treat a high bit count as a reason to look, never as a finding.
- The birthday bound assumes the printed resolution and a smooth density. Boards that round differently, or have clusters of similar entries, need different parameters.
- Bits add across metrics only if the metrics are independent. Related files give correlated metrics, so the sum can overstate. Several teams submitting the same public baseline will tie legitimately.
- The 7.2-bit value depends on board size N.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
