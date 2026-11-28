# Methods Kit 126 — E-distance between perturbed populations with a permutation test

**Area:** Perturbation modelling · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Whether a perturbation changed the whole distribution of cells, not just a gene or the mean, is a question that needs a distance between populations and a way to say how large is large. The energy distance needs no cell pairing and responds to shifts and to changes in spread. A label permutation test turns it into a p-value.

**Background:** energy distance (Szekely and Rizzo, 2004-2013) and its use as a perturbation-strength measure with a permutation test in scPerturb (Peidli et al., Nature Methods 2024); a minimal NumPy implementation of the statistic, not their package.

## Where it helps
Ranking perturbations by how far they move cells, filtering out perturbations with no detectable effect before further modelling, and comparing predicted with observed populations. It works on PCA coordinates of normalised expression and needs no gene-level model.

## How it works
E(X, Y) = 2 mean |x - y| - mean |x - x'| - mean |y - y'|, with Euclidean distances and the within-sample means taken over all ordered pairs (diagonal zeros included, the V-statistic, so E >= 0). The permutation test pools the cells, computes the pairwise distance matrix once, shuffles the labels and recomputes E using indicator vectors, so all permutations are one matrix product. p = (1 + number of permuted E at least the observed E) / (1 + number of permutations), which never returns 0. For one-dimensional normals the population value is closed form, E|N(delta, sx^2 + sy^2)| times 2 minus the two within terms.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/perturbation-modelling/126-e-distance-permutation-test/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "126-e-distance-permutation-test",
      "seed": 7,
      "cells_per_population": 150,
      "dims": 10,
      "tests": [
        {
          "perturbation": "no effect",
          "e_distance": 0.0624,
          "p_value": 0.326
        },
        {
          "perturbation": "mean shift 0.3 in 3 dims",
          "e_distance": 0.1455,
          "p_value": 0.002
        },
        {
          "perturbation": "mean shift 0.6 in 3 dims",
          "e_distance": 0.3513,
          "p_value": 0.002
        },
        {
          "perturbation": "variance x1.5 in all dims",
          "e_distance": 0.3474,
          "p_value": 0.002
        }
      ],
      "check_1d_normal_shift_0.5": {
        "estimate_n3000": 0.1425,
        "closed_form": 0.1396
      }
    }

## Reading the result
With no effect, E = 0.0624 and p = 0.326. A shift of 0.3 in three of ten dimensions gives E = 0.1455 and 0.6 gives 0.3513, both at the smallest attainable p-value (0.002 with 499 permutations). Making all variances 1.5 times larger, with no mean change, gives E = 0.3474, also detected. The check against theory for a one-dimensional shift of 0.5 gives 0.1425 from 3000 cells per group against the closed form 0.1396.

## Use it in your own project
    from tool import e_distance, e_test
    E, p = e_test(Z_ctrl, Z_pert, n_perm=999)    # Z: (cells, PCs)

Use 10-50 principal components of log-normalised expression, the same space for all perturbations. Distances are cheap to compute but O((n + m)^2) in memory per test; subsample large populations to a few thousand cells. For large screens, the scperturb package and dedicated GPU libraries provide the same statistic.

## Limits
E depends on the space and its scaling, so values are only comparable inside one embedding. With few cells the V-statistic is biased upward slightly; compare against permuted E rather than reading E in absolute terms. The test assumes the cells within a population are exchangeable, which fails when cells come from a few batches or specimens: shuffle labels within batch in that case.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
