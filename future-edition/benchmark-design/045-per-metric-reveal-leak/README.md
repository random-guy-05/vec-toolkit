# Toolkit 045 — Per-metric score reveals multiply what each submission leaks

**Area:** Benchmark robustness and scorer design for organisers · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Each score that comes back to a participant is information about the hidden truth. When a scorer reveals several metrics per submission, and each metric depends on a different block of the file, the information per submission is much larger than from a single total. This item shows an exact-recovery argument for known quadratic metrics.

## Why it matters for the next edition
The public board shows per-metric skills. If any metric is (or is close to) a smooth, known-form function of a block of the upload, a few submissions per block can pin that block down. The number of submissions needed depends on whether metrics are revealed separately. This is a general design class; the item makes no statement about the live scorer's metrics.

## What the tool does
Each metric is `s_j(x) = a - b ||x_j - t_j||^2`, with hidden `t_j`. Rearranged, `s_j + b||x_j||^2 = 2b x_j·t_j + c_j`, which is linear in `(t_j, c_j)`. So `q+1` random probes suffice for a block of q dimensions.
- `metric_scores(x, t, n_metrics)`: the M revealed scores.
- `recover_block(X, s)`: least-squares solve for `t` from k probes of one block.
- `attack(t, n_metrics, k, rng, mode)`: `per_metric` solves each block separately; `aggregate` uses only the sum.
- `run_demo(seed)`: 4 metrics with 5 dims each, k = 6, 12, 21 probes.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/benchmark-design/045-per-metric-reveal-leak/tool.py --seed 7

## Reference output (seed 7)
    {
      "n_metrics": 4,
      "dims_per_metric": 5,
      "hidden_dims": 20,
      "prior_rmse_no_reveal": 0.8245,
      "recovery_rmse": {
        "k=6": {
          "per_metric_reveal": 0.0,
          "aggregate_reveal": 2.676125
        },
        "k=12": {
          "per_metric_reveal": 0.0,
          "aggregate_reveal": 4.573484
        },
        "k=21": {
          "per_metric_reveal": 0.0,
          "aggregate_reveal": 0.0
        }
      },
      "submissions_for_exact_recovery": {
        "per_metric_reveal": 6,
        "aggregate_reveal": 21,
        "final_only_reveal": null
      }
    }

## Reading the result
- With per-metric reveal, 6 probes (q+1) recover all 20 hidden values (RMSE 0.0, against a no-information RMSE of 0.8245).
- With only the total, the same 6 probes give RMSE 2.676125 and 12 give 4.573484, both worse than the prior, because the linear system is underdetermined and the min-norm solution is arbitrary. The total needs p+1 = 21 probes, where RMSE is 0.0.
- So per-metric reveal reduces the exact-recovery probe count from 21 to 6 here (a factor equal to the number of metrics).
- `final_only_reveal: null` marks the case where no per-submission score is returned; no probing signal exists in this model.

Mitigation for organisers: reveal the minimum needed (a total or a coarse band, per-metric only for the final board), cap submission counts, round or add small noise to returned scores (see item 055), and avoid metrics that are exact smooth functions of one block of the file.

## Use it on your own scorer / predictions
    from tool import recover_block
    t_hat = recover_block(probe_blocks, probe_scores, b=known_curvature)
This applies only if you can write your own metric as `a - b||x - t||^2` on a block. Use it on a synthetic copy of your scorer to see how fast information accumulates. Do not run it on a live endpoint.

## Limits
- Real metrics are rarely exact quadratics, may include nonlinear normalisation, and `a`, `b` are assumed known. Real attacks would need more probes and would only be approximate.
- Noise or rounding on the returned scores degrades the recovery; the demo has none.
- The result is a worst case for the organiser and says nothing about what is feasible against a particular scorer.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
