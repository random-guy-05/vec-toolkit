# Toolkit 091 — Finding duplicated cells in a prediction and classifying the duplication

**Area:** Submission tooling and data hygiene · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Prediction files can contain cells that are copies of each other: the same expression row at a different position (typical of resampling baselines), the same row at the same position, near-copies with tiny noise, or different cells at the same point. This item counts each kind and reports an effective number of distinct cells.

## Why it matters for the next edition
Distribution and neighbourhood metrics treat a file as a sample of cells. A file where 5% of the rows are copies has fewer independent cells than its row count says, and spatial neighbourhoods around a pair of coincident cells are degenerate. Duplicates are not always a mistake (a baseline that resamples reference cells will have them), so the tool classifies them rather than rejecting. Whether duplicates are allowed is a question for the official rules page.

## What the tool does
`duplicate_report(X, coords=None, *, expr_tol=None, coord_tol=1e-6)`:
- Exact row groups from `np.unique(axis=0)` give `extra_rows_same_expression` (rows beyond the first of each group).
- If coordinates are given, the same on `[X | coords]` gives full duplicates, and the difference gives `extra_rows_expression_only_copy`. The same applies to coordinates, giving `extra_rows_coordinate_collision`.
- `near_duplicate_expression_pairs`: pairs closer than `expr_tol` that are not identical. By default `expr_tol` is 1% of the median distance between random cell pairs. Candidates are found with a chunked distance matrix and re-checked by direct differences, so floating-point cancellation does not create false pairs.
- `effective_distinct_expression = 1 / sum(p_g^2)` over exact-duplicate groups, where p_g is a group's share of the cells.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/io/091-duplicate-cell-detect/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "injected": {
        "expression_only_copy": 150,
        "near": 60,
        "coordinate_collision": 40,
        "full": 20
      },
      "report": {
        "n_cells": 3000,
        "distinct_expression_rows": 2830,
        "extra_rows_same_expression": 170,
        "largest_expression_group": 2,
        "expr_tol": 0.0970544,
        "near_duplicate_expression_pairs": 60,
        "extra_rows_full_duplicate": 20,
        "extra_rows_expression_only_copy": 150,
        "extra_rows_same_coordinates": 60,
        "extra_rows_coordinate_collision": 40,
        "near_coordinate_pairs": 0,
        "distinct_cells": 2980,
        "effective_distinct_expression": 2694.61
      }
    }

## Reading the result
- The synthetic file has 3000 cells with 150 expression-only copies, 60 near-copies, 40 coordinate collisions and 20 full duplicates injected. The report recovers each: `extra_rows_expression_only_copy` is 150, `near_duplicate_expression_pairs` 60, `extra_rows_coordinate_collision` 40 and `extra_rows_full_duplicate` 20.
- `extra_rows_same_expression` is 170 (150 + 20) and `extra_rows_same_coordinates` is 60 (40 + 20). The classes overlap by the full duplicates, so subtract rather than add.
- `distinct_cells` is 2980: only the 20 full duplicates are redundant rows in both senses.
- `effective_distinct_expression` is 2694.61 on 3000 rows. Groups have size 2 at most, and 170 of 3000 rows are second members; the effective count falls by about 10%.
- `near_coordinate_pairs` is 0 here because coordinate collisions were exact, and the near count excludes exact matches.

## Use it on your own predictions
    import anndata as ad, numpy as np
    from tool import duplicate_report
    a = ad.read_h5ad("prediction.h5ad")
    X = a.X.toarray() if hasattr(a.X, "toarray") else np.asarray(a.X)
    rep = duplicate_report(X, a.obsm["spatial_3D"])

Pass `expr_tol` explicitly if the default 1%-of-median-distance is wrong for your scale. The near-pair search builds an n-by-chunk distance matrix; for 25,000 or more cells it is slow but works, and a subsample is usually enough.

## Limits
- Exact matching depends on the stored precision. Two rows that are the same before rounding and differ after float16 are near-duplicates, not exact ones.
- The tolerance is a convention. Near-duplicates are common when expression is low and discrete, so they may not mean copying.
- Duplicate expression across different cell types in a real tissue can be legitimate (for example all-zero rows).
- Counts distinct states only; it does not say which rows were copied from where.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
