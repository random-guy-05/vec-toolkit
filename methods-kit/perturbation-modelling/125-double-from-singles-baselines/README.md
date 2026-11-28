# Methods Kit 125 — Predicting double perturbations from singles: additive and graph-prior baselines

**Area:** Perturbation modelling · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

The first question for any model of combinatorial perturbations is whether it beats adding the single effects. This item implements that additive baseline and a graph-prior baseline whose interaction term is borrowed from measured pairs of related genes, then tests both on held-out pairs.

**Background:** additive and prior-graph baselines for double-perturbation prediction, in the spirit of GEARS (Roohani et al., Nature Biotechnology 2023), which uses a gene-gene graph prior, and of the benchmark by Ahlmann-Eltze, Huber and Anders that found additive baselines hard to beat. This is a minimal smoothing baseline, not GEARS.

## Where it helps
Planning and evaluating combinatorial screens: which pairs to measure, whether a learned model is worth its cost, and how much a prior-knowledge graph (pathways, complexes, co-expression) is actually informative about interactions. Always report the additive baseline next to any model of double perturbations.

## How it works
Additive: d_AB = d_A + d_B. Graph prior: for a target pair (a, b) take the interaction delta_k = d_k - (d_u + d_v) of every measured pair k = (u, v) and weight it by w_k = max(W[a,u] W[b,v], W[a,v] W[b,u]), where W is a similarity matrix from the prior graph with W[a, a] = 1. The prediction is d_a + d_b + sum_k w_k delta_k / (sum_k w_k + shrink); the shrink term pulls the interaction to zero when few related pairs were measured. Held-out error is the mean squared error over genes and pairs. The synthetic modules make interactions depend only on the module pair (smooth) or draw an independent interaction per pair (random).

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/perturbation-modelling/125-double-from-singles-baselines/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "125-double-from-singles-baselines",
      "seed": 7,
      "repeats_per_setting": 20,
      "held_out_pairs_mean_squared_error": {
        "smooth interactions, correct prior graph": {
          "mse_additive": 0.6369,
          "mse_graph_prior": 0.0314,
          "mse_no_effect": 1.4087,
          "graph_over_additive": 0.049
        },
        "smooth interactions, wrong prior graph": {
          "mse_additive": 0.6374,
          "mse_graph_prior": 0.5814,
          "mse_no_effect": 1.3944,
          "graph_over_additive": 0.912
        },
        "pair-specific random interactions, correct prior graph": {
          "mse_additive": 0.2696,
          "mse_graph_prior": 0.2935,
          "mse_no_effect": 0.977,
          "graph_over_additive": 1.089
        }
      }
    }

## Reading the result
With smooth interactions and a graph that matches the modules, the graph prior reduces the held-out squared error from 0.6369 (additive) to 0.0314, a ratio of 0.049. When the graph is wrong (labels permuted) the ratio is 0.912, so a wrong graph keeps only a small part of the gain, which comes from the fraction of its edges that happen to be right. When each pair has its own independent interaction, the graph prior is worse than additive (ratio 1.089, 0.2935 versus 0.2696), because the interaction it borrows from neighbours is noise for the target. The no-effect prediction (control profile) is worst in all settings.

## Use it in your own project
    from tool import additive_prediction, graph_prior_prediction
    base = additive_prediction(S, target_pairs)             # S: (perturbations, genes) single effects
    pred = graph_prior_prediction(S, W, known_pairs, known_double, target_pairs, shrink=1.0)

`W` should be a symmetric non-negative (perturbations, perturbations) matrix with ones on the diagonal, for example a thresholded Gene Ontology or co-expression similarity. Choose `shrink` by cross-validation over measured pairs. Move to GEARS or similar graph-based deep models only if they beat these two on held-out pairs.

## Limits
The smoothing uses only the interaction of neighbouring pairs and assumes interactions are shared across related genes, which is the premise to test, not to assume. Single effects are used as measured, noise included, so noisy singles inflate the additive error. The demo has only 12 perturbations and three modules.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
