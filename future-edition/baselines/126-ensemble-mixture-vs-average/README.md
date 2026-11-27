# Toolkit 126 — Ensembling two cell-level predictions: pool the cells or average them?

**Area:** baselines · **Kind:** teach · **Runtime:** ~0.1 s · **Dependencies:** NumPy

You have two predictions of the same target, say a trend extrapolation and a copy-last, each as a set of cells, and you want to combine them. You can pool cells from both (a mixture) or average them cell by cell. Both give the same pseudobulk mean. They differ in spread, and the right choice depends on what the disagreement between the two predictions means. This item gives the closed forms and an exact identity that settles the choice.

## Why it matters for the next edition
Hedging between baselines is common near a deadline. "Average the two files" can mean either operation, and on cell-level distribution metrics (MMD, energy distance, cell-neighbourhood statistics) the two can differ by more than the gain the ensemble was meant to buy. Averaging two files whose cells are not paired (different random draws) also narrows every cell type, and no mean-based check will show it.

## What the tool does
Per type k, prediction A has cells `m_A + r`, prediction B has cells `m_B + r`, with residuals `r` from stage-4 training cells (covariance `S_k`) and `d = m_A - m_B`. Here A is the stage-6 trend and B the copy-last means.

| ensemble (weight w on A) | mean | within-type covariance |
|---|---|---|
| `mixture` (each cell from A with probability w) | `w m_A + (1-w) m_B` | `S + w(1-w) d d^T` |
| `paired_average` (`w A + (1-w) B`, same residual per cell) | same | `S` |
| `independent_average` (A paired with a fresh draw of B) | same | `(w^2 + (1-w)^2) S` |

Two kinds of truth:
1. **Truth between A and B:** the target mean is `w m_A + (1-w) m_B` (each prediction is wrong by a fraction of the gap). Weights 0.25, 0.5, 0.75.
2. **Truth is A or B, 50/50:** you do not know which prediction is right. The tool scores the expected energy distance over the two truths. Energy distance `ED(P, Q) = 2E|P-Q| - E|P-P'| - E|Q-Q'|` has a cross term that is linear in Q, so for equal-sized truth samples
   `E_T ED(P, T) = ED(P, T_A u T_B) + ED(T_A, T_B) / 4`,
   exactly, for every prediction P (with V-statistics on fixed samples). The best prediction under this uncertainty is therefore the one closest to the union of the possible truths, which is the mixture. The same argument holds for any squared MMD.

Metrics are a full V-statistic energy distance, composition-weighted type-mean RMSE, and composition-weighted within-type trace (illustrative, not challenge metrics).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/baselines/126-ensemble-mixture-vs-average/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "126-ensemble-mixture-vs-average",
      "seed": 7,
      "setup": "A = trend prediction (stage 6 means), B = copy-last means (stage 4); both carry the same 600 stage-4 residuals; independent_average pairs A with a fresh residual draw",
      "disagreement_sq_norm": 6.44,
      "truth_between_A_and_B": [
        {
          "weight_on_A": 0.25,
          "methods": {
            "oracle_resample": {
              "energy": 0.006,
              "type_mean_rmse": 0.0,
              "within_trace": 8.154
            },
            "mixture": {
              "energy": 0.0119,
              "type_mean_rmse": 0.0151,
              "within_trace": 9.616
            },
            "paired_average": {
              "energy": 0.0061,
              "type_mean_rmse": 0.0,
              "within_trace": 8.361
            },
            "independent_average": {
              "energy": 0.018,
              "type_mean_rmse": 0.0,
              "within_trace": 5.222
            }
          },
          "closed_form_within_trace": {
            "truth": 8.361,
            "mixture": 9.569,
            "paired_average": 8.361,
            "independent_average": 5.226
          },
          "best": "paired_average"
        },
        {
          "weight_on_A": 0.5,
          "methods": {
            "oracle_resample": {
              "energy": 0.0063,
              "type_mean_rmse": 0.0,
              "within_trace": 8.394
            },
            "mixture": {
              "energy": 0.0154,
              "type_mean_rmse": 0.0121,
              "within_trace": 10.056
            },
            "paired_average": {
              "energy": 0.0061,
              "type_mean_rmse": 0.0,
              "within_trace": 8.361
            },
            "independent_average": {
              "energy": 0.0331,
              "type_mean_rmse": 0.0,
              "within_trace": 4.211
            }
          },
          "closed_form_within_trace": {
            "truth": 8.361,
            "mixture": 9.971,
            "paired_average": 8.361,
            "independent_average": 4.18
          },
          "best": "paired_average"
        },
        {
          "weight_on_A": 0.75,
          "methods": {
            "oracle_resample": {
              "energy": 0.0069,
              "type_mean_rmse": 0.0,
              "within_trace": 8.608
            },
            "mixture": {
              "energy": 0.0129,
              "type_mean_rmse": 0.0259,
              "within_trace": 9.645
            },
            "paired_average": {
              "energy": 0.0062,
              "type_mean_rmse": 0.0,
              "within_trace": 8.361
            },
            "independent_average": {
              "energy": 0.0183,
              "type_mean_rmse": 0.0,
              "within_trace": 5.257
            }
          },
          "closed_form_within_trace": {
            "truth": 8.361,
            "mixture": 9.569,
            "paired_average": 8.361,
            "independent_average": 5.226
          },
          "best": "paired_average"
        }
      ],
      "truth_is_A_or_B": {
        "methods": {
          "A_only": {
            "expected_energy": 0.2716,
            "expected_sq_type_mean_err": 0.1073,
            "excess_over_floor": 0.1374
          },
          "B_only": {
            "expected_energy": 0.2699,
            "expected_sq_type_mean_err": 0.1073,
            "excess_over_floor": 0.1358
          },
          "mixture": {
            "expected_energy": 0.14,
            "expected_sq_type_mean_err": 0.054,
            "excess_over_floor": 0.0059
          },
          "paired_average": {
            "expected_energy": 0.1466,
            "expected_sq_type_mean_err": 0.0537,
            "excess_over_floor": 0.0125
          },
          "independent_average": {
            "expected_energy": 0.1909,
            "expected_sq_type_mean_err": 0.0537,
            "excess_over_floor": 0.0568
          }
        },
        "best_expected_energy": "mixture",
        "identity_constant_spread": 7.11e-15,
        "identity_constant": 0.134134,
        "identity_constant_closed_form_ED_AB_over_4": 0.134134
      }
    }

## Reading the result
- **Truth between:** `paired_average` is best at every weight and matches a second true sample (energy 0.0061 vs 0.0063 for the oracle at w = 0.5). The mixture is too wide (within-trace 10.056 against 8.361; closed form 9.971) and scores 0.0154. The independent average is too narrow (4.211; closed form 4.18) and scores worst, 0.0331. The mixture's penalty is largest at w = 0.5, where `w(1-w)` peaks.
- **Truth is A or B:** the mixture has the lowest expected energy (0.14, against 0.1466 paired and 0.1909 independent). Most of each number is the floor `ED(T_A, T_B)/4 = 0.1341`, which no prediction can avoid. Above the floor the mixture's excess is 0.0059, half the paired average's 0.0125. Picking one side is worst (excess about 0.137).
- `identity_constant_spread` is 7.1e-15: the gap between expected energy and the distance to the union is the same constant for all five predictions, and it equals the closed form.
- **Mean metrics cannot tell the ensembles apart.** Expected squared type-mean error is 0.054, 0.0537 and 0.0537 for mixture, paired and independent, half that of either single prediction (0.1073).

Rule of thumb: when the two predictions bracket a truth you believe lies between them, average them with paired residuals. When they are competing hypotheses, pool them. Never average unpaired cells.

## Use it on your own predictions
    from tool import mixture, average, residuals, cells_from_means
    pooled = mixture(A, B, w, rng)          # A, B: (n, G) cell matrices, same n, rows aligned by label
    paired = average(A, B, w)                # only meaningful if row i of A and B share a residual
    # to build paired cells from two mean predictions mA, mB (K, G):
    R = residuals(labels, X_train, K)
    A, B = cells_from_means(mA, labels, R), cells_from_means(mB, labels, R)
`expected_energy_identity(P, TA, TB)` lets you check the identity on your own point sets.

## Limits
- The identity needs a known prior over which truth is right. With a 50/50 prior the mixture uses equal halves; for other priors use those proportions.
- In the "between" case the paired average is exact only because both predictions carry the same residuals and the truth shares their covariance. If A and B also differ in spread, the average's covariance is a blend and needs checking.
- Energy distance is computed on all 30 genes with equal weight. Kernel-based metrics with a narrow bandwidth react to bimodality more sharply than this.
- Labels and composition are held fixed; ensembling compositions is a separate choice (average fractions in log space or linearly).

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
