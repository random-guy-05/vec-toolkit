# Toolkit 100 — One-command pre-submission checklist built from the other io items

**Area:** Submission tooling and data hygiene · **Kind:** build · **Runtime:** ~3 s · **Dependencies:** NumPy

Seven small checks cover most avoidable file problems: array validity, gene panel order, expression state, coordinate unit, row alignment, duplicates and size. This item runs them together on your arrays and returns a pass, warn or fail row for each. Nothing is uploaded anywhere.

## Why it matters for the next edition
A checklist is only used if it takes one call. This wires together items 081, 082, 089, 090, 091, 093 and 098, so a participant can run it on every candidate file before upload and compare runs. It runs locally, on arrays, with no network.

## What the tool does
`run_checklist(X, genes, cells, coords, panel, *, max_cells=None, byte_budget=None, expected_states=None, expected_unit="um", dup_warn_frac=0.01, root=None)` returns a list of `{"check", "status", "detail"}` rows:

| check | uses | fails when |
|---|---|---|
| `arrays` | 081 | any error-level issue (stops the rest: `remaining: skipped`) |
| `gene_panel` | 082 | missing or duplicate genes (warns if only the order differs) |
| `expression_state` | 090 | warns if the detected state is not in `expected_states` |
| `coord_units` | 089 | no plausible unit or a unit other than `expected_unit` |
| `row_alignment` | 098 | warns if no spatial coherence is found |
| `duplicates` | 091 | warns if repeated rows exceed `dup_warn_frac` of cells |
| `size` | 093 | the smaller of dense or CSR estimate exceeds `byte_budget` |

`overall(rows)` is `fail` if any row fails, `warn` for warnings, unavailable or skipped checks, otherwise `pass`. Sibling items are located by id prefix; a missing one gives `unavailable` rather than an error.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/io/100-submission-checklist/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "clean": {
        "overall": "pass",
        "rows": [
          {
            "check": "arrays",
            "status": "pass",
            "detail": "ok"
          },
          {
            "check": "gene_panel",
            "status": "pass",
            "detail": "identical order"
          },
          {
            "check": "expression_state",
            "status": "pass",
            "detail": "detected raw_counts"
          },
          {
            "check": "coord_units",
            "status": "pass",
            "detail": "best um (unambiguous), median NN 9.307"
          },
          {
            "check": "row_alignment",
            "status": "pass",
            "detail": "neighbour ratio 0.488 (z -175.3); warn = no spatial coherence found"
          },
          {
            "check": "duplicates",
            "status": "pass",
            "detail": "0 repeated expression rows, 0 repeated coordinates"
          },
          {
            "check": "size",
            "status": "pass",
            "detail": "uncompressed estimate 0.3 MiB vs budget 50.0 MiB"
          }
        ]
      },
      "broken": {
        "overall": "fail",
        "rows": [
          {
            "check": "arrays",
            "status": "pass",
            "detail": "ok"
          },
          {
            "check": "gene_panel",
            "status": "fail",
            "detail": "missing 3, near-misses 3, duplicates 0"
          },
          {
            "check": "expression_state",
            "status": "pass",
            "detail": "detected raw_counts"
          },
          {
            "check": "coord_units",
            "status": "fail",
            "detail": "best mm (unambiguous), median NN 0.009307"
          },
          {
            "check": "row_alignment",
            "status": "warn",
            "detail": "neighbour ratio 0.998 (z -0.1); warn = no spatial coherence found"
          },
          {
            "check": "duplicates",
            "status": "pass",
            "detail": "0 repeated expression rows, 0 repeated coordinates"
          },
          {
            "check": "size",
            "status": "pass",
            "detail": "uncompressed estimate 0.3 MiB vs budget 50.0 MiB"
          }
        ]
      },
      "nan_case": {
        "overall": "fail",
        "rows": [
          {
            "check": "arrays",
            "status": "fail",
            "detail": "x_nan(1)"
          },
          {
            "check": "remaining",
            "status": "skipped",
            "detail": "fix array errors first"
          }
        ]
      }
    }

## Reading the result
- The clean synthetic file (1500 cells, 40 genes) passes all seven checks: identical gene order, `raw_counts`, unit `um` with median NN 9.307, neighbour ratio 0.488, no duplicates, and 0.3 MiB against a 50 MiB budget.
- The broken file has three mistakes at once: three upper-cased gene names, coordinates in mm, and rows shuffled. The checklist fails on `gene_panel` (3 missing, 3 near misses) and `coord_units` (best unit `mm`, median NN 0.009307), and warns on `row_alignment` (ratio 0.998, z -0.1). Overall: `fail`.
- The `arrays` check passes for the broken file: shapes, names and values are all legal. The mistakes are only visible to the more specific checks.
- With one NaN in `X`, the `arrays` check fails (`x_nan(1)`) and the remaining checks are skipped, since they assume finite arrays.

## Use it on your own predictions
    import anndata as ad, numpy as np
    from tool import run_checklist, overall
    a = ad.read_h5ad("prediction.h5ad")
    X = a.X.toarray() if hasattr(a.X, "toarray") else np.asarray(a.X)
    rows = run_checklist(X, list(a.var_names), list(a.obs_names), a.obsm["spatial_3D"], panel_genes,
                         max_cells=CELL_LIMIT, byte_budget=BYTE_LIMIT, expected_states={"raw_counts"})
    print(overall(rows)); [print(r) for r in rows]

Take `CELL_LIMIT`, `BYTE_LIMIT`, the panel, the unit and the expected value state from the task description and the official rules page. The demo's limits are invented.

## Limits
- It reports only what the sibling checks can see; a pass is not a guarantee the upload will be accepted, and it does not know the official validator.
- `row_alignment` is a warning rather than a failure because a weak spatial model also looks incoherent; the check has a known blind spot for position-sorted rows.
- The size check is an uncompressed estimate, and ignores `.obs` columns.
- Needs sibling items 081, 082, 089, 090, 091, 093 and 098 in the same `future-edition/io/` folder.
- Dense, in-memory arrays only.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
