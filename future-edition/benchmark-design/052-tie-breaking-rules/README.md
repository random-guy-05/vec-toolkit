# Toolkit 052 — Tie-breaking rules for rounded leaderboard scores

**Area:** Benchmark robustness and scorer design for organisers · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

When board scores are rounded, teams tie at the prize line, and the organiser needs a rule decided in advance. This item simulates boards in which each team's score is the best of its noisy submissions, rounds them, and compares how often each rule picks the truly better of two tied teams.

## Why it matters for the next edition
Prizes at the boundary of the top places are decided by a rule, and rounded display scores make ties frequent. A rule that looks neutral (earliest timestamp) may be a coin flip, and one that looks precise (the unrounded score) may reward submission volume. Organisers should publish the rule before the phase starts.

## What the tool does
`simulate_board(rng)` draws 40 teams with true quality `q ~ N(70, 1)`, 1 to 39 submissions each, and a board score `q + max of noise` (so more submissions inflate the score). A secondary metric (correlated with `q`) and a timestamp (unrelated to `q`) are added. `run_demo(seed)` rounds scores to 0, 1 and 2 decimals, finds boards where a tie straddles the third place, picks two tied teams, and records how often each rule in `RULES` (unrounded score, fewest submissions, earliest timestamp, secondary metric) selects the one with higher true quality.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/benchmark-design/052-tie-breaking-rules/tool.py --seed 7

## Reference output (seed 7)
    {
      "boards_per_setting": 3000,
      "prize_places": 3,
      "by_rounding": {
        "decimals=0": {
          "p_tie_at_prize_line": 0.772,
          "p_rule_picks_truly_better": {
            "unrounded_score": 0.684,
            "fewest_submissions": 0.592,
            "earliest_timestamp": 0.498,
            "secondary_metric": 0.625
          }
        },
        "decimals=1": {
          "p_tie_at_prize_line": 0.2217,
          "p_rule_picks_truly_better": {
            "unrounded_score": 0.525,
            "fewest_submissions": 0.631,
            "earliest_timestamp": 0.502,
            "secondary_metric": 0.624
          }
        },
        "decimals=2": {
          "p_tie_at_prize_line": 0.024,
          "p_rule_picks_truly_better": {
            "unrounded_score": 0.625,
            "fewest_submissions": 0.522,
            "earliest_timestamp": 0.625,
            "secondary_metric": 0.556
          }
        }
      },
      "shared_placing": "always fair to both teams but splits the prize; use when no rule beats 0.5"
    }

## Reading the result
- Ties at the prize line are common with coarse rounding: 0.772 of boards at 0 decimals, 0.2217 at 1 decimal and 0.024 at 2 decimals.
- The earliest-timestamp rule is a coin flip (0.498, 0.502, 0.625; the last is based on only about 72 tied boards, so its sampling error is around 0.06).
- At 0 decimals the unrounded score picks the better team 0.684 of the time, the secondary metric 0.625, fewest submissions 0.592. At 1 decimal the unrounded score drops to 0.525, no better than chance, because the tied teams' unrounded scores differ by less than the inflation from the number of submissions, and the fewest-submissions rule (0.631) and the secondary metric (0.624) do better.
- No rule gets close to certainty; the advantage of any rule over 0.5 is modest in this setup.

Mitigation for organisers: publish the rule beforehand, avoid rules that reward submission volume or timing, prefer a secondary metric that is independent of the first's noise (or a fresh private evaluation), and consider sharing places when no rule beats chance. Coarse display rounding raises the tie rate, so do the rounding after thinking about this.

## Use it on your own scorer / predictions
    from tool import simulate_board, RULES
    q, raw, n_sub, secondary, timestamp = simulate_board(rng)
Replace the generator with your own board's number of teams, submission counts and noise, and compare the rules' picks to a fresh evaluation.

## Limits
- The generative model is simple: normal quality, Gaussian evaluation noise, uniform submission counts, one secondary metric.
- Only two-way ties, drawn at random from the tied set; ties of three or more are not analysed.
- The 2-decimal rows rest on few tied boards; use more boards or seeds for a firm number.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
