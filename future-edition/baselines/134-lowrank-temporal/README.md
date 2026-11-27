# Toolkit 134 — Low-rank temporal model: when shared programmes beat per-gene trends

**Area:** baselines · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Per-gene trend extrapolation has to choose between a straight line (biased when expression curves) and a per-gene polynomial (one noisy curvature per gene, which explodes when extrapolated). If many genes follow a few shared temporal programmes, you can fit the flexible time course once per programme instead. This item builds that low-rank model, shows where it wins, and shows the two cases where it is identical to per-gene fitting.

## Why it matters for the next edition
Extrapolating a later scRNA stage from a handful of earlier stages means fitting time courses from 4–8 points per gene. Quadratic or saturating per-gene fits overfit at that sample size. Developmental expression is dominated by a few coordinated programmes, so a low-rank temporal model is a natural way to allow curvature without paying for it gene by gene.

## What the tool does
1. Build `M` (S stages x K*G type-gene coordinates) from per-type stage means; estimate each column's stage-mean noise sd from within-type variance / cell count and divide by it (whitening).
2. SVD of the centred, whitened matrix: `(M - mbar)/sd = U diag(s) V^T`.
3. Rank: keep components with `s_j^2 > 2 * D (1 + sqrt(S/D))^2`, twice the largest singular value expected from pure noise in a whitened S x D matrix.
4. Fit each temporal score `F = U_r diag(s_r)` with a polynomial (degree 1 or 2) in t, extrapolate, rebuild `mbar + f(t*) V_r^T * sd`.

Three synthetic worlds (6 stages, 100 cells per stage):
- **linear** `mu = a + b t` (centred rank 1);
- **shared programme** `mu = a + b (t + kappa t^2)`: every gene follows one curved time course (centred rank 1);
- **independent curvature** `mu = a + b t + c t^2` with c independent of b (centred rank 2).

Two exact identities explain the null results: with all components kept, low-rank equals the per-gene fit of the same degree; and with linear scores, the rank-1 direction is essentially the per-gene slope vector re-estimated from the same data, so there is nothing to denoise.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/baselines/134-lowrank-temporal/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "134-lowrank-temporal",
      "seed": 7,
      "training_stages": [
        0,
        1,
        2,
        3,
        4,
        5
      ],
      "cells_per_stage": 100,
      "noiseless": {
        "shared_program_world": {
          "singular_values": [
            15.2,
            5.473e-15,
            1.76e-15
          ],
          "rank1_quadratic_max_error_t8": 4.219e-15
        },
        "independent_curvature_world": {
          "singular_values": [
            16.34,
            2.48,
            2.626e-15
          ],
          "rank2_quadratic_max_error_t8": 9.548e-15
        }
      },
      "linear_world": {
        "t_star": 8.0,
        "selected_rank": 1,
        "whitened_cumulative_energy": [
          0.9661,
          0.9793,
          0.9885,
          0.9954,
          1.0,
          1.0
        ],
        "type_mean_rmse": {
          "copy_last": 0.6717,
          "per_gene_linear": 0.1166,
          "per_gene_quadratic": 0.4165,
          "lowrank_linear_scores": 0.1168,
          "lowrank_quadratic_scores": 0.1161
        }
      },
      "shared_program_world": {
        "t_star": 7.0,
        "selected_rank": 1,
        "whitened_cumulative_energy": [
          0.9804,
          0.9875,
          0.9929,
          0.9974,
          1.0,
          1.0
        ],
        "type_mean_rmse": {
          "copy_last": 0.8804,
          "per_gene_linear": 0.3199,
          "per_gene_quadratic": 0.2858,
          "lowrank_linear_scores": 0.3195,
          "lowrank_quadratic_scores": 0.1084
        }
      },
      "independent_curvature_world": {
        "t_star": 7.0,
        "selected_rank": 2,
        "whitened_cumulative_energy": [
          0.9705,
          0.9906,
          0.9949,
          0.9976,
          1.0,
          1.0
        ],
        "type_mean_rmse": {
          "copy_last": 1.4732,
          "per_gene_linear": 1.0101,
          "per_gene_quadratic": 0.2679,
          "lowrank_linear_scores": 1.0103,
          "lowrank_quadratic_scores": 0.2697
        }
      }
    }

## Reading the result
- `noiseless`: the shared-programme world has one non-zero singular value and the independent-curvature world two; the matching low-rank quadratic model reproduces the truth at t=8 to machine precision.
- Linear world: low-rank with linear scores matches the per-gene line almost exactly (no free lunch), but low-rank with quadratic scores stays near the line's error, while per-gene quadratics are three to four times worse.
- Shared-programme world: per-gene lines are biased by the curvature and per-gene quadratics are noisy; the rank-1 model with a quadratic score is well below both.
- Independent-curvature world: rank 2 is selected, and rank-2 quadratic equals per-gene quadratic. There is no shared structure to exploit.
- Error is a composition-weighted type-mean RMSE, an illustrative measure, not a challenge metric.

## Use it on your own predictions
    from tool import lowrank_fit, lowrank_extrap, select_rank
    # M: (S, D) stage summaries (per-type means, pseudobulk, PCA loadings ...); sd: (D,) noise sd per column
    _, _, s, _ = lowrank_fit(M, sd)
    r = select_rank(s, M.shape[1])
    m_star = lowrank_extrap(stage_times, M, t_target, r, deg=2, scale=sd)
Without a noise estimate, pass `scale=None`, but then pick the rank from the scree plot yourself; the noise-edge rule assumes whitened columns.

## Limits
- Composition drift is damped here (`comp_slope_sd=0.1`) so every type has cells at every stage. Missing or near-empty type-stage cells create spurious components; with default composition drift the rule over-selects rank and the gain disappears. A missing-data SVD would be needed.
- The noise-edge rule assumes independent, roughly homoscedastic whitened noise; heavy heteroscedasticity across stages breaks it.
- Gains come only from shared temporal shape. If curvature is gene-specific, low-rank is per-gene fitting with extra steps.
- Polynomial scores still extrapolate polynomially; far horizons need a saturating score model.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
