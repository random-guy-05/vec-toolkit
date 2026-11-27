# Toolkit 139 — Error budget of a composite prediction: temporal control plus transferred knockout effect

**Area:** baselines · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

A knockout asked for at a stage with no measured control needs two baselines stacked: a temporal prediction of the control (copy-last or a linear trend) plus a KO effect transferred from another stage. When the result is off, you need to know which half to fix. The squared error splits exactly into a control part, an effect part and a cross term, and this item computes that split as the horizon grows.

## Why it matters for the next edition
Perturbation tasks can pair a KO with a stage that is not in the training data. Effort usually goes into the perturbation model, but at longer horizons the control half can dominate. The cross term also matters: if the same control sample is used both for the trend and for estimating the effect, the two errors are correlated and partly cancel. That flatters the composite on paper and changes when you re-estimate either half.

## What the tool does
Prediction of KO type means at `t* = t_last + h`: `C_hat + D_hat`, where `C_hat` is the copy-last or per-type linear-trend control and `D_hat` is the type-wise KO effect estimated at the training stage (KO type means minus control type means). With `e1 = C_hat - mu(t*)` and `e2 = D_hat - delta(t*)`:

    ||e1 + e2||^2 = ||e1||^2 + ||e2||^2 + 2 <e1, e2>,   <a, b> = sum_k p_k(t*) mean_g a_kg b_kg

where p is the true KO composition at the target. The tool reports the parts per horizon and the cosine between e1 and e2. It also splits the effect error into estimation noise and stage drift of the effect (dose change).

Shared-control experiment: the linear trend gives the KO training stage a weight `lambda = 1/S + (t* - t_bar)(t_ko - t_bar)/Sxx` at the target. If the effect uses the same control sample, its noise `eps` enters `e1` as `+lambda eps` and `e2` as `-eps`, so

    E[cross_shared] - E[cross_independent] = -2 lambda sum_k p_k mean_g Var(eps_kg),   Var(eps_kg) ~ cov_kgg / n_k

This is checked over 40 replicates against a run with an independent control sample. The closed form uses the expected cell count per type, so it slightly understates the variance.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/baselines/139-composite-error-budget/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "139-composite-error-budget",
      "seed": 7,
      "ko_gene": 7,
      "control_stages": [
        0,
        1,
        2,
        3
      ],
      "ko_training_stage": 2,
      "by_horizon": {
        "h=1": {
          "copy_last": {
            "total": 0.05051,
            "control": 0.04779,
            "effect": 0.0039,
            "cross": -0.00118,
            "identity_gap": 9.107298248878237e-18,
            "dominant": "control",
            "cos_e1_e2": -0.043
          },
          "linear_trend": {
            "total": 0.0047,
            "control": 0.00093,
            "effect": 0.0039,
            "cross": -0.00014,
            "identity_gap": 1.7076184216646695e-18,
            "dominant": "effect",
            "cos_e1_e2": -0.035
          }
        },
        "h=2": {
          "copy_last": {
            "total": 0.19114,
            "control": 0.18674,
            "effect": 0.00863,
            "cross": -0.00423,
            "identity_gap": 4.336808689942018e-18,
            "dominant": "control",
            "cos_e1_e2": -0.053
          },
          "linear_trend": {
            "total": 0.00948,
            "control": 0.0014,
            "effect": 0.00863,
            "cross": -0.00055,
            "identity_gap": 1.0842021724855044e-19,
            "dominant": "effect",
            "cos_e1_e2": -0.079
          }
        },
        "h=3": {
          "copy_last": {
            "total": 0.42503,
            "control": 0.4175,
            "effect": 0.01609,
            "cross": -0.00856,
            "identity_gap": 5.204170427930421e-17,
            "dominant": "control",
            "cos_e1_e2": -0.052
          },
          "linear_trend": {
            "total": 0.01679,
            "control": 0.00208,
            "effect": 0.01609,
            "cross": -0.00138,
            "identity_gap": 1.0842021724855044e-18,
            "dominant": "effect",
            "cos_e1_e2": -0.119
          }
        },
        "h=4": {
          "copy_last": {
            "total": 0.75247,
            "control": 0.74027,
            "effect": 0.02625,
            "cross": -0.01405,
            "identity_gap": 2.203098814490545e-16,
            "dominant": "control",
            "cos_e1_e2": -0.05
          },
          "linear_trend": {
            "total": 0.02663,
            "control": 0.00303,
            "effect": 0.02625,
            "cross": -0.00265,
            "identity_gap": 5.204170427930421e-18,
            "dominant": "effect",
            "cos_e1_e2": -0.149
          }
        }
      },
      "effect_error_parts_at_max_h": {
        "estimation_noise_rms": 0.0655,
        "stage_drift_rms": 0.0873
      },
      "shared_control_cross_term": {
        "horizon": 2,
        "replicates": 40,
        "trend_weight_of_ko_stage": 0.6,
        "mean_cross_shared_control": -0.000784,
        "mean_cross_independent_control": 0.000129,
        "measured_difference": -0.000913,
        "difference_standard_error": 0.000139,
        "closed_form_difference": -0.000727
      }
    }

## Reading the result
- `identity_gap` is about 1e-16: the split is exact, so the parts can be read as shares of the total.
- With copy-last control, the control part grows as h^2 (0.048 to 0.74 from h=1 to h=4) and accounts for almost all the error. Improving the KO model would hardly move the total.
- With a linear-trend control (the simulator's drift is linear), the control part stays small and the effect part dominates. The effect error grows with h because the KO gene's dose changes (`stage_drift_rms` > `estimation_noise_rms` at h=4).
- The cross term is negative for the trend. With a shared control sample the mean cross term is clearly negative and matches the closed form within noise; with an independent control it is about zero. Some of the composite's accuracy comes from errors cancelling, not from either half being accurate.

## Use it on your own predictions
    from tool import decompose
    parts = decompose(C_hat - C_ref, D_hat - D_ref, p)   # K x G arrays, p: K weights
On real data there is no true `C` and `D` at the target. Use the split in a backtest, for example on a KO stage you hold out, or with a reference built from a known-truth simulation, to decide which half to work on.

## Limits
- The simulator's control drift is linear, so the trend is unbiased. With curvature (see items 122 and 133) the control part of the trend would grow too.
- Type means only. Distribution-level errors (variance, composition) are not split here.
- The weighting by true KO composition is one choice; another weighting changes the shares but not the exactness of the identity.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
