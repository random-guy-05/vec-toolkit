# Methods Kit 165 — Notch–Delta lateral inhibition and salt-and-pepper patterns

**Area:** Developmental models · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

Lateral inhibition lets a sheet of identical cells pick out isolated cells with a different fate, as in neural precursor selection or hair-cell patterning. Each cell sends Delta to its neighbours and Notch signalling in the receiving cell lowers its own Delta. This item simulates that feedback on a hexagonal lattice, predicts from the loop gain when the uniform state becomes unstable, and checks the salt-and-pepper pattern that results.

**Background:** Collier, Monk, Maini and Lewis, Journal of Theoretical Biology, 1996, "Pattern formation by lateral inhibition with feedback". This is a minimal NumPy implementation of the idea in that model, not of any published code.

## Where it helps
Understanding fine-grained patterns in imaging data: neuroblast selection, sensory organ precursors, hair cells, intestinal secretory cells. It tells you how strong the feedback must be (loop gain), what fraction of cells to expect in the isolated state (at most one in three on a hexagonal lattice), and why such patterns are never made of two touching high-Delta cells. The neighbour-average operator generalises to any cell-contact graph from segmented tissue.

## How it works
For cell `i` with neighbours `j`: `dN_i/dt = F(mean_j D_j) − N_i`, `dD_i/dt = ν (G(N_i) − D_i)`, with increasing `F(x) = x^k/(a + x^k)` and decreasing `G(x) = 1/(1 + b x^h)`.

- The uniform state `(N*, D*)` solves `N = F(G(N))`. Linearising a lattice mode with neighbour-average eigenvalue `μ` gives the matrix `[[−1, F' μ], [ν G', −ν]]`.
- Its determinant is `ν (1 − F' G' μ)`. Because `F' > 0` and `G' < 0`, the mode is unstable iff `|F' G'| |μ| > 1` for `μ < 0`. The most unstable mode has the smallest eigenvalue `μ_min` of the neighbour-average operator, which is `−1/2` on a large hexagonal lattice, so the uniform state is unstable iff the loop gain `|F' G'|` exceeds 2 (it would be 1 on a square lattice, where `μ_min = −1`).
- Numerics: forward Euler for all cells at once with `dt = 0.05`; N relaxes at rate 1, D at rate ν = 1, and the coupling slopes are of order the loop gain (at most about 3 here), so `dt × rate` stays far below 1.
- Periodic lattice of offset rows, six neighbours each (`hex_neighbors`).

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/developmental-models/165-notch-delta-lateral-inhibition/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "165-notch-delta-lateral-inhibition",
      "seed": 7,
      "lattice": [
        16,
        16
      ],
      "neighbour_average_eigenvalue_min": -0.4979,
      "neighbour_average_eigenvalue_max": 1.0,
      "parameters": {
        "a": 0.01,
        "k": 2,
        "h": 2,
        "nu": 1.0
      },
      "by_Delta_repression_strength_b": {
        "b=1": {
          "loop_gain": 0.0692,
          "predicted_unstable": false,
          "growth_rate_of_most_unstable_mode": -0.8144,
          "delta_max_over_min": 1.0,
          "pattern_formed": false,
          "fraction_high_delta": null,
          "adjacent_high_pair_fraction": null
        },
        "b=3": {
          "loop_gain": 0.2941,
          "predicted_unstable": false,
          "growth_rate_of_most_unstable_mode": -0.6173,
          "delta_max_over_min": 1.0,
          "pattern_formed": false,
          "fraction_high_delta": null,
          "adjacent_high_pair_fraction": null
        },
        "b=10": {
          "loop_gain": 0.9338,
          "predicted_unstable": false,
          "growth_rate_of_most_unstable_mode": -0.3181,
          "delta_max_over_min": 1.0,
          "pattern_formed": false,
          "fraction_high_delta": null,
          "adjacent_high_pair_fraction": null
        },
        "b=100": {
          "loop_gain": 2.3937,
          "predicted_unstable": true,
          "growth_rate_of_most_unstable_mode": 0.0917,
          "delta_max_over_min": 92.244,
          "pattern_formed": true,
          "fraction_high_delta": 0.312,
          "adjacent_high_pair_fraction": 0.0
        },
        "b=1000": {
          "loop_gain": 3.2538,
          "predicted_unstable": true,
          "growth_rate_of_most_unstable_mode": 0.2729,
          "delta_max_over_min": 925.704,
          "pattern_formed": true,
          "fraction_high_delta": 0.285,
          "adjacent_high_pair_fraction": 0.0
        }
      },
      "pattern_at_b_100": {
        "cells": 256,
        "high_delta_cells": 80,
        "mean_Delta_of_neighbours_of_high_cells": 0.011,
        "mean_Delta_of_neighbours_of_low_cells": 0.4544,
        "mean_Notch_high_cells": 0.0119,
        "mean_Notch_low_cells": 0.9413
      }
    }

</details>

## Reading the result
On the 16 × 16 lattice the neighbour-average eigenvalues run from −0.4979 to 1. The loop gain rises with the Delta repression strength b: 0.0692, 0.294 and 0.934 for b = 1, 3, 10 (stable, growth rate of the most unstable mode negative, the sheet stays uniform), 2.394 at b = 100 and 3.254 at b = 1000 (unstable, positive growth rate 0.0917 and 0.2729). The simulation agrees with the prediction at every value of b. At b = 100 the pattern has 80 high-Delta cells out of 256 (31%, a little under the 1/3 limit of a perfect hexagonal arrangement), no two of them adjacent (adjacent high-high pair fraction 0.0), a Delta contrast of 92 between the highest and lowest cell, neighbours of high cells with Delta near 0.011 versus 0.45 around low cells, and Notch 0.012 in high-Delta cells versus 0.94 in the others.

## Use it in your own project
- `hex_neighbors(nx, ny)` returns an `(n, 6)` neighbour index array. Replace it with the contact graph of your segmented cells (padded or with variable degree and a mean over actual neighbours) to simulate real tissue.
- `simulate(nb, a, b, k, h, nu, t_end, dt, rng)` returns Notch and Delta per cell. `pattern_stats` summarises the result.
- `loop_gain`, `linear_growth_rate` and `neighbor_average_matrix` give the analytical threshold for any graph: compute the smallest eigenvalue of its neighbour-average matrix and apply `gain × |μ_min| > 1`.
- For tissues with growth, rearrangement or signalling through long protrusions, move to a vertex-based or agent-based framework.

## Limits
Toy model: two variables per cell, a fixed lattice, no cis-interactions between Notch and Delta in the same cell, no signalling delays or filopodia, no cell movement. The result depends on the Hill functions, whose parameters here are illustrative. The pattern found is the spacing preferred by the lattice (about one cell in three), not a measured spacing.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
