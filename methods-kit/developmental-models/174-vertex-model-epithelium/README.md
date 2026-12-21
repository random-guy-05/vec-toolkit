# Methods Kit 174 — A 2D vertex model of an epithelium

**Area:** Developmental models · **Kind:** teach · **Runtime:** < 1 s · **Dependencies:** NumPy

Represent a flat epithelial sheet as polygons with shared vertices and relax a simple mechanical energy. The demo compares the energy and force residual before and after moving a small patch of cells.

**Background** Farhadifar et al., Current Biology (2007), simplified to a target-area and target-perimeter energy on fixed connectivity.

## Where it helps

Explore whether differences in target area or boundary tension could explain shape differences in segmented epithelial patches. Shared vertices capture mechanical coupling between adjacent cells.

## How it works

Each cell contributes Kₐ(A−A₀)²/2 + Kₚ(P−P₀)²/2. The area derivative comes from the shoelace formula and the perimeter derivative from consecutive edge unit vectors. Gradients add at shared vertices. A backtracking step accepts an update when the total energy decreases or stays level.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/developmental-models/174-vertex-model-epithelium/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "cells": 4,
      "energy_at_steps_0_10_60": [
        0.0572199,
        0.0108686,
        0.0090729
      ],
      "final_force_norm": 0.0058023
    }

</details>

## Reading the result

Energy falls over successive updates. The final force norm measures the residual from a force-balanced configuration.

## Use it in your own project

Pass (n_vertices, 2) coordinates and a list of cyclic vertex index lists to relax. Reuse the same vertex index along shared borders. Compare the model to segmented shapes with common coordinate units and assess the influence of the boundary conditions. Tyssue provides vertex machinery for larger tissue meshes.

## Limits

The demo has free boundaries and a fixed topology. It omits cell divisions, neighbour exchanges, active stresses and out-of-plane deformation.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
