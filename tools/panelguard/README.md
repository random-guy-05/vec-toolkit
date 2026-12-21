# VEC PanelGuard

Compare `var_names` with the panel downloaded from the Challenge Data page. If the genes match exactly but appear in a different order, PanelGuard can write a reordered copy. It cannot supply missing genes or discard extras.

## Usage

```bash
vec-panelguard prediction.h5ad --panel T2__heart__val_interp.genes.txt

# Same set, wrong order? Write a repaired copy:
vec-panelguard prediction.h5ad \
  --panel T2__heart__val_interp.genes.txt \
  --fix prediction_ordered.h5ad
```

Output distinguishes:

- `EXACT_MATCH`
- `SAME_SET_WRONG_ORDER`
- `INCOMPATIBLE_GENE_SET`
- duplicate gene names

The repair preserves all rows and AnnData metadata while reordering the gene axis. Run the official validator after repair.
