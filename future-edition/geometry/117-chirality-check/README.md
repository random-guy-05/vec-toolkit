# Toolkit 117 — Detect a mirror-image prediction without alignment or cell correspondence

**Area:** geometry · **Kind:** build · **Runtime:** ~2 s · **Dependencies:** NumPy

A mirrored embryo or heart has exactly the same pairwise cell distances as the original. Every metric built only from distances (D2 shape distributions, radius-neighbourhood composition, variograms, Moran's I) therefore scores a prediction and its mirror image identically. This item gives a frame-free handedness test with a bootstrap confidence interval. It says "undecided" when the anatomy or the sample is not asymmetric enough to tell.

## Why it matters for the next edition
Left-right asymmetry is real biology; heart looping, for example, has a fixed direction. Mirror images also come easily from pipelines: a flipped axis convention, a PCA frame with an unresolved sign, or a reflection allowed during alignment. Because distance-only metrics cannot see a mirror, a participant can lose handedness without any of their local checks changing. Organisers who care about handedness need a test like this one, or a frame-fixed metric. This item does not cover aligning with proper rotations (the existing determinant lesson) or resolving PCA axis signs (item 104). It assumes nothing about the frame.

## What the tool does
Take three labelled populations (three cell types, or cells weighted by three genes). Let a, b and c be their centroids minus the overall centroid:

    chi = det[a, b, c] / (|a| |b| |c|),   -1 <= chi <= 1

chi is a pseudoscalar. It is unchanged by rotation, translation, uniform scaling and cell reordering, and it changes sign under any reflection. Swapping two fields also flips its sign, so keep the field order fixed. `bootstrap_chirality` resamples cells to get a 95% interval. `handedness_call(ref, pred)` returns "same", "mirrored", or "undecided" when either interval contains 0.

Demo: a toy organ with three cell-type regions. In the strong case they point well out of a common plane. In the weak case, one centre is only 12 µm off the plane of the other two. Predictions use new cells, a random proper rotation, 7% scaling and a shift; mirrored ones are reflected through a plane. The demo also runs illustrative D2-style and neighbourhood-composition comparisons (check veckit for the official metric definitions), and repeats the test with three graded genes instead of labels.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/geometry/117-chirality-check/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "117-chirality-check",
      "seed": 7,
      "n_cells": 6000,
      "strong_asymmetry": {
        "reference": {
          "chi": 0.7283,
          "ci95": [
            0.6849,
            0.7659
          ]
        },
        "prediction_same_hand": {
          "chi": 0.7299,
          "ci95": [
            0.6801,
            0.772
          ],
          "call": "same"
        },
        "prediction_mirrored": {
          "chi": -0.7299,
          "ci95": [
            -0.772,
            -0.6801
          ],
          "call": "mirrored"
        },
        "distance_only_metrics_cannot_tell": {
          "d2_w1_truth_vs_same_um": 1.105,
          "d2_w1_truth_vs_mirrored_um": 1.105,
          "nbhd_L1_truth_vs_same": 0.128615,
          "nbhd_L1_truth_vs_mirrored": 0.128615
        }
      },
      "gene_weighted": {
        "reference_chi": 0.6004,
        "same_hand": {
          "chi": 0.602,
          "call": "same"
        },
        "mirrored": {
          "chi": -0.602,
          "call": "mirrored"
        }
      },
      "weak_asymmetry_calls_out_of_12": {
        "300": {
          "correct": 3,
          "wrong": 0,
          "undecided": 9,
          "reference_chi": 0.1473
        },
        "1000": {
          "correct": 5,
          "wrong": 0,
          "undecided": 7,
          "reference_chi": 0.1491
        },
        "3000": {
          "correct": 10,
          "wrong": 0,
          "undecided": 2,
          "reference_chi": 0.1709
        },
        "10000": {
          "correct": 12,
          "wrong": 0,
          "undecided": 0,
          "reference_chi": 0.1292
        }
      }
    }

## Reading the result
- Strong asymmetry: the reference has chi = 0.728 (CI 0.685–0.766). The same-handed prediction gives 0.730 ("same") and its mirror -0.730 ("mirrored"). No alignment was needed, although the prediction is rotated, scaled and shifted.
- The distance-only comparisons are identical for the prediction and its mirror: D2 W1 1.105 µm both times, and neighbourhood-composition L1 0.1286 both times. They cannot detect the mirror.
- Weighting cells by three graded genes works the same way: 0.600 for the reference, 0.602 for the same hand, -0.602 for the mirror.
- Weak asymmetry (reference chi about 0.15): with 300 cells, 9 of 12 predictions are undecided. With 3000 cells only 2 are, and with 10,000 cells all 12 are called correctly. In this run no call was ever wrong. The test fails safe by abstaining instead of guessing.

## Use it on your own predictions
    from tool import one_hot, bootstrap_chirality, handedness_call
    W_ref  = one_hot(types_ref,  ("LV_CM", "RV_CM", "atrial_CM"))   # any 3 populations, fixed order
    W_pred = one_hot(types_pred, ("LV_CM", "RV_CM", "atrial_CM"))
    call = handedness_call(bootstrap_chirality(xyz_ref, W_ref), bootstrap_chirality(xyz_pred, W_pred))
Pick three populations whose centroids are clearly non-coplanar relative to the whole-organ centroid; |chi| well above the bootstrap width is the criterion. Expression weights (n, 3) work too, as long as they are non-negative.

## Limits
- It needs three labelled populations (or genes) with matching meaning in both clouds. If the prediction's types are wrong, the call is about the types, not the geometry.
- Near-planar configurations are undecidable by construction. That is a property of the anatomy, not a tuning problem.
- It tests global handedness only. A prediction can have the right global hand and a locally mirrored part (see the fold check in item 113).
- The cell bootstrap ignores spatial correlation, so intervals can be somewhat too narrow.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
