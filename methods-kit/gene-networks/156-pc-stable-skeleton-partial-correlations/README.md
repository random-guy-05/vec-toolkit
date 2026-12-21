# Methods Kit 156 — The PC algorithm skeleton with partial-correlation tests

**Area** Gene networks · **Kind** build · **Dependencies** NumPy

Infer an undirected dependency skeleton by deleting edges whose endpoints become conditionally independent. The synthetic example checks when a correlation disappears after accounting for a shared neighbour.

**Background** Spirtes, Glymour & Scheines, Causation, Prediction, and Search, 1993, introduced the PC framework. Colombo & Maathuis, Journal of Machine Learning Research, 2014, described the order-independent skeleton variant.

## Where it helps

Use this to explore conditional relations among a few continuous features measured across independent specimens.

## How it works

Start from a complete graph and test increasing conditioning-set sizes from each endpoint’s current neighbours. Regress both endpoints on the selected features, compute Fisher-transformed residual correlation and discard the edges for which the test fails to reject independence. Freeze adjacency within each level.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/gene-networks/156-pc-stable-skeleton-partial-correlations/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "adjacency": [
        [
          0,
          1,
          0
        ],
        [
          1,
          0,
          1
        ],
        [
          0,
          1,
          0
        ]
      ],
      "separating_sets": {
        "0-2": [
          1
        ]
      }
    }

</details>

## Reading the result

The three-variable chain retains neighbouring links and loses the endpoint association after conditioning on the middle feature.

## Use it in your own project

`skeleton(samples, alpha=0.01, depth=2)` accepts a (samples, variables) array and returns an adjacency matrix and separating sets. For orientation rules and alternate independence tests use causal-learn.

## Limits

The Gaussian test assumes independent rows and sufficient sample size. Latent common causes, weak signals and dependent cells can change the recovered skeleton. The output is undirected.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
