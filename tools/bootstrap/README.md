# VEC Bootstrap

Estimate how much local scores vary when cells are resampled with replacement. Each replicate runs `veckit==0.1.2` on the prediction, target and reference or wild-type files.

For two models, each replicate shares the target, reference and scorer seed. Predictions are resampled independently. The report counts how often B beats A using each metric’s direction.

## Usage

```bash
pip install -e .

# One-model uncertainty
vec-bootstrap model_a.h5ad   --task T1   --target pseudo_target.h5ad   --reference preceding_stage.h5ad   --reps 100   --out bootstrap_a

# Paired A/B comparison
vec-bootstrap model_a.h5ad   --prediction-b model_b.h5ad   --task T2 --setting heart   --target pseudo_target.h5ad   --reference preceding_stage.h5ad   --reps 100   --sample-cells 1500   --out bootstrap_compare
```

For T3, use `--wt matched_wt.h5ad`.

Outputs:

- `replicates.json` — every bootstrap scorer result;
- `summary.csv` — confidence intervals, SDs, paired improvement deltas and `bootstrap B-better fraction`;
- `report.md` — concise human-readable table.

## Interpretation

The default 95% percentile intervals describe cell sampling for a fixed model and split. They exclude training and split variability. A high win fraction cannot predict a hidden leaderboard rank.

See the [scorer snapshot](../challenge-reference.md).
