# Methods Kit 091 — Spatial domains with a Potts-model (HMRF) smoothing of labels

**Area:** spatial-methods · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Segment noisy spatial observations into coherent regions with a Gaussian Potts hidden Markov random field. Compare how weak and strong neighbour agreement penalties affect domain recovery.

**Background:** Fixed-neighbour Gibbs image models, Besag, JRSS B 1986. Spatial transcriptomic domains with HMRFs, Zhu et al., Nature Biotechnology 2018. This example implements fixed unary costs and iterated conditional modes.

## Where it helps

Use a regional marker or embedding to label sections with a known number of tissue domains. A neighbour penalty can reduce isolated labels caused by local measurement noise.

## How it works

The objective adds each cell's negative log-likelihood to a penalty of λ per edge with unlike labels. Start from the cheapest independent labels and update one cell at a time when its local energy strictly decreases. The example uses class means supplied by the simulation.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/spatial-methods/091-potts-hmrf-spatial-domains/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "091-potts-hmrf-spatial-domains",
      "seed": 7,
      "grid_shape": [
        21,
        24
      ],
      "results_by_strength": {
        "0.0": {
          "accuracy": 0.7837,
          "unlike_edges": 348,
          "energy_decrease": 0.0
        },
        "0.45": {
          "accuracy": 0.9385,
          "unlike_edges": 101,
          "energy_decrease": 67.458
        },
        "1.0": {
          "accuracy": 0.9702,
          "unlike_edges": 47,
          "energy_decrease": 227.703
        },
        "2.0": {
          "accuracy": 0.9663,
          "unlike_edges": 41,
          "energy_decrease": 526.622
        }
      }
    }

</details>

## Reading the result

At strength 1.0, label accuracy rises from 0.7837 to 0.9702. Increasing the strength to 2.0 leaves fewer unlike edges while reducing accuracy slightly, illustrating how extra smoothness can remove boundary detail.

## Use it in your own project

Supply a (cells, domains) array of unary costs and an undirected (edges, 2) integer array to `smooth_labels(cost, edges, strength)`. Estimate unary costs from reference domains when available. Spatial transcriptomics workflows such as Giotto offer more complete domain models.

## Limits

Sequential updates can settle in different local minima. A uniform edge penalty can absorb narrow domains and smooth over real irregular boundaries.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
