# Toolkit 082 — Aligning prediction gene columns to the required panel by name

**Area:** Submission tooling and data hygiene · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

If a prediction's gene columns are in a different order from the required panel and nothing aligns them by name, every gene is compared with the wrong gene. This item aligns by name, reports missing, extra, duplicate and near-miss names, and makes dropping or filling a missing gene an explicit, recorded choice.

## Why it matters for the next edition
Per-gene metrics treat column j as one gene. A prediction written in alphabetical order, or from a model that sorted its genes, is scored against a different gene at every position unless someone aligns it. The damage is silent: the file has the right shape. Case changes and stray whitespace in names (`RIPO4` vs `Ripo4`) are the usual reason a gene goes missing after an export.

## What the tool does
`align_to_panel(X, genes, panel, on_missing="error", fill_value=None)` builds an index `idx[k] = position of panel[k] in genes` and returns `X[:, idx]`.

- Duplicate names on either side raise `PanelError` (alignment would be ambiguous).
- Missing panel genes raise `PanelError` by default. `on_missing="drop"` returns only the present genes, in panel order. `on_missing="fill"` needs an explicit `fill_value` and lists the filled genes in the report.
- `near_miss` maps each missing panel gene to extra input names that match after `strip().casefold()`. The tool reports these but never merges them silently.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/io/082-gene-panel-align/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_cells": 500,
      "n_panel": 80,
      "positional_mean_gene_corr": 0.0233136,
      "name_aligned_mean_gene_corr": 0.864437,
      "aligned_equals_truth_order": true,
      "case_damaged": {
        "missing": [
          "Xeba15",
          "Ripo4",
          "Talo3"
        ],
        "extra": [
          "RIPO4",
          "TALO3",
          "XEBA15",
          "Extra1"
        ],
        "near_miss": {
          "Xeba15": [
            "XEBA15"
          ],
          "Ripo4": [
            "RIPO4"
          ],
          "Talo3": [
            "TALO3"
          ]
        },
        "default_raises": true,
        "drop_shape": [
          500,
          77
        ]
      }
    }

## Reading the result
- A synthetic prediction (truth plus noise) is written in alphabetical gene order. Compared by position, the mean per-gene correlation with truth is 0.0233. After name alignment it is 0.864437, and the aligned matrix equals the original order exactly (`aligned_equals_truth_order: true`).
- In the damaged case three genes were upper-cased and one extra column added. The default call raises. The report lists the three missing panel names (`Xeba15`, `Ripo4`, `Talo3`), four extra names, and pairs each missing gene with its upper-case look-alike under `near_miss`.
- `drop` gives an 500 x 77 matrix: the 80-gene panel minus the three unmatched genes. Whether to rename the near misses, fill, or drop is left to the user.

## Use it on your own predictions
    import anndata as ad
    from tool import align_to_panel
    a = ad.read_h5ad("prediction.h5ad")
    X = a.X.toarray() if hasattr(a.X, "toarray") else np.asarray(a.X)
    X2, cols, rep = align_to_panel(X, list(a.var_names), panel_genes)

`panel_genes` is the required gene list in the required order, taken from the task description or the official rules page. If the report shows near misses, fix the names upstream and rerun.

## Limits
- Exact string match only, plus the case-fold/strip hint. It does not resolve synonyms or old and new symbols (see the symbol normalisation item).
- Does not check values, only which column is which.
- "fill" with a constant is a convenience; a filled gene carries no information and will be scored as such.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
