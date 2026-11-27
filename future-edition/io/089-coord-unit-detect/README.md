# Toolkit 089 — Guessing the unit of 3D cell coordinates from nearest-neighbour spacing

**Area:** Submission tooling and data hygiene · **Kind:** build · **Runtime:** ~2 s · **Dependencies:** NumPy

Coordinates in `obsm['spatial_3D']` have a unit that the array itself does not record. A file in millimetres or in pixels looks like a valid float array. This item estimates the unit from the median nearest-neighbour distance and flags odd axes: a constant axis, or a z axis that is really a section index.

## Why it matters for the next edition
Spatial tasks are scored on geometry (distances, neighbourhoods, point-cloud agreement). A prediction at the wrong scale, or with z holding section numbers, can have the right shape and a ruinous geometry. A median nearest-neighbour spacing of order ten micrometres is a physical fact about densely packed tissue, so it gives a unit check that needs no reference data. Which unit the challenge expects is a rules question; check the official rules page.

## What the tool does
- `nn_distances(C, max_n=3000)` gives the nearest-neighbour distance for up to 3000 sampled cells against all cells, by direct differences.
- `detect_units(C, expected_nn_um=(4.0, 30.0))` takes the median NN distance d, converts it under each candidate unit (`um`, `mm`, `m`, `nm`, `0.1um_px`) with `implied_nn_um = d / factor`, and marks units whose implied spacing is inside the assumed range. The verdict is `unambiguous` (one unit fits), `ambiguous` (several) or `none_plausible`. It also gives the pixel size that would make d plausible.
- `axis_checks(C)` flags `constant_axis`, `integer_levels_section_index?` (integer values with few levels) and `extent_tiny_vs_other_axes`.

The 4-30 µm range is an assumption about dense tissue; change it for your tissue.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/io/089-coord-unit-detect/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "assumed_nn_range_um": [
        4.0,
        30.0
      ],
      "variants": [
        {
          "variant": "um",
          "true_unit": "um",
          "median_nn": 8.20794,
          "best_unit": "um",
          "verdict": "unambiguous",
          "axis_flags": {}
        },
        {
          "variant": "mm",
          "true_unit": "mm",
          "median_nn": 0.00820794,
          "best_unit": "mm",
          "verdict": "unambiguous",
          "axis_flags": {}
        },
        {
          "variant": "m",
          "true_unit": "m",
          "median_nn": 8.20794e-06,
          "best_unit": "m",
          "verdict": "unambiguous",
          "axis_flags": {}
        },
        {
          "variant": "nm",
          "true_unit": "nm",
          "median_nn": 8207.94,
          "best_unit": "nm",
          "verdict": "unambiguous",
          "axis_flags": {}
        },
        {
          "variant": "pixels_0.1um",
          "true_unit": "0.1um_px",
          "median_nn": 82.0794,
          "best_unit": "0.1um_px",
          "verdict": "unambiguous",
          "axis_flags": {}
        },
        {
          "variant": "z_section_index",
          "true_unit": null,
          "median_nn": 1.91857,
          "best_unit": "um",
          "verdict": "none_plausible",
          "axis_flags": {
            "2": [
              "integer_levels_section_index?"
            ]
          }
        },
        {
          "variant": "flat_z",
          "true_unit": null,
          "median_nn": 0.688826,
          "best_unit": "um",
          "verdict": "none_plausible",
          "axis_flags": {
            "2": [
              "constant_axis"
            ]
          }
        }
      ]
    }

## Reading the result
- The synthetic tissue has a median NN distance of 8.20794 in micrometres. The same cloud stored in mm, m, nm or 0.1 µm pixels gives 0.00820794, 8.20794e-06, 8207.94 and 82.0794. Each is recognised as the right unit, with verdict `unambiguous`.
- `z_section_index`: z replaced by integer section numbers shrinks the median NN distance to 1.91857, so no unit fits (`none_plausible`) and axis 2 is flagged `integer_levels_section_index?`. The `best_unit` printed there (`um`) is only the nearest of the candidates; ignore it when the verdict is `none_plausible`.
- `flat_z`: z set to 0 gives median NN 0.688826 (`none_plausible`) and axis 2 is flagged `constant_axis`.
- The detector works because the demo cloud has a known spacing. Real tissue with sparse or clumped cells can have a median spacing outside the assumed range.

## Use it on your own predictions
    import anndata as ad
    from tool import detect_units
    a = ad.read_h5ad("prediction.h5ad")
    r = detect_units(a.obsm["spatial_3D"], expected_nn_um=(LOW, HIGH))
    print(r["verdict"], r["best_unit"], r["multiply_by_to_get_um"], r["axes"])

Choose `(LOW, HIGH)` from the tissue you are predicting. Compare the detected unit with what the task description and official rules page say; if they differ, find out why before rescaling.

## Limits
- It is a plausibility check on spacing, not a proof of the unit. Two units that differ by less than the width of the assumed range can both fit, giving `ambiguous`.
- Cell density in a prediction may not match real tissue: a model may output merged or sparse cells. A prediction with cell counts far below real tissue density gives a larger NN distance than real tissue.
- Only median NN is used; anisotropic voxel sizes or sampling of a thin slab can distort it.
- Tested on a jittered-lattice synthetic cloud.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
