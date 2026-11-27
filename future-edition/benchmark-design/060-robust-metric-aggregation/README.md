# Toolkit 060 — Robust aggregation of per-metric skills: what each aggregator costs and what it resists

**Area:** Benchmark robustness and scorer design for organisers · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A summed skill lets a high score on one metric compensate for the rest, so a team that pushes one easily gamed metric to the ceiling can climb the total. Other aggregators resist that, at a cost in ranking accuracy on honest boards. This item measures both effects for six aggregators.

## Why it matters for the next edition
Each task has several metrics with a public per-metric skill and a total. If one metric is cheaper to optimise than the others (see items 048 and 049), the aggregation rule decides how much that metric is worth to a gamer. The next edition can choose the rule on evidence rather than habit.

## What the tool does
Aggregators over per-metric skills: `sum`, `median`, `trimmed_mean_1` (drop one lowest and one highest), `minimum`, `geometric_mean_excess` (geometric mean of skill above 50, plus 50), and `rank_sum_borda`. Three measurements for 7 metrics and 20 teams:
1. `balanced_minus_specialist`: a balanced team (+14 on all metrics) minus a specialist (+49 on two metrics, 0 elsewhere), same total excess of 98. Zero means the aggregator treats them alike.
2. Rank of a mid-table team before and after setting one of its metrics to 100.
3. `honest_rank_tau`: agreement of the aggregate with true quality on noisy honest boards (200 repetitions).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/benchmark-design/060-robust-metric-aggregation/tool.py --seed 7

## Reference output (seed 7)
    {
      "metrics": 7,
      "teams": 20,
      "by_aggregator": {
        "sum": {
          "balanced_minus_specialist": 0.0,
          "hacker_rank_before": 8,
          "hacker_rank_after_one_metric_100": 1,
          "honest_rank_tau": 0.693
        },
        "median": {
          "balanced_minus_specialist": 14.0,
          "hacker_rank_before": 10,
          "hacker_rank_after_one_metric_100": 10,
          "honest_rank_tau": 0.6475
        },
        "trimmed_mean_1": {
          "balanced_minus_specialist": 4.2,
          "hacker_rank_before": 9,
          "hacker_rank_after_one_metric_100": 9,
          "honest_rank_tau": 0.7043
        },
        "minimum": {
          "balanced_minus_specialist": 14.0,
          "hacker_rank_before": 7,
          "hacker_rank_after_one_metric_100": 7,
          "honest_rank_tau": 0.5567
        },
        "geometric_mean_excess": {
          "balanced_minus_specialist": 12.147,
          "hacker_rank_before": 8,
          "hacker_rank_after_one_metric_100": 2,
          "honest_rank_tau": 0.7088
        },
        "rank_sum_borda": {
          "balanced_minus_specialist": 40.0,
          "hacker_rank_before": 8,
          "hacker_rank_after_one_metric_100": 7,
          "honest_rank_tau": 0.6996
        }
      }
    }

## Reading the result
- `sum` is indifferent between balanced and specialist (0.0) and the hack moves the mid-table team from rank 8 to rank 1.
- `median`, `trimmed_mean_1` and `minimum` do not move at all under the hack (10 to 10, 9 to 9, 7 to 7), and prefer the balanced team (14.0, 4.2, 14.0).
- `geometric_mean_excess` prefers the balanced team (12.147) but is not robust here: the hacker still goes from rank 8 to rank 2. `rank_sum_borda` moves it only from 8 to 7.
- Efficiency cost: honest tau is 0.693 for sum, 0.6475 for median and 0.5567 for minimum, so the minimum loses the most. Trimmed mean (0.7043), geometric mean (0.7088) and Borda (0.6996) are at or slightly above the sum; differences of about 0.01 are within the noise of this simulation.

Mitigation for organisers: prefer a trimmed mean or a rank-based total over a plain sum if a cheap metric exists, use the minimum only where every metric is a hard requirement, and publish the per-metric profile with the total. The trade-off here depends on the noise level and the number of metrics; recheck it on your own.

## Use it on your own scorer / predictions
    from tool import AGGREGATORS
    totals = {name: f(skill_matrix) for name, f in AGGREGATORS.items() if name != "rank_sum_borda"}
`skill_matrix` is teams x metrics. For `rank_sum_borda` the input is the same, and the function ranks within each metric over teams.

## Limits
- Independent Gaussian metric noise and one hacked metric; correlated metrics change the ranking accuracy.
- A single mid-table hacker and one seed of boards in the headline numbers.
- Aggregators here are generic; a real board would also need to handle missing metrics and ties.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
