# Toolkit 123 — Interpolating a middle stage with optimal-transport midpoints, and what they shrink

**Area:** baselines · **Kind:** build · **Runtime:** ~2.5 s · **Dependencies:** NumPy

A simple way to predict cells at a stage between two measured stages is to pool the two (a mixture). When expression drifts a lot between them, the pool is bimodal and the truth sits between its two modes. Optimal-transport (OT) midpoints fix the location: pair the cells of the two stages and put each pair at its midpoint. This item shows that the fix has three costs that are easy to miss (spread shrinkage, entropic blur and forced cross-type pairs) and gives a type-aware variant that removes them.

## Why it matters for the next edition
Interpolation tasks ask for cells, and distribution metrics (MMD, energy distance, neighbourhood and spatial statistics computed on cells) reward the right spread as well as the right location. OT-based interpolation is a standard tool (displacement interpolation, Waddington-OT style couplings). In high-dimensional, noisy expression it produces a population that is too narrow, and Sinkhorn with a large regularisation makes it much narrower. A mean metric cannot see any of this: every balanced midpoint has exactly the same pseudobulk as the mixture.

## What the tool does
Two bracketing stages `X` (t = 1) and `Y` (t = 3), 300 cells each, 30 genes, 4 types; target t = 2.

- **Mixture:** all cells of both stages.
- **Random-pair midpoint:** `(x_i + y_pi(i)) / 2` for a random permutation. For independent pairs the within-type covariance becomes `(Sigma_X + Sigma_Y) / 4`.
- **Exact OT midpoint:** `pi = argmin sum ||x_i - y_pi(i)||^2` (Hungarian), then `(x_i + y_pi(i)) / 2` (McCann interpolation). The midpoint mean equals `(mean X + mean Y) / 2` exactly. If `Y = X + v`, the optimal assignment is the identity and the midpoint is exactly `X + v/2`.
- **Sinkhorn midpoint:** entropic plan `P` (log-domain Sinkhorn, `eps = eps_rel * median squared distance`), barycentric map `T(x_i) = sum_j P_ij y_j / sum_j P_ij`, midpoints from both sides. As `eps` grows, `T(x)` tends to `mean(Y)`, so the midpoint spread tends to `Sigma_X / 4`.
- **Cross-type pairs:** a balanced coupling between label histograms `f0` and `f1` must pair at least `TV(f0, f1) = 0.5 * sum |f0 - f1|` of the cells across types. The tool reports the exact-OT cross-type fraction next to this lower bound.
- **Type-wise midpoint:** Sinkhorn midpoints within each type (small eps), then resampled to a composition interpolated in log space. **Spread restored:** each type's midpoint pool is recoloured, `z -> c + (z - c) C_mid^(-1/2) S^(1/2)`, so its covariance equals the average `S` of the two brackets' within-type covariances.

Two worlds: `slope_sd = 0.25` (small drift, drift-to-spread ratio about 0.8) and `slope_sd = 1.0` (large drift, ratio about 3.4). Evaluation against 600 true cells at t = 2: V-statistic energy distance, pseudobulk RMSE, and `spread_ratio = tr Cov(pred) / tr Cov(truth)` (illustrative, not challenge metrics).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/baselines/123-ot-midpoint-interp/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "123-ot-midpoint-interp",
      "seed": 7,
      "setup": "stages 1 and 3 -> predict stage 2; 300 cells per bracket, 600 truth cells, 30 genes",
      "eps_definition": "eps = eps_rel * median squared distance between bracket cells",
      "scenarios": [
        {
          "slope_sd": 0.25,
          "drift_to_spread_ratio": 0.84,
          "true_comp_tv_t0_t1": 0.2684,
          "methods": {
            "oracle_resample": {
              "energy": 0.0115,
              "pseudobulk_rmse": 0.0291,
              "spread_ratio": 0.9595
            },
            "mixture_of_brackets": {
              "energy": 0.0322,
              "pseudobulk_rmse": 0.049,
              "spread_ratio": 1.0078
            },
            "random_pair_midpoint": {
              "energy": 0.1848,
              "pseudobulk_rmse": 0.049,
              "spread_ratio": 0.4537
            },
            "exact_ot_midpoint": {
              "energy": 0.0513,
              "pseudobulk_rmse": 0.049,
              "spread_ratio": 0.765
            },
            "sinkhorn_midpoint_eps0.01": {
              "energy": 0.0649,
              "pseudobulk_rmse": 0.049,
              "spread_ratio": 0.7221
            },
            "sinkhorn_midpoint_eps0.1": {
              "energy": 0.1341,
              "pseudobulk_rmse": 0.049,
              "spread_ratio": 0.5976
            },
            "sinkhorn_midpoint_eps1": {
              "energy": 0.3281,
              "pseudobulk_rmse": 0.049,
              "spread_ratio": 0.3693
            },
            "typewise_sinkhorn_midpoint": {
              "energy": 0.0593,
              "pseudobulk_rmse": 0.0551,
              "spread_ratio": 0.8225
            },
            "typewise_midpoint_spread_restored": {
              "energy": 0.0286,
              "pseudobulk_rmse": 0.0504,
              "spread_ratio": 1.0215
            }
          },
          "exact_ot_cross_type_fraction": 0.2367,
          "min_possible_cross_type_fraction": 0.2367,
          "midpoint_mean_error_max": 1.11e-15
        },
        {
          "slope_sd": 1.0,
          "drift_to_spread_ratio": 3.361,
          "true_comp_tv_t0_t1": 0.2684,
          "methods": {
            "oracle_resample": {
              "energy": 0.021,
              "pseudobulk_rmse": 0.0464,
              "spread_ratio": 0.9929
            },
            "mixture_of_brackets": {
              "energy": 0.8721,
              "pseudobulk_rmse": 0.1291,
              "spread_ratio": 1.237
            },
            "random_pair_midpoint": {
              "energy": 0.4227,
              "pseudobulk_rmse": 0.1291,
              "spread_ratio": 0.4083
            },
            "exact_ot_midpoint": {
              "energy": 0.2087,
              "pseudobulk_rmse": 0.1291,
              "spread_ratio": 0.6376
            },
            "sinkhorn_midpoint_eps0.01": {
              "energy": 0.2692,
              "pseudobulk_rmse": 0.1291,
              "spread_ratio": 0.5685
            },
            "sinkhorn_midpoint_eps0.1": {
              "energy": 0.4454,
              "pseudobulk_rmse": 0.1291,
              "spread_ratio": 0.4404
            },
            "sinkhorn_midpoint_eps1": {
              "energy": 0.8066,
              "pseudobulk_rmse": 0.1291,
              "spread_ratio": 0.2673
            },
            "typewise_sinkhorn_midpoint": {
              "energy": 0.0893,
              "pseudobulk_rmse": 0.0894,
              "spread_ratio": 0.9011
            },
            "typewise_midpoint_spread_restored": {
              "energy": 0.0269,
              "pseudobulk_rmse": 0.0531,
              "spread_ratio": 0.9784
            }
          },
          "exact_ot_cross_type_fraction": 0.3267,
          "min_possible_cross_type_fraction": 0.3267,
          "midpoint_mean_error_max": 1.776e-15
        }
      ]
    }

## Reading the result
- **Large drift (`slope_sd` 1.0):** the mixture is far off (energy 0.8721, against 0.021 for a second true sample) and the exact OT midpoint is much better (0.2087). The midpoint is still too narrow (spread 0.6376), and Sinkhorn makes it narrower as eps grows (0.5685, 0.4404, 0.2673 for eps_rel 0.01, 0.1, 1). With eps_rel 1 it is about as bad as the mixture (0.8066).
- **Small drift (`slope_sd` 0.25):** the mixture is a good baseline (0.0322) and beats the exact OT midpoint (0.0513), whose shrinkage (spread 0.765) costs more than its better location gains.
- **Why it shrinks:** OT can line up the low-dimensional signal (type and drift) but not independent per-gene noise, so the noise is partly averaged. The random-pair midpoint (spread 0.4537 and 0.4083, near the 0.5 of the independent-pair formula) is the extreme case.
- **Cross-type pairs:** exact OT pairs 0.2367 and 0.3267 of the cells across types, equal to the TV lower bound in both worlds. That share is forced by the composition change, and its midpoints fall between types.
- **Type-wise plus spread restoration** is the best non-oracle method in both worlds (energy 0.0286 and 0.0269, spread 1.0215 and 0.9784). Type-wise matching without restoration still shrinks (spread 0.8225 and 0.9011).
- All balanced midpoints share the mixture's pseudobulk RMSE (0.049 and 0.1291) to four decimals, so a mean-based check would rate them all the same.

## Use it on your own predictions
    from tool import exact_midpoint, sinkhorn_midpoint, typewise_midpoint, recolour
    mid, pairing = exact_midpoint(X0, X1, s=0.5)          # equal cell counts; s = fractional position
    mid = sinkhorn_midpoint(X0, X1, eps_rel=0.01, s=0.5)   # any sizes; returns both-side midpoints
    labels, cells = typewise_midpoint(lab0, X0, lab1, X1, K, n_out, rng, restore_spread=True)
Use `s = (t - t0) / (t1 - t0)` for a target that is not halfway. Work in a reduced space (for example 30-50 PCs of log-normalised expression) for speed. Exact assignment is O(n^3), so subsample to a few hundred cells per stage, or use Sinkhorn with a small eps.

## Limits
- In this simulator each type is a Gaussian cloud whose mean drifts, so "type-wise midpoint plus spread restoration" is close to type-mean interpolation plus residuals. OT's extra value shows up with continuous within-type trajectories, which this simulator does not have.
- Recolouring needs more cells per type than genes (or a reduced space); with few cells use a shrunk covariance target.
- The composition step interpolates log fractions linearly; see item 124 for composition trends.
- Energy distance here is computed on all 30 genes with equal weight; real metrics use other spaces and kernels.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
