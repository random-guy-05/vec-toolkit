# Toolkit 191 — A marker-gene cell-type classifier, and when it fails

**Area:** onboarding · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Labelling cells by a few known marker genes is usually the first thing a newcomer does with a measured or predicted embryo. It works well with enough markers and enough counts, and fails quietly otherwise, especially for a cell type that is not in your marker list. This item implements the standard recipe and measures on synthetic data how accuracy depends on markers per type, counts per cell and the unassigned threshold.

## Why it matters for the next edition
Cell-type labels feed composition checks, per-type baselines and sanity plots for every task type. Spatial panels contain a limited set of genes, so the number of markers per type may be small, and MERFISH-style cells have few counts. A cell type that appears only at the target stage has no markers in a list built from training stages. Knowing how the classifier behaves in those cases tells you how much to trust its labels.

## What the tool does
`classify(X, markers, min_score)`:
1. normalise to 10⁴ counts per cell and take `log1p`;
2. z-score each gene across cells;
3. score each type as the mean z of its markers;
4. assign the best-scoring type, or −1 (unassigned) if the best score is below `min_score`.

The simulation has 5 known types with 5 markers each (6-fold enrichment) and one novel type with its own enriched genes, none of them in the marker list. Accuracy counts unassigned known cells as wrong.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/onboarding/191-marker-cell-type-classifier/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "accuracy_vs_markers_per_type(depth_200)": {
        "1": 0.637,
        "2": 0.727,
        "3": 0.855,
        "5": 0.921
      },
      "accuracy_vs_counts_per_cell(5_markers)": {
        "50": 0.737,
        "200": 0.949,
        "1000": 1.0
      },
      "threshold_tradeoff(5_markers,depth_200)": {
        "0.0": {
          "accuracy_known_types": 0.964,
          "unassigned_known": 0.002,
          "novel_left_unassigned": 0.156
        },
        "0.5": {
          "accuracy_known_types": 0.921,
          "unassigned_known": 0.056,
          "novel_left_unassigned": 0.77
        },
        "1.0": {
          "accuracy_known_types": 0.648,
          "unassigned_known": 0.351,
          "novel_left_unassigned": 1.0
        }
      }
    }

## Reading the result
- **Markers per type** (200 counts per cell): accuracy is 0.637 with 1 marker, 0.727 with 2, 0.855 with 3 and 0.921 with 5.
- **Counts per cell** (5 markers): 0.737 at 50 counts, 0.949 at 200, 1.0 at 1000.
- **Threshold**: with no threshold (0.0) accuracy on known types is 0.964, but only 0.156 of the novel type is left unassigned, so 84% of it is forced into a known type. At 0.5, 0.77 of the novel cells stay unassigned at the cost of 5.6% of known cells. At 1.0 every novel cell is unassigned, but 35.1% of known cells are too and accuracy falls to 0.648.
- There is no threshold that is free; choose it with the cost of each error in mind.

## Use it on your own predictions
    from tool import classify, marker_scores
    labels = classify(X, {"typeA": idx_a, "typeB": idx_b}, min_score=0.5)  # idx_*: column indices of markers
Z-scores are relative to the cells you pass in. To compare a prediction with a reference, classify them together (stack them, then split the labels) so both use the same gene scaling.

## Limits
- Synthetic markers are clean and enriched 6-fold; real markers overlap between types and vary with stage.
- No doublets, no continuous trajectories, no batch effects.
- Mean z-score is the simplest score; rank-based or likelihood-based scores behave differently.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
