#!/usr/bin/env Rscript

usage <- function() {
  cat(
    "Usage: Rscript guides/r-data-tour/scripts/inspect_h5ad.R FILE.h5ad [BOARD.genes.txt]\n",
    "Reads one local H5AD and optionally compares its ordered feature names\n",
    "with a downloaded board panel. The input file is never modified.\n",
    file = stderr()
  )
  quit(status = 2L)
}

input_path <- function(path, label) {
  if (!file.exists(path) || dir.exists(path)) {
    stop(label, " file does not exist or is not a file: ", path, call. = FALSE)
  }
  normalizePath(path, mustWork = TRUE)
}

print_names <- function(label, values) {
  text <- if (length(values)) paste(values, collapse = ", ") else "(none)"
  cat(label, ": ", text, "\n", sep = "")
}

print_count <- function(label, values) {
  cat(label, ": ", length(values), " total; ", sum(duplicated(values)),
      " duplicate name(s)\n", sep = "")
}

print_difference <- function(label, values) {
  cat(label, ": ", length(values), "\n", sep = "")
  if (length(values)) {
    preview <- paste(head(values, 10L), collapse = ", ")
    cat("  ", preview, if (length(values) > 10L) ", ..." else "", "\n", sep = "")
  }
}

compare_panel <- function(genes, path) {
  if (is.null(genes)) stop("Cannot compare the panel: the H5AD has no feature names.")
  panel <- readLines(path, warn = FALSE, encoding = "UTF-8")
  panel <- panel[nzchar(panel)]
  cat("Panel file: ", path, "\n", sep = "")
  print_count("Panel entries", panel)
  cat("Exact ordered match: ", if (identical(genes, panel)) "yes" else "no", "\n", sep = "")
  print_difference("Panel genes missing from H5AD", setdiff(panel, genes))
  print_difference("H5AD genes not in panel", setdiff(genes, panel))
}

inspect_h5ad <- function(args) {
  if (!length(args) || length(args) > 2L) usage()
  h5ad_path <- input_path(args[[1L]], "H5AD")
  if (length(args) == 2L) panel_path <- input_path(args[[2L]], "Panel")

  for (package in c("zellkonverter", "HDF5Array")) {
    if (!requireNamespace(package, quietly = TRUE)) {
      stop("Missing package '", package, "'. Install with BiocManager::install('",
           package, "')", call. = FALSE)
    }
  }

  sce <- zellkonverter::readH5AD(h5ad_path, use_hdf5 = TRUE, reader = "R", verbose = FALSE)
  cat("VEC R Data Tour\n==============\n")
  cat("File: ", h5ad_path, "\n", sep = "")
  cat("R orientation: ", nrow(sce), " features x ", ncol(sce), " cells\n", sep = "")
  print_names("Assays", SummarizedExperiment::assayNames(sce))
  print_names("Cell metadata columns", colnames(SummarizedExperiment::colData(sce)))
  print_names("Reduced-dimension names", SingleCellExperiment::reducedDimNames(sce))

  genes <- rownames(sce)
  if (is.null(genes)) {
    cat("Feature names: absent\n")
  } else {
    print_count("Feature names", genes)
  }
  if (length(args) == 2L) compare_panel(genes, panel_path)
  cat("\nThis is an inspection report, not an official validator or score.\n")
}

if (sys.nframe() == 0L) inspect_h5ad(commandArgs(trailingOnly = TRUE))
