# Toolkit 093 — Planning the on-disk size of a prediction and the largest cell count that fits

**Area:** Submission tooling and data hygiene · **Kind:** build · **Runtime:** ~2 s · **Dependencies:** NumPy

A size limit on the upload makes the number of cells a function of gene count, density, dtype and storage layout. This item gives exact byte formulas for dense and CSR storage, the dense/CSR break-even density, a measured zlib compression ratio on a sample of your own matrix, and the largest cell count under a budget.

## Why it matters for the next edition
Gene panels differ by task (hundreds of genes for spatial panels, tens of thousands for scRNA), so the same cell count is a trivial file in one task and several gigabytes dense in another. Knowing the size before writing saves failed uploads and tells you whether sparse storage or float16 is needed. The 500 MiB budget in the demo is only illustrative; get the real limit from the official rules page.

## What the tool does
- `bytes_dense(n, g, vb) = n*g*vb`; `bytes_csr(n, nnz, vb, ib, pb) = nnz*(vb+ib) + (n+1)*pb` (value, column index and row-pointer widths in bytes).
- `breakeven_density(n, g, vb, ib, pb)`: the density where CSR equals dense, about 0.5 for float32 values and int32 indices.
- `other_bytes(...)`: coordinates, cell ids and gene names (rough averages).
- `max_cells(budget, g, density, storage, vb, ratio=1.0)`: the largest n such that `ratio * (X + coords + names) <= budget`, found by bisection, since every term is affine in n.
- `zlib_ratio(sample)`: compressed over raw size on a sample (default level 4).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/io/093-size-budget-planner/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "illustrative_budget_MiB": 500.0,
      "scenarios": [
        {
          "scenario": "scRNA_like",
          "n_cells": 30000,
          "n_genes": 32000,
          "density": 0.06,
          "breakeven_density_f32_i32": 0.499969,
          "configs": [
            {
              "config": "counts/dense/float32",
              "raw_MiB": 3663.04,
              "zlib_ratio": 0.0406776,
              "est_compressed_MiB": 149.004,
              "fits_raw": false,
              "max_cells_raw": 4093,
              "max_cells_compressed": 100673
            },
            {
              "config": "counts/csr/float32",
              "raw_MiB": 440.188,
              "zlib_ratio": 0.307822,
              "est_compressed_MiB": 135.5,
              "fits_raw": true,
              "max_cells_raw": 34078,
              "max_cells_compressed": 110746
            },
            {
              "config": "counts/csr/float16",
              "raw_MiB": 330.431,
              "zlib_ratio": 0.382137,
              "est_compressed_MiB": 126.27,
              "fits_raw": true,
              "max_cells_raw": 45406,
              "max_cells_compressed": 118858
            },
            {
              "config": "log1p_cp10k/dense/float32",
              "raw_MiB": 3663.04,
              "zlib_ratio": 0.0402599,
              "est_compressed_MiB": 147.474,
              "fits_raw": false,
              "max_cells_raw": 4093,
              "max_cells_compressed": 101717
            },
            {
              "config": "log1p_cp10k/csr/float32",
              "raw_MiB": 440.02,
              "zlib_ratio": 0.305516,
              "est_compressed_MiB": 134.433,
              "fits_raw": true,
              "max_cells_raw": 34091,
              "max_cells_compressed": 111624
            }
          ]
        },
        {
          "scenario": "panel_like",
          "n_cells": 60000,
          "n_genes": 500,
          "density": 0.35,
          "breakeven_density_f32_i32": 0.498,
          "configs": [
            {
              "config": "counts/dense/float32",
              "raw_MiB": 115.818,
              "zlib_ratio": 0.13195,
              "est_compressed_MiB": 15.2822,
              "fits_raw": true,
              "max_cells_raw": 259033,
              "max_cells_compressed": 1963132
            },
            {
              "config": "counts/csr/float32",
              "raw_MiB": 82.534,
              "zlib_ratio": 0.243356,
              "est_compressed_MiB": 20.0852,
              "fits_raw": true,
              "max_cells_raw": 363500,
              "max_cells_compressed": 1493706
            },
            {
              "config": "counts/csr/float16",
              "raw_MiB": 62.3592,
              "zlib_ratio": 0.299464,
              "est_compressed_MiB": 18.6743,
              "fits_raw": true,
              "max_cells_raw": 481109,
              "max_cells_compressed": 1606576
            },
            {
              "config": "log1p_cp10k/dense/float32",
              "raw_MiB": 115.818,
              "zlib_ratio": 0.144375,
              "est_compressed_MiB": 16.7212,
              "fits_raw": true,
              "max_cells_raw": 259033,
              "max_cells_compressed": 1794183
            },
            {
              "config": "log1p_cp10k/csr/float32",
              "raw_MiB": 82.0305,
              "zlib_ratio": 0.267174,
              "est_compressed_MiB": 21.9164,
              "fits_raw": true,
              "max_cells_raw": 365731,
              "max_cells_compressed": 1368896
            }
          ]
        }
      ],
      "note": "compressed sizes are estimates from zlib on a sample; HDF5 chunking/filters differ"
    }

## Reading the result
- Break-even density is 0.499969 for the 30,000 x 32,000 scenario and 0.498 for the 500-gene panel: below about half density, CSR is smaller than dense.
- scRNA-like (30,000 cells, 32,000 genes, 6% dense): dense float32 is 3663 MiB raw and does not fit 500 MiB (at most 4093 cells uncompressed). CSR float32 is 440.188 MiB and fits (up to 34,078 cells); CSR float16 is 330.431 MiB (45,406 cells).
- Compression changes the ranking: a dense matrix of mostly zeros compresses to 0.0407 of its size (est. 149 MiB), close to CSR's 135.5 MiB estimate.
- Panel-like (60,000 cells, 500 genes, 35% dense): everything fits raw (115.818 MiB dense float32), and the choices matter little for a 500 MiB limit.
- The compressed numbers are estimates from a 200-row sample. Whether the limit applies to the compressed file or to the in-memory size is a rules question.

## Use it on your own predictions
    from tool import max_cells, zlib_ratio, x_bytes, other_bytes
    density = float((X != 0).mean())
    ratio = zlib_ratio(X[:200].astype("float32"))
    n_max = max_cells(LIMIT_BYTES, X.shape[1], density, "csr", 4, ratio=ratio)

`X` is the dense array from `a.X` (see the validator item for how to get it from an h5ad). Replace `LIMIT_BYTES` with the number in the official rules and, if the limit is on the compressed file, keep `ratio`; otherwise leave it at 1.0.

## Limits
- zlib on a sample is not what an h5ad writer does. HDF5 chunking, shuffle filters, gzip level and metadata overhead all change the number. Write a real file for a final check.
- The dense compression ratio is measured on the first 60 rows of a 200-row sample, and the CSR ratio ignores the row pointers. Both are rough.
- Names, ids and coordinates use rough average lengths; `.obs` columns are not counted.
- The demo budget and scenarios are invented.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
