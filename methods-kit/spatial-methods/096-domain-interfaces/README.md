# Methods Kit 096 — Detecting the interfaces between spatial domains

**Area:** spatial-methods · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Locate internal interfaces in a segmented tissue and measure physical contact lengths between region labels. An anisotropic grid shows why edge direction and spacing matter.

**Background:** Digital boundary geometry and topology, Rosenfeld, JACM 1970. This example sums shared pixel faces on a rectangular grid.

## Where it helps

Quantify contacts between tissues or measure how segmentation edits affect interface length. The edge coordinates can be overlaid on the source image to check discontinuities and tiny fragments.

## How it works

Compare horizontal and vertical adjacent pixels. Save the midpoint and unordered label pair whenever labels disagree. An edge between horizontally adjacent pixel centres contributes one vertical pixel spacing and vice versa.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/spatial-methods/096-domain-interfaces/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "096-domain-interfaces",
      "seed": 7,
      "grid_spacing_yx": [
        0.8,
        0.5
      ],
      "clean_interface_length": {
        "0|1": 33.1,
        "1|2": 15.0
      },
      "noisy_interface_length": {
        "0|1": 83.2,
        "0|2": 6.8,
        "1|2": 67.3
      }
    }

</details>

## Reading the result

The clean segmentation has interfaces 0–1 and 1–2. Random single-pixel errors inflate both lengths and create spurious 0–2 contacts.

## Use it in your own project

Pass an integer (rows, columns) array and physical `spacing=(dy, dx)` to `interfaces` or `contact_lengths`. Use scikit-image contour tools when you need connected contours or subpixel geometry.

## Limits

Face-length sums measure the raster boundary, which can overestimate a diagonal continuous interface. Crop edges and contacts outside the image are excluded.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
