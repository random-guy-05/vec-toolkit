# Methods Kit 136 — In-silico knockouts by propagating through a linear structural equation model

**Area:** Perturbation modelling · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Given a regulatory graph and unperturbed cells, what would a knockout do? A linear structural equation model answers by cutting the arrows into the knocked-out gene, fixing its value and propagating the change along every directed path. This item fits the model from observational cells, predicts a knockout, checks it against simulated knockout cells and shows why a correlation-based prediction gets the wrong genes.

**Background:** linear structural equation models and path analysis (Wright, Journal of Agricultural Research 1921) with the intervention (do) operator (Pearl, Causality, 2000; 2nd ed. 2009). Linear SEMs underlie many causal network methods for expression data. A minimal NumPy implementation with a known graph.

## Where it helps
Turning a regulatory network (from prior knowledge, ChIP or a network-inference method) into quantitative knockout predictions; checking whether a network explains a measured perturbation; planning which knockout would change a gene of interest most; comparing a learned network's predictions with a Perturb-seq screen. For developmental systems it gives a first, linear guess at how a lost regulator spreads through a gene module.

## How it works
Each gene is a weighted sum of its regulators plus independent noise with mean c:

    x = B x + e,   E[x] = (I - B)^{-1} c,   (I - B)^{-1} = I + B + B^2 + ...

Entry [i, k] of (I - B)^{-1} is the total effect of k on i, summed over directed paths. The knockout do(x_k = v) zeroes row k of B (the arrows into k) and sets c_k = v, so the new mean is (I - B_k)^{-1} c_k. In a DAG this equals the observational mean plus (I - B)^{-1}[:, k] (v - E[x_k]): only descendants of k move. With feedback, (I - B)^{-1} still gives the steady state of x <- B x + e when the spectral radius of B is below 1, and the code checks that.

With the graph known, each row of B is a least-squares regression of a gene on its parents (with an intercept). The correlational baseline regresses each gene on x_k alone and predicts slope * (v - mean x_k). It also moves genes that only share a regulator with k, and it mixes direct and back-door association for descendants.

The demo plants a 12-gene DAG with a hub above the knocked-out gene, three children of the knockout target, three siblings (children of the hub only) and random further edges, simulates 3000 observational cells, and compares predictions with the exact knockout means and with 3000 simulated knockout cells.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/perturbation-modelling/136-linear-sem-in-silico-knockout/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "136-linear-sem-in-silico-knockout",
      "seed": 7,
      "setting": {
        "genes": 12,
        "knocked_out": "Kzx2",
        "edges": 16,
        "descendants_of_knockout": 7,
        "cells_observational": 3000
      },
      "max_abs_error_B_hat": 0.033,
      "mean_abs_error_vs_true_change": {
        "descendants": {
          "sem": 0.046,
          "marginal_regression": 0.386,
          "measured_knockout_cells": 0.015
        },
        "non_descendants": {
          "sem": 0.0,
          "marginal_regression": 1.242,
          "measured_knockout_cells": 0.01
        }
      },
      "example_non_descendant": {
        "gene": "Pqx4",
        "true_change": 0.0,
        "sem": 0.0,
        "marginal_regression": -1.173
      }
    }

## Reading the result
The fitted weights are within 0.033 of the planted ones. For the 7 descendants of the knocked-out gene the SEM prediction is off by 0.046 on average, against 0.386 for the correlational baseline (simulated knockout cells themselves are 0.015 from the exact means, which is sampling noise). For non-descendants the SEM predicts no change, which is right by construction once the graph is right, while the baseline is off by 1.242 on average. The sibling Pqx4 shares only the hub with the knocked-out gene: its true change is 0, and the baseline predicts -1.173 because the two genes are correlated through the hub.

## Use it in your own project
    from tool import fit_sem, knockout_mean, observational_mean, total_effects
    B, c = fit_sem(X, parents)              # X: cells x genes; parents[i]: list of regulator indices of gene i
    change = knockout_mean(B, c, k, value=0.0) - observational_mean(B, c)

Fit on log-normalised or pseudobulk expression of unperturbed cells, ideally of one cell type, since the linear weights differ between types. A "knockout" value of 0 is only meaningful on a scale where 0 means no expression; for a knockdown use the measured residual level. To learn the graph as well, use a causal discovery method (e.g. NOTEARS-style continuous optimisation or the PC algorithm in the causal-learn Python package), then plug its graph into this propagation. For many genes, replace the dense inverse by a sparse solve (scipy.sparse.linalg).

## Limits
Everything here depends on the graph being right: a missing confounder or a reversed edge gives confident wrong predictions, and observational data alone cannot orient every edge. Real regulation is non-linear and saturating, so large knockouts propagate less linearly than modelled. Noise must be independent between genes (no hidden shared factor). Feedback loops need a stable steady state, and cells may not reach it within the time of an experiment.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
