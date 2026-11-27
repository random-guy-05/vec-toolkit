# Toolkit 130 — Rescale a knockout effect by the knocked-out gene's dose at the new stage

**Area:** baselines · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

When the same knockout is asked for at a different stage, copying the training effect assumes the effect does not change. But removing a gene matters more where it was expressed more. If the downstream effect is proportional to the KO gene's dose, the copy is biased by exactly `(1 - ratio) x effect`. This item rescales the effect per cell type by `dose_target / dose_train`, with the dose read from control expression of the KO gene at both stages, and shows how a wrong dose law can make things worse.

## Why it matters for the next edition
Perturbation tasks ask for a KO at a stage the training KO did not cover. Control data at the target stage are usually available, and they show how much of the KO gene each type expresses there. That is cheap information a plain copy throws away. The same correction carries over to the type-wise transfer of item 128.

## What the tool does
Simulator (`devsim.py`): the effect of knocking out j on module gene g in type k is `-s r_k sigmoid(mu_kj(t)) w_g`. The self effect on j is a stage-constant `-3`.

- `ratio_k = dose(m2_k) / dose(m1_k)`, where `m1_k` and `m2_k` are control type means of the KO gene at the training and target stages.
- **scaled:** `delta_pred[k,g] = delta_train[k,g] * ratio_k` for every gene except j, which keeps its self effect.
- **unscaled copy:** `delta_train`. Its exact bias on downstream genes is `(1 - ratio_k) delta_train[k,g]`.
- **misspecified law:** `dose = exp(m)`, i.e. linear in expression and never saturating. This shows the cost of the wrong law.

The scenario picks the KO gene whose dose changes most between stages 0 and 5, so this is the regime where scaling matters. The noiseless version uses the true type means and is exact.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/baselines/130-ko-dose-scaling/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "130-ko-dose-scaling",
      "seed": 7,
      "ko_gene": 25,
      "t_train": 0.0,
      "t_target": 5.0,
      "true_dose_ratio_per_type": [
        0.375,
        0.544,
        2.209,
        0.251
      ],
      "estimated_dose_ratio_per_type": [
        0.435,
        0.543,
        2.622,
        0.238
      ],
      "effect_rmse": {
        "zero": 0.657,
        "unscaled_copy": 0.2447,
        "scaled_sigmoid_law": 0.0884,
        "scaled_exp_law_misspecified": 1.6355
      },
      "ko_type_mean_rmse": {
        "zero": 0.7165,
        "unscaled_copy": 0.3294,
        "scaled_sigmoid_law": 0.2338,
        "scaled_exp_law_misspecified": 1.6465
      },
      "noiseless_scaled_max_abs_error": 2.220446049250313e-16,
      "unscaled_bias_identity_max_abs_error": 2.220446049250313e-16
    }

## Reading the result
- True dose ratios range from 0.25 to 2.2 across types. A single global scale would not fix this, so the rescaling has to be per type.
- Effect RMSE drops from 0.24 (copy) to 0.09 (scaled). The remainder is estimation noise in the training effect and in the ratio of the rare type.
- The noiseless check is exact to machine precision, and so is the bias identity `(1 - ratio) x effect`.
- Using the wrong dose law (`exp`) is much worse than not scaling at all, because it multiplies the effect by `exp(m2 - m1)` where the true law saturates. The size of the correction is only as good as the dose law behind it.

## Use it on your own predictions
    from tool import type_effects, dose_ratio, scale_effect
    d1 = type_effects((ctrl1_L, ctrl1_X), (ko1_L, ko1_X), K)
    r = dose_ratio((ctrl1_L, ctrl1_X), (ctrl2_L, ctrl2_X), gene, K, law="sigmoid")
    d2_pred = scale_effect(d1, r, gene)
On real data the dose law is unknown. Try a mild law (for example detection rate or a saturating curve) and report the result next to the unscaled copy instead of trusting one law.

## Limits
- It assumes the effect is proportional to one scalar dose per type and that the self effect does not change. Real KO effects can switch sign or recruit new genes at new stages.
- The correction can be far worse than doing nothing under the wrong law, as the misspecified row shows.
- Ratios for rare types are noisy. With few cells, consider shrinking the ratio toward 1.
- Effect RMSE is illustrative, not an official metric.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
