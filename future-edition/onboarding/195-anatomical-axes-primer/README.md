# Toolkit 195 — Anatomical axes primer: find anterior-posterior, dorsal-ventral and left-right from genes

**Area:** onboarding · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

Coordinates in a spatial dataset come in an arbitrary instrument frame. Biology is described in anatomical terms: anterior-posterior (AP, head to tail), dorsal-ventral (DV, back to belly) and left-right (LR). This item builds a toy embryo in a random rotated, shifted frame, with a posterior-high gene, a ventral gene and a left-sided gene, recovers each axis from expression, and shows how to tell left from right.

## Why it matters for the next edition
3D tasks compare predicted and real cell clouds. Before you can say "my heart is too far anterior" or align a prediction to a reference, you need the anatomical axes in your coordinates. Genes give axis directions with a sign; the shape alone (PCA) gives the long axis but not which end is which. Left and right need extra care: they are fixed by handedness, so a mirrored dataset looks normal in every other respect. Real embryos have well-known asymmetric genes, such as Pitx2 in the left lateral plate mesoderm.

## What the tool does
For each axis gene, fit `log1p(x_gene) ~ b0 + b · (xyz − centroid)` by least squares and take `axis = b / |b|`, plus the fit's R².

`anatomical_coordinates(xyz, posterior, ventral)` orthonormalises the two axes (Gram-Schmidt) and takes the third as `posterior × ventral`. In a right-handed coordinate frame this cross product points to the animal's right (equivalently, anterior × dorsal = right). A left-sided gene should therefore point the opposite way; if it points the same way, the coordinates are mirrored. The tests check that mirroring flips the conclusion. Tools for resolving mirrors and axis signs belong to the geometry area.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/onboarding/195-anatomical-axes-primer/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "recovered_axes": {
        "posterior": {
          "gene": "posterior_gradient_gene",
          "angle_error_deg": 0.16,
          "fit_r2": 0.766
        },
        "ventral": {
          "gene": "ventral_gene",
          "angle_error_deg": 0.78,
          "fit_r2": 0.777
        },
        "left": {
          "gene": "left_sided_gene",
          "angle_error_deg": 0.64,
          "fit_r2": 0.618
        }
      },
      "uniform_gene_fit_r2": 0.0008,
      "posterior_x_ventral_points_away_from_left_gene(=right)": true,
      "extent_along_recovered_axes_um": [
        589.0,
        294.2,
        237.1
      ],
      "pca_long_axis_angle_to_AP_ignoring_sign_deg": 0.37
    }

## Reading the result
- All three axes come back within a degree: 0.16° (posterior), 0.78° (ventral) and 0.64° (left), with fit R² of 0.766, 0.777 and 0.618. A gene with no pattern gives R² 0.0008, so a low R² is a warning that the gene carries no axis.
- `posterior_x_ventral_points_away_from_left_gene(=right): true`. The toy embryo is not mirrored, and the cross product is its right side.
- Extents along the recovered axes are 589.0, 294.2 and 237.1 µm, close to the toy's full lengths of 600, 300 and 240.
- The PCA long axis is 0.37° from AP, ignoring sign. Shape finds the axis; only a gene says which end is posterior.

## Use it on your own predictions
    from tool import gradient_axis, anatomical_coordinates
    post, r2 = gradient_axis(X[:, gene_index["posterior_marker"]], xyz)
    vent, _ = gradient_axis(X[:, gene_index["ventral_marker"]], xyz)
    coords, frame = anatomical_coordinates(xyz, post, vent)   # columns: posterior, ventral, right
Pick marker genes from the literature for your stage and tissue, and check the third axis against a known left-sided gene.

## Limits
- A straight axis is a poor model once the embryo curves and turns; local axes (per region or organ) are then better.
- Real axis genes are expressed in domains, not clean gradients, and some are tissue-specific; R² will be lower.
- The handedness rule assumes a right-handed coordinate frame; confirm the frame convention of your data.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
