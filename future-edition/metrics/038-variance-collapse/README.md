# Toolkit 038 — Variance collapse: the best per-cell guess is the worst population

**Area:** Metric reimplementations and their behaviour · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

Predicting each cell as its expected profile (its cell-type centroid) minimises the matched per-cell squared error. It also produces cells with too little spread, so distribution metrics rank it last. This item makes that trade-off exact in closed form and shows it in numbers.

MMD and energy distance here are illustrative reimplementations; check veckit (github.com/aristoteleo/veckit) for the official definitions.

## Why it matters for the next edition
Which generation strategy is best depends on the metric family being scored. A model tuned to pseudobulk or per-cell error will shrink its output towards the mean, while one tuned to distribution metrics must keep cell-to-cell variation. For the temporal scRNA and perturbation tasks, a participant needs to know which family a metric belongs to before deciding whether to sample cells or to output expected values.

## What the tool does
Truth: 500 cells with 5 cell-type centroids in 20 dimensions, plus noise of SD sigma = 0.8. Three predictions with the correct cell types and matched cells: `sampled_cells` (centroid plus fresh noise of SD sigma), `shrunk_halfway` (noise SD sigma/2) and `centroid_per_cell` (no noise). For per-cell matched MSE the expected values are `2 sigma^2`, `1.25 sigma^2` and `sigma^2` respectively: a sampled cell has the truth's noise plus its own independent noise, whereas the centroid carries only the truth's noise. Also reported: pseudobulk MSE (mean profile), an unbiased Gaussian MMD^2 with a pooled-median bandwidth, energy distance and the mean per-gene variance ratio to truth.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/metrics/038-variance-collapse/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "038-variance-collapse",
      "seed": 7,
      "sigma": 0.8,
      "expected_matched_mse": {
        "sampled_cells": 1.28,
        "shrunk_halfway": 0.8,
        "centroid_per_cell": 0.64
      },
      "results": {
        "sampled_cells": {
          "matched_mse": 1.2771,
          "pseudobulk_mse": 0.00298,
          "mmd2_median": -0.00079,
          "energy": 0.0224,
          "mean_gene_variance_ratio": 0.987
        },
        "shrunk_halfway": {
          "matched_mse": 0.7826,
          "pseudobulk_mse": 0.00162,
          "mmd2_median": 0.00174,
          "energy": 0.1233,
          "mean_gene_variance_ratio": 0.705
        },
        "centroid_per_cell": {
          "matched_mse": 0.6339,
          "pseudobulk_mse": 0.00137,
          "mmd2_median": 0.00402,
          "energy": 0.4746,
          "mean_gene_variance_ratio": 0.617
        }
      },
      "note": "MMD/energy are illustrative reimplementations; check veckit for the official definitions"
    }

## Reading the result
- Matched MSE reproduces the closed form: 1.2771 (expected 1.28), 0.7826 (0.8) and 0.6339 (0.64). The centroid prediction has half the per-cell error of the sampled one.
- The distribution metrics order them the other way. MMD^2 is -0.00079 for the sampled cells (indistinguishable from zero), 0.00174 for the half-shrunk and 0.00402 for the centroid prediction. Energy distance goes 0.0224, 0.1233, 0.4746.
- Variance ratios say why: 0.987 for sampled cells, 0.705 half-shrunk, 0.617 centroid. The centroid prediction is below 1 since the type structure still contributes variance.
- Pseudobulk MSE is small for all three (0.00298, 0.00162, 0.00137), so a pseudobulk score does not tell them apart. All three have the right mean.

## Use it on your own predictions
    from tool import matched_mse, pseudobulk_mse, mmd2_median, energy
    print(matched_mse(pred, truth), pseudobulk_mse(pred, truth), mmd2_median(pred, truth), energy(pred, truth))
    print(float(np.mean(pred.var(0) / truth.var(0))))     # variance ratio: should be near 1

`pred` and `truth` are `(cells, genes)` arrays; `matched_mse` needs the cells paired in order, the others do not. Check the variance ratio before trusting a per-cell error score: a ratio well below 1 means the model is shrinking.

## Limits
- The closed forms assume Gaussian noise around known centroids and a prediction that has the right centroid for every cell.
- Real models do not know the cell-type centroid; a model with an imperfect centroid pays a bias term as well.
- Which metric the challenge uses for each task is not decided here; the point is the direction of the trade-off.
- With only 5 types in 20 dimensions the type structure is easy; weaker structure shifts the numbers.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
