# Toolkit 095 — Checking whether predicted cells are copies or near-copies of a reference set

**Area:** Submission tooling and data hygiene · **Kind:** build · **Runtime:** ~2 s · **Dependencies:** NumPy

Sometimes you need to confirm that a pipeline did not put verbatim cells from a data source into the prediction: a source the rules exclude, or a held-out split of your own validation data. This item finds exact copies by fingerprinting rounded expression rows, and near-copies by comparing each predicted cell's distance to the reference with the reference's own nearest-neighbour spacing.

## Why it matters for the next edition
Resampling baselines legitimately reuse training cells. Pipelines that pull in extra atlases can also reuse cells by accident, and a held-out split that leaked into training makes a validation number meaningless. A self-audit before upload tells you what fraction of a file is verbatim reference material. Which sources are allowed is set by the official rules page, and the tool does not know that; it measures overlap with whichever reference you give it.

## What the tool does
`copy_check(pred, ref, decimals=3, near_factor=0.25, exact_rel_tol=1e-4)`:
- `row_fingerprints`: each row rounded to `decimals` and stored as float32 bytes (so float64 and float32 copies of the same row agree, and `-0` equals `0`).
- `exact`: the fingerprint is in the reference, or the nearest-reference distance is at most `exact_rel_tol * scale`, which catches copies whose rounding straddled a boundary.
- `scale`: the median reference-to-reference nearest-neighbour distance.
- `near`: nearest-reference distance below `near_factor * scale`, and not exact.
- `baseline_near_frac`: the same near test between two random halves of the reference. This is how often independent cells of the same biology look near, and `near_copy_excess` subtracts it.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/io/095-reference-copy-check/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "injected": {
        "exact": 0.1,
        "near": 0.05
      },
      "check": {
        "n_pred": 1500,
        "n_ref": 2000,
        "ref_nn_median": 0.865392,
        "exact_copy_frac": 0.1,
        "exact_by_hash_frac": 0.1,
        "near_copy_frac": 0.05,
        "baseline_near_frac": 0.0,
        "near_copy_excess": 0.05,
        "pred_to_ref_nn_quantiles": [
          9.74052e-08,
          1.9481e-07,
          2.25605
        ]
      },
      "exact_flags_precision": 1.0,
      "near_flags_precision": 1.0,
      "clean_subset": {
        "n_pred": 1275,
        "n_ref": 2000,
        "ref_nn_median": 0.865392,
        "exact_copy_frac": 0.0,
        "exact_by_hash_frac": 0.0,
        "near_copy_frac": 0.0,
        "baseline_near_frac": 0.0,
        "near_copy_excess": 0.0,
        "pred_to_ref_nn_quantiles": [
          1.75401,
          1.8934,
          2.32824
        ]
      }
    }

## Reading the result
- The synthetic prediction has 1500 cells: noisy cells generated from source A, plus 10% verbatim copies and 5% noisy copies of source B (the reference). The check reports `exact_copy_frac` 0.1 and `near_copy_frac` 0.05, and the flagged rows match the injected ones (precision 1.0 for both).
- `exact_by_hash_frac` is also 0.1: all injected copies were found by the fingerprint, so the distance rule was not needed here.
- `baseline_near_frac` is 0.0, so in this setup independent cells never look near, and `near_copy_excess` equals the near fraction.
- The lower quantiles of `pred_to_ref_nn_quantiles` are about 1e-7 of the reference spacing (copies); the median is 2.26 reference spacings.
- On the clean subset (the 1275 generated cells), nothing is flagged and the 1% quantile of the distance is 1.75 spacings.

## Use it on your own predictions
    import numpy as np
    from tool import copy_check
    r = copy_check(pred_X, ref_X)       # both are cells x genes on the same genes and scale
    print(r["exact_copy_frac"], r["near_copy_frac"], r["near_copy_excess"])
    rows = r["flags"]["exact"]          # row indices in pred_X

Get both matrices from h5ad files (`a.X`, converted to dense), restrict them to the same genes in the same order, and put them on the same scale first. Interpret the near fraction next to `baseline_near_frac`, never alone.

## Limits
- Only finds overlap with the reference you give it. Absence of flags does not prove a source was never used; the source may have been transformed or re-noised.
- A large near fraction can come from a low-dimensional, dense reference; judge the excess over the baseline.
- Distances are computed in the full gene space. A few high-variance genes can dominate it.
- Dense nearest-neighbour search: cost grows with `n_pred * n_ref`.
- The numbers in the demo come from a synthetic reference; the thresholds (`near_factor` 0.25) are conventions.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
