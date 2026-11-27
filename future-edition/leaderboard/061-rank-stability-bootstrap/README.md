# Toolkit 061 — How stable is each leaderboard rank under score noise?

**Area:** Leaderboard analytics and integrity · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A leaderboard prints one rank per team, as if it were exact. Scores carry noise, and the aggregate depends on which metrics are averaged. This item puts a rank interval and a probability of finishing first or in the top k on each team of a synthetic board, using two bootstraps.

## Why it matters for the next edition
Prize and recognition thresholds are drawn on ranks. If two teams are 0.15 points apart and the per-metric noise is 1 point, the order between them is not established by the board. Organisers can publish rank intervals next to ranks, and participants can see how much a position is worth. All teams here are invented.

## What the tool does
For a board of per-metric scores `obs[team, metric]` and an aggregate equal to the mean over metrics:
- Parametric bootstrap (`parametric_draws`): redraw every value as `obs + N(0, sigma)` and re-rank, `n_boot` times. This asks how the order moves under score noise.
- Metric bootstrap (`metric_bootstrap_draws`): resample the metric columns with replacement. This asks whether the order survives a slightly different set of metrics.
- `rank_summary(draws, top_k, level)` returns the percentile rank interval, `P(rank 1)` and `P(rank <= top_k)` for each team.

The synthetic board has 14 teams, 7 metrics, and true skill per metric known, so the coverage of the true rank by the interval can be checked.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/leaderboard/061-rank-stability-bootstrap/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_teams": 14,
      "sigma_per_metric": 1.0,
      "n_boot": 2000,
      "teams": [
        {
          "team": "Hazel",
          "score": 73.9718,
          "rank": 1,
          "true_rank": 1,
          "noise_rank_ci": [
            1,
            1
          ],
          "p_rank1_noise": 1.0,
          "p_top3_noise": 1.0,
          "metric_set_rank_ci": [
            1,
            3
          ]
        },
        {
          "team": "Kelp",
          "score": 72.3241,
          "rank": 2,
          "true_rank": 3,
          "noise_rank_ci": [
            2,
            3
          ],
          "p_rank1_noise": 0.001,
          "p_top3_noise": 1.0,
          "metric_set_rank_ci": [
            1,
            4
          ]
        },
        {
          "team": "Larch",
          "score": 72.1719,
          "rank": 3,
          "true_rank": 2,
          "noise_rank_ci": [
            2,
            3
          ],
          "p_rank1_noise": 0.0,
          "p_top3_noise": 0.999,
          "metric_set_rank_ci": [
            1,
            4
          ]
        },
        {
          "team": "Ginkgo",
          "score": 70.525,
          "rank": 4,
          "true_rank": 4,
          "noise_rank_ci": [
            4,
            4
          ],
          "p_rank1_noise": 0.0,
          "p_top3_noise": 0.002,
          "metric_set_rank_ci": [
            2,
            6
          ]
        },
        {
          "team": "Maple",
          "score": 68.9242,
          "rank": 5,
          "true_rank": 6,
          "noise_rank_ci": [
            5,
            6
          ],
          "p_rank1_noise": 0.0,
          "p_top3_noise": 0.0,
          "metric_set_rank_ci": [
            2,
            13
          ]
        },
        {
          "team": "Birch",
          "score": 68.2719,
          "rank": 6,
          "true_rank": 5,
          "noise_rank_ci": [
            5,
            9
          ],
          "p_rank1_noise": 0.0,
          "p_top3_noise": 0.0,
          "metric_set_rank_ci": [
            4,
            14
          ]
        },
        {
          "team": "Juniper",
          "score": 67.5953,
          "rank": 7,
          "true_rank": 8,
          "noise_rank_ci": [
            6,
            12
          ],
          "p_rank1_noise": 0.0,
          "p_top3_noise": 0.0,
          "metric_set_rank_ci": [
            6,
            12
          ]
        },
        {
          "team": "Iris",
          "score": 67.5759,
          "rank": 8,
          "true_rank": 7,
          "noise_rank_ci": [
            6,
            12
          ],
          "p_rank1_noise": 0.0,
          "p_top3_noise": 0.0,
          "metric_set_rank_ci": [
            5,
            14
          ]
        },
        {
          "team": "Elm",
          "score": 67.4763,
          "rank": 9,
          "true_rank": 9,
          "noise_rank_ci": [
            6,
            12
          ],
          "p_rank1_noise": 0.0,
          "p_top3_noise": 0.0,
          "metric_set_rank_ci": [
            5,
            14
          ]
        },
        {
          "team": "Fern",
          "score": 67.4744,
          "rank": 10,
          "true_rank": 10,
          "noise_rank_ci": [
            6,
            12
          ],
          "p_rank1_noise": 0.0,
          "p_top3_noise": 0.0,
          "metric_set_rank_ci": [
            4,
            14
          ]
        },
        {
          "team": "Cedar",
          "score": 67.0627,
          "rank": 11,
          "true_rank": 11,
          "noise_rank_ci": [
            7,
            13
          ],
          "p_rank1_noise": 0.0,
          "p_top3_noise": 0.0,
          "metric_set_rank_ci": [
            5,
            14
          ]
        },
        {
          "team": "Nettle",
          "score": 66.9729,
          "rank": 12,
          "true_rank": 12,
          "noise_rank_ci": [
            8,
            13
          ],
          "p_rank1_noise": 0.0,
          "p_top3_noise": 0.0,
          "metric_set_rank_ci": [
            7,
            13
          ]
        },
        {
          "team": "Aster",
          "score": 66.229,
          "rank": 13,
          "true_rank": 13,
          "noise_rank_ci": [
            11,
            14
          ],
          "p_rank1_noise": 0.0,
          "p_top3_noise": 0.0,
          "metric_set_rank_ci": [
            6,
            14
          ]
        },
        {
          "team": "Dahlia",
          "score": 66.1194,
          "rank": 14,
          "true_rank": 14,
          "noise_rank_ci": [
            12,
            14
          ],
          "p_rank1_noise": 0.0,
          "p_top3_noise": 0.0,
          "metric_set_rank_ci": [
            9,
            14
          ]
        }
      ],
      "mean_noise_ci_width": 3.357,
      "mean_metric_set_ci_width": 6.786,
      "true_rank_coverage_noise_ci": 1.0,
      "leader_p_rank1_noise": 1.0
    }

## Reading the result
- The leader (`Hazel`, 73.9718) is ahead of the second team by 1.65 points. With per-metric noise of 1.0 the aggregate noise is about 0.38, so the noise interval is `[1, 1]` and `p_rank1_noise` is 1.0. The metric-set interval is wider, `[1, 3]`: with a different weighting of metrics another team could lead.
- `Kelp` (72.3241) and `Larch` (72.1719) are 0.15 apart. Their noise intervals are both `[2, 3]`. Their order on the board is the reverse of their true order (true ranks 3 and 2), so a position that looks like a clear second place is a coin flip.
- Teams in the middle (`Juniper` to `Fern`, scores within 0.12 of each other) all have the noise interval `[6, 12]`.
- On average the noise interval spans 3.357 ranks and the metric-set interval 6.786 ranks. How the metrics are chosen matters more here than score noise.
- `true_rank_coverage_noise_ci` is 1.0: every true rank lies inside its interval for this seed. A 95% interval does not promise that for every seed.

## Use it on your own predictions
    import numpy as np
    from tool import parametric_draws, metric_bootstrap_draws, rank_summary
    # obs: teams x metrics array of public per-metric scores (higher is better)
    rng = np.random.default_rng(0)
    s = rank_summary(parametric_draws(obs, sigma, 2000, rng), top_k=3)

`obs` can be built from a public board. `sigma` is an assumption about per-metric noise: estimate it from repeated submissions of the same file, or from a reference replicate, and check the official rules page for how the board is aggregated. Use `lo`, `hi` and `p_top1` from `s`.

## Limits
- The aggregate is an unweighted mean of metrics; a board with other weights needs the aggregate changed.
- Noise is independent per metric and the same `sigma` for all teams; real noise can be correlated and team-specific.
- Metric bootstrap treats the metrics as exchangeable draws, which they are not. It is a sensitivity check, not a probability.
- A rank interval is evidence about order stability. It says nothing about the cause of a gap between two teams.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
