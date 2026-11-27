# Toolkit 129 — Predict a knockout of a new gene from a training knockout through gene modules

**Area:** baselines · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Perturbation tasks can train on a knockout of gene A and ask for a knockout of gene B. Copying A's response is right only if B acts on the same genes. Predicting no effect is safe but leaves B's downstream genes unchanged. This item builds a module-aware predictor: it learns gene modules and gene loadings from control co-variation across specimens, fits a per-type response scale on A's module, and moves that response onto B's module, with the strong self effect placed on B and not on A.

## Why it matters for the next edition
A perturbation task with a different training KO is exactly this problem. Copying the training KO can be worse than predicting nothing when B sits in a different module: the copy puts effects on genes B does not touch and misses the genes it does. A baseline that reasons about where the effect lands gives a fairer floor than either trivial choice.

## What the tool does
Simulator (`devsim.py`): knocking out gene j shifts every gene g in j's module by `-s r_k dose_k(j) w_g`, and shifts j itself by `-3`.

**Honest note:** module membership does not show up in the simulator's control cells. `tool.py` therefore adds one extra synthetic signal: per-specimen control pseudobulks in which each module has a shared random activity `f_{s,m}` loaded on its genes with the same weights `w_g` that the KO uses. Real data would need a comparable source of co-variation, such as specimens, perturbation atlases or a GRN prior. Without one this predictor has nothing to learn from.

Predictor (`module_aware_predict`):
1. Module of gene x: genes whose specimen correlation with x is above 0.5.
2. Loading `l_g` = specimen standard deviation of gene g (proportional to `w_g`).
3. Per-type scale fitted on A's module, excluding A: `c_k = sum_g delta_A[k,g] l_g / sum_g l_g^2`.
4. Prediction for B: `c_k l_g` on B's module, and A's mean self effect on B.

These are compared with zero effect, a copy of the training effect, and the true effect. The test KO is taken from A's module ("same module") and from another module ("different module").

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/baselines/129-module-ko-transfer/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "129-module-ko-transfer",
      "seed": 7,
      "train_ko_gene": 1,
      "n_specimens": 24,
      "corr_threshold": 0.5,
      "same_module": {
        "test_ko_gene": 2,
        "effect_rmse_all_genes": {
          "zero": 0.6441,
          "copy_training": 0.666,
          "module_aware": 0.1696
        },
        "effect_rmse_excluding_A_B": {
          "zero": 0.3386,
          "copy_training": 0.1889,
          "module_aware": 0.1694
        },
        "module_membership_accuracy": 1.0,
        "predicted_self_effect": -3.012,
        "true_self_effect": -3.0
      },
      "different_module": {
        "test_ko_gene": 0,
        "effect_rmse_all_genes": {
          "zero": 0.6289,
          "copy_training": 0.9051,
          "module_aware": 0.1646
        },
        "effect_rmse_excluding_A_B": {
          "zero": 0.3199,
          "copy_training": 0.4865,
          "module_aware": 0.1704
        },
        "module_membership_accuracy": 1.0,
        "predicted_self_effect": -3.012,
        "true_self_effect": -3.0
      },
      "specimen_count_sensitivity": {
        "n_spec=4": {
          "membership_accuracy": 0.747,
          "module_aware_rmse_different_module": 0.2621
        },
        "n_spec=8": {
          "membership_accuracy": 0.98,
          "module_aware_rmse_different_module": 0.1694
        },
        "n_spec=24": {
          "membership_accuracy": 1.0,
          "module_aware_rmse_different_module": 0.1278
        }
      }
    }

## Reading the result
- **Same module:** on genes other than A and B, the copy beats zero because it hits the right genes. Over all genes the copy is no better than zero, because it puts the -3 self effect on A and misses it on B. The module-aware predictor fixes the self effect and is best on both readings.
- **Different module:** the copy is worse than zero (0.91 vs 0.63 RMSE). The module-aware predictor is far better than both, because it moves the response shape onto B's module.
- The remaining module-aware error is mostly dose: B's dose per type differs from A's, and the predictor assumes they are equal.
- `specimen_count_sensitivity`: with 4 specimens, module discovery is unreliable (about 75% membership accuracy). With 8 or more it is nearly perfect in this simulator.

## Use it on your own predictions
    from tool import type_effects, module_aware_predict
    delta_A = type_effects((ctrl_L, ctrl_X), (koA_L, koA_X), K)       # K x G, training KO
    pred_B, modA, modB = module_aware_predict(delta_A, A, B, P)        # P: specimens x G control pseudobulks
`P` can be any samples x genes matrix whose co-variation reflects regulatory modules. Check `modA`/`modB` by eye before trusting the prediction, and tune the correlation threshold to your number of samples.

## Limits
- The co-variation signal is planted by the tool with the same weights the KO uses. That is the best case. Real co-expression modules agree only partly with perturbation response.
- It assumes equal dose for A and B and the same per-type responsiveness for both modules.
- A hard correlation threshold assigns each gene to one module. Overlapping modules and indirect effects are not modelled.
- Effect RMSE is an illustrative metric, not the challenge's DE metrics.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
