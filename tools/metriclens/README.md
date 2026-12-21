# VEC MetricLens

Run `veckit==0.1.2` and inspect gene-level errors, spatial geometry and metric weights for one prediction. Published point contributions apply only when the target matches the validation board.

## Usage

```bash
pip install -e .

# Any local pseudo-target: raw metrics + attribution, no fake aggregate
vec-metriclens prediction.h5ad   --task T1   --target pseudo_target.h5ad   --reference preceding_stage.h5ad   --out lens

# Published validation-board accounting (only if the supplied target really is that board)
vec-metriclens prediction.h5ad   --task T2 --setting heart   --target validation_target.h5ad   --reference preceding_stage.h5ad   --board T2:heart:val_extrap   --out lens
```

For Task 3 use `--wt matched_wt.h5ad`.

Outputs:

- `analysis.json` — scorer metrics + structured diagnostics;
- `genes.csv` — every gene's true change, predicted change, error and direction agreement;
- `report.md` — ranked bottlenecks and top gene/spatial discrepancies.

## Published-board contribution accounting

When `--board` is supplied, MetricLens reproduces the current published hyperbolic skill transform and official task weights. The report sorts metrics by **points lost versus the published ceiling**, which turns “my score is 61” into an actionable bottleneck list.

Do **not** apply a validation board's anchors to an unrelated pseudo-target. Without `--board`, MetricLens deliberately refuses to invent a combined score and reports only raw local metrics.

## Gene lens

For each gene:

- true change = mean(target) − mean(reference/WT);
- predicted change = mean(prediction) − mean(reference/WT);
- change error = predicted − true change;
- sign agreement tells whether the response moved in the same direction.

The report also gives global change MAE/RMSE, predicted-vs-true change correlation, and direction agreement among the 100 strongest observed shifts. Large H5AD matrices are mean-reduced in chunks instead of densifying the full transcriptome at once.

## Spatial lens

For T2/T3, geometry summaries use only the first three `spatial_3D` columns and center each cloud, so arbitrary translations do not contaminate the diagnostics. The lens reports overall scale and anisotropy-like eigenvalue structure; the official scorer remains the authority for the actual spatial metrics.

See [challenge reference](../challenge-reference.md) for the official metric/anchor snapshot.
