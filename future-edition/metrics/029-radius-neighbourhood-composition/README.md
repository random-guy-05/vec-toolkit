# Toolkit 029 — Radius-neighbourhood composition: what it sees and what density changes do to it

**Area:** Metric reimplementations and their behaviour · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

A neighbourhood-composition score compares, for each cell type, what types of cells surround it. This item implements one version, shows what it detects (shuffled labels, a changed arrangement of tissue bands), and shows that it is nearly insensitive to cell density, which is useful in some settings and a blind spot in others.

This is an illustrative reimplementation; check veckit (github.com/aristoteleo/veckit) for the official definition.

## Why it matters for the next edition
In the 3D MERFISH tasks the cell-type map is a main output. A neighbourhood score is a natural way to ask whether types are next to the right types. Knowing that a prediction with 30% of the cells still scores almost the same tells a participant that this score does not reward getting cell numbers right, and that another metric has to cover that.

## What the tool does
For every cell, count the cell types among neighbours within radius `r` (excluding itself) and turn that into fractions. `C[a, b]` is the mean fraction of type `b` around cells of type `a`; each row is a distribution. Similarity is

`1 - 0.5 * sum_a w_a * L1(C_pred[a], C_truth[a])`

with `w_a` the truth's share of cells of type a. The tissue is a 1.05 x 1 x 1 slab with three bands along x, 10% random relabelling, and 800 cells. Predictions: an independent replicate, the truth's labels shuffled, bands in order 0,2,1 instead of 0,1,2, and a 30% subsample of a replicate.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/metrics/029-radius-neighbourhood-composition/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "029-radius-neighbourhood-composition",
      "seed": 7,
      "radius": 0.18,
      "truth": {
        "C": [
          [
            0.794,
            0.164,
            0.042
          ],
          [
            0.169,
            0.702,
            0.129
          ],
          [
            0.042,
            0.124,
            0.834
          ]
        ],
        "mean_neighbour_count": 15.05,
        "isolated_fraction": 0.0
      },
      "predictions": {
        "replicate": {
          "similarity": 0.9816,
          "mean_neighbour_count": 15.43,
          "isolated_fraction": 0.0
        },
        "labels_shuffled": {
          "similarity": 0.5471,
          "mean_neighbour_count": 15.05,
          "isolated_fraction": 0.0
        },
        "band_order_0_2_1": {
          "similarity": 0.8705,
          "mean_neighbour_count": 15.3,
          "isolated_fraction": 0.0
        },
        "subsampled_30pct": {
          "similarity": 0.9686,
          "mean_neighbour_count": 4.23,
          "isolated_fraction": 0.022
        }
      },
      "shuffled_rows_vs_global_composition_max_abs": 0.0148,
      "note": "illustrative reimplementation; check veckit for the official definition"
    }

## Reading the result
- The truth's matrix `C` has strong diagonals (0.794, 0.702, 0.834) because neighbours are mostly the same band type. The mean neighbour count is 15.05 and no cell is isolated.
- An independent replicate scores 0.9816, which is the practical ceiling here.
- Shuffling the labels drops the score to 0.5471. After shuffling, each row of `C` matches the global composition within 0.0148, as expected.
- Swapping the order of bands (0,2,1) gives 0.8705. This is lower than the replicate but far above the shuffled case: only cells near a band boundary change neighbours, and most cells sit inside a band, so most of the score survives a rearrangement.
- A 30% subsample scores 0.9686, only 0.013 below the replicate, while the mean neighbour count falls from 15.43 to 4.23 and 2.2% of cells have no neighbours. The score does not measure how many cells are present.

## Use it on your own predictions
    from tool import neighbour_matrix, neighbourhood_similarity
    Ct, nn_t, iso_t = neighbour_matrix(xyz_truth, labels_truth, K, radius)   # labels: int array 0..K-1
    Cp, nn_p, iso_p = neighbour_matrix(xyz_pred, labels_pred, K, radius)
    s = neighbourhood_similarity(Cp, Ct, np.bincount(labels_truth, minlength=K))

Always look at `nn_p` and `iso_p` next to the score: a very different mean neighbour count means the density differs, which the score hides. Choose a radius in the same units as your coordinates, near the typical spacing of a few cells.

## Limits
- Builds a dense n x n x 3 difference array, so memory grows as n^2; use a few thousand cells at most.
- One banded 3-type toy tissue; real tissue has many types and gradual boundaries.
- Cells with no neighbours are left out of the average, so a very sparse prediction is scored on fewer cells.
- Row weights follow the truth composition, so rare types matter little.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
