# Toolkit 085 — Reducing a prediction to a cell cap while keeping cell-type composition and spatial density

**Area:** Submission tooling and data hygiene · **Kind:** build · **Runtime:** ~3 s · **Dependencies:** NumPy

A file with more cells than the cap has to be cut down. Uniform random subsampling is the default, and it loses rare cell types and thins dense regions by chance. This item does a two-level stratified cut: cell types first, then spatial voxels, then random cells inside each voxel.

## Why it matters for the next edition
Spatial tasks score composition-sensitive and geometry-sensitive quantities, and the participant's file usually has to fit under a cell limit. A rare cell type that has 59 cells out of 20,000 can be cut to 4 by a uniform draw, or kept at 7 by a stratified one. The exact limit differs by task; check the official rules page.

## What the tool does
1. `apportion(counts, total, min_per_group)` splits the cap across groups by largest-remainder (Hamilton) rounding. With no minimum, every allocation is the floor or ceiling of `total * count / N`.
2. Within each cell type, cells are put into cubic voxels (`voxel_ids`), and the type's quota is apportioned across voxels by the same rule.
3. Inside each voxel, cells are drawn at random without replacement.

`stratified_cap(labels, cap, coords=None, *, voxel=None, min_per_group=1, rng=None)` returns sorted row indices. The default voxel edge is `2 * (bounding_volume / cap) ** (1/3)`. The CLI compares it with uniform sampling over 20 repeats using `composition_l1` (L1 distance of type proportions) and `density_l1` (L1 distance of voxel occupancy).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/io/085-stratified-cell-cap/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_cells": 20000,
      "cap": 2500,
      "reps": 20,
      "rare_type_cells": 59,
      "rare_expected_quota": 7.375,
      "n_eval_voxels": 160,
      "uniform": {
        "composition_l1_mean": 0.02758,
        "density_l1_same_grid": 0.12651,
        "density_l1_shifted_grid": 0.126575,
        "rare_kept_min": 4,
        "rare_kept_max": 12
      },
      "stratified": {
        "composition_l1_mean": 0.0008,
        "density_l1_same_grid": 0.0186,
        "density_l1_shifted_grid": 0.112505,
        "rare_kept_min": 7,
        "rare_kept_max": 7
      },
      "composition_l1_ratio": 0.0290065,
      "density_l1_ratio_same_grid": 0.147024,
      "density_l1_ratio_shifted_grid": 0.888841
    }

## Reading the result
- Composition: the mean L1 error is 0.0008 for stratified and 0.02758 for uniform, a ratio of 0.029. The stratified draw is limited only by rounding.
- Rare type: the synthetic embryo has 59 cells of `type5`; the expected quota at cap 2500 is 7.375. Stratified keeps exactly 7 in all 20 repeats. Uniform keeps between 4 and 12.
- Density on the grid used for stratifying: 0.0186 versus 0.12651 (ratio 0.147). That is optimistic, since the sampler targeted those voxels.
- Density on a grid shifted by half a voxel: 0.112505 versus 0.126575 (ratio 0.889). Most of the density gain is specific to the grid. Off-grid, the benefit is small. Do not read the same-grid number as a general density guarantee.

## Use it on your own predictions
    import anndata as ad
    from tool import stratified_cap
    a = ad.read_h5ad("prediction.h5ad")
    idx = stratified_cap(a.obs["cell_type"].to_numpy(), CAP, a.obsm["spatial_3D"], rng=0)
    a_small = a[idx].copy()

`CAP` comes from the official rules page. For files without coordinates, call it with `coords=None` to stratify by type only. Use `min_per_group=0` if you want the plain quota rule.

## Limits
- Only types and positions are balanced. Expression distributions within a type are not.
- A cap is an information loss; stratification reduces the avoidable part, and it does not know what the scorer weights.
- The voxel size is a heuristic. The same-grid density number is flattering; the shifted-grid number is the fair one.
- Strata with fewer cells than `min_per_group` are kept whole, and `min_per_group` can raise a rare type above its quota.
- The cut changes the composition by at most rounding. If the task wants a different composition, this is the wrong tool.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
