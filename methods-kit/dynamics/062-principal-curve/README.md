# Methods Kit 062 — Fitting a principal curve to a trajectory

**Area:** Trajectories, velocity and fate · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A principal curve is a smooth curve that runs through the middle of a point cloud, where each point of the curve is the average of the cells that project onto it. It turns a low-dimensional embedding of a developmental trajectory into an ordered path and a position for each cell. This item implements the project-then-smooth alternation and shows it recovering a planted arc where a straight line (the first principal component) cannot.

**Background:** Principal curves; Hastie & Stuetzle, Journal of the American Statistical Association 1989. A minimal NumPy implementation of the idea (local-linear smoother, polyline projection), not the published software.

## Where it helps
- Getting an ordering and a smooth path from cells embedded in a few PCs or latent dimensions when the trajectory is curved.
- Fitting gene trends against position along the path afterwards (item 073).
- Tracing a 3D tissue axis from cell coordinates (a curved notochord, gut tube or somite column) and measuring position along it.

## How it works
Start with the first principal component as the initial parameter `lambda` for each cell. Then repeat: (1) smooth each coordinate of the data against `lambda` with a Gaussian-kernel local-linear regression evaluated on a grid of knots, giving the curve `f(lambda)`; (2) project every cell onto the polyline through the knots; (3) replace `lambda` by the arc length of the projection, rescaled to 0..1. The loop stops when the summed squared distance to the curve stops falling.

The main choice is the bandwidth (a fraction of curve length). Too small and the curve chases noise, too large and it cuts corners.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/dynamics/062-principal-curve/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "062-principal-curve",
      "seed": 7,
      "n_cells": 500,
      "noise_sd": 0.07,
      "curve_length": 3.2727,
      "true_arc_length": 3.1416,
      "mean_abs_radial_error_of_curve": 0.0265,
      "max_abs_radial_error_of_curve": 0.0995,
      "spearman_position_vs_true_angle": 0.9968,
      "residual_over_perpendicular_noise_floor": 1.2214,
      "straight_line_residual_over_noise_floor": 19.3628,
      "iterations": 58,
      "sse_first_last": [
        3.664,
        2.993
      ]
    }

## Reading the result
The demo has 500 cells on a half circle (true length 3.1416, noise sd 0.07 per coordinate). The fitted curve has length 3.2727, mean radial error 0.0265 (max 0.0995), and the position along it matches the true angle at Spearman 0.9968. The residual is 1.2214 times the perpendicular noise floor `n sd^2` (the excess comes from the curve ends and a little smoothing bias), against 19.36 for the straight-line fit. The squared distance falls from 3.664 to 2.993 over 58 iterations.

## Use it in your own project
    from tool import principal_curve
    fit = principal_curve(X, bandwidth=0.08)   # X: (n_cells, d)
    fit['lam']     # (n_cells,) position along the curve, 0..1
    fit['knots']   # (80, d) points of the curve

Standardise features first if they have different scales. For large data replace the dense cell-by-knot projection by chunking or use `princurve` in R / `slingshot`, which fits several curves over clusters.

## Limits
One curve only: branching data need a curve per branch. Open curves have end effects, because noise along the tangent at an end pushes cells to the endpoint. No closed curves (see item 072 for a circle). The bandwidth must be chosen by hand or by cross-validation.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
