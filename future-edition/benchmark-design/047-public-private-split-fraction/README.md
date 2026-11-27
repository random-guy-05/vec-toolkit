# Toolkit 047 — Choosing the public/private split of a fixed truth budget

**Area:** Benchmark robustness and scorer design for organisers · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

When a limited truth set has to serve both for public feedback and for the final ranking, the split fraction trades two things: feedback quality for participants and ranking reliability at the end. This item simulates teams that pick the best of several variants on the public part and tabulates the trade-off.

## Why it matters for the next edition
Truth sets for stages, perturbations and 3D sections are small and costly to produce. Organisers decide how much of that truth is used for public scores. A large public part reduces optimism and the cost of choosing among variants, but it leaves less for the private ranking.

## What the tool does
`simulate(rng, n_units, n_teams, n_variants, fracs)`: teams of true accuracy 0.62 to 0.66, each with 10 variants (small random accuracy offsets), all scored on `n_units` = 2000 truth units. For each public fraction f the team picks the variant with the best public score, and three quantities are measured:
- `public_optimism`: public score of the pick minus its true accuracy.
- `selection_regret`: best variant's true accuracy minus the pick's.
- `private_rank_tau`: Kendall tau between private scores of the picks and true accuracies of the picks.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/benchmark-design/047-public-private-split-fraction/tool.py --seed 7

## Reference output (seed 7)
    {
      "truth_units": 2000,
      "teams": 20,
      "variants_per_team": 10,
      "reps": 30,
      "by_public_fraction": {
        "0.1": {
          "public_optimism": 0.05073,
          "selection_regret": 0.01075,
          "private_rank_tau": 0.5916
        },
        "0.2": {
          "public_optimism": 0.03432,
          "selection_regret": 0.00895,
          "private_rank_tau": 0.5743
        },
        "0.3": {
          "public_optimism": 0.02731,
          "selection_regret": 0.00838,
          "private_rank_tau": 0.5558
        },
        "0.5": {
          "public_optimism": 0.02004,
          "selection_regret": 0.00689,
          "private_rank_tau": 0.4636
        },
        "0.7": {
          "public_optimism": 0.0162,
          "selection_regret": 0.00615,
          "private_rank_tau": 0.3928
        },
        "0.9": {
          "public_optimism": 0.01384,
          "selection_regret": 0.00559,
          "private_rank_tau": 0.2544
        }
      },
      "example_choice_tau_minus_50x_regret": 0.3
    }

## Reading the result
- Public optimism falls from 0.05073 at a 10% public share to 0.01384 at 90%. Selection regret falls from 0.01075 to 0.00559.
- Private ranking reliability falls from tau 0.5916 at 10% to 0.2544 at 90%.
- So there is no free choice: the tool's example criterion (`tau - 50 x regret`) picks 0.3, but this weighting is arbitrary and only illustrates how an organiser might encode a preference.

Mitigation for organisers: decide the split from the quantities above on a synthetic replica of your own board (number of teams, variants, truth units), state it in the rules, and report the optimism you expect. Avoid reusing the public part for the final ranking.

## Use it on your own scorer / predictions
    from tool import simulate
    res = simulate(np.random.default_rng(0), n_units=YOUR_N, n_teams=YOUR_TEAMS, n_variants=YOUR_V, fracs=(0.2, 0.5))
    # res[f] = (optimism, regret, tau)
Replace `n_units`, `n_teams`, `n_variants` with figures from your own design. Average over repetitions as `run_demo` does.

## Limits
- Per-unit scores are Bernoulli correct/incorrect; a real metric is continuous with unit-level structure and dependence between units.
- Teams differ only by a constant plus noise; no correlation between variants beyond that.
- Real teams do not select by a pure argmax, and the number of variants is unknown to organisers.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
