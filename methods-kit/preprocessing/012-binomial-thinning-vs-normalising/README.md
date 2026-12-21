# Methods Kit 012 — Binomial thinning to equal depth versus normalising for depth

**Area:** preprocessing · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Scaling counts by library size and taking `log1p` equalises cells on average, but not in distribution: at the same true level, a shallow cell has more zeros and a lower mean of the log values. Two groups sequenced to different depths then differ in hundreds of genes that do not change. Binomial thinning instead throws reads away at random until every cell has the same expected depth, which makes the count distributions match exactly. This item implements thinning and exact downsampling, computes the depth bias of log normalisation from the count distribution, and compares false and true differential calls under both.

**Background:** Depth bias of log-transformed normalised counts, Lun, bioRxiv 2018 ("Overcoming systematic errors caused by log-transformation of normalized single-cell RNA sequencing data"); binomial thinning of count data as a tool, Gerard, BMC Bioinformatics 2020; downsampling libraries to equal depth is also offered when combining runs in 10x Genomics' Cell Ranger (`aggr`). This is a minimal NumPy implementation of the idea, not any of those tools.

## Where it helps
Comparing samples, stages or batches that were sequenced to different depths: an early embryo sample with fewer reads per cell than a later one, a knockout library run on a different flow cell, or imaging panels with different detection efficiency per section. Thinning is also a clean way to simulate lower depth from real data when testing how a method degrades. Use it when the comparison itself must not depend on depth; use size-factor normalisation (or a count model with depth as an offset) when you cannot afford to discard reads.

## How it works
- Depth bias. With normalised level `L` (counts per 10,000) and depth `d`, the count has mean `m = L d / 10^4`, and the normalised value is `log1p(x 10^4 / d)`. Its expectation `E[log1p(x 10^4 / d)] = sum_k P(k; m) log1p(k 10^4 / d)` is computed exactly from the negative-binomial pmf. By Jensen's inequality it lies below `log1p(L)` and moves towards it as `d` grows, so it depends on depth even though `L` does not.
- Binomial thinning. Keep each read with probability `p_c = target / total_c`. If `x ~ Poisson(m)` then the thinned count is `Poisson(p m)`; if `x` is negative binomial with shape `theta`, the thinned count is negative binomial with mean `p m` and the same `theta`. After thinning, every cell's counts follow the law of a cell sequenced to the target depth. Cells already below the target cannot be thinned up; drop them or accept a lower target.
- Exact downsampling draws exactly `target` reads per cell without replacement (multivariate hypergeometric), so totals are equal rather than equal in expectation.

The demo has 400 cells sequenced to about 6,000 reads and 400 to about 1,500, with identical biology except 50 genes raised 2-fold in the shallow group. Genes are called when `|Welch z| > 4` on log values.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/preprocessing/012-binomial-thinning-vs-normalising/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "012-binomial-thinning-vs-normalising",
      "seed": 7,
      "design": {
        "cells_per_group": 400,
        "genes": 1000,
        "planted_2fold_genes": 50,
        "depth_A": 6000,
        "depth_B": 1500,
        "call_rule": "|Welch z| > 4"
      },
      "exact_mean_log_normalised_value": {
        "level_0.5_per_10k": {
          "depth_1500": 0.1487,
          "depth_6000": 0.2725,
          "true_log1p_level": 0.4055
        },
        "level_5_per_10k": {
          "depth_1500": 1.1903,
          "depth_6000": 1.6327,
          "true_log1p_level": 1.7918
        },
        "level_50_per_10k": {
          "depth_1500": 3.8285,
          "depth_6000": 3.8903,
          "true_log1p_level": 3.9318
        }
      },
      "log_normalise": {
        "null_genes_mean_z2": 37.14,
        "false_calls_null_genes": 787,
        "true_calls_planted_genes": 19,
        "false_calls_pointing_to_deep_group": 787
      },
      "thin_to_min_depth_then_log1p": {
        "null_genes_mean_z2": 1.22,
        "false_calls_null_genes": 0,
        "true_calls_planted_genes": 38,
        "false_calls_pointing_to_deep_group": 0
      },
      "depth_bias_null_genes": {
        "corr_observed_vs_closed_form": 0.921,
        "mean_shift_observed_by_expression_tertile": [
          0.211,
          0.455,
          0.316
        ],
        "mean_shift_closed_form_by_expression_tertile": [
          0.208,
          0.426,
          0.259
        ]
      },
      "thinning": {
        "target_reads": 863,
        "median_reads_before": {
          "A": 5998,
          "B": 1468
        },
        "fraction_of_reads_kept": 0.226,
        "cells_below_target": 0
      }
    }

</details>

## Reading the result
The exact table shows the bias: at 0.5 counts per 10,000 the mean log-normalised value is 0.1487 at depth 1,500 and 0.2725 at depth 6,000 (the true `log1p` level is 0.4055); at 5 per 10,000 it is 1.1903 against 1.6327; only at 50 per 10,000 do the two depths nearly agree (3.8285 and 3.8903). On the simulated data, log normalisation calls 787 of the 950 unchanged genes, all pointing towards the deeper group, and the mean squared z of unchanged genes is 37.14 instead of about 1. The depth bias also hides real changes: only 19 of the 50 raised genes are called, because the bias works against them. The observed shift of unchanged genes follows the closed form (correlation 0.921; by expression tertile 0.211, 0.455 and 0.316 observed against 0.208, 0.426 and 0.259 predicted). The remaining gap at higher expression is a real composition effect: the raised genes take a larger share of the shallow group's reads, so every other gene's share falls slightly. After thinning every cell to 863 reads, there are 0 false calls, the mean squared z is 1.22 (the excess over 1 is that composition effect), and 38 of the 50 raised genes are called. The cost is that 77% of the reads are discarded (22.6% kept).

## Use it in your own project
Inputs are integer `(cells, genes)` count arrays. `binomial_thin(X, target, rng)` and `downsample_exact(X, target, rng)` return `(counts, mask)` where `mask` marks cells that reached the target. `expected_log_norm(level, depth, scale=1e4, theta=None)` gives the exact mean log-normalised value, so you can check how large the depth bias is at your own depths and expression levels. `log_normalise` and `welch_z` are the comparison pipeline. Choose the target as a low quantile of cell totals and drop cells below it rather than thinning everything to the single shallowest cell. For large sparse data, `scanpy.pp.downsample_counts` does per-cell downsampling; DropletUtils has `downsampleMatrix`.

## Limits
Thinning equalises depth but not composition: if a group's biology shifts many reads into a few genes, every other gene's share moves too. Discarding reads lowers power, and for very unequal depths the shallowest cells set a low target. Thinning assumes reads are independent draws (it does not model UMI saturation or PCR duplicates). The simulation uses one shape parameter for all genes.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
