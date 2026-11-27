# Toolkit 088 — Checking the structure of a CSR sparse matrix before it is written to an h5ad

**Area:** Submission tooling and data hygiene · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Expression matrices in h5ad files are often stored sparse as three arrays (`data`, `indices`, `indptr`) plus a shape. Unsorted indices, duplicate entries, explicit zeros, a CSC matrix read as CSR, or int32 overflow can sit in a file without any error, and then a downstream reader disagrees about what the matrix is. This item is a small CSR implementation and a structural validator that names each defect.

## Why it matters for the next edition
Prediction files of tens of thousands of cells by hundreds of genes are written sparse to save space. A file whose sparse structure is odd (duplicates summed by one reader and ignored by another, or a transposed layout) can load as a different matrix in different tools. Checking the three arrays directly removes that ambiguity. See also the official rules page for the formats the upload accepts.

## What the tool does
- `check_csr(data, indices, indptr, shape)` returns a list of issues (empty means valid and canonical). Errors: `indptr_length` (with a hint when the length equals `n_cols + 1`, the CSC-read-as-CSR signature), `indptr_start`, `indptr_decreasing`, `nnz_mismatch`, `index_out_of_range`, `nonfinite_data`, `index_dtype_overflow`. Warnings: `unsorted_indices`, `duplicate_entries`, `explicit_zeros`.
- `canonicalise(...)` sorts indices, sums duplicates and drops explicit zeros.
- `csr_from_dense`, `csr_to_dense` (duplicates summed), `csr_row_sums`, `csr_matvec` and `index_dtype_needed(nnz, n_cols)` support the checks. Each of these is a small reference version; use scipy.sparse for production work.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/io/088-csr-structure-check/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "shape": [
        300,
        120
      ],
      "nnz": 3362,
      "density": 0.0933889,
      "roundtrip_exact": true,
      "row_sums_match": true,
      "matvec_match": true,
      "clean_issues": [],
      "bytes_dense": 144000,
      "bytes_csr": 28100,
      "index_dtype_for_3e9_nnz": "int64",
      "corruptions": [
        {
          "case": "unsorted",
          "expected": "unsorted_indices",
          "raised": "unsorted_indices",
          "canonical_valid": true,
          "canonical_equals_dense_sum": true
        },
        {
          "case": "duplicate",
          "expected": "duplicate_entries",
          "raised": "duplicate_entries",
          "canonical_valid": true,
          "canonical_equals_dense_sum": true
        },
        {
          "case": "explicit_zeros",
          "expected": "explicit_zeros",
          "raised": "explicit_zeros",
          "canonical_valid": true,
          "canonical_equals_dense_sum": true
        },
        {
          "case": "out_of_range",
          "expected": "index_out_of_range",
          "raised": "index_out_of_range"
        },
        {
          "case": "indptr_decreasing",
          "expected": "indptr_decreasing",
          "raised": "indptr_decreasing"
        },
        {
          "case": "truncated_data",
          "expected": "nnz_mismatch",
          "raised": "nnz_mismatch"
        },
        {
          "case": "nan_value",
          "expected": "nonfinite_data",
          "raised": "nonfinite_data"
        },
        {
          "case": "csc_read_as_csr",
          "expected": "indptr_length",
          "raised": "indptr_length"
        }
      ]
    }

## Reading the result
- A 300 x 120 count matrix with density 0.0934 (3362 stored values) round-trips exactly, with matching row sums and matrix-vector product, and `clean_issues` is empty. CSR takes 28,100 bytes against 144,000 dense.
- All eight corruptions raise their expected code, including `csc_read_as_csr` (`indptr_length`).
- For the three warning-level defects (`unsorted`, `duplicate`, `explicit_zeros`), `canonicalise` yields a valid matrix, and its dense form equals the dense form of the defective input (duplicates summed). Canonicalising does not change the matrix a summing reader would see.
- `index_dtype_for_3e9_nnz` is `int64`: more than 2^31 - 1 stored values cannot be indexed with int32.

## Use it on your own predictions
You need the three arrays and the shape from the h5ad:

    import anndata as ad
    from tool import check_csr
    a = ad.read_h5ad("prediction.h5ad")
    X = a.X
    if hasattr(X, "indptr") and X.format == "csr":
        print(check_csr(X.data, X.indices, X.indptr, X.shape))

Reading with anndata already builds a scipy matrix, which can repair or hide some defects. To check the file as written, read the `X/data`, `X/indices` and `X/indptr` datasets directly (for example with h5py) and pass them in, along with the shape attribute.

## Limits
- CSR only; CSC and COO are not implemented (a CSC file is detected through its `indptr` length, nothing more).
- `duplicate_entries` is flagged but readers differ on whether they sum or reject duplicates. Canonicalise before writing.
- Structure only: no checks on gene or cell names, or values beyond finiteness.
- The reference matvec and conversions are simple NumPy code for tests, and are not optimised.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
