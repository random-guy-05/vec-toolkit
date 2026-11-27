# Toolkit 081 — Validating a prediction matrix, its names and its 3D coordinates before upload

**Area:** Submission tooling and data hygiene · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A prediction file can fail for dull reasons: a NaN in one cell, a duplicated gene name, a coordinate array padded to 3D with a constant axis. Some of these are rejected by the upload check; others are accepted and quietly cost score. This item is a single array-level validator that returns structured issues (code, severity, count, detail) so a pipeline can stop on errors and log warnings.

## Why it matters for the next edition
Every task type (temporal scRNA, 3D MERFISH heart and embryo interpolation or extrapolation, perturbation) ends in a cells-by-genes matrix, and the spatial tasks add an `(n_cells, 3)` coordinate array. The checks here are the same ones every participant writes by hand the night before the deadline. A shared, tested version with exact counts saves time and makes failures reproducible in a bug report.

## What the tool does
`validate_arrays(X, genes, cells=None, coords=None, ...)` runs these checks and returns `{"ok", "issues"}`. `ok` means no error-severity issue.

- Errors: `x_not_2d`, `x_bad_dtype`, `x_empty`, `genes_len_mismatch`, `n_genes_unexpected`, `genes_duplicate`, `genes_empty_name`, `cells_len_mismatch`, `cells_duplicate_id`, `too_many_cells`, `x_nan`, `x_inf`, `x_negative`, `coords_bad_shape`, `coords_bad_dtype`, `coords_nonfinite`.
- Warnings: `x_float16`, `cells_all_zero`, `genes_all_zero`, `genes_constant_nonzero`, `coords_flat_axis`, `coords_duplicate_points`.

Counts are exact (for example `too_many_cells` counts the excess, `genes_duplicate` counts every row involved in a duplicate). The demo injects one defect at a time into a clean synthetic submission and checks that the expected code appears with the expected count.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/io/081-submission-array-validator/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "shape": [
        400,
        60
      ],
      "clean": {
        "ok": true,
        "codes": []
      },
      "variants": [
        {
          "variant": "nan_values",
          "expected_code": "x_nan",
          "raised": "x_nan",
          "count_ok": true,
          "ok": false
        },
        {
          "variant": "negative_value",
          "expected_code": "x_negative",
          "raised": "x_negative",
          "count_ok": true,
          "ok": false
        },
        {
          "variant": "duplicate_gene",
          "expected_code": "genes_duplicate",
          "raised": "genes_duplicate",
          "count_ok": true,
          "ok": false
        },
        {
          "variant": "gene_list_short",
          "expected_code": "genes_len_mismatch",
          "raised": "genes_len_mismatch",
          "count_ok": true,
          "ok": false
        },
        {
          "variant": "zero_cell",
          "expected_code": "cells_all_zero",
          "raised": "cells_all_zero,genes_all_zero",
          "count_ok": true,
          "ok": true
        },
        {
          "variant": "flat_z",
          "expected_code": "coords_flat_axis",
          "raised": "coords_flat_axis",
          "count_ok": true,
          "ok": true
        },
        {
          "variant": "coords_2d",
          "expected_code": "coords_bad_shape",
          "raised": "coords_bad_shape",
          "count_ok": true,
          "ok": false
        },
        {
          "variant": "duplicate_cell_id",
          "expected_code": "cells_duplicate_id",
          "raised": "cells_duplicate_id",
          "count_ok": true,
          "ok": false
        },
        {
          "variant": "object_dtype",
          "expected_code": "x_bad_dtype",
          "raised": "x_bad_dtype",
          "count_ok": true,
          "ok": false
        }
      ],
      "all_detected": true
    }

## Reading the result
- The clean 400 x 60 submission has `ok: true` and an empty `codes` list.
- Each of the nine corrupted variants raises its expected code with the expected count (`count_ok: true` everywhere, `all_detected: true`).
- Errors flip `ok` to false (`nan_values`, `negative_value`, `duplicate_gene`, `gene_list_short`, `coords_2d`, `duplicate_cell_id`, `object_dtype`). Warnings do not: `zero_cell` and `flat_z` stay `ok: true`, so a pipeline that only checks `ok` would let them through. Decide per project whether warnings should block.
- `zero_cell` also raises `genes_all_zero`. That is a side effect of the demo data (the cell I zeroed held the only nonzero entry of one gene), and it shows that one defect can trigger two codes.

## Use it on your own predictions
Read the h5ad with anndata (not a dependency of this repo) and pass plain arrays:

    import anndata as ad, numpy as np
    from tool import validate_arrays
    a = ad.read_h5ad("prediction.h5ad")
    X = a.X.toarray() if hasattr(a.X, "toarray") else np.asarray(a.X)
    rep = validate_arrays(X, a.var_names, a.obs_names, a.obsm["spatial_3D"],
                          max_cells=LIMIT, expected_n_genes=PANEL_SIZE)
    assert rep["ok"], rep["issues"]

Signature: `validate_arrays(X, genes, cells=None, coords=None, *, max_cells=None, require_nonneg=True, coord_dim=3, expected_n_genes=None)`. Take `LIMIT`, the panel size, the coordinate key and whether negative values are allowed from the official rules page for the task; the numbers in this demo are placeholders.

## Limits
- It checks structure, not meaning. A matrix that is the right shape but biologically wrong passes.
- It does not read h5ad files, check `.obs` columns, or know the official limits; it does not replace the organisers' upload check.
- Dense arrays only: a very large matrix has to be densified or checked in chunks (see the chunked statistics item).
- `genes_constant_nonzero` and `coords_duplicate_points` are heuristics for suspicious files, not errors by themselves.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
