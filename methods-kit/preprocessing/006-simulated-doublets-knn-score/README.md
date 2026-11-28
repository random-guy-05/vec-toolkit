# Methods Kit 006 — Simulated doublets and a kNN doublet score

**Area:** preprocessing · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

When two cells share a droplet or well, the resulting profile looks like a mixture of two cell types and can be mistaken for a new intermediate state, which is a particular risk in developmental data where intermediates are expected. This item implements the simulate-and-compare approach: build artificial doublets from the observed cells, embed all cells together, and score each observed cell by the fraction of artificial doublets among its neighbours.

**Background:** Scrublet, Wolock, Lopez & Klein, Cell Systems 2019. A minimal NumPy implementation of the neighbour-fraction idea; it does not reproduce Scrublet's score rescaling or automatic threshold.

## Where it helps
Droplet scRNA-seq of developing tissues, where a doublet of progenitor and differentiated cell resembles a transition state, and any dataset used to count intermediate states or to fit trajectories. Run it before clustering or pseudotime and inspect high-scoring cells rather than deleting them blindly. The same construction (add counts of random pairs, embed, compare) is a general way to build a "what would a mixture look like" reference.

## How it works
1. Draw `sim_ratio * n_cells` random pairs of observed cells and add their raw counts.
2. Library-normalise every cell to the same total, take `log(1 + x)`, and fit PCA on the observed cells only.
3. Project the artificial doublets into that space.
4. For each observed cell find its `k` nearest neighbours among all other observed cells and all artificial doublets. The score is the fraction that are artificial.

A heterotypic doublet lies between clusters, where artificial doublets are dense and real cells are sparse, so its score is near 1. A single cell inside a cluster has real neighbours around it. A homotypic doublet is two cells of the same type: after library normalisation it looks like a slightly less noisy cell of that type, so there is no signal to find. Default `k` is `0.5 sqrt(n_cells + n_artificial)`.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/preprocessing/006-simulated-doublets-knn-score/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "006-simulated-doublets-knn-score",
      "seed": 7,
      "n_cells": 888,
      "n_doublets": 88,
      "n_heterotypic": 62,
      "n_homotypic": 26,
      "auc_heterotypic_vs_singlets": 0.996,
      "auc_homotypic_vs_singlets": 0.874,
      "mean_score": {
        "singlets": 0.439,
        "heterotypic": 0.939,
        "homotypic": 0.717
      },
      "top_n_doublets_called": {
        "precision": 0.705,
        "recall_heterotypic": 0.968,
        "recall_homotypic": 0.077
      }
    }

## Reading the result
There are 888 cells, 88 of them planted doublets: 62 heterotypic and 26 homotypic (random pairs; about 70% are heterotypic with three types). The AUC for heterotypic doublets against singlets is 0.996. For homotypic doublets it is 0.874, above 0.5 only because two cells' worth of counts is less noisy and sits nearer the cluster centre than a typical single cell, not because the method sees a mixture. Mean score is 0.439 for singlets (not 0, because artificial doublets also fall inside clusters and the pool is two-thirds artificial), 0.939 for heterotypic and 0.717 for homotypic doublets. Calling the top 88 scores recovers 96.8% of heterotypic doublets and 7.7% of homotypic ones, with precision 0.705 overall: the homotypic share caps what can be found.

## Use it in your own project
`doublet_scores(X, sim_ratio=2.0, k=None, n_pcs=10, seed=0)` takes raw counts `(cells, genes)` (restrict to the top variable genes first) and returns a score per cell. Choose a threshold from the score histogram (the heterotypic doublets form a high mode) or from your expected doublet rate for the loading density, and run it separately per sample or capture lane. For large data replace the dense distance matrix with approximate nearest neighbours; in practice use Scrublet or scDblFinder.

## Limits
Dense pairwise distances are used, so memory grows as n squared (fine to a few thousand cells). Homotypic doublets, and doublets of very similar types, are mostly missed by construction. Pairs are sampled uniformly, so rare types are underrepresented among artificial doublets. The simulation has clean, well separated types; real continua make the call harder.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
