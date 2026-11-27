# Toolkit 196 — Writing a 2D SVG projection of a 3D cell cloud (no plotting library)

**Area:** onboarding · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Looking at a prediction is the fastest sanity check there is. A mirrored embryo, a collapsed organ or a missing cell type is often obvious in a picture and invisible in a table. This item is a small SVG writer that projects a 3D cell cloud onto two axes, colours cells by category and writes a file any browser opens, using only NumPy and the standard library.

## Why it matters for the next edition
3D tasks ask for cell clouds with coordinates, and remote or locked-down environments do not always have plotting libraries. A deterministic, dependency-free picture of the prediction next to the training stages catches gross errors before a metric is computed, and the SVG hash gives a cheap regression check between runs.

## What the tool does
`write_svg(xyz, labels, view="xy", max_points=None, seed=0)`:
- orthographic projection onto two axes (`xy`, `xz` or `yz`), keeping the aspect ratio;
- y flipped so that +v points up;
- painter's order: cells with smaller values on the dropped axis are drawn first;
- optional deterministic subsampling to `max_points` (seeded, order preserved);
- an Okabe-Ito colour-blind-safe palette (8 colours, cycled), a legend, and XML-escaped labels.

`run` draws a toy embryo (an ellipsoid with posterior, ventral, heart-like and other regions) and reports what it wrote. `--out file.svg` saves the picture.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/onboarding/196-svg-embryo-projection/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "view": "xy",
      "cells": 2500,
      "circles_drawn": 2000,
      "categories": {
        "heart_like": 146,
        "other": 1406,
        "posterior_tissue": 577,
        "ventral_tissue": 371
      },
      "svg_bytes": 199194,
      "svg_sha256_16": "1d7b9ff8031af5ee",
      "written_to": null
    }

## Reading the result
- 2500 cells, 2000 circles drawn after deterministic subsampling.
- Categories: 146 heart_like, 1406 other, 577 posterior_tissue, 371 ventral_tissue. Small categories stay visible because each has its own colour.
- The SVG is 199,194 bytes, roughly 100 bytes per circle; keep `max_points` in the low thousands for files you share.
- `svg_sha256_16` (1d7b9ff8031af5ee) is identical on every run with the same seed. If it changes after you edit your pipeline, something changed in the coordinates or labels.

## Use it on your own predictions
    python3 future-edition/onboarding/196-svg-embryo-projection/tool.py --seed 7 --out toy.svg --view xz

    from tool import write_svg
    svg = write_svg(xyz, cell_types, view="xy", max_points=3000, seed=0, title="prediction")
    open("prediction.svg", "w").write(svg)
Draw the prediction and the nearest training stage with the same view and compare them side by side.

## Limits
- Orthographic projection only; dense clouds hide interior structure. Draw thin slabs (filter on the dropped axis) to look inside.
- More than 8 categories reuse colours.
- No axis ticks or scale bar; the caption states which axes are shown.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
