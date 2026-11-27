# Toolkit 128 — Transfer a knockout effect to a new stage type by type, with composition in log-odds

**Area:** baselines · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A perturbation task gives a knockout (KO) and its control at one stage and asks for the KO at another stage where only control cells exist. The quickest transfer, one pooled pseudobulk log shift added to every target cell, mixes the expression effect with the KO's composition change and applies one average shift to every cell type. This item builds the per-type alternative: a log shift for each type plus a composition shift added in log-odds space, and shows when it is exact.

## Why it matters for the next edition
Perturbation tasks ask for a KO at a stage that differs from the training KO's stage. Cell-type composition differs between stages and the KO itself can deplete or enrich types. A transfer has to keep the expression part and the composition part apart, and it has to produce valid proportions at the target stage. Adding a raw proportion difference can give negative proportions when a type is rare at the target stage.

## What the tool does
Simulator (`devsim.py`, copied into the folder): K types with log-space means `mu_k(t)`, composition `softmax(alpha + beta t)`, and a KO whose effect on type k is `delta_k(t) = -s r_k dose_k(t) w_g` on the KO gene's module plus a self effect. The KO also adds a logit shift to the composition.

Four predictions of the target KO population, all built from target control cells:
- **no effect**: the target control cells unchanged.
- **pooled shift**: add `mean(KO_train) - mean(ctrl_train)` to every cell. This shift splits exactly into an effect part `sum_k p^KO_k delta_k` and a composition part `sum_k (p^KO_k - p^ctrl_k) mu_k`.
- **type-wise + log-odds**: `delta_hat_k` = KO type mean minus control type mean at the training stage. `Dlogit_k = log p^KO_k - log p^ctrl_k` (smoothed counts). Target proportions are `softmax(log p_target + Dlogit)`. Target control cells are resampled to those proportions and each cell gets `delta_hat_k` added.
- **oracle resample**: fresh cells from the true target KO population, which sets the sampling-noise floor.

The noiseless version (`population_transfer`) is exact when the KO effect and its composition shift do not change between stages. In this simulator that means the KO gene's dose is stage-constant (`freeze_dose`). With the default world the remaining error is the dose drift, which item 130 handles.

Metrics are illustrative: composition-weighted type-mean RMSE, composition L1, pseudobulk RMSE and a V-statistic energy distance. They are not the challenge's metrics.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/baselines/128-typewise-ko-transfer/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "128-typewise-ko-transfer",
      "seed": 7,
      "ko_gene": 7,
      "t_train": 1.0,
      "t_target": 4.0,
      "cell_level": {
        "no_effect": {
          "type_mean_rmse": 0.7085,
          "comp_l1": 0.0365,
          "pseudobulk_rmse": 0.7104,
          "energy": 2.967
        },
        "pooled_shift": {
          "type_mean_rmse": 0.1281,
          "comp_l1": 0.0365,
          "pseudobulk_rmse": 0.1048,
          "energy": 0.1181
        },
        "typewise_logodds": {
          "type_mean_rmse": 0.0904,
          "comp_l1": 0.0302,
          "pseudobulk_rmse": 0.0797,
          "energy": 0.0749
        },
        "oracle_resample": {
          "type_mean_rmse": 0.0376,
          "comp_l1": 0.004,
          "pseudobulk_rmse": 0.0181,
          "energy": 0.0571
        }
      },
      "pooled_shift_split_rms": {
        "effect_part": 0.7384,
        "composition_part": 0.0868
      },
      "noiseless_typewise_residual_max_abs": {
        "default_world_means": 0.1878,
        "default_world_composition": 0.0001,
        "frozen_dose_means": 0.0,
        "frozen_dose_composition": 1.3877787807814457e-17
      },
      "proportion_difference_transfer": {
        "prediction": [
          -0.0279,
          0.9357,
          -0.005,
          0.0972
        ],
        "min": -0.0279,
        "logodds_prediction": [
          0.0158,
          0.9238,
          0.0151,
          0.0452
        ],
        "truth": [
          0.0159,
          0.9239,
          0.0151,
          0.0451
        ]
      }
    }

## Reading the result
- Both transfers beat "no effect" by a wide margin. The type-wise transfer beats the pooled shift on type-mean RMSE and energy, because the true effect differs between types (`r_k dose_k`) while the pooled shift gives each type the same average.
- `pooled_shift_split_rms` shows how much of the pooled shift comes from the composition change and not from expression. This is a contamination, not an effect.
- Noiseless residuals: zero for a frozen dose and about 0.19 on type means for the default world. The type-wise transfer is exact under its assumption, and the default world breaks that assumption through the dose.
- The proportion-difference transfer gives negative proportions for two types here. The log-odds prediction stays valid and matches the true KO composition to about 1e-4.

## Use it on your own predictions
    from tool import type_effects, logit_shift, typewise_transfer, logodds_transfer
    delta = type_effects((ctrl_labels, ctrl_X), (ko_labels, ko_X), K)        # K x G, training stage
    dlogit = logit_shift((ctrl_labels, ctrl_X), (ko_labels, ko_X), K)        # K
    labels, X = typewise_transfer((tgt_labels, tgt_X), delta, dlogit, rng)   # predicted target KO cells
Labels must be a shared cell-type annotation across stages. `X` should be in a log space where you believe effects add, for example log1p of normalised counts. Item 130 adds dose rescaling to `delta`.

## Limits
- It assumes the effect for a given type does not depend on stage. When the KO gene's expression changes between stages this fails; see item 130.
- It needs consistent cell-type labels at both stages. A type that is absent from the target control cannot be created.
- Resampling target control cells reuses their within-type noise. Real KO cells can also change their variance.
- The metrics are stand-ins, not the official definitions.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
