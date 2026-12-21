# Methods Kit 144 — Per-target lasso regression for network inference

**Area:** Gene regulatory networks · **Kind:** build · **Runtime:** ~2 s · **Dependencies:** NumPy

Inferring a regulatory network can be cut into one sparse regression per target gene: which candidate regulators best predict this gene? This item implements the lasso by coordinate descent, the per-target loop with directed edges regulator to target, and stability selection to turn a fragile single fit into an edge confidence.

**Background:** Neighbourhood selection by lasso, Meinshausen & Bühlmann, Annals of Statistics 2006; stability selection, Meinshausen & Bühlmann, Journal of the Royal Statistical Society B 2010. The one-regression-per-target scheme is also the idea behind tree-based GENIE3 (Huynh-Thu et al., PLoS ONE 2010). A minimal NumPy implementation of the lasso version.

## Where it helps
- scRNA-seq or bulk time-course data with a known list of transcription factors, where you want directed candidate edges from TFs to targets.
- Perturbation screens: regress each readout gene on the perturbed regulators' expression or on guide indicators.
- Any setting where regulators are correlated (shared programs, cell-cycle or cell-type structure) and plain correlation would link a target to every member of a correlated group.

## How it works
For each target g, with standardised regulator matrix X (cells x regulators) and centred target y: minimise (1/2n)|y - Xb|^2 + lambda |b|_1. The solver sweeps coordinates, setting b_k = soft(c_k - sum_{j != k} G_kj b_j, lambda) / G_kk with G = X'X/n and c = X'y/n. At lambda_max = max|X'y|/n every coefficient is zero. For stability selection, fit on many random half-samples of the cells at lambda = 0.3 lambda_max and record how often each regulator has a non-zero coefficient. A regulator selected in most subsamples is a confident edge; correlated decoys flip in and out and score lower.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/gene-networks/144-per-target-lasso-network-inference/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "144-per-target-lasso-network-inference",
      "seed": 7,
      "n_cells": 80,
      "n_regulators": 20,
      "n_targets": 30,
      "true_edges": 90,
      "auc_marginal_correlation": 0.842,
      "auc_single_lasso_fit": 0.9713,
      "auc_stability_selection": 0.9831,
      "edges_with_frequency_at_least_0.8": 80,
      "of_which_true": 72,
      "mean_frequency_true_edges": 0.877,
      "mean_frequency_false_edges": 0.136
    }

</details>

## Reading the result
The synthetic data have 80 cells, 20 correlated regulators and 30 targets with 3 regulators each (90 true edges). Ranking edges by absolute marginal correlation gives an AUC of 0.842: a decoy that shares a latent program with a true regulator looks nearly as good. A single lasso fit at 0.3 lambda_max gives 0.9713, and stability selection over 40 half-samples gives 0.9831. Calling every edge selected in at least 80 percent of subsamples gives 80 edges, 72 of them true. The mean selection frequency is 0.877 for true edges and 0.136 for false ones.

## Use it in your own project
`lasso(X, y, lam)` for one regression, `stability_selection(X, y, lam_frac, n_sub, rng)` for one target and `infer_network(X_tf, Y, lam_frac, n_sub, seed)` for all targets: X_tf is (cells, regulators), Y is (cells, targets), the result is a (regulators, targets) matrix of frequencies. Standardise columns. Restrict regulators to a TF list, and remove a target from its own regulator set if it is a TF. For many thousand genes, use glmnet (R), scikit-learn's Lasso or a tree-based method such as GENIE3 or GRNBoost2.

## Limits
- Linear and additive: no thresholds, interactions or saturation.
- Expression correlation is not causation; unmeasured shared drivers create edges.
- Frequencies depend on lambda and the subsample size; compare edges by ranking rather than reading them as probabilities.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
