# Toolkit 182 — A glossary of challenge terms, each with a runnable demo

**Area:** onboarding · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

Newcomers meet a lot of vocabulary at once: library size, gene panel, pseudobulk, split-half ceiling, conditional knockout. A definition alone is easy to misread. This glossary gives each of 14 terms a plain definition, a few lines of NumPy that show it on synthetic data, and a check of the property the definition claims.

## Why it matters for the next edition
The challenge spans scRNA counts, 3D spatial cell tables and perturbations, so participants come from different fields and use the same words differently. A shared, executable glossary removes some of that ambiguity. Where the official site or veckit defines a term, that definition wins.

## What the tool does
`GLOSSARY` is a list of `(term, definition, demo, check)`. `run(seed)` runs every demo on its own seeded generator and reports whether its property holds. Examples:
- **library size**: total counts per cell; the demo shows the max/min spread across cells.
- **normalisation (CPM, log1p)**: `cpm = 1e6 * x / sum(x)`, then `log(1 + cpm)`; checks rows sum to 1e6 and zeros stay zero.
- **gene panel**: what share of expected counts a 500-gene subset of 2000 genes carries.
- **split-half ceiling**: two halves of the same sample are not at distance zero.
- **floor / skill score**: a linear map with the floor at 50 and the ceiling at 100 (illustrative).
- **kNN neighbourhood**: same-type neighbours in space versus after shuffling labels.
- **conditional knockout**: recombination only inside the Cre lineage.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/onboarding/182-glossary-with-code/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_terms": 14,
      "all_properties_hold": true,
      "glossary": [
        {
          "term": "counts matrix",
          "definition": "Cells x genes table of non-negative integer molecule counts (UMIs for scRNA, decoded spots for MERFISH).",
          "demo": {
            "shape": [
              200,
              50
            ],
            "dtype_kind": "i",
            "fraction_zero": 0.4023
          },
          "property_holds": true
        },
        {
          "term": "library size",
          "definition": "Total counts in one cell. It varies between cells for technical reasons (capture, sequencing depth) and biological ones (cell size), so raw counts are not directly comparable.",
          "demo": {
            "min": 22,
            "median": 74.0,
            "max": 251,
            "max_over_min": 11.4091
          },
          "property_holds": true
        },
        {
          "term": "normalisation (CPM, log1p)",
          "definition": "Divide by library size and rescale (counts per million), then log(1+x) to tame the long right tail.",
          "demo": {
            "cpm_row_sums_all_1e6": true,
            "log1p_of_zero_is_zero": true,
            "log1p_monotone": true
          },
          "property_holds": true
        },
        {
          "term": "gene panel",
          "definition": "The fixed list of genes an assay measures. Imaging methods such as MERFISH measure a few hundred chosen genes, not the whole transcriptome.",
          "demo": {
            "transcriptome_genes": 2000,
            "panel_genes": 500,
            "share_of_expected_counts_in_panel": 0.2325
          },
          "property_holds": true
        },
        {
          "term": "cell-type composition",
          "definition": "Fraction of cells in each cell type. Fractions sum to 1.",
          "demo": {
            "fractions": [
              0.51,
              0.2967,
              0.1367,
              0.0567
            ],
            "sum": 1.0
          },
          "property_holds": true
        },
        {
          "term": "pseudobulk",
          "definition": "Sum (or average) counts over all cells of a group, giving one profile per group or sample.",
          "demo": {
            "pseudobulk_shape": [
              3,
              50
            ],
            "total_preserved": true
          },
          "property_holds": true
        },
        {
          "term": "log fold change",
          "definition": "log2 of the ratio of two group means, usually with a pseudocount. Positive means higher in the first group.",
          "demo": {
            "mean_A": 19.67,
            "mean_B": 9.93,
            "log2FC_A_vs_B": 0.9192,
            "positive_means_higher_in_A": true
          },
          "property_holds": true
        },
        {
          "term": "embryonic day (E-day)",
          "definition": "Mouse developmental age in days post coitum, conventionally counted from the day a mating plug is seen (often taken as E0.5). Fractional labels such as E8.25 are quarter-day steps; embryos with the same label still differ in true developmental age.",
          "demo": {
            "stages": [
              7.5,
              7.75,
              8.0,
              8.25,
              8.5
            ],
            "gap_hours": [
              6.0,
              6.0,
              6.0,
              6.0
            ]
          },
          "property_holds": true
        },
        {
          "term": "interpolation vs extrapolation",
          "definition": "Predicting a stage between training stages vs beyond the last (or before the first) one.",
          "demo": {
            "7.75": "interpolation",
            "8.75": "extrapolation"
          },
          "property_holds": true
        },
        {
          "term": "split-half ceiling",
          "definition": "The score obtained by comparing two random halves of the truth: a noise level that a prediction is measured against, not a hard maximum.",
          "demo": {
            "half_vs_half": 0.3285,
            "shifted_vs_half": 0.8953,
            "half_split_is_not_zero": true
          },
          "property_holds": true
        },
        {
          "term": "floor / skill score",
          "definition": "A reference baseline mapped to 50 and the split-half ceiling mapped to 100 (linear in between in this demo).",
          "demo": {
            "skill_at_floor": 50.0,
            "skill_at_ceiling": 100.0,
            "skill_halfway": 75.0
          },
          "property_holds": true
        },
        {
          "term": "kNN neighbourhood",
          "definition": "The k nearest cells in space; used to describe local tissue composition.",
          "demo": {
            "same_type_neighbours_spatial": 0.904,
            "same_type_neighbours_shuffled": 0.521
          },
          "property_holds": true
        },
        {
          "term": "conditional knockout",
          "definition": "A gene deleted only in cells of a chosen lineage, typically via Cre recombinase acting on loxP-flanked (floxed) DNA.",
          "demo": {
            "lineage_fraction": 0.322,
            "recombined_fraction_of_all": 0.295,
            "recombined_only_inside_lineage": true
          },
          "property_holds": true
        },
        {
          "term": "spatial transcriptomics cell table",
          "definition": "Expression matrix plus a cells x 3 coordinate array (x, y, z) in a stated length unit.",
          "demo": {
            "expression_shape": [
              500,
              500
            ],
            "coordinate_shape": [
              500,
              3
            ],
            "median_counts_per_cell": 149.0
          },
          "property_holds": true
        }
      ]
    }

## Reading the result
- All 14 properties hold (`all_properties_hold: true`).
- **library size**: cells range from 22 to 251 counts, an 11.4-fold spread from depth alone. That is why raw counts are not compared directly.
- **gene panel**: 500 of 2000 genes (25%) carry 23.25% of the expected counts. A panel measures a chosen slice of the transcriptome, not a scaled-down copy of it.
- **split-half ceiling**: half against half gives 0.3285, a shifted sample 0.8953. The ceiling is a noise level, not zero.
- **kNN neighbourhood**: 0.904 of spatial neighbours share a type, against 0.521 after shuffling. Spatial structure is visible to neighbourhood statistics.
- **E-day**: quarter-day labels are 6 hours apart.

## Use it on your own predictions
Import a demo to see a term in action, or add your own entry:

    from tool import GLOSSARY, run
    GLOSSARY.append(("my term", "plain definition ...", my_demo, lambda r: r["ok"]))
    run(7)
Each demo takes a `np.random.Generator` and returns a JSON-safe dict.

## Limits
- Definitions are general-purpose and short; they do not replace the official definitions.
- The skill-score demo uses a simple linear map for illustration; check veckit for how scores are actually computed.
- The demos are minimal and do not cover edge cases (for example empty cells in normalisation).

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
