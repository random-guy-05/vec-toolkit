# Toolkit 079 — See which prize decisions depend on which integrity flag

**Area:** Leaderboard analytics and integrity · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Before an organiser acts on integrity flags, they need to know which prize decisions actually hinge on which flag, and how large those changes are next to the scorer's own noise. This item takes a board (rows with a team and a score), a list of flags (a row and its evidence in bits) and a set of prize tiers, and reports how the tiers move under two removal policies as the evidence threshold changes. Teams, rows and flags are invented.

## Why it matters for the next edition
A flag is evidence for review, not proof, and public data cannot distinguish a shared recipe from a shared account. A decision still has to be made about the board in front of the organisers, and it helps to know in advance how much of it rests on any one judgement. Most flags change nothing (the flagged row is not its team's best, or the team sits outside the tiers), a few change the podium, and the policy chosen (drop a row or drop the team) can matter more than the threshold. Comparing the change with scorer noise also shows how much of the podium was already uncertain without any removal. The tool shows the consequences of policies; it does not recommend removing anyone.

## What the tool does
- `make_board(seed)`: 30 invented teams, 157 rows, six flags planted on strong teams. Some flagged rows are not the team's best row.
- `apply_policy(teams, scores, flags, T, policy)`: removes what the policy says for all flags with `bits >= T` and returns the team ranking. `drop_rows` removes flagged rows and each team keeps its best remaining row. `drop_team` removes the whole team. `keep_all` and `T = inf` are the no-op baseline.
- Tiers: gold (1), silver (2), bronze (3), finalist (4 to 10). `tier_moves(base, new)` lists each team whose tier changes.
- **Sweep and breakpoints:** the podium and the number of tier moves at each flag's bit value used as a threshold, and the thresholds at which the podium changes.
- **Single-flag hinge:** for each flag alone, whether it is the team's best row, whether the podium changes and which tiers move.
- **Noise:** `boundary_margins` gives the score gap between the last team in a tier and the next, in units of the scorer's noise (the difference of two noisy scores has sd `sigma * sqrt(2)`). `podium_probability` adds independent `N(0, sigma^2)` noise to every row score, 300 draws, and counts how often each team is on the podium. The demo uses sigma = 0.5 and a reference threshold of 20 bits (a stated demo value, not a recommendation).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/leaderboard/079-prize-tier-sensitivity/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "079-prize-tier-sensitivity",
      "seed": 7,
      "n_rows": 157,
      "n_teams": 30,
      "tiers": {
        "gold": "1",
        "silver": "2",
        "bronze": "3",
        "finalist": "4-10"
      },
      "flags": [
        "row 1 (team-agate): 9 bits",
        "row 3 (team-basalt): 52 bits",
        "row 9 (team-cobalt): 31 bits",
        "row 15 (team-dolomite): 18 bits",
        "row 25 (team-feldspar): 24 bits",
        "row 46 (team-ilmenite): 12 bits"
      ],
      "baseline": {
        "podium": "team-ilmenite > team-feldspar > team-basalt",
        "finalists": "team-agate, team-dolomite, team-cobalt, team-epidote, team-mica, team-garnet, team-jasper",
        "margins": {
          "gold": {
            "gap": 0.8,
            "gap_over_noise": 1.13
          },
          "silver": {
            "gap": 0.44,
            "gap_over_noise": 0.62
          },
          "bronze": {
            "gap": 0.09,
            "gap_over_noise": 0.13
          },
          "finalist": {
            "gap": 0.47,
            "gap_over_noise": 0.66
          }
        }
      },
      "threshold_sweep": [
        {
          "T": "inf",
          "drop_rows": {
            "podium": "team-ilmenite > team-feldspar > team-basalt",
            "n_tier_moves": 0
          },
          "drop_team": {
            "podium": "team-ilmenite > team-feldspar > team-basalt",
            "n_tier_moves": 0
          }
        },
        {
          "T": 52.0,
          "drop_rows": {
            "podium": "team-ilmenite > team-feldspar > team-agate",
            "n_tier_moves": 2
          },
          "drop_team": {
            "podium": "team-ilmenite > team-feldspar > team-agate",
            "n_tier_moves": 3
          }
        },
        {
          "T": 31.0,
          "drop_rows": {
            "podium": "team-ilmenite > team-feldspar > team-agate",
            "n_tier_moves": 2
          },
          "drop_team": {
            "podium": "team-ilmenite > team-feldspar > team-agate",
            "n_tier_moves": 5
          }
        },
        {
          "T": 24.0,
          "drop_rows": {
            "podium": "team-ilmenite > team-agate > team-dolomite",
            "n_tier_moves": 4
          },
          "drop_team": {
            "podium": "team-ilmenite > team-agate > team-dolomite",
            "n_tier_moves": 8
          }
        },
        {
          "T": 18.0,
          "drop_rows": {
            "podium": "team-ilmenite > team-agate > team-basalt",
            "n_tier_moves": 2
          },
          "drop_team": {
            "podium": "team-ilmenite > team-agate > team-epidote",
            "n_tier_moves": 10
          }
        },
        {
          "T": 12.0,
          "drop_rows": {
            "podium": "team-agate > team-basalt > team-cobalt",
            "n_tier_moves": 5
          },
          "drop_team": {
            "podium": "team-agate > team-epidote > team-mica",
            "n_tier_moves": 13
          }
        },
        {
          "T": 9.0,
          "drop_rows": {
            "podium": "team-agate > team-basalt > team-cobalt",
            "n_tier_moves": 5
          },
          "drop_team": {
            "podium": "team-epidote > team-mica > team-garnet",
            "n_tier_moves": 15
          }
        }
      ],
      "podium_breakpoints": {
        "drop_rows": [
          {
            "T": 52.0,
            "podium": "team-ilmenite > team-feldspar > team-agate"
          },
          {
            "T": 24.0,
            "podium": "team-ilmenite > team-agate > team-dolomite"
          },
          {
            "T": 18.0,
            "podium": "team-ilmenite > team-agate > team-basalt"
          },
          {
            "T": 12.0,
            "podium": "team-agate > team-basalt > team-cobalt"
          }
        ],
        "drop_team": [
          {
            "T": 52.0,
            "podium": "team-ilmenite > team-feldspar > team-agate"
          },
          {
            "T": 24.0,
            "podium": "team-ilmenite > team-agate > team-dolomite"
          },
          {
            "T": 18.0,
            "podium": "team-ilmenite > team-agate > team-epidote"
          },
          {
            "T": 12.0,
            "podium": "team-agate > team-epidote > team-mica"
          },
          {
            "T": 9.0,
            "podium": "team-epidote > team-mica > team-garnet"
          }
        ]
      },
      "single_flag_hinge": [
        {
          "row": 1,
          "team": "team-agate",
          "bits": 9.0,
          "is_team_best_row": true,
          "podium_changes_alone": false,
          "tier_moves_alone": []
        },
        {
          "row": 3,
          "team": "team-basalt",
          "bits": 52.0,
          "is_team_best_row": true,
          "podium_changes_alone": true,
          "tier_moves_alone": [
            "team-basalt: bronze -> finalist",
            "team-agate: finalist -> bronze"
          ]
        },
        {
          "row": 9,
          "team": "team-cobalt",
          "bits": 31.0,
          "is_team_best_row": false,
          "podium_changes_alone": false,
          "tier_moves_alone": []
        },
        {
          "row": 15,
          "team": "team-dolomite",
          "bits": 18.0,
          "is_team_best_row": true,
          "podium_changes_alone": false,
          "tier_moves_alone": []
        },
        {
          "row": 25,
          "team": "team-feldspar",
          "bits": 24.0,
          "is_team_best_row": true,
          "podium_changes_alone": true,
          "tier_moves_alone": [
            "team-feldspar: silver -> finalist",
            "team-basalt: bronze -> silver",
            "team-agate: finalist -> bronze"
          ]
        },
        {
          "row": 46,
          "team": "team-ilmenite",
          "bits": 12.0,
          "is_team_best_row": true,
          "podium_changes_alone": true,
          "tier_moves_alone": [
            "team-ilmenite: gold -> finalist",
            "team-feldspar: silver -> gold",
            "team-basalt: bronze -> silver",
            "team-agate: finalist -> bronze"
          ]
        }
      ],
      "noise": {
        "scorer_noise_sd": 0.5,
        "reference_T": 20.0,
        "margins_after_drop_rows": {
          "gold": {
            "gap": 1.33,
            "gap_over_noise": 1.88
          },
          "silver": {
            "gap": 0.91,
            "gap_over_noise": 1.29
          },
          "bronze": {
            "gap": 3.27,
            "gap_over_noise": 4.62
          },
          "finalist": {
            "gap": 0.47,
            "gap_over_noise": 0.66
          }
        },
        "podium_probability": {
          "keep_all": {
            "team-ilmenite": 0.997,
            "team-feldspar": 0.85,
            "team-basalt": 0.583,
            "team-agate": 0.53,
            "team-dolomite": 0.04
          },
          "drop_rows": {
            "team-ilmenite": 1.0,
            "team-agate": 1.0,
            "team-dolomite": 1.0
          }
        }
      }
    }

## Reading the result
- **Baseline.** The podium is `team-ilmenite > team-feldspar > team-basalt`. The gap between bronze and fourth place is 0.09 points, 0.13 in noise units, so third place is close to a coin flip before any removal. The gold gap is 0.8 (1.13 noise units).
- **Only three of the six flags change the podium on their own:** `team-basalt` at 52 bits, `team-feldspar` at 24 bits and `team-ilmenite` at 12 bits. The flag on `team-cobalt` (31 bits) is on a row that is not its team's best, so removing it changes nothing. The flags on `team-agate` (9 bits) and `team-dolomite` (18 bits) move no tier alone.
- **The threshold matters, and not monotonically.** With `drop_rows` the number of tier moves is 2 at 52 bits, 2 at 31, 4 at 24, 2 at 18, and 5 at 12 and 9. The podium changes at 52, 24, 18 and 12 bits. With `drop_team` it is 3, 5, 8, 10, 13 and 15 moves, with an extra podium change at 9 bits.
- **The policy matters as much as the threshold.** At 18 bits `drop_rows` leaves `team-ilmenite > team-agate > team-basalt` while `drop_team` gives `team-ilmenite > team-agate > team-epidote`. At 9 bits `drop_team` gives `team-epidote > team-mica > team-garnet`, while `drop_rows` keeps `team-agate > team-basalt > team-cobalt`.
- **Noise next to removal.** At the reference threshold of 20 bits (`drop_rows`) the margins become 1.33 (1.88 noise units, gold), 0.91 (1.29, silver), 3.27 (4.62, bronze) and 0.47 (0.66, finalist). Podium probabilities under noise are 0.997 for `team-ilmenite`, 0.85 for `team-feldspar`, 0.583 for `team-basalt` and 0.53 for `team-agate` before removal (the last two are near even), and 1.0 for each of `team-ilmenite`, `team-agate` and `team-dolomite` after it. The removal moves the podium by more than scorer noise would, but the finalist boundary stays within one noise unit either way.

## Use it on your own predictions
    from tool import apply_policy, tier_moves, tiers_of, boundary_margins, team_best, podium_probability
    # teams: np.array of team labels per row; scores: np.array of row scores; flags: [(row_index, bits), ...]
    base = apply_policy(teams, scores, flags, math.inf, "keep_all")
    new = apply_policy(teams, scores, flags, 20.0, "drop_rows")      # or "drop_team"
    print(tier_moves(base, new))
    best = team_best(teams, scores, np.ones(len(scores), bool))
    print(boundary_margins(base, best, sigma=0.5))
Set `TIERS` to the real prize structure and use the bits from your own evidence method. Run the single-flag hinge for each flag before any policy discussion, and report the table of consequences without a recommendation attached.

## Limits
- Flags are evidence, not proof. A shared recipe and a shared account look the same in public data, and this tool takes the flags as given and does not assess them.
- The score noise is independent per row with one sd; real scorer noise can be correlated or depend on the metric.
- Only per-team best rows decide tiers here. Other prize rules (best per task, minimum counts, eligibility conditions) need changes to `tiers_of` and `apply_policy`.
- Removing a flagged row is a stand-in for any consequence; real processes also involve review, appeal and discretion.
- Teams here are invented rock and mineral names. The board is synthetic.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
