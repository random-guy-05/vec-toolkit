# Toolkit 097 — A self-describing .npz bundle for predictions, with an embedded schema and checksums

**Area:** Submission tooling and data hygiene · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

When a NumPy-only pipeline hands a prediction to whoever writes the final h5ad, the arrays travel without their context: units, stage, value state, which array belongs to which. This item writes arrays and an embedded JSON schema into one `.npz`, and verifies shapes, dtypes and content hashes on reading.

## Why it matters for the next edition
Hand-offs between people or scripts are where a gene list gets truncated, coordinates lose their unit, or a stale array is paired with new names. A bundle that carries its own checks makes those failures visible at the point of conversion. The final file is still an h5ad; check the official rules page for what it must contain.

## What the tool does
- `write_bundle(path, arrays, meta=None)` stores each array, and a schema holding for every array its shape, dtype and a SHA-256 of `dtype|shape|bytes`, plus free-form `meta` (task, stage, units, value state). Object-dtype arrays are refused, since they need pickle to load; convert strings with `np.asarray(x, dtype=str)`.
- `read_bundle(path)` loads with `allow_pickle=False` and returns `(arrays, schema, issues)`. Issues are listed for a missing schema, unknown format, missing or unlisted arrays, and shape, dtype or hash mismatch.
- `cross_checks(arrays)` enforces: `cell_ids` length equals the rows of `X`, `gene_names` length equals the columns, `spatial_3D` is `(n, 3)`, and ids and names are unique.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/io/097-npz-bundle-schema/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "roundtrip": {
        "issues": [],
        "exact": true,
        "meta": {
          "coord_unit": "um",
          "stage": "E8.25",
          "task": "synthetic-spatial",
          "value_state": "raw_counts"
        },
        "file_bytes": 19685,
        "raw_bytes": 98640
      },
      "tampered_issues": [
        "X: content hash mismatch"
      ],
      "short_cell_ids_issues": [
        "cell_ids length 499 != X rows 500"
      ],
      "2d_coords_issues": [
        "spatial_3D shape (500, 2) != (500, 3)"
      ],
      "object_dtype": "refused: gene_names: object dtype needs pickle to load; convert strings with np.asarray(x, dtype=str)"
    }

## Reading the result
- A 500 x 40 bundle round-trips exactly with no issues, and the metadata (stage, unit, value state, task) comes back. The file is 19,685 bytes against 98,640 raw bytes.
- Changing a single entry of `X` while keeping the old schema produces exactly one issue: `X: content hash mismatch`.
- A `cell_ids` array one element short is reported as `cell_ids length 499 != X rows 500`, and a 2-column coordinate array as `spatial_3D shape (500, 2) != (500, 3)`.
- Writing an object-dtype gene name array is refused at write time with the advice to convert to a string dtype.

## Use it on your own predictions
    import anndata as ad, numpy as np
    from tool import write_bundle, read_bundle
    a = ad.read_h5ad("prediction.h5ad")
    X = a.X.toarray() if hasattr(a.X, "toarray") else np.asarray(a.X)
    write_bundle("pred.npz",
                 {"X": X, "gene_names": np.asarray(a.var_names, dtype=str),
                  "cell_ids": np.asarray(a.obs_names, dtype=str), "spatial_3D": a.obsm["spatial_3D"]},
                 meta={"stage": "E8.25", "coord_unit": "um", "value_state": "raw_counts"})
    arrays, schema, issues = read_bundle("pred.npz")

Your own meta keys are free-form; use the names and units the task description uses.

## Limits
- A SHA-256 over content detects accidental change and mismatch with the schema. It is not a signature: anyone who edits both the array and the schema passes.
- Only the keys `X`, `cell_ids`, `gene_names` and `spatial_3D` have cross-checks. Other arrays are verified for integrity only.
- This is a hand-off format, not a replacement for the h5ad; it does not store sparse matrices, `.obs` tables or layers.
- Meta is stored as is and not validated.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
