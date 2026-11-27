# Toolkit 098 — Detecting when expression rows and coordinate rows have fallen out of alignment

**Area:** Submission tooling and data hygiene · **Kind:** build · **Runtime:** ~3 s · **Dependencies:** NumPy

After subsetting, sorting or concatenating, the expression matrix and `obsm['spatial_3D']` can end up in different row orders. Shapes still match, so nothing complains, but every cell now has another cell's position. This item tests whether neighbours in space are more similar in expression than random pairs, and locates a block of rows where that fails.

## Why it matters for the next edition
Spatial tasks score neighbourhood structure. A desynced file has the right marginal distributions and a wrecked geometry-expression link, so it scores like a model that has learned nothing spatial. The check needs no reference data, only the file itself.

## What the tool does
Standardise each gene, find each cell's `k` nearest spatial neighbours (`knn`), and compute `r = mean squared difference to neighbours / 2`, where 2 is the expected value for independent standardised values. `r < 1` means locally coherent expression; `r` near 1 means no relation.

- `desync_test(X, C, k=8, n_perm=50, rng=0, z_thresh=-5)` compares `r` with a null from permuting the expression rows, and gives `z` and a permutation p-value. The verdict is `spatially_coherent` when `z < -5`, and `no_detectable_alignment` otherwise. A z-score threshold is used because with many cells a p-value alone flags tiny effects. The p-value cannot go below `1 / (n_perm + 1)`.
- `locate_block(X, C, k=8, window=101, thresh=0.9)` smooths the per-cell ratio along the row index and returns segments where it stays above `thresh`.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/io/098-row-desync-detect/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_cells": 3000,
      "tests": {
        "aligned": {
          "ratio": 0.478488,
          "null_mean": 1.00075,
          "null_sd": 0.00318226,
          "z": -164.117,
          "p_aligned_like": 0.0196078,
          "verdict": "spatially_coherent"
        },
        "rows_shuffled": {
          "ratio": 0.995205,
          "null_mean": 1.00057,
          "null_sd": 0.00325639,
          "z": -1.64718,
          "p_aligned_like": 0.0588235,
          "verdict": "no_detectable_alignment"
        },
        "off_by_one_random_row_order": {
          "ratio": 1.0024,
          "null_mean": 1.00069,
          "null_sd": 0.00322083,
          "z": 0.532057,
          "p_aligned_like": 0.705882,
          "verdict": "no_detectable_alignment"
        },
        "off_by_one_rows_sorted_by_x": {
          "ratio": 0.721216,
          "null_mean": 1.00021,
          "null_sd": 0.00339321,
          "z": -82.2217,
          "p_aligned_like": 0.0196078,
          "verdict": "spatially_coherent"
        }
      },
      "block_true": [
        1200,
        1799
      ],
      "block_found": [
        [
          1229,
          1781
        ]
      ]
    }

## Reading the result
- Aligned: ratio 0.478488 against a null of 1.00075 (z -164), verdict `spatially_coherent`.
- `rows_shuffled`: ratio 0.995205 (z -1.65) and `off_by_one_random_row_order`: ratio 1.0024 (z 0.53) both give `no_detectable_alignment`. Rows shifted by one in a random order are as bad as a full shuffle.
- Blind spot: `off_by_one_rows_sorted_by_x` still gets ratio 0.721216 and is called coherent. When rows are sorted along an axis, row i+1 is a spatial neighbour of row i, so a one-row shift keeps most of the locality. The test does not detect this case. If the rows of your file are sorted by position, do not rely on this check alone.
- Block localisation: 600 rows (1200 to 1799) were shuffled inside an otherwise aligned file. The detector returns one segment, 1229 to 1781, close to the truth but trimmed at the edges by the smoothing window (101 rows).

## Use it on your own predictions
    import anndata as ad, numpy as np
    from tool import desync_test, locate_block
    a = ad.read_h5ad("prediction.h5ad")
    X = a.X.toarray() if hasattr(a.X, "toarray") else np.asarray(a.X)
    C = a.obsm["spatial_3D"]
    print(desync_test(X, C))
    segments, smoothed = locate_block(X, C)

Neighbour search and the null are dense: for 25,000 cells or more, run on a random subset of rows with their coordinates (same indices on both).

## Limits
- A predicted matrix from a model with little spatial signal looks "no_detectable_alignment" even when rows are in order; it is evidence of "no coherence", not proof of misalignment. The checklist item reports this as a warning.
- The off-by-one blind spot above. Also weak with very few informative genes.
- The null permutes expression rows against fixed neighbours; it assumes cells are exchangeable apart from position.
- `locate_block` needs blocks of a few hundred rows; short misaligned runs are missed.
- The synthetic tissue has smooth Gaussian gene fields; real tissue coherence differs.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
