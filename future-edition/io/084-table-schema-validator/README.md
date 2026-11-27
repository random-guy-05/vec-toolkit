# Toolkit 084 — Validating obs/var metadata tables against a declarative schema

**Area:** Submission tooling and data hygiene · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Metadata columns in an h5ad (`obs`, `var`) fail in quieter ways than the expression matrix: stage stored as strings, "nan" as a label, a typo in a cell-type name, hours instead of days. This item checks a table against a small declarative schema and returns structured issues.

## Why it matters for the next edition
Stage labels, cell-type labels and cell ids are what temporal, spatial and perturbation tasks use to group and join cells. A stage in the wrong unit or a cell type spelled two ways changes which cells count as which group, without any error. A schema written once per task lets a participant check their own file and lets organisers publish what they expect.

## What the tool does
A table is a dict `{column: 1D array}`. A schema maps each column to `{"kind": "str"|"int"|"float"|"bool", "required", "nullable", "unique", "allowed", "min", "max", "warn_rare_below"}`. `validate_table(table, schema, name="table", allow_extra=True)` returns `{"ok", "issues"}`, where each issue has table, column, code, severity and exact count.

Codes: `ragged_columns`, `missing_column`, `wrong_kind`, `numeric_stored_as_string` (every value parses as the wanted number, so the fix is a cast), `nulls` (including string nulls such as `"nan"`, `"NA"`, `"None"`, empty), `not_unique`, `not_allowed`, `below_min`, `above_max`, `rare_categories` (warning), `unexpected_column` (warning).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/io/084-table-schema-validator/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "clean_ok": true,
      "clean_issue_codes": [],
      "defects": [
        {
          "defect": "duplicate_cell_id",
          "expected": "not_unique",
          "raised": "not_unique",
          "ok": false
        },
        {
          "defect": "stage_as_string",
          "expected": "numeric_stored_as_string",
          "raised": "numeric_stored_as_string",
          "ok": false
        },
        {
          "defect": "label_typo",
          "expected": "not_allowed",
          "raised": "not_allowed,rare_categories",
          "ok": false
        },
        {
          "defect": "float_counts_with_nan",
          "expected": "wrong_kind",
          "raised": "wrong_kind",
          "ok": false
        },
        {
          "defect": "string_nan_label",
          "expected": "nulls",
          "raised": "nulls",
          "ok": false
        },
        {
          "defect": "missing_column",
          "expected": "missing_column",
          "raised": "missing_column",
          "ok": false
        },
        {
          "defect": "stage_in_hours",
          "expected": "above_max",
          "raised": "above_max",
          "ok": false
        },
        {
          "defect": "ragged",
          "expected": "ragged_columns",
          "raised": "ragged_columns",
          "ok": false
        }
      ],
      "all_detected": true
    }

## Reading the result
- The clean synthetic `obs` and `var` tables pass with no issues.
- All eight defects are caught with their expected code (`all_detected: true`) and each makes `ok` false.
- `label_typo` (`Cardiomyocyte` instead of `cardiomyocyte`) also raises `rare_categories`, a warning: the typo makes a category with one row, which is itself a good clue.
- `stage_in_hours` is caught only because the schema sets `max: 19.0`. A schema with no range accepts any number. The units live in the schema, so write them down there.
- `float_counts_with_nan` raises `wrong_kind` because the schema says `int`. The demo does not distinguish "float because of a NaN" from "float for another reason".

## Use it on your own predictions
    import anndata as ad, numpy as np
    from tool import validate_table
    a = ad.read_h5ad("prediction.h5ad")
    obs = {c: a.obs[c].to_numpy() for c in a.obs.columns}
    obs["cell_id"] = np.asarray(a.obs_names)
    rep = validate_table(obs, MY_OBS_SCHEMA, name="obs")

Write `MY_OBS_SCHEMA` from the column names, units, allowed labels and ranges in the task description. Take the required columns and any limits from the official rules page. The `OBS_SCHEMA` in `tool.py` is an example with invented labels and a made-up stage range.

## Limits
- Per-column checks only. It does not check relations between columns (for example, that a cell type exists at a stage) or between tables.
- Categorical `.obs` columns need `.to_numpy()` first; the tool sees arrays, not pandas dtypes.
- The null-string list is fixed and English-only.
- It does not know the official schema; the demo schema is illustrative.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
