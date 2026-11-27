# Toolkit 194 — Planning memory and compute before you run

**Area:** onboarding · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

A newcomer's laptop usually fails on the third step, not the first: the dense matrix loads, PCA is slow but fine, and then an all-pairs distance matrix asks for more memory than the machine has. This planning sheet computes memory and an operation count for the usual steps before you run them, flags what will not fit, and gives the largest chunk or subsample that does.

## Why it matters for the next edition
Spatial tasks involve tens of thousands of cells and up to whole-embryo sizes; scRNA references can be larger. Neighbourhood statistics, kernel metrics and kNN baselines all scale with the square of the cell count. Planning first avoids crashed sessions and lets you choose chunk sizes and validation subsamples on purpose.

## What the tool does
For a scenario (cells n, genes g, PCs d, validation cells m, memory budget, throughput):
- dense matrix: `n g × 4` bytes (float32);
- PCA: memory `n g × 8 + g² × 8`, operations ≈ `2 n g² + 10 g³` (covariance plus eigendecomposition);
- all-pairs distances in PC space: memory `n² × 8`, operations ≈ `2 n² d`;
- kernel metric on a validation subsample with three m × m blocks (XX, YY, XY): `3 m² × 8` bytes;
- largest kNN row chunk with an r × n block in a quarter of the budget: `r = floor(budget / (8 n))`;
- largest kernel subsample with three m × m blocks in a quarter of the budget: `m = floor(sqrt(budget / 24))`.

Times assume 2 × 10⁹ useful operations per second unless you pass `--measure`, which times a matmul on your machine (not deterministic). The tool also checks that a chunked nearest-neighbour pass equals the all-at-once one. GB here means 1024³ bytes.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/onboarding/194-compute-budget-planning/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "plans": [
        {
          "scenario": {
            "cells": 30000,
            "genes": 500,
            "pcs": 30,
            "validation_cells": 5000,
            "memory_budget_GB": 8.0,
            "assumed_flops_per_s": 2000000000.0
          },
          "steps": [
            {
              "step": "dense float32 matrix",
              "memory_GB": 0.056,
              "fits": true,
              "est_seconds": 0.0
            },
            {
              "step": "PCA on the full matrix",
              "memory_GB": 0.114,
              "fits": true,
              "est_seconds": 8.1
            },
            {
              "step": "all-pairs distances in PCA space (kNN)",
              "memory_GB": 6.706,
              "fits": true,
              "est_seconds": 27.0
            },
            {
              "step": "kernel metric on validation subsample (3 blocks)",
              "memory_GB": 0.559,
              "fits": true,
              "est_seconds": 2.2
            }
          ],
          "largest_knn_row_chunk": 8947,
          "largest_kernel_subsample": 9459
        },
        {
          "scenario": {
            "cells": 150000,
            "genes": 2000,
            "pcs": 50,
            "validation_cells": 10000,
            "memory_budget_GB": 8.0,
            "assumed_flops_per_s": 2000000000.0
          },
          "steps": [
            {
              "step": "dense float32 matrix",
              "memory_GB": 1.118,
              "fits": true,
              "est_seconds": 0.0
            },
            {
              "step": "PCA on the full matrix",
              "memory_GB": 2.265,
              "fits": true,
              "est_seconds": 640.0
            },
            {
              "step": "all-pairs distances in PCA space (kNN)",
              "memory_GB": 167.638,
              "fits": false,
              "est_seconds": 1125.0
            },
            {
              "step": "kernel metric on validation subsample (3 blocks)",
              "memory_GB": 2.235,
              "fits": true,
              "est_seconds": 15.0
            }
          ],
          "largest_knn_row_chunk": 1789,
          "largest_kernel_subsample": 9459
        }
      ],
      "chunked_nn_equals_full": true,
      "note": "scenario sizes are illustrative; throughput is assumed"
    }

## Reading the result
- **30,000 cells × 500 genes**: the dense matrix is 0.056 GB and PCA about 8.1 s. All-pairs distances need 6.706 GB, which fits an 8 GB budget on paper but leaves almost nothing for anything else, so chunk anyway. A 5000-cell kernel metric needs 0.559 GB.
- **150,000 cells × 2000 genes**: the dense matrix is 1.118 GB and PCA about 640 s, but all-pairs distances need 167.638 GB and do not fit. Process at most 1789 rows per chunk to stay within 2 GB. A kernel metric fits up to 9459 validation cells.
- `chunked_nn_equals_full: true`: chunking changes memory, not the answer.

## Use it on your own predictions
    python3 future-edition/onboarding/194-compute-budget-planning/tool.py --seed 7 --measure   # your machine's throughput

    from tool import plan, chunked_nn_sqdist
    plan(n_cells, n_genes, pcs=30, val_cells=5000, mem_gb=16, flops_per_s=5e9)
    d2 = chunked_nn_sqdist(A, B, chunk=2000)   # nearest-neighbour squared distances, A to B

## Limits
- Operation counts are rough; real speed depends on BLAS, memory bandwidth, threads and Python overhead.
- Libraries often make temporary copies, so peak memory can be two to three times the estimate.
- Sparse matrices, approximate nearest neighbours and randomised PCA change the picture and are not modelled.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
