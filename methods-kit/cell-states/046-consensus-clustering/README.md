# Methods Kit 046 — Consensus clustering with a co-association matrix

**Area:** Clustering and annotation · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

A consensus matrix tracks how often a pair clusters together when both cells appear in a subsample. This example uses the matrix to spot ambiguous group assignments and obtain a final partition.

**Background:** Consensus clustering, Monti et al., Machine Learning 2003. Proportion of ambiguous clustering, Şenbabaoğlu et al., Scientific Reports 2014. This example implements the core ideas in NumPy.

## Where it helps

Assess whether a cluster boundary is robust to dropping cells and changing the random start.

## How it works

Divide each pair’s co-assignment count by its co-observation count. Compare candidate k using the fraction of off-diagonal consensus values lying inside an ambiguity interval. Apply average linkage to one minus consensus.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/cell-states/046-consensus-clustering/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "046-consensus-clustering",
      "seed": 7,
      "planted_k": 4,
      "PAC_by_k": {
        "2": 0.0,
        "3": 0.0,
        "4": 0.0,
        "5": 0.1149,
        "6": 0.1705,
        "7": 0.2176
      },
      "chosen_k": 4,
      "ARI_consensus_labels": 0.9832,
      "ARI_single_kmeans_run_one_init": 0.6243,
      "structureless_uniform_cloud_PAC": {
        "2": 0.6042,
        "3": 0.7177,
        "4": 0.6267
      }
    }

</details>

## Reading the result

Four clusters give low ambiguity and closely recover the four planted groups. The uniform comparison has far higher ambiguity for the displayed choices.

## Use it in your own project

Call `consensus_matrix(X, k, rng, n_rep=60, frac=0.8)` on cell embeddings, then `average_linkage_labels(1 - M, k)`. Use ConsensusClusterPlus in R for plotting and alternate resampling schemes.

## Limits

The co-association matrix requires quadratic space. Large stable groups can dominate the ambiguity statistic, and a small k may conceal structure.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
