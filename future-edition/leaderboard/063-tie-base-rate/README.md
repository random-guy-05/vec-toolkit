# Toolkit 063 — The base rate of "k or more exact ties" before flagging pairs

**Area:** Leaderboard analytics and integrity · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A rule such as "flag any two rows that tie exactly on at least 2 metrics" sounds strict. Its number of false flags is `C(N,2) * P(>= 2 ties | unrelated rows)`, and that depends heavily on which columns are included. This item computes the base rate two ways, analytically and by counting all pairs, for each metric set and threshold. Rows and teams are invented.

## Why it matters for the next edition
Boards mix continuous metrics with ones that take only a few values (a count out of 46 or 25, scaled) or that cap at 100. Ties in those columns are common among unrelated entries. A flag rule that includes them produces hundreds of pairs that mean nothing, and reviewers learn to ignore flags. A flag is evidence that two rows may be related, not proof, and public numbers cannot separate a shared recipe from a shared account; calibrating the base rate keeps the evidence honest.

## What the tool does
- `collision_prob(col)`: chance that two unrelated rows tie in a column. For lattice and capped columns it is exact (sum of squared value frequencies). For continuous columns it is a smoothed density times the printed resolution (1e-4), so one-off planted ties do not inflate it.
- `poisson_binomial_sf(q, k)`: the exact probability of at least k ties among independent columns with collision probabilities `q`, by dynamic programming.
- `pair_tie_counts(vals, cols)`: the observed number of tied metrics for every pair.
- The demo compares the analytic and empirical base rates and counts flagged cross-team pairs for `all_metrics` and `continuous_only` at k = 1, 2, 3, on a 300-row board with 4 planted partial copies.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/leaderboard/063-tie-base-rate/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_rows": 300,
      "n_pairs": 44850,
      "collision_prob": {
        "de": 0.0648,
        "dir": 4.19e-06,
        "mmd": 4.16e-06,
        "vario": 4.15e-06,
        "d2": 0.00381,
        "dice": 0.0999,
        "nbhd": 3.95e-06
      },
      "table": [
        {
          "metric_set": "all_metrics",
          "min_ties": 1,
          "analytic_base_rate": 0.161,
          "empirical_base_rate": 0.161,
          "expected_false_flags": 7240.0,
          "flagged_cross_team_pairs": 7119,
          "planted_recovered": 4
        },
        {
          "metric_set": "all_metrics",
          "min_ties": 2,
          "analytic_base_rate": 0.00705,
          "empirical_base_rate": 0.00751,
          "expected_false_flags": 316.0,
          "flagged_cross_team_pairs": 331,
          "planted_recovered": 4
        },
        {
          "metric_set": "all_metrics",
          "min_ties": 3,
          "analytic_base_rate": 2.48e-05,
          "empirical_base_rate": 2.23e-05,
          "expected_false_flags": 1.11,
          "flagged_cross_team_pairs": 1,
          "planted_recovered": 1
        },
        {
          "metric_set": "continuous_only",
          "min_ties": 1,
          "analytic_base_rate": 1.64e-05,
          "empirical_base_rate": 0.000111,
          "expected_false_flags": 0.737,
          "flagged_cross_team_pairs": 5,
          "planted_recovered": 4
        },
        {
          "metric_set": "continuous_only",
          "min_ties": 2,
          "analytic_base_rate": 1.01e-10,
          "empirical_base_rate": 8.92e-05,
          "expected_false_flags": 4.55e-06,
          "flagged_cross_team_pairs": 4,
          "planted_recovered": 4
        },
        {
          "metric_set": "continuous_only",
          "min_ties": 3,
          "analytic_base_rate": 2.78e-16,
          "empirical_base_rate": 2.23e-05,
          "expected_false_flags": 1.25e-11,
          "flagged_cross_team_pairs": 1,
          "planted_recovered": 1
        }
      ],
      "n_planted": 4
    }

## Reading the result
- Per-column collision probabilities: about 4e-06 for each continuous metric, but 0.0648 for `de`, 0.0999 for `dice` and 0.00381 for `d2`.
- With all seven metrics, "at least 2 ties" has a base rate of 0.00705 over 44,850 pairs: about 316 false flags expected, and 331 cross-team pairs flagged. The 4 planted pairs are found, among 327 others.
- Restricted to continuous metrics, the same rule has an analytic base rate of 1.01e-10 (expected false flags 4.55e-06) and flags 4 pairs, all planted.
- At "at least 3 ties" over all metrics, the expected false flags are 1.11 and 1 pair is flagged (a planted one). The k=3 rule is acceptable only because 3 ties is rare even when two columns are lattices.
- The empirical base rate for the continuous set at k=2 (8.92e-05) is far above the analytic one (1.01e-10). That is because the empirical count includes the planted pairs; it is not an error of the analytic formula.

## Use it on your own predictions
    import numpy as np
    from tool import collision_prob, poisson_binomial_sf, pair_tie_counts
    # vals: rows x metrics board values (4 decimals); cols: indices of the metrics to use
    q = [collision_prob(vals[:, c]) for c in cols]
    base = poisson_binomial_sf(q, k=2)
    expected_false_flags = base * len(vals) * (len(vals) - 1) / 2

Choose `k` and the column set so that the expected number of false flags is well under 1, and report the base rate next to every flag. `METRICS`, `LATTICE` and `CAPPED` at the top of `tool.py` name the demo columns; adapt them.

## Limits
- Assumes independence between metrics for unrelated rows. Metrics from the same model are correlated, so the analytic rate can be too low.
- Related-but-legitimate entries (the same public baseline submitted twice, one team's close variants) tie for good reasons; the base rate counts unrelated rows only.
- A flag still cannot say whether two rows came from a shared recipe, a shared account or a copied file.
- The smoothed density assumes a unimodal-ish column and 4-decimal printing.
- A planted pair that happens to share only lattice columns is invisible to the continuous-only rule.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
