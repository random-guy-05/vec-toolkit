# Methods Kit 123 — Finding cells that escaped a perturbation with a posterior classifier

**Area:** Perturbation modelling · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Cells that carry a guide are not all perturbed. Averaging over them shrinks every effect size by the escape fraction. This item computes a perturbation signature that is free of cell-state differences, projects it on the response direction, and fits a mixture in which the escaped component is pinned to the distribution seen in control cells.

**Background:** a minimal NumPy implementation of the idea behind Mixscape (Papalexi et al., Nature Genetics 2021): nearest-control-neighbour signatures and a mixture to separate perturbed from non-perturbed guide-carrying cells. It does not reproduce the published software.

## Where it helps
Perturb-seq or CROP-seq data where knockout or knockdown efficiency is partial, or where cell states differ and the effect is context-dependent. Use the responder posterior to weight cells in differential expression and to report the fraction of cells that responded, which is a quality measure for each guide.

## How it works
(1) Build a cell-state space Z and, for every cell, average the k nearest control cells in Z; the signature is the cell's expression minus that average. (2) Take the mean signature of guide cells minus that of controls, normalise it to a unit direction v, and project all signatures on it to get a score s. (3) Fit s of guide cells as (1 - pi) N(mu0, sd0) + pi N(mu1, sd1), with mu0 and sd0 fixed to the control cells' scores and the other three parameters fitted by EM. (4) Cells with posterior above 0.5 are responders; recompute v from responders only and repeat. If the responding component sits less than min_sep control standard deviations from the control mean, no cell is called responding.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/perturbation-modelling/123-escaped-cell-posterior/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "123-escaped-cell-posterior",
      "seed": 7,
      "guide_cells": 500,
      "true_escape_fraction": 0.284,
      "estimated_escape_fraction": 0.285,
      "auc_posterior_vs_truth": 1.0,
      "classification_accuracy": 1.0,
      "mean_response_amplitude_genes_20_39": {
        "true_effect": 1.0,
        "all_guide_cells": 0.705,
        "cells_classified_as_responding": 0.991
      }
    }

## Reading the result
Of 500 guide cells, 28.4% were planted as escaped and the fit estimates 28.5%. The posterior separates responders from escapers perfectly on this seed (AUC 1.0, accuracy 1.0). The mean absolute response over genes 20-39 is 0.705 if all guide cells are used, against a true effect of 1.0; among cells classified as responding it is 0.991.

## Use it in your own project
    from tool import pca_scores, classify_responders
    post, resp_fraction, score = classify_responders(X, Z, is_ctrl, is_guide, k=20)

`X` is (cells, genes) log-normalised expression, `Z` a (cells, d) state embedding (for example PCA of variable genes), `is_ctrl` and `is_guide` boolean vectors. `post` is NaN for control cells. Choose Z to reflect cell state, not the perturbation response, or the neighbour subtraction removes the effect it is meant to find. For big data replace the dense distance matrix with an approximate-neighbour index.

## Limits
The demo's state space is built from the genes that define cell state, which a real analysis must approximate with variable genes. Control cells must cover every state present among guide cells. A weak effect (small separation from controls) cannot be classified cell by cell; the min_sep rule then declines to call anyone. The Gaussian assumption on the projection score is approximate for real data.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
