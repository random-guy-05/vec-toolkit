# Toolkit 184 — What 3D MERFISH-style data look like: a synthetic generator and a describer

**Area:** onboarding · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

MERFISH (multiplexed error-robust fluorescence in situ hybridisation) images a chosen panel of genes directly in tissue. Each segmented cell gets counts for the panel genes and a position; stacking serial sections gives a 3D embryo or organ. People coming from scRNA are often surprised by how different these tables look. This item generates a small synthetic dataset with the same broad features and gives a describer you can run on real arrays.

## Why it matters for the next edition
The challenge's 3D tasks (heart and whole embryo, interpolation and extrapolation) ask for cells with expression and 3D coordinates. Before modelling, you need to know your data: how many counts per cell, how sparse, what length unit the coordinates are in, whether z is quantised into sections, and which genes carry spatial pattern. `describe_spatial` answers those in one call.

## What the tool does
**Generator** (`generate_merfish_like`): cells uniform inside an ellipsoid (toy radii 400, 250, 200 µm), with z snapped to `n_sections` planes `dz` apart (plus 1 µm jitter); a 500-gene panel with log-normal gene abundances; 10 genes with a gradient along x or y (`logit += 2 * coord / radius`); counts are Poisson around depth × normalised gene weights, with log-normal depth (median 150).

**Describer** (`describe_spatial(X, xyz)`): counts per cell (5/50/95%), median genes detected, fraction of zero entries, extent per axis, sections, and the genes most correlated with any axis.
- Sections: sort z, take the gaps between consecutive values, and cut at the biggest relative drop `gap[k] / gap[k+1]` among gaps at least a quarter of the largest. A drop below 2 means one section.
- Spatial pattern: Pearson correlation of log-normalised expression with each centred coordinate; a gene's score is its largest absolute correlation.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/onboarding/184-merfish-data-anatomy/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "generator_truth": {
        "n_sections": 12,
        "dz": 12.0,
        "patterned_genes": [
          0,
          1,
          2,
          3,
          4,
          5,
          6,
          7,
          8,
          9
        ]
      },
      "description": {
        "n_cells": 4000,
        "n_genes": 500,
        "counts_per_cell_quantiles_5_50_95": [
          75.0,
          150.0,
          287.0
        ],
        "genes_detected_per_cell_median": 106.0,
        "fraction_zero_entries": 0.7849,
        "extent_xyz": [
          787.1,
          493.9,
          136.9
        ],
        "n_sections_found": 12,
        "section_spacing_median": 11.97,
        "cells_per_section_min_max": [
          289,
          383
        ],
        "most_spatially_patterned_genes": [
          7,
          1,
          8,
          9,
          5
        ],
        "their_max_abs_axis_correlation": [
          0.593,
          0.519,
          0.507,
          0.455,
          0.414
        ]
      },
      "top5_patterned_that_are_true_gradients": 5
    }

## Reading the result
- 4000 cells × 500 genes, with 75, 150 and 287 counts per cell at the 5th, 50th and 95th percentiles. The median cell has only 106 of 500 genes detected, and 78.5% of all entries are zero.
- The extent is 787 × 494 × 137 (toy µm). The z extent is small because cells sit on 12 sections.
- The section finder recovers all 12 sections with median spacing 11.97 (true 12), with 289 to 383 cells per section.
- The five most patterned genes (7, 1, 8, 9, 5) are all true gradient genes, with |correlation| 0.414 to 0.593. Patterned genes stand out even at these low counts.

## Use it on your own predictions
    from tool import describe_spatial, find_sections
    d = describe_spatial(X, xyz)       # X: cells x genes counts, xyz: cells x 3 in one length unit
    centres, sizes = find_sections(xyz[:, 2])
Run it on the training data and on your prediction side by side. Differences in counts per cell, zero fraction, extent or section structure are worth fixing before any metric is computed.

## Limits
- The generator is a toy. Real data have segmentation errors, uneven tissue, section thickness, missing sections and panel-specific detection efficiency.
- Real z may already be registered or interpolated, in which case there are no clean gaps and the finder reports one section; that is the intended behaviour.
- Correlation only finds monotone (roughly linear) gradients, not domains in the middle of the tissue.
- The describer does not check the length unit; confirm it from the data documentation.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
