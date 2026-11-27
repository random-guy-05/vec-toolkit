# Toolkit 083 — Mapping messy gene identifiers onto a target panel with an auditable rule per name

**Area:** Submission tooling and data hygiene · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Gene names arrive in several damaged forms: Ensembl IDs with a version suffix, spreadsheet-converted dates, upper-cased symbols, and old aliases. This item maps each input name to a panel gene with a named rule, and refuses to guess when two panel genes (or two inputs) compete for the same target.

## Why it matters for the next edition
A name that fails to match is dropped or zero-filled downstream, so it is scored as an unmeasured gene. A name that matches the wrong gene is worse: it injects a plausible but wrong column. Per-gene and per-cell metrics both depend on the panel being mapped correctly, and the failure is invisible in the file shape. A per-name rule log lets a participant or an organiser see exactly what was changed.

## What the tool does
`normalise_names(names, panel, aliases=None)` tries, in order, and records the first rule that fires:

1. `exact` match to the panel.
2. `ensembl_version`: `ENSMUSG00000000001.7` becomes `ENSMUSG00000000001`.
3. `alias`: a user-supplied table `{old: panel_name}`.
4. `excel_date`: `7-Sep` or `Sep-07` maps to a stem such as `Septin7`, only if exactly one panel gene fits.
5. `case`: case-insensitive match, only if exactly one panel gene fits.

If several panel genes fit, the rule is `ambiguous` and nothing is mapped. If two inputs land on the same panel gene, an exact match keeps it and the others become `collision` (unmapped); with no exact match, all of them are unmapped. The month-to-stem table is a short list of examples, not a nomenclature database.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/io/083-gene-symbol-normalise/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_panel": 65,
      "rule_counts": {
        "alias": 9,
        "ambiguous": 2,
        "case": 11,
        "exact": 40,
        "excel_date": 3
      },
      "correct": 63,
      "wrong": 0,
      "unresolved": 2,
      "ambiguous": [
        {
          "input": "1-Mar",
          "mapped": null,
          "rule": "ambiguous",
          "candidates": [
            "Marc1",
            "March1"
          ]
        },
        {
          "input": "1-Mar",
          "mapped": null,
          "rule": "ambiguous",
          "candidates": [
            "Marc1",
            "March1"
          ]
        }
      ],
      "ensembl_rule_counts": {
        "ensembl_version": 5
      },
      "collision_example": [
        {
          "input": "Abce3",
          "mapped": "Abce3",
          "rule": "exact"
        },
        {
          "input": "ABCE3",
          "mapped": null,
          "rule": "collision",
          "collides_with": "Abce3"
        }
      ]
    }

## Reading the result
- The synthetic panel has 65 names. 40 are exact, 11 are fixed by case, 9 by alias and 3 by the date rule. 63 map correctly and `wrong` is 0.
- The two unresolved names are both `1-Mar`. Two panel genes (`Marc1`, `March1`) could have produced it, so the tool lists both as `candidates` and maps neither. Returning `wrong: 0` here is the point: a rule that picked one would be right half the time.
- The five Ensembl IDs with version suffixes all map (`ensembl_version: 5`).
- In `collision_example`, `Abce3` and `ABCE3` both want `Abce3`. The exact one keeps it and the other is unmapped with `collides_with` set. Two columns cannot both be that gene.

## Use it on your own predictions
    import anndata as ad
    from tool import normalise_names
    a = ad.read_h5ad("prediction.h5ad")
    mapped, rep = normalise_names(list(a.var_names), panel_genes, aliases=my_aliases)
    print(rep["rule_counts"], rep["n_unresolved"], rep["panel_not_covered"])

Keep `rep["per_name"]` with your run notes. Use `mapped` to rename columns, then align them to the panel (see the gene panel item). Names with `None` need a human decision. Check the official rules page and the task panel file for which identifier type is expected.

## Limits
- It does not know current gene nomenclature. The alias table and the month-to-stem map are inputs you must check against an up-to-date source.
- It maps names, not values: it cannot tell that two different names are the same gene unless you say so.
- Whitespace and Unicode look-alikes are not handled here (see the string hygiene item).
- Case matching can be wrong for genes whose symbols differ only by case; the tool reports those as ambiguous instead of choosing.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
