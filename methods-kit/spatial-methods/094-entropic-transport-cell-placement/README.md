# Methods Kit 094 — Placing dissociated cells into a tissue with entropic transport on expression similarity

**Area:** spatial-methods · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Place dissociated cells probabilistically into a tissue using shared expression and a capacity constraint. The coupling records how much cell mass is assigned to each candidate location.

**Background:** Entropic optimal transport, Cuturi, NeurIPS 2013. Expression-guided cell placement, Biancalani et al., Nature Methods 2021. This example solves a balanced transport problem with a fixed expression cost.

## Where it helps

Use a targeted tissue panel to make a first probabilistic map of dissociated cells. The target capacity can reflect measured numbers of cells in each location.

## How it works

Construct a squared-distance cost between cell and location profiles. Minimise total transport cost minus a multiple of the coupling's Shannon entropy under prescribed row and column sums. Log-domain Sinkhorn updates alternate enforcing the two margins.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/spatial-methods/094-entropic-transport-cell-placement/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "094-entropic-transport-cell-placement",
      "seed": 7,
      "cells_and_locations": 100,
      "mean_absolute_position_error_nearest": 0.0321,
      "mean_absolute_position_error_transport": 0.0313,
      "locations_used_by_nearest": 67,
      "maximum_target_mass_error": 0.0
    }

</details>

## Reading the result

Nearest-neighbour mapping uses 67 of the 100 candidate locations. Transport matches the specified location masses and gives a slightly smaller mean position error in this simulation.

## Use it in your own project

Use `transport(cost, entropy, source=None, target=None)` with an (n_cells, n_locations) matrix and optional positive mass vectors. The normalised rows of the coupling are location probabilities. Python Optimal Transport supports larger or unbalanced problems.

## Limits

Incorrect capacities can force mass into implausible locations. Similar profiles in different regions remain ambiguous, and a mean coordinate can lie between several plausible locations.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
