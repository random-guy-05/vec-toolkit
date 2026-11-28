# Methods Kit 103 — A count simulator with groups, paths and batch effects

**Area:** generative · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A simulator whose generating model you know lets you test an analysis before it meets real data: does a marker test find the planted markers, does a trajectory method see the planted path, does a batch correction remove the planted shift? This item generates negative-binomial counts with discrete groups, one continuous pseudotime path and batch effects, and returns the true mean matrix with every truth table.

**Background:** Gamma-Poisson (negative-binomial) count simulators in the style of Splatter (Zappia, Phipson & Oshlack, Genome Biology 2017). This is a minimal NumPy sketch of that idea with far fewer features.

## Where it helps
- Checking a clustering, marker or differential-expression workflow against known answers before applying it to a scRNA time course.
- Producing data with a known pseudotime for testing trajectory and ordering methods; the path genes are smooth sigmoids and bumps.
- Studying how batch size, depth and sparsity change what can be recovered, by varying `mean_log_depth` and `batch_sd`.
- Generating training data for the neural generative models in this area (items 106 to 111).

## How it works
log mu_ig = log s_i + b_g + G[group_i, g] + P_g(t_i) + B[batch_i, g]; x_ig ~ NB(mu_ig, theta_g).

- b_g: base level, log-normal across genes. theta_g: per-gene size, log-normal around a median.
- G: each group has its own set of marker genes raised by `lfc_marker` (natural log).
- P_g: cells of the path group get t ~ U(0, 1); a path gene is a sigmoid or a bump centred at a random point, with random sign and amplitude `path_amp`.
- B: per-batch, per-gene Gaussian shift, plus a per-batch whole-library offset in the size factor.
- Counts are drawn as a gamma-Poisson mixture, which is exactly NB with mean mu and size theta.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generative/103-count-simulator-groups-paths-batches/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "103-count-simulator-groups-paths-batches",
      "seed": 7,
      "shape": [
        900,
        200
      ],
      "zero_fraction": 0.444,
      "group_sizes": [
        290,
        285,
        325
      ],
      "marker_recovery": {
        "planted_lfc": 1.5,
        "median_estimated_lfc_marker_genes": 1.514,
        "median_estimated_lfc_other_genes": -0.01
      },
      "path_recovery": {
        "median_abs_spearman_path_genes": 0.26,
        "median_abs_spearman_other_genes": 0.036
      },
      "batch_recovery": {
        "batch_sd_planted": 0.4,
        "corr_estimated_vs_planted_shift": 0.954
      },
      "standardised_squared_residual_mean": 0.997
    }

## Reading the result
The demo simulates 900 cells and 200 genes (44% zeros) and then checks that each planted effect is recoverable with simple estimators.

- Markers: the median estimated log fold change of group 1's marker genes against all other cells is 1.514 (planted 1.5), and for unrelated genes it is -0.010.
- Path: inside the path group the median absolute Spearman correlation with pseudotime is 0.26 for the path genes and 0.036 for other genes. Path effects are visible but modest per gene, and the sigmoid and bump shapes make some genes non-monotone.
- Batch: the estimated batch-1 against batch-0 shift in group 1 correlates 0.954 with the planted per-gene shift.
- Mean-variance: the mean of (x - mu)^2 / (mu + mu^2/theta) is 0.997, which confirms the draws have the intended NB variance.

## Use it in your own project
`simulate_counts(rng, n_cells, n_genes, n_groups, n_batches, ...)` returns a dict: `counts` (cells x genes), `mu` (the true means), `group`, `batch`, `t` (pseudotime, nan off the path), `size`, `theta`, `marker_of`, `path_genes`, `batch_effect`. To mimic your own data, set `base` and `theta` from fitted per-gene values (item 101) and keep the structure. For richer simulators with realistic mean-variance trends, dropout and many paths, use Splatter in R.

## Limits
- Genes are independent given the group, path and batch; real genes co-vary (item 113 adds dependence).
- One path, in one group; no branching.
- Batch effects act on the log scale only; real batches can also change which genes are detected.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
