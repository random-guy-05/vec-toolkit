# Toolkit 034 — An invariance test suite for spatial-transcriptomics metrics

**Area:** Metric reimplementations and their behaviour · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Before relying on a metric you should know what changes it ignores. This item applies ten controlled transformations to a prediction (cell reorder, rotation, translation, mirror, coordinate scale, expression scale and shift, gene reorder) and reports for each metric whether its value stays fixed. You can plug in your own metric functions.

The nine built-in metrics are illustrative reimplementations; check veckit (github.com/aristoteleo/veckit) for the official definitions.

## Why it matters for the next edition
Coordinate frames, units, gene order and cell order are easy to get wrong when writing a submission file. A metric that depends on them punishes a correct but differently-framed prediction, and one that ignores them can reward a wrong one. Running a metric through this table once shows which assumptions the submission format must enforce. Organisers can use it on a draft scorer, and participants on a local one.

## What the tool does
`check_invariance(metrics, pred_expr, pred_xyz, truth_expr, truth_xyz, rng, rtol=1e-6)` computes each metric on the original inputs and on each transformed prediction, and records `True` when `|v - base| <= rtol * (1 + |base|)`. A metric is any function `f(pred_expr, pred_xyz, truth_expr, truth_xyz) -> float`. The built-in metrics are mean-profile MSE, MMD with a fixed sigma and with a pooled median sigma, energy distance, normalised D2, occupancy Dice (voxel 0.6), sliced Wasserstein (fixed directions), log RMS-radius ratio, and a normalised variogram distance. The test file asserts the whole table against theory.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/metrics/034-metric-invariance-suite/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "034-metric-invariance-suite",
      "seed": 7,
      "invariant_table": {
        "mean_profile_mse": {
          "base": 0.078381,
          "cell_permutation": true,
          "rotate_pred": true,
          "translate_pred": true,
          "mirror_pred": true,
          "rotate_both": true,
          "scale_coords_pred_1.3": true,
          "scale_expr_pred_x2": false,
          "shift_expr_pred_+1": false,
          "gene_permutation_both": true,
          "gene_permutation_pred_only": false
        },
        "mmd_fixed_sigma": {
          "base": 0.028562,
          "cell_permutation": true,
          "rotate_pred": true,
          "translate_pred": true,
          "mirror_pred": true,
          "rotate_both": true,
          "scale_coords_pred_1.3": true,
          "scale_expr_pred_x2": false,
          "shift_expr_pred_+1": false,
          "gene_permutation_both": true,
          "gene_permutation_pred_only": false
        },
        "mmd_median_pooled": {
          "base": 0.047713,
          "cell_permutation": true,
          "rotate_pred": true,
          "translate_pred": true,
          "mirror_pred": true,
          "rotate_both": true,
          "scale_coords_pred_1.3": true,
          "scale_expr_pred_x2": false,
          "shift_expr_pred_+1": false,
          "gene_permutation_both": true,
          "gene_permutation_pred_only": false
        },
        "energy": {
          "base": 0.301274,
          "cell_permutation": true,
          "rotate_pred": true,
          "translate_pred": true,
          "mirror_pred": true,
          "rotate_both": true,
          "scale_coords_pred_1.3": true,
          "scale_expr_pred_x2": false,
          "shift_expr_pred_+1": false,
          "gene_permutation_both": true,
          "gene_permutation_pred_only": false
        },
        "d2_normalised": {
          "base": 0.037302,
          "cell_permutation": true,
          "rotate_pred": true,
          "translate_pred": true,
          "mirror_pred": true,
          "rotate_both": true,
          "scale_coords_pred_1.3": true,
          "scale_expr_pred_x2": true,
          "shift_expr_pred_+1": true,
          "gene_permutation_both": true,
          "gene_permutation_pred_only": true
        },
        "occupancy_dice": {
          "base": 0.518135,
          "cell_permutation": true,
          "rotate_pred": false,
          "translate_pred": false,
          "mirror_pred": false,
          "rotate_both": false,
          "scale_coords_pred_1.3": false,
          "scale_expr_pred_x2": true,
          "shift_expr_pred_+1": true,
          "gene_permutation_both": true,
          "gene_permutation_pred_only": true
        },
        "sliced_wasserstein": {
          "base": 0.176962,
          "cell_permutation": true,
          "rotate_pred": false,
          "translate_pred": false,
          "mirror_pred": false,
          "rotate_both": false,
          "scale_coords_pred_1.3": false,
          "scale_expr_pred_x2": true,
          "shift_expr_pred_+1": true,
          "gene_permutation_both": true,
          "gene_permutation_pred_only": true
        },
        "scale_log_ratio_rms": {
          "base": 0.079478,
          "cell_permutation": true,
          "rotate_pred": true,
          "translate_pred": true,
          "mirror_pred": true,
          "rotate_both": true,
          "scale_coords_pred_1.3": false,
          "scale_expr_pred_x2": true,
          "shift_expr_pred_+1": true,
          "gene_permutation_both": true,
          "gene_permutation_pred_only": true
        },
        "variogram_normalised": {
          "base": 0.166986,
          "cell_permutation": true,
          "rotate_pred": true,
          "translate_pred": true,
          "mirror_pred": true,
          "rotate_both": true,
          "scale_coords_pred_1.3": false,
          "scale_expr_pred_x2": true,
          "shift_expr_pred_+1": true,
          "gene_permutation_both": true,
          "gene_permutation_pred_only": false
        }
      },
      "note": "True = value unchanged (rel tol 1e-6). Built-in metrics are illustrative reimplementations; check veckit for the official definitions."
    }

## Reading the result
- The four expression metrics (`mean_profile_mse`, both MMDs, `energy`) are `true` for every spatial transformation, because they never read coordinates. They are `false` for expression scale (x2), expression shift (+1) and permuting the genes of the prediction only. They are `true` for permuting the genes of both prediction and truth.
- `d2_normalised` is `true` for all ten transformations. It uses only coordinates and normalises scale. The caveat is that it ignores expression and gene order completely.
- `occupancy_dice` and `sliced_wasserstein` are `false` for rotation (of the prediction or of both), translation, mirroring and coordinate scaling: they need an agreed frame. Rotating both clouds still changes them because the voxel grid and the fixed directions do not rotate with the data. They are `true` for every expression change.
- `scale_log_ratio_rms` and `variogram_normalised` pass all rigid motions and fail only coordinate scaling (and, for the variogram, a prediction-only gene permutation). That is expected: scale is what the first measures, and the variogram's distance bins are in absolute units.
- The `base` values (for example 0.518135 for Dice and 0.301274 for energy) are not comparable between metrics; the table is about structure.

## Use it on your own predictions
    from tool import check_invariance, METRICS
    my = {"my_metric": lambda pe, px, te, tx: my_score(pe, px, te, tx)}   # arrays: expr (cells, genes), xyz (cells, 3)
    table = check_invariance({**METRICS, **my}, pred_expr, pred_xyz, truth_expr, truth_xyz,
                             np.random.default_rng(0))
    print(table["my_metric"])

The transformations are fixed in `transforms(rng, n_genes)`; edit it to add your own (for example a stage-specific unit change). Use a prediction and truth with the same cell count since several built-ins assume it. Whether a failed invariance is a bug depends on the intent: Dice failing under rotation is a design decision, not an error.

## Limits
- Tests only the transformations listed. A metric can pass all of them and still have problems.
- Needs equal cell counts and, for the built-in metrics, the same gene set; it will not catch behaviour at different cell counts.
- Invariance is judged at one random draw and a tolerance of 1e-6 relative, so stochastic metrics need a fixed seed inside the function.
- The built-ins are simplified stand-ins, not the official metrics.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
