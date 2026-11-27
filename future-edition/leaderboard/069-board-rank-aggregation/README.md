# Toolkit 069 — One overall ranking from several boards: the aggregation rule picks the winner

**Area:** Leaderboard analytics and integrity · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

When a challenge has several boards (temporal scRNA, spatial heart, embryo, perturbation) and teams enter some of them, an overall ranking has to be built by a rule. Different reasonable rules give different winners. This item compares five rules on a synthetic field of invented teams.

## Why it matters for the next edition
Boards in one edition have different score spreads (one board's scores span 4 points, another's 16) and teams enter different subsets. A mean of raw scores is dominated by the wide board; a mean of ranks ignores gaps; a rule that counts a missing board as last place rewards breadth. Organisers should state the rule before the results exist, and participants should know what each rule rewards.

## What the tool does
For a teams-by-boards score table with `NaN` for boards not entered, `aggregate(s)` gives per-team values (higher is better) for:
- `mean_score`: mean raw score over boards entered;
- `mean_z`: mean per-board z-score over boards entered;
- `mean_rank`: mean per-board rank (ties averaged);
- `borda_missing`: Borda points `n - rank` per board entered, where a missing board counts for zero points;
- `copeland`: pairwise wins minus losses over the boards two teams both entered (by the sign of the board majority).
`kendall_tau_a` compares the rule orders. The synthetic field has 14 teams and 4 boards with spreads of 1x to 4x; each team misses about 20% of boards, but enters at least one.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/leaderboard/069-board-rank-aggregation/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "boards": [
        "temporal",
        "heart",
        "embryo",
        "perturb"
      ],
      "n_teams": 14,
      "boards_entered": {
        "Aster": 4,
        "Birch": 4,
        "Cedar": 3,
        "Dahlia": 4,
        "Elm": 3,
        "Fern": 4,
        "Ginkgo": 3,
        "Hazel": 3,
        "Iris": 4,
        "Juniper": 4,
        "Kelp": 3,
        "Larch": 3,
        "Maple": 3,
        "Nettle": 3
      },
      "winners": {
        "mean_score": "Hazel",
        "mean_z": "Hazel",
        "mean_rank": "Kelp",
        "borda_missing": "Iris",
        "copeland": "Hazel"
      },
      "top5": {
        "mean_score": [
          "Hazel",
          "Kelp",
          "Ginkgo",
          "Maple",
          "Nettle"
        ],
        "mean_z": [
          "Hazel",
          "Kelp",
          "Iris",
          "Larch",
          "Ginkgo"
        ],
        "mean_rank": [
          "Kelp",
          "Hazel",
          "Larch",
          "Iris",
          "Maple"
        ],
        "borda_missing": [
          "Iris",
          "Kelp",
          "Hazel",
          "Juniper",
          "Larch"
        ],
        "copeland": [
          "Hazel",
          "Kelp",
          "Larch",
          "Iris",
          "Maple"
        ]
      },
      "n_distinct_winners": 3,
      "kendall_tau_between_rules": {
        "mean_score~mean_z": 0.67,
        "mean_score~mean_rank": 0.516,
        "mean_score~borda_missing": 0.352,
        "mean_score~copeland": 0.582,
        "mean_z~mean_rank": 0.846,
        "mean_z~borda_missing": 0.681,
        "mean_z~copeland": 0.89,
        "mean_rank~borda_missing": 0.78,
        "mean_rank~copeland": 0.934,
        "borda_missing~copeland": 0.725
      }
    }

## Reading the result
- Three teams win under some rule: `Hazel` (`mean_score`, `mean_z`, `copeland`), `Kelp` (`mean_rank`) and `Iris` (`borda_missing`). `n_distinct_winners` is 3.
- `Iris` enters all four boards, `Hazel` and `Kelp` three. Borda with missing boards at zero gives `Iris` the top place and puts `Hazel` third. That is a rule on participation, not only on skill.
- Rule orders agree only partly: Kendall tau is 0.934 between `mean_rank` and `copeland`, but 0.352 between `mean_score` and `borda_missing`.
- The three rank-based rules (`mean_rank`, `borda_missing`, `copeland`) do not change if a board's scores are transformed monotonically (checked in the tests). `mean_score` does change, and is the most sensitive to a single wide board.

## Use it on your own predictions
    import numpy as np
    from tool import aggregate, order
    # s: teams x boards array of scores (higher is better), np.nan for boards not entered
    agg = aggregate(s)
    ranking = {rule: order(v) for rule, v in agg.items()}

Use it on a copy of a real board before the final results are posted, to see how much the choice of rule matters. Which rule the challenge uses is stated in the official rules; check that page.

## Limits
- Synthetic scores: one latent skill with board-specific noise and spreads. Real boards have specialists.
- `borda_missing` and `copeland` treat boards as equally weighted; a weighted scheme needs other code.
- Copeland can have cycles and ties; the order here breaks them by position.
- No claim that one rule is right. The point is that the rule is a choice with consequences.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
