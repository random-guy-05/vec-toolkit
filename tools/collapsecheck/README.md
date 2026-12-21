# VEC CollapseCheck

Check whether a prediction contains repeated or nearly identical cells. The more expensive checks sample up to 1,024 cells by default. Diversity alone cannot establish biological accuracy.

## Checks

- exact duplicate-cell fraction after scorer-style float32 casting;
- median and near-zero per-gene variance;
- effective matrix rank;
- sampled pairwise cell-distance distribution;
- number of unique sampled expression rows.

## Install and run

```bash
pip install -e .
vec-collapsecheck prediction.h5ad
vec-collapsecheck prediction.h5ad --json collapse.json
```

Exit codes:

- `0`: no obvious collapse;
- `3`: low-diversity warning;
- `4`: severe collapse;
- `2`: unreadable/invalid input.

The thresholds intentionally target obvious pipeline failures rather than subtle biological judgments.

## Development

```bash
pip install -e '.[dev]'
pytest
ruff check src tests
```

The test suite includes end-to-end synthetic H5AD CLI tests for a repeated-cell collapse and a diverse population, plus sparse-matrix and sampling-parameter regression tests.
