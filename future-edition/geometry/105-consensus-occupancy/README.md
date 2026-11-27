# Toolkit 105 — Consensus occupancy masks from replicate specimens: choosing the threshold

**Area:** geometry · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Occupancy-style shape comparisons need a voxel mask of the tissue, and one sparsely sampled specimen is a poor mask. Pooling several registered replicates helps, but the vote threshold q matters, and no fixed q (union, majority, intersection) is right at every voxel size. This item builds the consensus mask, shows the failure of fixed thresholds at two voxel sizes, and tests a closed-form rule for q that depends on cells per voxel.

## Why it matters for the next edition
Occupancy overlap (Dice on voxelised cells) is a natural geometry metric for 3D MERFISH hearts and embryos, and in practice a reference mask is built from replicate specimens of a stage. The voxel size and the number of cells per voxel change what the best mask is, so a threshold tuned at one resolution silently inflates or erodes the shape at another. Organisers choosing a protocol, and participants checking their own predicted occupancy, both need to know this.

## What the tool does
1. `occupancy(X, grid)` marks each voxel that holds at least one cell; `occupancy_frequency` averages this over specimens; `consensus_mask(freq, q)` keeps voxels occupied in at least a fraction q of them.
2. For `n` cells placed uniformly in volume `V`, an interior voxel of side `h` is occupied with probability `1 - (1 - h^3 / V)^n` (`expected_fill_fraction`).
3. Half-voxel rule: set `q*` to the occupancy probability of a voxel that is half inside the shape, `1 - (1 - h^3 / (2V))^n`, rounded to a reachable level `k / K` with at least `1 / K`. Such a voxel is on the boundary, so this puts the cut at the boundary.
4. `evaluate` compares six rules (union, 0.25, majority, 0.75, intersection, half-voxel) on Dice against the known synthetic ellipsoid and on leave-one-specimen-out Dice against the held-out specimen's own occupancy.

Replicates (8 specimens, 6000 cells each, ellipsoid axes 300, 200, 150 um) carry registration error (shift sd 8 um, 2 degree rotation, 2% scale) and 0.5% debris.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/geometry/105-consensus-occupancy/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "105-consensus-occupancy",
      "seed": 7,
      "n_specimens": 8,
      "cells_per_specimen": 6000,
      "shape_axes_um": [
        300.0,
        200.0,
        150.0
      ],
      "registration_error": {
        "shift_sd_um": 8.0,
        "rotation_deg": 2.0,
        "scale_sd": 0.02
      },
      "coarse_voxels": {
        "voxel_um": 40.0,
        "cells_per_voxel": 10.186,
        "fill_fraction_closed_form": 1.0,
        "fill_fraction_observed": 1.0,
        "half_voxel_fill_closed_form": 0.9939,
        "single_specimen": {
          "dice_vs_true_shape": 0.8724,
          "volume_ratio": 1.2721,
          "dice_vs_another_specimen": 0.8835
        },
        "consensus": {
          "union": {
            "q": 0.125,
            "dice_vs_true_shape": 0.7179,
            "volume_ratio": 1.7858,
            "loo_dice_vs_held_out_specimen": 0.8141
          },
          "q_0.25": {
            "q": 0.25,
            "dice_vs_true_shape": 0.8259,
            "volume_ratio": 1.4216,
            "loo_dice_vs_held_out_specimen": 0.9021
          },
          "majority_0.5": {
            "q": 0.5,
            "dice_vs_true_shape": 0.8818,
            "volume_ratio": 1.2681,
            "loo_dice_vs_held_out_specimen": 0.9137
          },
          "q_0.75": {
            "q": 0.75,
            "dice_vs_true_shape": 0.9309,
            "volume_ratio": 1.1484,
            "loo_dice_vs_held_out_specimen": 0.8939
          },
          "intersection": {
            "q": 1.0,
            "dice_vs_true_shape": 0.9601,
            "volume_ratio": 0.9427,
            "loo_dice_vs_held_out_specimen": 0.8452
          },
          "half_voxel_rule": {
            "q": 1.0,
            "dice_vs_true_shape": 0.9601,
            "volume_ratio": 0.9427,
            "loo_dice_vs_held_out_specimen": 0.8452
          }
        },
        "best_rule_vs_true_shape": "intersection"
      },
      "fine_voxels": {
        "voxel_um": 15.0,
        "cells_per_voxel": 0.537,
        "fill_fraction_closed_form": 0.4156,
        "fill_fraction_observed": 0.4148,
        "half_voxel_fill_closed_form": 0.2355,
        "single_specimen": {
          "dice_vs_true_shape": 0.5542,
          "volume_ratio": 0.419,
          "dice_vs_another_specimen": 0.3802
        },
        "consensus": {
          "union": {
            "q": 0.125,
            "dice_vs_true_shape": 0.9149,
            "volume_ratio": 1.133,
            "loo_dice_vs_held_out_specimen": 0.5134
          },
          "q_0.25": {
            "q": 0.25,
            "dice_vs_true_shape": 0.9128,
            "volume_ratio": 0.9118,
            "loo_dice_vs_held_out_specimen": 0.5227
          },
          "majority_0.5": {
            "q": 0.5,
            "dice_vs_true_shape": 0.5696,
            "volume_ratio": 0.3993,
            "loo_dice_vs_held_out_specimen": 0.3281
          },
          "q_0.75": {
            "q": 0.75,
            "dice_vs_true_shape": 0.092,
            "volume_ratio": 0.0482,
            "loo_dice_vs_held_out_specimen": 0.0395
          },
          "intersection": {
            "q": 1.0,
            "dice_vs_true_shape": 0.0016,
            "volume_ratio": 0.0008,
            "loo_dice_vs_held_out_specimen": 0.0038
          },
          "half_voxel_rule": {
            "q": 0.25,
            "dice_vs_true_shape": 0.9128,
            "volume_ratio": 0.9118,
            "loo_dice_vs_held_out_specimen": 0.5227
          }
        },
        "best_rule_vs_true_shape": "union"
      }
    }

## Reading the result
- Coarse voxels (40 um, 10.2 cells per voxel): nearly every interior voxel is filled (observed fill 1.0). Single specimens inflate the shape (volume ratio 1.2721, Dice 0.8724). Loose rules make it worse (union: volume ratio 1.7858, Dice 0.7179) and strict ones are best against the truth (intersection: Dice 0.9601, volume ratio 0.9427). The half-voxel rule picks q = 1.0, the same mask as the intersection.
- Fine voxels (15 um, 0.537 cells per voxel): only 0.4148 of interior voxels are filled in a single specimen (closed form 0.4156), so a specimen alone has volume ratio 0.419 and Dice 0.5542. Now strict rules collapse (intersection Dice 0.0016, q = 0.75 gives 0.092) and the best is the loose end: union 0.9149. The half-voxel rule picks q = 0.25 with Dice 0.9128, within 0.002 of the best.
- No fixed rule is good at both sizes: intersection is best at 40 um and useless at 15 um, union is the reverse. The half-voxel rule is within 0.002 of the best at both sizes in this run.
- The leave-one-out column shows a caution. At 40 um it prefers `majority_0.5` (0.9137) over intersection (0.8452), the opposite of what the true shape says, because it scores a mask against another noisy specimen, which carries the same inflation. Use it as a sanity check, not as the selector.

## Use it on your own predictions
    from tool import make_grid, occupancy, occupancy_frequency, consensus_mask, half_voxel_threshold, dice
    grid = make_grid(clouds, h)                         # clouds: list of (n_i, 3) arrays already in a common frame
    freq = occupancy_frequency(clouds, grid)
    q = half_voxel_threshold(n_cells, volume, h, len(clouds))   # volume: approximate tissue volume in the same units cubed
    mask = consensus_mask(freq, q)
    score = dice(mask_pred, mask)                       # boolean arrays on the same grid

## Limits
- The rule assumes cells are spread uniformly through the tissue. Real tissue has density gradients and voids, so the true occupancy probability varies by region.
- It needs the tissue volume and the cell count; wrong values shift q.
- Specimens must already be registered; the demo uses small errors (8 um, 2 degrees), and larger errors blur the boundary and favour lower q.
- With few specimens only a handful of q values are reachable, which limits how close the rule can get.
- The true mask is a discretised ellipsoid. "Best" refers to that synthetic truth, not to any real reference mask.
- Illustrative; this is not the challenge's occupancy metric.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
