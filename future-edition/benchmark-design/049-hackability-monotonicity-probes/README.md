# Toolkit 049 — Monotonicity probes: degrading a prediction must not raise its score

**Area:** Benchmark robustness and scorer design for organisers · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A well-posed metric should not reward a prediction for becoming worse in an obvious way. This item takes a good synthetic prediction, applies four degrading transformations, and reports for each scorer whether the score goes up beyond resampling noise (VIOLATION), stays the same (INSENSITIVE) or goes down (penalised).

## Why it matters for the next edition
Annual boards attract optimisation against the metric. Precision-only metrics, mean-only metrics and others can be moved by operations that make the prediction less like the truth, such as collapsing cells to their cluster centres, duplicating the best-fitting cells, or dropping a rare cell type. Running such probes on a candidate scorer is quick and requires no hidden data.

## What the tool does
`transforms(pred, lab, truth, centers, rng)` builds: collapse to cluster centroids (50%), duplicate the best 10% of cells, drop the rarest type, add 5% far outliers. Three scorers are probed: `knn_precision` (fraction of predicted cells near some truth cell), `mean_correlation`, and `neg_energy`. The tolerance for each scorer is 2 x the standard deviation of its score over 8 fresh good predictions, so verdicts do not depend on a hand-set threshold.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/benchmark-design/049-hackability-monotonicity-probes/tool.py --seed 7

## Reference output (seed 7)
    {
      "knn_precision_only": {
        "good_score": 0.5075,
        "tolerance": 0.04902,
        "probes": {
          "collapse_to_centroids_50pct": {
            "delta": 0.47,
            "verdict": "VIOLATION"
          },
          "duplicate_best_10pct": {
            "delta": 0.4925,
            "verdict": "VIOLATION"
          },
          "drop_rarest_type": {
            "delta": 0.0775,
            "verdict": "VIOLATION"
          },
          "add_5pct_far_outliers": {
            "delta": -0.025,
            "verdict": "INSENSITIVE"
          }
        }
      },
      "mean_profile_correlation": {
        "good_score": 0.99335,
        "tolerance": 0.0044,
        "probes": {
          "collapse_to_centroids_50pct": {
            "delta": 0.00079,
            "verdict": "INSENSITIVE"
          },
          "duplicate_best_10pct": {
            "delta": -0.01692,
            "verdict": "penalised"
          },
          "drop_rarest_type": {
            "delta": -0.03516,
            "verdict": "penalised"
          },
          "add_5pct_far_outliers": {
            "delta": 0.0,
            "verdict": "INSENSITIVE"
          }
        }
      },
      "negative_energy_distance": {
        "good_score": -0.08438,
        "tolerance": 0.04451,
        "probes": {
          "collapse_to_centroids_50pct": {
            "delta": -0.17619,
            "verdict": "penalised"
          },
          "duplicate_best_10pct": {
            "delta": -0.56298,
            "verdict": "penalised"
          },
          "drop_rarest_type": {
            "delta": -0.60295,
            "verdict": "penalised"
          },
          "add_5pct_far_outliers": {
            "delta": -0.1427,
            "verdict": "penalised"
          }
        }
      }
    }

## Reading the result
- `knn_precision_only` (tolerance 0.04902) rises by 0.47 under centroid collapse and 0.4925 under duplication of the best cells, and by 0.0775 when the rarest type is dropped: three VIOLATIONs. Far outliers move it by -0.025, within tolerance.
- `mean_profile_correlation` (tolerance 0.0044) is INSENSITIVE to collapse (+0.00079) and to far outliers (0.0). It penalises duplication (-0.01692) and dropping a type (-0.03516), because those change the mean.
- `negative_energy_distance` (tolerance 0.04451) penalises all four (deltas -0.17619, -0.56298, -0.60295, -0.1427).
- Insensitivity is not a violation but means the metric does not measure that aspect, so another metric in the set must.

Mitigation for organisers: run these probes, extend them with task-specific transformations (for 3D: jitter, mirroring, density changes), and require that no probe produces a VIOLATION in the scorer and that every degradation is penalised by at least one metric.

## Use it on your own scorer / predictions
    from tool import transforms, run_demo
    # add your scorer to tool.SCORERS: a function (pred, truth) -> float, higher is better
    out = run_demo(seed=7)
The tolerance logic requires several fresh good predictions from a generator; for a real scorer, use resamples of a held-out reference.

## Limits
- Four transformations, three scorers, one synthetic cluster world.
- Tolerance uses 8 reference draws and a 2 SD rule, which is rough.
- Scorers here are simple stand-ins; they are not the challenge's metrics.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
