# VEC Slim

Reduce an H5AD prediction to the fields the scorer reads. Keep `.X`, `var_names` and, for T2/T3, the first three columns of `obsm["spatial_3D"]`. Removing unused embeddings, layers and metadata can help meet the 1,200 MB upload limit.

## Quick start

```bash
pip install -e .
vec-slim prediction.h5ad submission.h5ad --task T2
```

The tool:

- casts scorer-read expression to float32, matching scorer behavior;
- keeps the exact gene names/order;
- keeps only the first 3 spatial columns for T2/T3;
- drops layers, `raw`, extra `obsm`, `uns`, and ignored `obs` columns;
- writes gzip-compressed H5AD;
- computes scorer-semantic fingerprints before and after rewriting and refuses success if they differ;
- prints before/after bytes and reduction percentage.

This is not a validator. Run the official/local format checker after slimming too.

## Safety notes

- Input and output must be different files; the CLI rejects paths, symlinks, and hardlinks that refer to the source.
- The CLI writes and verifies a temporary H5AD in the output directory before replacing the destination atomically. A failed write or fingerprint check leaves an existing destination unchanged.
- The semantic fingerprint checks scorer-visible expression, ordered gene names, and the first three spatial columns for T2/T3 after float32 casting.
- Slimming does not prove that a prediction is valid for a particular board. Run the normal VEC validator afterward.
