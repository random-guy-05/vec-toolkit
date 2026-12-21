# Inspect H5AD files in R

Check the dimensions, assays, metadata and gene order of a [released dataset](https://virtualembryo.ai/challenge/data). The script reads expression values through an HDF5-backed assay and leaves the file unchanged.

## Install

```r
if (!requireNamespace("BiocManager", quietly = TRUE)) {
  install.packages("BiocManager")
}
BiocManager::install(c("zellkonverter", "HDF5Array"))
```

## Run

From the repository root, pass an H5AD file and optionally the panel for its board.

```sh
Rscript guides/r-data-tour/scripts/inspect_h5ad.R stage.h5ad T2__heart__val_interp.genes.txt
```

AnnData stores cells in rows. The R report shows genes in rows and cells in columns. The dimensions describe the same data.

An exact match requires the same genes in the same order, including repeats. The report shows duplicate counts and up to ten names from each set difference. A reversed panel can have zero missing and zero extra genes and still fail the order check.

A mismatch prints a report. An unreadable input exits with an error. Use the [official validator](https://virtualembryo.ai/challenge/evaluation) before uploading predictions.

Run `Rscript guides/r-data-tour/tests/test_panel.R` to test panel comparisons with base R.

[Reader documentation](https://bioconductor.org/packages/release/bioc/html/zellkonverter.html) · [MIT license](LICENSE)
