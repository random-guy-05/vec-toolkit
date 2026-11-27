# Toolkit 121 — Copy-last-stage and pooled-train-mean floors, with their exact bias

**Area:** baselines · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Any temporal prediction (a later scRNA stage, an interpolated MERFISH stage) should be reported next to the two cheapest floors: copy the last training stage, or pool every training stage. This item builds both on a synthetic developmental simulator and gives their exact type-mean bias, so you can see how far a floor should be from the truth before you trust a "gain" over it.

## Why it matters for the next edition
Extrapolation tasks (predict a later stage from earlier scRNA stages) and interpolation tasks (predict a stage between two measured MERFISH stages) both have a free floor. Copy-last is often surprisingly strong at short horizons and the pooled mean is often strong in the middle of the training range. A method that does not beat the right floor for the task type is not yet a method.

## What the tool does
Simulator (`devsim.py`, copied into the folder): K cell types with log-space type means `mu_k(t) = a_k + b_k t` and composition `p(t) = softmax(alpha + beta t)`; cells add correlated within-type noise.

- **Copy-last** at horizon h: type-mean bias is exactly `b_k h`, so its RMSE grows linearly in h.
- **Pooled train mean** over stages S: the type-k mean of the pool is `sum_s p_k(s) mu_k(s) / sum_s p_k(s)`. Composition drift tilts the effective stage per type, so even a target in the exact centre of symmetric training stages is biased unless composition is frozen.
- **Pooled variance inflation**: pooling stages adds `b_kg^2 Var(t)` to every within-type variance (the pool is a blur along time).
- An **oracle resample** (fresh cells from the true target) gives the sampling-noise floor for each metric.

Metrics are simple and illustrative: composition-weighted type-mean RMSE, composition L1, and a V-statistic energy distance between cell sets. They are not the challenge's metrics.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/baselines/121-trivial-floors/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "121-trivial-floors",
      "seed": 7,
      "extrapolation": {
        "h=1": {
          "copy_last": {
            "type_mean_rmse": 0.2174,
            "comp_l1": 0.0571,
            "energy": 0.3524
          },
          "train_mean": {
            "type_mean_rmse": 0.5806,
            "comp_l1": 0.5324,
            "energy": 2.4193
          },
          "oracle_resample": {
            "type_mean_rmse": 0.0541,
            "comp_l1": 0.0263,
            "energy": 0.0306
          },
          "closed_form_type_mean_rmse": {
            "copy_last": 0.2162,
            "train_mean": 0.5847
          }
        },
        "h=2": {
          "copy_last": {
            "type_mean_rmse": 0.4312,
            "comp_l1": 0.0948,
            "energy": 1.4744
          },
          "train_mean": {
            "type_mean_rmse": 0.7868,
            "comp_l1": 0.5701,
            "energy": 4.0388
          },
          "oracle_resample": {
            "type_mean_rmse": 0.0549,
            "comp_l1": 0.0059,
            "energy": 0.0259
          },
          "closed_form_type_mean_rmse": {
            "copy_last": 0.4313,
            "train_mean": 0.7908
          }
        },
        "h=3": {
          "copy_last": {
            "type_mean_rmse": 0.6459,
            "comp_l1": 0.1139,
            "energy": 2.7101
          },
          "train_mean": {
            "type_mean_rmse": 0.9974,
            "comp_l1": 0.5892,
            "energy": 5.8107
          },
          "oracle_resample": {
            "type_mean_rmse": 0.0529,
            "comp_l1": 0.0032,
            "energy": 0.0308
          },
          "closed_form_type_mean_rmse": {
            "copy_last": 0.646,
            "train_mean": 1.0013
          }
        }
      },
      "interpolation": {
        "target_stage": 2,
        "copy_nearest": {
          "type_mean_rmse": 0.2218,
          "comp_l1": 0.3639,
          "energy": 0.4209
        },
        "train_mean": {
          "type_mean_rmse": 0.1557,
          "comp_l1": 0.133,
          "energy": 0.1412
        },
        "closed_form_type_mean_rmse": {
          "copy_nearest": 0.2224,
          "train_mean": 0.156,
          "train_mean_if_composition_frozen": 0.0
        }
      },
      "pooled_variance_inflation": {
        "type": 1,
        "mean_excess_variance": 0.0843,
        "closed_form_mean_b2_var_t": 0.0925,
        "corr_excess_vs_closed_form": 0.993
      },
      "error_growth_ratio_h3_over_h1": 2.971
    }

## Reading the result
- Copy-last measured type-mean RMSE matches the closed form `b h` to within sampling noise, and the h=3/h=1 ratio is close to 3: the floor's error is linear in horizon.
- The pooled mean is much worse than copy-last for extrapolation (its effective stage sits near the middle of the training range) and its error matches the exact composition-weighted formula.
- In interpolation the pooled mean beats copy-nearest, but its residual bias is not zero; it equals the composition-drift term (the frozen-composition value is 0.0).
- The pooled population is also too wide: the excess within-type variance tracks `b^2 Var(t)` (correlation near 1).

## Use it on your own predictions
    from tool import copy_last, train_mean, pooled_type_means, closed_form_pooled_rmse
    train = {stage: (labels, X)}         # labels: int array (n,), X: (n, G) log expression
    floor_a = copy_last(train)           # (labels, X)
    floor_b = train_mean(train)
Report your method's metric next to both floors computed with the same metric code. `pooled_type_means(world, stages)` and `closed_form_bias_rmse` need the simulator's true parameters; on real data use them only to reason about how the floors behave under a linear drift.

## Limits
- The closed forms assume a linear drift in log space; curvature (see items 122 and 133) adds bias the formulas do not include.
- Copy-last of real data also copies batch and depth properties of the last stage; the simulator has none.
- The metrics are stand-ins chosen to show the mechanism, not the official ones.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
