# Methods Kit 166 — Cell sorting by differential adhesion in a cellular Potts model

**Area:** Developmental models · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

Simulate the sorting of mixed animal cells whose boundary sites can copy neighbouring cell identities. The contact penalty competes with a target-volume term, and the demo tracks interfaces between different types.

**Background** The cellular Potts model follows Graner & Glazier, Physical Review Letters (1992), and Glazier & Graner, Physical Review E (1993).

## Where it helps

Develop a qualitative baseline for how a mixed multicellular aggregate could segregate into domains when like and unlike contacts have different effective energies. Compare changes in interfaces with segmented time-lapse images.

## How it works

Each unlike cell label at neighbouring sites contributes contact energy J(type₁,type₂). Each cell also contributes λ(V−V₀)². For every proposal, a target site copies a neighbour label with probability min(1, exp(−ΔH/T)). The implementation evaluates ΔH locally and handles downhill-only evolution at zero temperature.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/developmental-models/166-cellular-potts-cell-sorting/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "166-cellular-potts-cell-sorting",
      "seed": 7,
      "cells": 49,
      "lattice": 28,
      "target_volume": 16,
      "lambda": 2.0,
      "temperature": 3.0,
      "mcs": 300,
      "runs": {
        "differential_adhesion_J_AB=8": {
          "energy_at_mcs": {
            "0": 5672.0,
            "50": 4344.0,
            "100": 4166.0,
            "150": 3948.0,
            "200": 3882.0,
            "250": 3856.0,
            "300": 3762.0
          },
          "heterotypic_fraction_at_mcs": {
            "0": 0.544,
            "50": 0.252,
            "100": 0.217,
            "150": 0.201,
            "200": 0.2,
            "250": 0.196,
            "300": 0.193
          },
          "mean_cell_volume": 16.0,
          "volume_sd": 0.782
        },
        "no_driving_force_J_AB=2": {
          "energy_at_mcs": {
            "0": 2156.0,
            "50": 2464.0,
            "100": 2474.0,
            "150": 2472.0,
            "200": 2534.0,
            "250": 2578.0,
            "300": 2546.0
          },
          "heterotypic_fraction_at_mcs": {
            "0": 0.544,
            "50": 0.53,
            "100": 0.541,
            "150": 0.535,
            "200": 0.541,
            "250": 0.525,
            "300": 0.538
          },
          "mean_cell_volume": 16.0,
          "volume_sd": 0.756
        }
      }
    }

## Reading the result

Strong unlike-type contact costs lower the heterotypic interface fraction across simulated steps. Equal costs keep the mixture much closer to its initial interface fraction.

## Use it in your own project

Pass a 2D square grid of integer cell labels and a type per label into run_mcs. Use total_energy and heterotypic_fraction to compare conditions. CompuCell3D and Morpheus support larger and biologically richer cellular Potts models.

## Limits

The teaching lattice uses periodic boundaries and a fixed target volume. Individual label connectivity is allowed to change. Contact energy, lattice geometry and active cell mechanics can change the interpretation.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
