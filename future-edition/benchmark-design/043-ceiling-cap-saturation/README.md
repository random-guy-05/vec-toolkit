# Toolkit 043 — A 100-point cap at a split-half ceiling saturates the top of the board

**Area:** Benchmark robustness and scorer design for organisers · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A skill score anchored between a naive floor (50) and a "ceiling" (100) needs a ceiling that a good prediction can actually reach. A ceiling built by comparing two noisy halves of the truth is itself noisy twice over, so a prediction of the underlying population beats it comfortably. If scores are then capped at 100, the best teams tie. This item quantifies that for a mean-profile metric.

## Why it matters for the next edition
Per-metric skills with a 50 anchor and a 100 anchor are easy to read, but the anchors define the dynamic range. When the ceiling is too easy, the leaderboard's top has no resolution at the point where prizes are decided. This applies to any task type with a replicate or split-half ceiling.

## What the tool does
With truth cells = population mean `mu` + unit noise, `n` cells, `d` genes:
- Split-half ceiling error: `||mean(A) - mean(B)||^2` for two disjoint halves. Its expectation is `4 d / n`.
- Noise-matched ceiling: `trace(Sigma)/n`, an unbiased estimate of `E||mu - mean(truth)||^2`, the error of a perfect population prediction against one full-size truth. Expectation `d / n`, so the split-half ceiling is about 4 times higher.
- `skill(err, floor_err, ceil_err, cap=None) = 50 + 50 (floor - err) / (floor - ceil)`, optionally capped.
- `run_demo(seed)`: 25 teams with predicted mean offset of squared norm `b` in [0, 1]; the truth order is `-b`. Compares capped, uncapped and noise-matched versions by Kendall tau.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/benchmark-design/043-ceiling-cap-saturation/tool.py --seed 7

## Reference output (seed 7)
    {
      "floor_error": 3.0859,
      "split_half_ceiling_error": 0.5315,
      "noise_matched_ceiling_error": 0.1232,
      "mean_splithalf_over_oracle_ratio_200_reps": 4.066,
      "perfect_prediction_skill": {
        "split_half_ceiling": 107.89,
        "noise_matched_ceiling": 99.91
      },
      "teams_at_cap_100": 11,
      "kendall_tau_vs_true_quality": {
        "capped": 0.7562,
        "uncapped": 0.8,
        "noise_matched_ceiling": 0.8
      },
      "top5_reported_capped": [
        100.0,
        100.0,
        100.0,
        100.0,
        100.0
      ],
      "top5_reported_uncapped": [
        107.25,
        106.57,
        105.75,
        105.66,
        103.57
      ]
    }

## Reading the result
- Over 200 repetitions the split-half ceiling error is 4.066 times the noise-matched one, close to the theoretical 4.
- A perfect population prediction gets skill 107.89 against the split-half ceiling, but 99.91 against the noise-matched ceiling.
- With the cap, 11 of 25 teams sit at 100 and the top five are identical (100.0 each). Uncapped, the top five are 107.25, 106.57, 105.75, 105.66, 103.57.
- Rank agreement with true quality: Kendall tau 0.7562 capped, 0.8 uncapped, 0.8 with the noise-matched ceiling.

Mitigation for organisers: build the ceiling so that a perfect prediction scores about 100, for example by correcting for the truth-sample noise (the noise-matched anchor), or leave the top uncapped (or report a rank) so the best teams are distinguishable.

## Use it on your own scorer / predictions
    from tool import skill, split_half_error, oracle_error_estimate
    ceil = oracle_error_estimate(truth_cells)     # truth_cells: (n_cells, n_genes)
    s = skill(err_of_submission, floor_err, ceil)
Compare `split_half_error` (averaged over many splits) with `oracle_error_estimate` on your own replicate-level data to see how far apart your anchors are.

## Limits
- The 4x ratio is exact only for a mean-profile metric with independent noise. Other metrics (distances between distributions, spatial statistics) have other ratios, which must be measured, not assumed.
- Real predictions cannot recover the population mean; the demo's "teams" only vary a bias term.
- The skill formula is an illustration of the linear anchor design, not the challenge's formula.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
