# Toolkit 087 — What float32 and float16 storage do to expression values and 3D coordinates

**Area:** Submission tooling and data hygiene · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

Narrow float storage saves bytes and is often needed to fit a file size limit. It also overflows, loses integer exactness and, for uncentred coordinates, moves cells. This item measures those effects on synthetic expression and coordinate arrays.

## Why it matters for the next edition
A float16 count matrix overflows above 65504 and stops representing integers exactly above 2048. Spatial coordinates written in raw stage units (thousands of micrometres) lose most of their resolution in float16, so nearest-neighbour structure changes, and neighbourhood metrics move. Float16 can be fine for log-normalised expression. Whether it is fine for coordinates depends on centring. Check the official rules page for which dtypes the upload accepts.

## What the tool does
- `downcast_report(a, dtype)`: converts a float64 array to `dtype` and counts overflow to inf, flush to zero, subnormals, integers no longer exact, the median and max relative error, and the bytes.
- `coord_report(C, dtype, nn_ref)`: for coordinates, the representable spacing at the largest |coordinate|, the max absolute error, the fraction of cells whose nearest neighbour changes, and the number of distinct points left.
- The demo has raw counts with two very high-count genes (means 3e4 and 7e4), a log1p CP10k version, and 3D coordinates with a large offset (about 12000, 8000, 3000) versus the same coordinates centred.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/io/087-precision-downcast/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "raw_counts": [
        {
          "dtype": "float32",
          "overflow_to_inf": 0,
          "flush_to_zero": 0,
          "subnormal": 0,
          "integers_no_longer_exact": 0,
          "exact_integer_limit": 16777216,
          "max_rel_err": 0.0,
          "median_rel_err": 0.0,
          "bytes": 240000,
          "bytes_float64": 480000
        },
        {
          "dtype": "float16",
          "overflow_to_inf": 1500,
          "flush_to_zero": 0,
          "subnormal": 0,
          "integers_no_longer_exact": 1412,
          "exact_integer_limit": 2048,
          "max_rel_err": 0.00026976,
          "median_rel_err": 0.0,
          "bytes": 120000,
          "bytes_float64": 480000
        }
      ],
      "log1p_cp10k": [
        {
          "dtype": "float32",
          "overflow_to_inf": 0,
          "flush_to_zero": 0,
          "subnormal": 0,
          "integers_no_longer_exact": 0,
          "exact_integer_limit": 16777216,
          "max_rel_err": 5.95375e-08,
          "median_rel_err": 2.09154e-08,
          "bytes": 240000,
          "bytes_float64": 480000
        },
        {
          "dtype": "float16",
          "overflow_to_inf": 0,
          "flush_to_zero": 0,
          "subnormal": 0,
          "integers_no_longer_exact": 0,
          "exact_integer_limit": 2048,
          "max_rel_err": 0.000487581,
          "median_rel_err": 0.000171757,
          "bytes": 120000,
          "bytes_float64": 480000
        }
      ],
      "coords_uncentred": [
        {
          "dtype": "float32",
          "max_abs_coord": 12369.3,
          "spacing_at_max": 0.000976562,
          "max_abs_err": 0.000486919,
          "nn_changed_frac": 0.0,
          "distinct_points": 1500
        },
        {
          "dtype": "float16",
          "max_abs_coord": 12369.3,
          "spacing_at_max": 8.0,
          "max_abs_err": 3.99948,
          "nn_changed_frac": 0.170667,
          "distinct_points": 1498
        }
      ],
      "coords_centred": [
        {
          "dtype": "float32",
          "max_abs_coord": 488.078,
          "spacing_at_max": 3.05176e-05,
          "max_abs_err": 1.51588e-05,
          "nn_changed_frac": 0.0,
          "distinct_points": 1500
        },
        {
          "dtype": "float16",
          "max_abs_coord": 488.078,
          "spacing_at_max": 0.25,
          "max_abs_err": 0.122629,
          "nn_changed_frac": 0.00133333,
          "distinct_points": 1500
        }
      ]
    }

## Reading the result
- Raw counts, float16: 1500 values overflow to inf (every cell of the 7e4-mean gene) and 1412 integers are no longer exact (exact limit is 2048). Float32 loses nothing (exact up to 16,777,216).
- Log-normalised values are safe in float16: no overflow, maximum relative error 0.000488 (about 2^-11), at a quarter of the float64 size (120,000 bytes against 480,000).
- Uncentred coordinates in float16 have spacing 8.0 at the largest value. The maximum error is 3.99948, and the nearest neighbour changes for 17.07% of cells; 1498 of 1500 points stay distinct. Float32 keeps spacing 0.000977 and changes no neighbour.
- Centring the coordinates first (largest value 488.078) cuts the float16 spacing to 0.25, and the changed-neighbour fraction falls to 0.13%.

## Use it on your own predictions
    import anndata as ad, numpy as np
    from tool import downcast_report, coord_report
    a = ad.read_h5ad("prediction.h5ad")
    X = a.X.toarray() if hasattr(a.X, "toarray") else np.asarray(a.X)
    print(downcast_report(X, np.float16))
    C = np.asarray(a.obsm["spatial_3D"], dtype=float)
    print(coord_report(C - C.mean(0), np.float16))

Check whether centring is allowed: moving the origin may matter for tasks scored in absolute coordinates, so confirm on the official rules page before shifting, and record the offset you removed. Default to float32 for coordinates when the size limit allows it.

## Limits
- The neighbour-change measure is brute force and meant for a few thousand cells; subsample larger files.
- Only float32 and float16 are covered; no bfloat16, integer quantisation or compression codecs.
- Synthetic data. The numbers show the mechanism and are not predictions for any real file.
- Rounding error here is measured against the float64 input; it ignores any error already in the prediction.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
