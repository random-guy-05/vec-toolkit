# Toolkit 027 — The D2 shape distribution: what it is blind to by construction

**Area:** Metric reimplementations and their behaviour · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

D2 is a histogram of pairwise distances between cells. It is invariant to rotation, translation and mirroring, and it uses no expression. This item measures how large the invariances are, how much the scale normalisation matters, how large the replicate floor is at different cell counts, and shows two different point sets with exactly the same D2.

This is an illustrative reimplementation; check veckit (github.com/aristoteleo/veckit) for the official definition.

## Why it matters for the next edition
A shape metric that ignores pose lets a prediction be scored without a registered coordinate frame, which is helpful, but a good D2 score does not mean the cells are in the right places. A participant who matches D2 may still have a mirrored or distorted anatomy. A score near the floor is also a statement about the sampling floor at that cell count.

## What the tool does
`pair_distances(x)` returns all i<j distances; `d2_hist` bins them into 40 bins on [0, 3] after dividing by the mean distance (or on a fixed range if `normalise=False`); `d2_distance` is the total-variation distance (0 to 1) between two histograms. The test cloud is an ellipsoid with axes (2.0, 1.2, 1.0). A homometric pair (two 6-point sets on a line, `[0,1,4,10,12,17]` and `[0,1,8,11,13,17]`) has the same multiset of pair distances but is not congruent, not even after mirroring, as the test verifies.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/metrics/027-d2-shape-distribution/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "027-d2-shape-distribution",
      "seed": 7,
      "rigid_motion": 0.0,
      "mirror_image": 0.0,
      "scale_1.25": {
        "raw_d2": 0.2042,
        "normalised_d2": 0.0
      },
      "elongated_long_axis_2.0_to_2.6": 0.0434,
      "replicate_floor_by_n": {
        "100": 0.0438,
        "250": 0.0243,
        "500": 0.013
      },
      "homometric_pair": {
        "A": [
          0.0,
          1.0,
          4.0,
          10.0,
          12.0,
          17.0
        ],
        "B": [
          0.0,
          1.0,
          8.0,
          11.0,
          13.0,
          17.0
        ],
        "same_sorted_distances": true,
        "d2_distance": 0.0,
        "congruent": false
      },
      "note": "illustrative reimplementation; check veckit for the official definition"
    }

## Reading the result
- A random rotation plus translation (`rigid_motion`) and a mirror image (`mirror_image`) both give a D2 distance of 0.0.
- Scaling by 1.25 gives 0.2042 with a fixed range (raw D2) and 0.0 with the mean-distance normalisation. Whether the metric normalises is a choice that decides if size errors count.
- Stretching the long axis from 2.0 to 2.6 gives 0.0434. The replicate floor for 500 cells is 0.013, so this change is visible (about 3.3x the floor).
- The floor depends on cell count: 0.0438 at 100 cells, 0.0243 at 250, 0.013 at 500. A given D2 distance can be a real difference at 500 cells and noise at 100.
- The homometric pair has `same_sorted_distances: true` and a D2 distance of 0.0 while `congruent` is false. D2 cannot see the difference by construction.

## Use it on your own predictions
    from tool import d2_hist, d2_distance
    d = d2_distance(pred_xyz, truth_xyz)                                     # normalised, 40 bins on [0, 3]
    d_raw = d2_distance(pred_xyz, truth_xyz, normalise=False, rmax=6.0)      # raw units; rmax required

Inputs are `(cells, 3)` arrays. Subsample both sides to the same number of cells before comparing, since the floor depends on n. Estimate a floor from two halves of the truth.

## Limits
- Pairwise distances are computed in full, O(n^2) memory; subsample for large clouds.
- The homometric example is a one-dimensional toy. Real clouds with the same D2 but different shapes exist but are rarer, so D2 may be more informative in practice than the example suggests.
- Total variation on a 40-bin histogram is one distance choice; other histograms and distances will rank differently.
- It ignores expression entirely.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
