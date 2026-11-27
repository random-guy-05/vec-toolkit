# Toolkit 114 — Detect and correct z-sectioning artefacts in serial-section 3D data

**Area:** geometry · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Serial-section 3D reconstructions put every cell of a section at the same z, lose some sections, and give each section a small xy registration offset. This item simulates those three artefacts on a continuous synthetic cloud. It detects them from the coordinates alone, corrects what can be corrected, and measures which geometry summaries actually notice them.

## Why it matters for the next edition
3D MERFISH-style hearts and embryos for interpolation and extrapolation tasks can be built from stacked sections, while predictions are often generated as continuous clouds, or the other way round. If one side is quantised in z and the other is not, local structure differs at the scale of the section thickness. A neighbourhood or fine-voxel metric can then reward or punish that instead of biology. Before comparing or training on such data, you want to know the section spacing, whether sections are missing, and whether per-section offsets are large enough to matter.

## What the tool does
- `section(X, h, ...)`: assigns cells to slabs of thickness h, sets z to the slab centre, drops a fraction of slabs, and adds per-slab xy offsets. Offsets are either independent N(0, sd^2) (registration jitter) or a random walk (slow drift).
- `detect_sections(z)`: z is "sectioned" when there are at least 20 cells per distinct z level. The spacing is the least-squares fit to the gaps between levels, h = sum(gap) / sum(round(gap / h0)) with h0 the smallest gap. Missing sections = sum(round(gap / h) - 1).
- `estimate_section_drift`: section centroid minus a running median of centroids over 5 neighbouring sections. This only identifies offsets that change from section to section.
- `correct`: removes the estimated offsets and dequantises z by z + U(-h/2, h/2).
- Variance facts. For a smooth density, slab centres have Var(z) inflated by h^2/12 (Sheppard). Uniform dequantisation adds another h^2/12.
- Diagnostics against an independent continuous "truth": mean |cos| between each cell's nearest-neighbour vector and the z axis (0.5 for isotropic local structure), median nearest-neighbour distance next to the Poisson value (3 ln 2 / (4 pi rho))^(1/3), D2-style W1 between pair-distance distributions, and occupancy Dice at 8 µm and 25 µm voxels. These metrics are illustrative reimplementations; check veckit for the official definitions.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/geometry/114-z-section-artifacts/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "114-z-section-artifacts",
      "seed": 7,
      "n_cells": 40000,
      "section_thickness_um": 12.0,
      "z_variance": {
        "var_z_continuous": 4506.56,
        "excess_var_z_sectioned": 13.02,
        "excess_var_z_dequantised": 23.4,
        "h2_over_12": 12.0
      },
      "detection": {
        "continuous_cloud_flagged_sectioned": false,
        "sectioned_flagged": true,
        "true_spacing_um": 12.0,
        "est_spacing_um": 12.0,
        "n_levels": 24,
        "true_missing": 2,
        "est_missing": 2,
        "drift_independent_per_section": {
          "true_offset_rms_um": 7.271,
          "residual_rms_after_correction_um": 4.958,
          "est_vs_true_corr_x": 0.775
        },
        "drift_random_walk": {
          "true_offset_rms_um": 6.876,
          "residual_rms_after_correction_um": 6.906,
          "est_vs_true_corr_x": 0.21
        }
      },
      "metrics_vs_truth": {
        "poisson_median_nn_um_predicted": 5.383,
        "replicate_continuous": {
          "nn_mean_abs_cos_z": 0.4921,
          "nn_median_dist_um": 5.374,
          "d2_w1_um": 0.624,
          "dice_voxel_8um": 0.4118,
          "dice_voxel_25um": 0.9819
        },
        "sectioned_only": {
          "nn_mean_abs_cos_z": 0.0054,
          "nn_median_dist_um": 4.237,
          "d2_w1_um": 0.619,
          "dice_voxel_8um": 0.3863,
          "dice_voxel_25um": 0.9731
        },
        "sectioned_dequantised": {
          "nn_mean_abs_cos_z": 0.4885,
          "nn_median_dist_um": 5.469,
          "d2_w1_um": 0.593,
          "dice_voxel_8um": 0.4071,
          "dice_voxel_25um": 0.9725
        },
        "sectioned_drop8pct": {
          "nn_mean_abs_cos_z": 0.0032,
          "nn_median_dist_um": 4.186,
          "d2_w1_um": 0.814,
          "dice_voxel_8um": 0.3699,
          "dice_voxel_25um": 0.9703
        },
        "sectioned_drop_drift": {
          "nn_mean_abs_cos_z": 0.0031,
          "nn_median_dist_um": 4.242,
          "d2_w1_um": 0.452,
          "dice_voxel_8um": 0.3632,
          "dice_voxel_25um": 0.9616
        },
        "drop_drift_dequantised_only": {
          "nn_mean_abs_cos_z": 0.5016,
          "nn_median_dist_um": 5.484,
          "d2_w1_um": 0.44,
          "dice_voxel_8um": 0.3848,
          "dice_voxel_25um": 0.9619
        },
        "drop_drift_drift_removed_and_dequantised": {
          "nn_mean_abs_cos_z": 0.4984,
          "nn_median_dist_um": 5.571,
          "d2_w1_um": 0.455,
          "dice_voxel_8um": 0.3883,
          "dice_voxel_25um": 0.9658
        }
      }
    }

## Reading the result
- Detection is exact here. The continuous cloud is not flagged. The sectioned one is, with spacing 12.0 µm and 2 of 2 missing sections found.
- z variance: sectioning adds 13.0 µm^2 and dequantising brings the total excess to 23.4, against h^2/12 = 12 and 2 h^2/12 = 24.
- Independent per-section offsets (true RMS 7.3 µm) are partly recovered: correlation 0.78 with the truth, residual 5.0 µm. A random-walk drift of similar size is not recovered (6.9 -> 6.9 µm, correlation 0.21). A slow drift looks exactly like a bent organ, and no coordinate-only method can separate the two.
- Local structure is where sectioning shows. The nearest-neighbour |cos z| falls from 0.49 (replicate) to 0.005, and the median nearest-neighbour distance from 5.37 µm (Poisson prediction 5.38) to 4.24 µm. Dequantising restores both (0.49, 5.47 µm).
- Global geometry barely notices sectioning alone. The D2 W1 is 0.62 µm for the sectioned cloud against 0.62 for the continuous replicate, and 25 µm Dice moves by less than 0.01 (0.973 against 0.982). Dropping 8% of sections raises D2 W1 the most (0.81) and lowers 8 µm Dice to 0.370 (replicate 0.412). Adding drift on top lowers the Dice values further (0.363 at 8 µm, 0.962 at 25 µm), but D2 W1 falls to 0.45, so that metric does not move monotonically with the artefacts.

## Use it on your own predictions
    from tool import detect_sections, estimate_section_drift, correct, nn_vertical_cosine
    det = detect_sections(xyz[:, 2])                 # det["sectioned"], det["spacing"], det["n_missing"]
    c, d = nn_vertical_cosine(xyz)                   # ~0.5 if locally isotropic, ~0 if sectioned
    if det["sectioned"]:
        xyz_fixed = correct(xyz, det["spacing"], rng, levels=det["levels"])
Run it on the reference and on your prediction. If only one of them is sectioned, decide which convention to match before tuning anything at the cell-neighbourhood scale.

## Limits
- Detection assumes z is stored exactly per section. If z has been jittered within the section, use a tolerance (`tol`) or a periodogram of z instead.
- The drift estimator assumes the true section centroid changes smoothly with z, and it needs many cells per section (here about 1700). Centroid noise grows as sd(x) / sqrt(cells per section).
- Uniform dequantisation fixes local isotropy but over-inflates the z variance by h^2/12. It does not restore missing sections.
- Sections are taken as perpendicular to z. Oblique or warped sections need a plane fit first.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
