# Toolkit 028 — Occupancy Dice depends on voxel size and grid origin

**Area:** Metric reimplementations and their behaviour · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

Occupancy Dice scores how much two cell clouds fill the same voxels. The answer depends on the voxel size, and for fine voxels two independent samples of the same shape barely overlap. This item sweeps the voxel size, averages over random grid origins, and shows where the metric can tell a wrong shape from a right one.

This is an illustrative reimplementation; check veckit (github.com/aristoteleo/veckit) for the official definition.

## Why it matters for the next edition
Spatial overlap is an obvious metric for 3D MERFISH predictions, and voxel size is a free parameter. Too small and any prediction scores near 0 because it is a different sample of cells. Too large and any prediction scores near 1. The usable range, and how many cells you have, decide how much information the score carries. Organisers fixing a voxel size and participants tuning locally should check this curve for their cell counts.

## What the tool does
`occupancy(x, voxel, origin)` returns the set of integer voxel indices holding at least one cell, and `dice(a, b) = 2|A n B| / (|A| + |B|)`. The truth is an ellipsoid (axes 2.0, 1.2, 1.0) with 1500 cells. Two predictions: another sample of the same shape, and a sample scaled by 1.15. Each voxel size is evaluated at 8 random grid origins and averaged; `gap` is the same-shape Dice minus the scaled Dice, and `origin_range_same_shape` is the max-min Dice over the origins.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/metrics/028-occupancy-dice-voxel-size/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "028-occupancy-dice-voxel-size",
      "seed": 7,
      "n_cells_each": 1500,
      "sweep": [
        {
          "voxel": 0.01,
          "dice_same_shape": 0.0,
          "dice_scaled_1.15": 0.0001,
          "gap": -0.0001,
          "origin_range_same_shape": 0.0
        },
        {
          "voxel": 0.03,
          "dice_same_shape": 0.0028,
          "dice_scaled_1.15": 0.0032,
          "gap": -0.0003,
          "origin_range_same_shape": 0.0047
        },
        {
          "voxel": 0.06,
          "dice_same_shape": 0.0314,
          "dice_scaled_1.15": 0.0222,
          "gap": 0.0092,
          "origin_range_same_shape": 0.0055
        },
        {
          "voxel": 0.12,
          "dice_same_shape": 0.2138,
          "dice_scaled_1.15": 0.1567,
          "gap": 0.0571,
          "origin_range_same_shape": 0.0204
        },
        {
          "voxel": 0.25,
          "dice_same_shape": 0.8371,
          "dice_scaled_1.15": 0.6939,
          "gap": 0.1432,
          "origin_range_same_shape": 0.0261
        },
        {
          "voxel": 0.5,
          "dice_same_shape": 0.9501,
          "dice_scaled_1.15": 0.8382,
          "gap": 0.1119,
          "origin_range_same_shape": 0.0306
        },
        {
          "voxel": 1.0,
          "dice_same_shape": 0.9743,
          "dice_scaled_1.15": 0.8899,
          "gap": 0.0844,
          "origin_range_same_shape": 0.0435
        },
        {
          "voxel": 20.0,
          "dice_same_shape": 1.0,
          "dice_scaled_1.15": 1.0,
          "gap": 0.0,
          "origin_range_same_shape": 0.0
        }
      ],
      "most_discriminating_voxel": 0.25,
      "note": "illustrative reimplementation; check veckit for the official definition"
    }

## Reading the result
- At a voxel of 0.01 the same-shape Dice is 0.0, and at 0.03 it is 0.0028: two samples of the same shape share almost no voxels. The scaled shape scores the same (0.0001 and 0.0032), so the gap is zero or slightly negative.
- At 20.0 both Dice values are 1.0 and the gap is 0.0: everything is in one voxel.
- The gap peaks at a voxel of 0.25 (`most_discriminating_voxel`): same shape 0.8371 against 0.6939 for the 1.15x scaled cloud, a gap of 0.1432.
- Even at the best voxel size the same-shape Dice is 0.84, not 1, because the two samples are independent. That is the sampling ceiling for 1500 cells and this voxel size.
- The grid origin alone moves the Dice by up to 0.0261 at voxel 0.25 and 0.0435 at voxel 1.0 (`origin_range_same_shape`). Differences of that size between predictions should not be read as real.

## Use it on your own predictions
    from tool import occupancy_dice
    for v in (0.05, 0.1, 0.25, 0.5):
        print(v, occupancy_dice(pred_xyz, truth_xyz, v, origin=None))     # (cells, 3) arrays

`occupancy_dice(x, y, voxel, origin=None)` takes an optional origin offset (3-vector); average over several origins as the tool does. Compute the same score for a second independent sample or half of the truth to find the ceiling at your cell count and voxel size, and score predictions relative to it.

## Limits
- One ellipsoid and one kind of error (a 15% size change); other errors peak at other voxel sizes.
- Voxel indices are not capped, so for very large clouds with tiny voxels the sets can be large.
- The most discriminating voxel here is a property of this cloud and cell count.
- This does not reproduce any official voxel size or rule.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
