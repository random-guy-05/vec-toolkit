# Methods Kit 097 — Square versus hexagonal binning and the modifiable areal unit problem

**Area:** spatial-methods · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

Compare how square and hexagonal grids change spatial summaries of the same tissue cells. The example varies bin size and alignment while keeping the underlying measurements fixed.

**Background:** The modifiable areal unit problem, Openshaw, Concepts and Techniques in Modern Geography 1984. This toy experiment implements two equal-area tessellations.

## Where it helps

Use this check when aggregating imaging-derived cell measurements into tiles for visualisation or comparison. A feature near the scale of a chosen tile can be lost or exaggerated by bin assignment.

## How it works

Square labels come from flooring scaled coordinates. Hex labels come from rounding pointy-top lattice coordinates with their cube-coordinate sum constrained to zero. Set hex cell area equal to square cell area and compare cell-count-weighted bin means and their variability.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/spatial-methods/097-square-hex-binning-maup/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "097-square-hex-binning-maup",
      "seed": 7,
      "binning_comparisons": [
        {
          "spacing": 0.09,
          "shape": "square",
          "origin_fraction": 0.0,
          "occupied_bins": 142,
          "between_bin_sd": 0.5845,
          "global_weighted_mean": -0.0192
        },
        {
          "spacing": 0.09,
          "shape": "square",
          "origin_fraction": 0.45,
          "occupied_bins": 144,
          "between_bin_sd": 0.6007,
          "global_weighted_mean": -0.0192
        },
        {
          "spacing": 0.09,
          "shape": "hex",
          "origin_fraction": 0.0,
          "occupied_bins": 143,
          "between_bin_sd": 0.597,
          "global_weighted_mean": -0.0192
        },
        {
          "spacing": 0.09,
          "shape": "hex",
          "origin_fraction": 0.45,
          "occupied_bins": 143,
          "between_bin_sd": 0.5873,
          "global_weighted_mean": -0.0192
        },
        {
          "spacing": 0.24,
          "shape": "square",
          "origin_fraction": 0.0,
          "occupied_bins": 25,
          "between_bin_sd": 0.1683,
          "global_weighted_mean": -0.0192
        },
        {
          "spacing": 0.24,
          "shape": "square",
          "origin_fraction": 0.45,
          "occupied_bins": 25,
          "between_bin_sd": 0.229,
          "global_weighted_mean": -0.0192
        },
        {
          "spacing": 0.24,
          "shape": "hex",
          "origin_fraction": 0.0,
          "occupied_bins": 27,
          "between_bin_sd": 0.2243,
          "global_weighted_mean": -0.0192
        },
        {
          "spacing": 0.24,
          "shape": "hex",
          "origin_fraction": 0.45,
          "occupied_bins": 27,
          "between_bin_sd": 0.2081,
          "global_weighted_mean": -0.0192
        }
      ]
    }

</details>

## Reading the result

All eight grids preserve the same global weighted mean. Coarser bins suppress variability, and shifting the coarse square grid raises the between-bin standard deviation from 0.1683 to 0.229.

## Use it in your own project

Pass an (n, 2) coordinate array to `grid_ids(points, spacing, shape, origin)` and an (n,) measurement vector to `bin_means`. Choose spacing in tissue units and compare multiple origins. Polars or GeoPandas can aggregate larger datasets after grid assignment.

## Limits

Boundary bins may have smaller observed areas. Cell-count-weighted expression averages and area-weighted density estimates answer different questions and need separate normalisation.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
