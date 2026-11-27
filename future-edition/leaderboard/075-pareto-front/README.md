# Toolkit 075 — Pareto fronts across metrics: who is best at something

**Area:** Leaderboard analytics and integrity · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

An aggregate score hides trade-offs. One team may win the expression metrics and lose the geometry ones, and another the reverse. This item computes the non-dominated fronts of a board, how many rows dominate each row, and which teams win under at least one positive weighting of the metrics. Teams are invented.

## Why it matters for the next edition
Several tasks combine expression metrics (differential expression, direction) and geometry metrics (MMD, variogram, neighbourhood). Organisers who pick an aggregation rule are choosing a weighting. A front shows which teams are unbeaten on a combination of metrics no matter the weights, and which are dominated by someone else on every metric. It also shows that a team can be on the front and still win under no weighting.

## What the tool does
- `dominates(a, b)`: `a >= b` on every metric and `>` on at least one.
- `nondominated_sort(X)`: front 1 is undominated rows, front 2 is undominated once front 1 is removed, and so on.
- `dominance_matrix(X)`: how many rows dominate each row.
- `crowding(X)`: NSGA-II crowding distance within a front (boundary rows get infinity).
- `weight_winners(X, n_w, rng)`: rows that maximise `w . X` for at least one of `n_w` random positive weight vectors (Dirichlet). Every such winner is on front 1; front-1 rows in a concave part of the front win under no weighting.
The synthetic board has 24 teams, 5 metrics, a common skill and a built-in expression/geometry trade-off.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/leaderboard/075-pareto-front/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "metrics": [
        "de",
        "mmd",
        "vario",
        "d2",
        "nbhd"
      ],
      "n_teams": 24,
      "n_fronts": 4,
      "front_sizes": [
        7,
        8,
        5,
        4
      ],
      "front1": [
        {
          "team": "Aster",
          "crowding": null,
          "aggregate_rank": 7,
          "wins_some_weighting": true
        },
        {
          "team": "Birch",
          "crowding": 2.353,
          "aggregate_rank": 3,
          "wins_some_weighting": false
        },
        {
          "team": "Hazel",
          "crowding": null,
          "aggregate_rank": 1,
          "wins_some_weighting": true
        },
        {
          "team": "Kelp",
          "crowding": null,
          "aggregate_rank": 6,
          "wins_some_weighting": true
        },
        {
          "team": "Olive",
          "crowding": null,
          "aggregate_rank": 10,
          "wins_some_weighting": true
        },
        {
          "team": "Poppy",
          "crowding": null,
          "aggregate_rank": 4,
          "wins_some_weighting": true
        },
        {
          "team": "Yarrow",
          "crowding": 1.398,
          "aggregate_rank": 9,
          "wins_some_weighting": false
        }
      ],
      "weighted_winners": [
        "Aster",
        "Hazel",
        "Kelp",
        "Olive",
        "Poppy"
      ],
      "most_dominated": [
        {
          "team": "Sorrel",
          "dominated_by": 16
        },
        {
          "team": "Umber",
          "dominated_by": 13
        },
        {
          "team": "Tansy",
          "dominated_by": 11
        }
      ],
      "aggregate_winner": "Hazel"
    }

## Reading the result
- 24 teams fall in 4 fronts of sizes 7, 8, 5 and 4. Seven teams are unbeaten.
- The aggregate winner (`Hazel`, aggregate rank 1) is on front 1. So is `Olive`, with aggregate rank 10: it is best at something even though the mean puts it tenth.
- Five of the seven front-1 teams win under some weighting (5000 random weightings): `Aster`, `Hazel`, `Kelp`, `Olive`, `Poppy`. `Birch` (aggregate rank 3) and `Yarrow` (rank 9) are on the front but win under none. They sit in a concave part of the front: a mix of two other teams always beats them under a weighted sum.
- The most dominated team, `Sorrel`, is beaten on every metric by 16 other teams.
- Front membership does not change if a metric is transformed monotonically (checked in the tests), which a weighted sum does not allow.

## Use it on your own predictions
    import numpy as np
    from tool import nondominated_sort, dominance_matrix, weight_winners
    # X: teams x metrics board values, higher is better
    front = nondominated_sort(X)
    winners = weight_winners(X, 5000, np.random.default_rng(0))

`METRICS` names the demo columns; the functions only need the array. Use the metrics as they are used for the board (flip a metric where lower is better).

## Limits
- Metrics here are treated as equally relevant objectives. Several metrics that move together (expression metrics here) make a front larger than the real number of trade-offs.
- With noise on every score, the front is not exact; a team near the front boundary may be on or off it by chance. Combine with the rank-stability item.
- More metrics produce larger front 1 (in the limit most teams are unbeaten), which weakens the statement.
- Weighted-sum coverage is estimated with random weights, not by an exact convex hull.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
