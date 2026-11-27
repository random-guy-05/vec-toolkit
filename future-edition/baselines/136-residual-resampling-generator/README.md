# Toolkit 136 — Turning predicted type means into cells: residual resampling vs independent noise

**Area:** baselines · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Most temporal and perturbation baselines predict a table of type means (K types x G genes). A submission needs individual cells. This item compares three ways to spread cells around the same predicted means: put every cell on the mean, add independent per-gene Gaussian noise, or add real residuals resampled from training cells of the same type. Only residual resampling keeps the gene-gene covariance.

## Why it matters for the next edition
Population-level metrics (MMD- or energy-style distances, gene-gene co-variation, neighbourhood composition in 3D) see the spread of the cells, not just their means. A temporal scRNA extrapolation or a knockout prediction can have perfect means and still score badly if the cells are generated with the wrong covariance. The generator is a separate design choice from the mean model and should be tested separately.

## What the tool does
Given predicted means `m_k` and output labels, each generator returns cells `x_i`:

- **at_mean:** `x_i = m_{k(i)}` (zero spread).
- **independent_gaussian:** `x_ig = m_{k(i)g} + s_kg * e_ig`, with `s_kg` the per-gene training standard deviation of type k. Right marginal variances, no correlation.
- **residual_resample:** `x_i = m_{k(i)} + (y_j - ybar_{k(i)})`, where `y_j` is a random training cell of the same type from the nearest stage and `ybar_k` is that type's training mean. Residuals carry the full within-type covariance (and any non-Gaussian shape). Types missing from training fall back to pooled residuals.

All generators get the true target means and the same labels, so differences come only from the spread. The truth is a fresh sample from the simulator at the target stage. Evaluation: energy distance to the truth sample, composition-weighted relative Frobenius error of within-type covariance against the true covariance, and the mean absolute off-diagonal gene-gene correlation of the largest type. These are illustrative metrics, not the challenge's.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/baselines/136-residual-resampling-generator/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "136-residual-resampling-generator",
      "seed": 7,
      "generators": {
        "at_mean": {
          "energy": 1.3439,
          "cov_rel_frobenius": 1.0,
          "mean_abs_offdiag_corr_main_type": null,
          "type_mean_rmse": 0.0
        },
        "independent_gaussian": {
          "energy": 0.0596,
          "cov_rel_frobenius": 0.9001,
          "mean_abs_offdiag_corr_main_type": 0.0329,
          "type_mean_rmse": 0.0392
        },
        "residual_resample": {
          "energy": 0.0166,
          "cov_rel_frobenius": 0.2193,
          "mean_abs_offdiag_corr_main_type": 0.2616,
          "type_mean_rmse": 0.0329
        },
        "oracle_resample": {
          "energy": 0.0234,
          "cov_rel_frobenius": 0.1446,
          "mean_abs_offdiag_corr_main_type": 0.2567,
          "type_mean_rmse": 0.0551
        }
      },
      "truth_mean_abs_offdiag_corr_main_type": 0.2614,
      "energy_ranking_best_first": [
        "residual_resample",
        "oracle_resample",
        "independent_gaussian",
        "at_mean"
      ]
    }

## Reading the result
- `at_mean` has perfect type means (RMSE 0) and the worst energy distance by more than an order of magnitude: means alone are not a population.
- `independent_gaussian` gets the variances right but its gene-gene correlation is near 0 while the truth's is about 0.26, so its covariance error stays near 0.9 and its energy distance is several times that of residual resampling.
- `residual_resample` reproduces the true correlation level and lands at the oracle's energy distance (the oracle is a second true sample, so its value is the sampling-noise floor).

## Use it on your own predictions
    from tool import residual_resample, independent_gaussian
    X_pred = residual_resample(pred_means, train_labels, train_X, labels_out, rng)
    # pred_means: (K, G) predicted type means in the same space as train_X (e.g. log1p)
    # train_labels: (n,) ints, train_X: (n, G) cells from the stage nearest the target
    # labels_out: (m,) ints, the type of each cell you want to output
Pick `labels_out` from your predicted composition. Use residuals from the stage closest to the target, since covariance can change with stage.

## Limits
- In the simulator the within-type covariance does not change with stage, so residuals from any stage are exactly right. On real data the residuals carry the covariance of the source stage; a stage where variability changes will be off.
- Resampled residuals repeat training cells (shifted). With few training cells of a type the output contains near-duplicates; check duplicate rates if a metric is sensitive to them.
- Residuals live in the space you compute them in. If the means are in log space, apply them in log space, then convert to counts with a count model (see item 137).

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
