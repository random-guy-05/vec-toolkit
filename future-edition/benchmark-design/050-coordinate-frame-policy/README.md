# Toolkit 050 — Coordinate-frame policy for 3D spatial scoring: declare the frame, or align inside the scorer

**Area:** Benchmark robustness and scorer design for organisers · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A correct 3D prediction submitted in a different coordinate frame (shifted, rotated, mirrored or in other units) can look arbitrarily wrong to a raw-coordinate scorer. If the frame is undeclared, participants must guess it. This item scores a synthetic helical-tube shape in several frames, with and without scorer-side alignment, and shows which differences alignment should remove and which it must not.

## Why it matters for the next edition
The 3D MERFISH tasks (heart, embryo interpolation and extrapolation) compare point clouds in physical coordinates. A policy is needed: either document the frame explicitly, or align in the scorer. Alignment should be limited to proper rigid motions, because reflection and rescaling change the biology (chirality, size).

## What the tool does
- `chamfer(a, b)`: symmetric mean nearest-neighbour distance.
- `kabsch(p, q)`: proper rotation (determinant +1) that best maps p to q.
- `align_proper(pred, truth)`: principal-axis pre-alignment tried under the four proper sign flips, each refined with iterated closest-point plus Kabsch (rotation and translation only); keeps the lowest Chamfer. It never reflects or rescales.
- `run_demo(seed)`: the same helical tube in seven frames, reported as raw Chamfer and aligned Chamfer.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/benchmark-design/050-coordinate-frame-policy/tool.py --seed 7

## Reference output (seed 7)
    {
      "n_points": 500,
      "invariances_granted": [
        "translation",
        "proper rotation"
      ],
      "invariances_withheld": [
        "reflection",
        "scale"
      ],
      "cases": {
        "same_frame": {
          "raw_chamfer": 0.1523,
          "aligned_chamfer": 0.1519
        },
        "translated": {
          "raw_chamfer": 24.2321,
          "aligned_chamfer": 0.1519
        },
        "rotated": {
          "raw_chamfer": 1.3666,
          "aligned_chamfer": 0.1519
        },
        "rotated_translated": {
          "raw_chamfer": 10.0718,
          "aligned_chamfer": 0.1519
        },
        "mirrored": {
          "raw_chamfer": 0.7671,
          "aligned_chamfer": 0.2844
        },
        "rotated_mirrored": {
          "raw_chamfer": 1.6238,
          "aligned_chamfer": 0.2844
        },
        "units_x1.5": {
          "raw_chamfer": 0.5239,
          "aligned_chamfer": 0.4243
        }
      }
    }

## Reading the result
- The right shape in the right frame scores 0.1523 raw and 0.1519 aligned: this is the floor set by cell sampling.
- Translation (raw 24.2321), rotation (1.3666) and both (10.0718) are all brought back to 0.1519 by alignment.
- A mirror image stays wrong: 0.2844 aligned (raw 0.7671 or 1.6238 for the rotated mirror). So does a 1.5x unit error: 0.4243 aligned (raw 0.5239). The helix has a handedness, so a mirror image cannot be superimposed by rotation.
- Without alignment, a participant is penalised by the frame guess (raw scores range from 0.15 to 24 across frames for the same shape).

Mitigation for organisers: publish the frame and units in the task description and validate them on upload (extent and centroid checks), or align in the scorer with proper rigid motions only; do not grant reflection or scale invariance unless the biology allows it, and document the choice.

## Use it on your own scorer / predictions
    from tool import align_proper, chamfer
    aligned_pred, truth_c = align_proper(pred_xyz, truth_xyz)   # both (N, 3)
    print(chamfer(aligned_pred, truth_c))
The aligned prediction is returned in the centred, principal-axis frame of the truth.

## Limits
- Alignment relies on the shape having distinct principal axes; near-symmetric shapes can fail or choose a flip that is not the true one.
- The shape is synthetic with a clear handedness; real tissue has partial coverage, which complicates PCA pre-alignment.
- Chamfer is a stand-in for the actual spatial metrics, and the alignment here is not the scorer's.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
