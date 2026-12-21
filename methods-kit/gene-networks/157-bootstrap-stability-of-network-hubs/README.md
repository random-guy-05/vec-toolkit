# Methods Kit 157 — Hub genes: centrality measures and their bootstrap stability

**Area** Gene networks · **Kind** build · **Dependencies** NumPy

Measure degree and eigenvector centrality and estimate how often each feature ranks as a hub after resampling observations. The example includes one planted highly connected feature.

**Background** Bonacich, Journal of Mathematical Sociology, 1972, described eigenvector centrality. Efron, Annals of Statistics, 1979, introduced the bootstrap.

## Where it helps

Use this before drawing conclusions from a correlation network built from a modest number of independent developmental specimens.

## How it works

Make a graph with edges for absolute correlations above a fixed threshold. Count edges and compute eigenvector centrality. Resample rows, rebuild the graph and tally how often each feature appears in the top k by degree.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/gene-networks/157-bootstrap-stability-of-network-hubs/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "degree": [
        5,
        1,
        1,
        1,
        1,
        1,
        0,
        0,
        0
      ],
      "eigenvector": [
        0.707,
        0.316,
        0.316,
        0.316,
        0.316,
        0.316,
        0.0,
        0.0,
        0.0
      ],
      "fraction_top_rank_by_degree": [
        1.0,
        0.0,
        0.0,
        0.0,
        0.0,
        0.0,
        0.0,
        0.0,
        0.0
      ]
    }

</details>

## Reading the result

The central feature has both high degree and stable rank under resampling. Inspect selection fractions for similar candidates before treating their ordering as robust.

## Use it in your own project

`centralities(adjacency)` accepts a symmetric nonnegative matrix. `hub_frequency(samples, threshold, k, draws, rng)` takes (specimens, features). Use NetworkX for larger sparse graphs.

## Limits

Threshold and input normalization can change the network. Resample the true independent unit. Equal ranks use feature order, and eigenvector centrality may be ambiguous in disconnected graphs.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
