# Methods Kit 020 — Transcript spillover between neighbouring cells in imaging data: simulate and correct

**Area:** Preprocessing · **Kind:** build · **Runtime:** ~2 s · **Dependencies:** NumPy

Model transcript sharing across neighbouring segmented cells and estimate a global sharing rate from type-specific markers. Given that rate, undo the expected mixing through nonnegative least squares.

**Background** The nonnegative mixture fit uses accelerated projected gradient following Beck & Teboulle, SIAM Journal on Imaging Sciences (2009).

## Where it helps

Assess how segmentation or assignment errors could create apparently mixed expression states in imaging-based spatial assays. A boundary comparison can show whether apparent low-level co-expression concentrates near other cell types.

## How it works

Neighbour distances set symmetric contact weights W. Off-diagonal entries of M are the fitted rate times W, and each diagonal retains the remainder. Observed counts have expectation MᵀT. A marker count ratio updates the rate, and a constrained gradient iteration estimates T.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/preprocessing/020-transcript-spillover-correction/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "020-transcript-spillover-correction",
      "seed": 7,
      "cells": 576,
      "genes": 44,
      "boundary_cells": 335,
      "planted_rate": 0.03,
      "estimated_rate": 0.0299,
      "mean_share_of_transcripts_leaving_a_cell": 0.038,
      "transcripts_conserved": true,
      "true_counts": {
        "foreign_marker_fraction": 0.0,
        "cells_looking_mixed": 0.0
      },
      "observed": {
        "foreign_marker_fraction": 0.0066,
        "cells_looking_mixed": 0.056
      },
      "corrected": {
        "foreign_marker_fraction": 0.0049,
        "cells_looking_mixed": 0.009
      },
      "foreign_marker_counts_mean": {
        "boundary_cells_observed": 1.8,
        "interior_cells_observed": 0.0
      },
      "shared_gene_relative_error": {
        "observed": 0.0543,
        "corrected_estimated_rate": 0.0632,
        "corrected_true_rate": 0.0632,
        "corrected_twice_the_rate": 0.0735
      }
    }

</details>

## Reading the result

Total transcripts are conserved by the synthetic assignment process. Correcting reduces foreign-marker contamination. Shared-gene error in the reference run increases after correction, showing that recovering an expected mixture can amplify observation noise.

## Use it in your own project

Pass coordinates (cells, dimensions) to contact_weights, or use measured adjacencies where available. Give estimate_rate a cell-by-gene count array, matching weights, cell-type labels and a marker-index mapping. scipy.optimize.nnls or a sparse projected solver can handle larger fits.

## Limits

The demo assumes exclusive type markers, adequate contacts across types and a uniform mixing rate. Co-expression can be real, and smoothing, spatial segmentation and observation noise affect how interpretable the fitted correction is.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
