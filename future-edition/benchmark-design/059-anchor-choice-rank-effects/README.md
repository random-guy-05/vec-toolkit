# Toolkit 059 — Anchor choice sets each metric's effective weight and can flip winners

**Area:** Benchmark robustness and scorer design for organisers · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A skill score that maps a raw error between a floor (50) and a ceiling (100) gives one raw unit a value of `50 / (floor - ceiling)` skill points. A metric whose floor baseline sits close to the ceiling is therefore steep, and it dominates a summed total. This item shows how the choice of anchors changes the winner in a two-metric total.

## Why it matters for the next edition
Boards add per-metric skills. Which baseline defines each metric's floor is a design decision, often made case by case, and a stronger baseline on one metric silently raises that metric's weight in the total. Organisers can check effective weights before a task opens.

## What the tool does
- `skill(raw, floor, ceil) = 50 + 50 (floor - raw) / (floor - ceil)`.
- `effective_weight(floor, ceil) = 50 / (floor - ceil)`.
- `make_teams(rng)`: eight teams on a trade-off frontier between two raw errors (one metric's error rises as the other's falls).
- `run_demo(seed)`: three anchor sets: metric 1 has the strong floor (0.35 versus 0.60 for metric 2, same ceiling 0.10), the reverse, and equal floors. It reports weight ratios, winners, totals and Kendall tau between the resulting rankings.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/benchmark-design/059-anchor-choice-rank-effects/tool.py --seed 7

## Reference output (seed 7)
    {
      "teams": 8,
      "raw_metric1": [
        0.198,
        0.242,
        0.287,
        0.325,
        0.369,
        0.404,
        0.457,
        0.512
      ],
      "raw_metric2": [
        0.493,
        0.453,
        0.406,
        0.37,
        0.322,
        0.29,
        0.236,
        0.193
      ],
      "by_anchor_set": {
        "A_metric1_floor_is_strong_baseline": {
          "weight_ratio_metric1_over_metric2": 2.0,
          "winner_team": 0,
          "totals": [
            141.16,
            136.38,
            132.05,
            127.97,
            123.95,
            120.21,
            114.91,
            108.36
          ]
        },
        "B_metric2_floor_is_strong_baseline": {
          "weight_ratio_metric1_over_metric2": 0.5,
          "winner_team": 7,
          "totals": [
            111.59,
            115.23,
            120.06,
            123.43,
            128.66,
            131.53,
            137.03,
            140.19
          ]
        },
        "C_same_floor_difficulty": {
          "weight_ratio_metric1_over_metric2": 1.0,
          "winner_team": 0,
          "totals": [
            150.92,
            150.54,
            150.71,
            150.47,
            150.87,
            150.58,
            150.65,
            149.52
          ]
        }
      },
      "kendall_tau_between_anchor_sets": {
        "A_metric1_floor_is_strong_baseline|B_metric2_floor_is_strong_baseline": -1.0,
        "A_metric1_floor_is_strong_baseline|C_same_floor_difficulty": 0.357,
        "B_metric2_floor_is_strong_baseline|C_same_floor_difficulty": -0.357
      },
      "winner_changes": true
    }

## Reading the result
- The weight ratio of metric 1 over metric 2 is 2.0 in set A, 0.5 in set B, 1.0 in set C.
- Under A the winner is team 0 (best on metric 1, total 141.16); under B it is team 7 (best on metric 2, total 140.19). The two rankings have Kendall tau -1.0: the order is fully reversed by the anchors alone.
- Under equal anchors (C) the totals range only from 149.52 to 150.92, so the frontier teams are effectively tied, and the winner (team 0 at 150.92, with 150.87 for team 4) is decided by noise.

Mitigation for organisers: report the effective weights (`50 / (floor - ceiling)`) with the board, set floors so that equal raw improvements are worth equal skill unless weighting is intended, and say how the total is formed; consider reporting ranks or a profile instead of one sum.

## Use it on your own scorer / predictions
    from tool import effective_weight, skill
    w = [effective_weight(f, c) for f, c in zip(floors, ceilings)]    # one per metric
    print(np.array(w) / np.mean(w))                                    # relative weights
Replace the floors and ceilings with your own anchors.

## Limits
- Two metrics and teams exactly on a linear trade-off frontier; real metrics are correlated and the frontier is not linear.
- Eight teams with small noise. Real winners also depend on noise in the raw metrics.
- The skill formula and anchors are illustrations of a linear anchor design, not the challenge's own definitions.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
