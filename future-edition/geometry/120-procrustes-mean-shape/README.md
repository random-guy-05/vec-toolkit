# Toolkit 120 — Procrustes mean shape from several specimens

**Area:** geometry · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A stage reference built from several specimens (replicate embryos or hearts) needs a mean shape. Averaging landmark coordinates in each specimen's own frame shrinks and blurs the result, because the specimens differ in position, size and orientation as well as in shape. This item implements generalised Procrustes analysis (GPA), Procrustes distances, a tangent-space PCA of shape variation and an outlier check, and shows how large the error of the naive mean is.

## Why it matters for the next edition
Stage tasks in 3D rely on a few specimens per stage. A reference, a hold-out target or a baseline built by pooling or averaging those specimens inherits any frame mismatch between them. The average of misoriented specimens is too small and too round, and nothing in a mean-expression check shows it. GPA gives a mean shape that is free of that artefact, a distance of every specimen to the mean (useful for spotting a specimen with swapped landmark labels or a mirror image), and the main mode of real shape variation between specimens.

## What the tool does
Landmarks are matched points per specimen, shape `(m, 3)`. When there are no cell correspondences, `type_centroid_landmarks(X, labels, types)` turns a labelled cell cloud into one centroid per cell type, in a fixed order.

- `preshape(X)`: centre and scale to unit centroid size. `centroid_size(X)` is the root of the summed squared distances to the centroid.
- `rotate_onto(X, M)`: the proper rotation (determinant +1) that best maps centred `X` onto `M`. A mirror image is therefore not removed.
- `procrustes_distance(A, B)`: full Procrustes distance after optimal translation, rotation and scale, in [0, 1).
- `gpa(shapes)`: iterate "rotate and scale every specimen onto the current mean, re-average" until the mean stops changing. Returns the mean (unit size), the aligned specimens, the objective per iteration and each specimen's distance to the mean.
- `shape_pca(aligned, mean)`: PCA of the aligned residuals (tangent space), with explained-variance fractions. `tangent_projection(V, mean)` removes translation, size and infinitesimal rotation from a displacement field so that a known mode can be compared with PC1.

For specimens rotated by angle theta about uniformly random axes, `E[R] = (1 + 2 cos theta)/3 * I`, so the naive mean has that fraction of the true size even with no other noise. The demo checks this at 20, 45 and 90 degrees.

Synthetic specimens: 14 landmarks on an asymmetric curve, 10 specimens, one mode of biological variation (elongation of the first axis), landmark noise of 3 um, then a random rotation, a scale between 0.8 and 1.25 and a translation.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/geometry/120-procrustes-mean-shape/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "120-procrustes-mean-shape",
      "seed": 7,
      "gpa": {
        "n_specimens": 10,
        "n_landmarks": 14,
        "procrustes_dist_to_true_mean": {
          "naive_coordinate_mean": 0.2895,
          "centred_then_averaged": 0.2895,
          "gpa_mean": 0.01,
          "single_specimen_median": 0.0484
        },
        "centroid_size_ratio_centred_mean_vs_true": 0.3542,
        "gpa_iterations": 5,
        "gpa_objective_first_last": [
          0.02603494,
          0.02596365
        ],
        "pc1_explained_fraction": 0.7565,
        "pc1_abs_cos_with_true_mode": 0.9823,
        "pc1_score_corr_with_true_coef": 0.9969
      },
      "naive_mean_shrinkage_vs_rotation_angle_deg": {
        "20": {
          "centroid_size_ratio_naive_mean": 0.9602,
          "predicted_(1+2cos)/3": 0.9598
        },
        "45": {
          "centroid_size_ratio_naive_mean": 0.8043,
          "predicted_(1+2cos)/3": 0.8047
        },
        "90": {
          "centroid_size_ratio_naive_mean": 0.3357,
          "predicted_(1+2cos)/3": 0.3333
        }
      },
      "swapped_landmark_outlier": {
        "swapped_specimen": 3,
        "flagged_specimen_max_distance": 3,
        "its_distance": 0.6948,
        "others_median": 0.0696,
        "robust_z": 64.63
      }
    }

## Reading the result
- **GPA recovers the shape, the naive mean does not.** The Procrustes distance to the true mean shape is 0.2895 for the naive coordinate mean, 0.01 for the GPA mean and 0.0484 for the median single specimen. The GPA mean is closer to the truth than any typical specimen, as averaging noise should make it.
- **Centring does not help.** The centred-then-averaged mean has the same distance, 0.2895. Translation was never the problem. Its centroid size is 0.3542 of the truth, because random orientations and sizes average away most of the shape.
- **The shrinkage law holds.** For a rotation angle of 20, 45 and 90 degrees, the naive mean's size ratio is 0.9602, 0.8043 and 0.3357, against 0.9598, 0.8047 and 0.3333 from `(1 + 2 cos theta)/3`.
- **GPA converges fast.** It stops after 5 iterations, with the summed squared distance to the mean going from 0.02603494 to 0.02596365 (it never increases).
- **The shape mode is found.** PC1 explains 0.7565 of the variation, its alignment with the true elongation mode (projected into the tangent space) is 0.9823 in absolute cosine, and its scores correlate with the true specimen coefficients at 0.9969 in absolute value.
- **A swapped-label specimen stands out.** With two landmark labels swapped in specimen 3, it has the largest distance to the mean (0.6948 against a median of 0.0696 for the others, robust z of 64.63).

## Use it on your own predictions
    from tool import gpa, procrustes_distance, shape_pca, type_centroid_landmarks
    shapes = np.array([type_centroid_landmarks(X_i, labels_i, types) for X_i, labels_i in specimens])  # (K, m, 3)
    res = gpa(shapes)            # res["mean"], res["aligned"], res["distances"], res["history"]
    modes, frac = shape_pca(res["aligned"], res["mean"])
    d = procrustes_distance(predicted_landmarks, res["mean"])
The mean has unit centroid size. To get a mean in physical units, scale it by the average centroid size of your specimens, or fit it back to one specimen with `rotate_onto`. Landmark order must be identical across specimens.

## Limits
- Needs matched landmarks. Type centroids are only as good as the cell-type labels and composition of each specimen; a specimen missing a type cannot be included.
- Full GPA removes size, so it says nothing about size differences between specimens; keep `centroid_size` separately if size matters.
- The tool does not remove mirror images. A specimen reflected in the coordinate frame will show up as an outlier rather than being corrected, which is intended but needs a decision.
- With few specimens (the demo uses 10) and many landmarks, tangent PCA has at most K - 1 informative modes.
- The distances and PCA are shape summaries, not challenge metrics.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
