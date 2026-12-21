source("guides/r-data-tour/scripts/inspect_h5ad.R")

report <- function(genes, panel) {
  path <- tempfile()
  on.exit(unlink(path))
  writeLines(panel, path)
  capture.output(compare_panel(genes, path))
}

genes <- c("Cdh5", "Pecam1")
stopifnot("Exact ordered match: yes" %in% report(genes, genes))
reversed <- report(genes, rev(genes))
stopifnot(
  "Exact ordered match: no" %in% reversed,
  "Panel genes missing from H5AD: 0" %in% reversed,
  "H5AD genes not in panel: 0" %in% reversed
)
duplicates <- report(genes, c("Cdh5", "", "Cldn5", "Cldn5"))
stopifnot(
  "Panel entries: 3 total; 1 duplicate name(s)" %in% duplicates,
  "Panel genes missing from H5AD: 1" %in% duplicates,
  "H5AD genes not in panel: 1" %in% duplicates
)
