# Toolkit 096 — Explaining what changed between two versions of a prediction

**Area:** Submission tooling and data hygiene · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Before re-uploading a revised prediction, you want to know that the only differences are the ones you meant. This item aligns two versions by cell id and gene name and reports added and removed cells and genes, whether the files differ only by row or column order, which genes changed and by how much, and how the coordinates moved.

## Why it matters for the next edition
Files evolve through many small edits: a different cap, a re-sorted matrix, a gene-wise rescaling, a shifted coordinate frame. Compare by position and a re-sort looks like a total change; compare by name and a real change in four genes is easy to see. A coordinate translation or rescale is a one-line description rather than a thousand moved cells. This is a pre-flight check for any task.

## What the tool does
`diff_submissions(A, genes_a, cells_a, B, genes_b, cells_b, coords_a=None, coords_b=None, atol=1e-6, top=10)`:
- Aligns on the common cell ids and gene names (names must be unique).
- Reports `cells_added`, `cells_removed`, `genes_added`, `genes_removed`, whether the order of common cells or genes changed, `n_genes_changed`, `n_cells_changed` (entries differing by more than `atol`) and `max_abs_diff`.
- `top_changed_genes`: ranked by `|mean shift| / pooled sd`, with the fraction of cells that changed.
- With coordinates: the common translation, the rms residual after removing it, the ratio of rms radii (a scale change) and the number of cells moved.
- `identical_content` (same sets, no value or coordinate change) and `only_reordered` (identical content in a different order).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/io/096-submission-diff/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "truth_modified_genes": [
        "G008",
        "G009",
        "G033",
        "G043"
      ],
      "diff": {
        "cells_added": [
          "new000",
          "new001",
          "new002",
          "new003",
          "new004"
        ],
        "cells_removed": {
          "n": 12,
          "match_truth": true
        },
        "genes_added": [],
        "genes_removed": [],
        "n_common_cells": 588,
        "n_common_genes": 60,
        "cell_order_changed": true,
        "gene_order_changed": true,
        "n_genes_changed": 4,
        "n_cells_changed": 588,
        "max_abs_diff": 3.61615,
        "top_changed_genes": [
          {
            "gene": "G043",
            "mean_shift": 0.520522,
            "std_shift": 0.406868,
            "frac_cells_changed": 1.0
          },
          {
            "gene": "G033",
            "mean_shift": 0.518837,
            "std_shift": 0.400808,
            "frac_cells_changed": 1.0
          },
          {
            "gene": "G009",
            "mean_shift": 0.488659,
            "std_shift": 0.400425,
            "frac_cells_changed": 1.0
          },
          {
            "gene": "G008",
            "mean_shift": 0.500869,
            "std_shift": 0.395552,
            "frac_cells_changed": 1.0
          }
        ],
        "coords": {
          "mean_translation": [
            5.0,
            -3.0,
            0.0
          ],
          "rms_residual_after_translation": 1.54088e-15,
          "rms_radius_ratio": 1.0,
          "n_cells_moved": 588
        },
        "identical_content": false,
        "only_reordered": false
      },
      "reorder_only_case": {
        "identical_content": true,
        "only_reordered": true
      }
    }

## Reading the result
- Version 2 of the synthetic file drops 12 cells, adds 5 new ones, multiplies 4 genes by 1.5, shifts coordinates by (5, -3, 0) and shuffles rows and columns. The diff finds the 12 removed cells (matching the truth), the 5 added, and exactly the four modified genes (`G008`, `G009`, `G033`, `G043`), out of 60 genes.
- Order changed for both cells and genes, but `n_cells_changed` is 588 (every common cell) because the four genes changed in every cell, so `frac_cells_changed` is 1.0 for each.
- The coordinate shift is recovered as `[5.0, -3.0, 0.0]` with residual 1.5e-15 and radius ratio 1.0: a pure translation. All 588 common cells moved.
- The reorder-only case reports `identical_content: true` and `only_reordered: true`, so a re-sort alone is recognised as no change.

## Use it on your own predictions
    import anndata as ad, numpy as np
    from tool import diff_submissions
    a1, a2 = ad.read_h5ad("v1.h5ad"), ad.read_h5ad("v2.h5ad")
    dense = lambda a: a.X.toarray() if hasattr(a.X, "toarray") else np.asarray(a.X)
    rep = diff_submissions(dense(a1), a1.var_names, a1.obs_names, dense(a2), a2.var_names, a2.obs_names,
                           a1.obsm["spatial_3D"], a2.obsm["spatial_3D"])

Cell ids and gene names have to be unique and stable across versions. If your pipeline regenerates cell ids on each run, there is nothing to align on.

## Limits
- Reports differences in values and positions, not whether they are better or worse.
- Metadata in `.obs` and `.var` is not compared.
- A rotation shows up as a large residual after translation; the tool does not fit one.
- Loads both matrices densely and builds an index-aligned copy.
- `atol` of 1e-6 treats float32 rounding of a float64 source as a change; raise it for mixed-precision comparisons.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
