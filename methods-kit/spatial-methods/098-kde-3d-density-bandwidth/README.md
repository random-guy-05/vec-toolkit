# Methods Kit 098 — 3D cell density by kernel estimation with bandwidth selection

**Area:** spatial-methods · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Estimate three-dimensional cell density with Gaussian kernels and choose bandwidth by leave-one-out likelihood. The example checks whether smoothing keeps two tissue density peaks distinct.

**Background:** Multivariate kernel density, Parzen, Annals of Mathematical Statistics 1962. Likelihood cross-validation for smoothing, Duin, IEEE Transactions on Computers 1976.

## Where it helps

Map relative cell concentration across a registered three-dimensional specimen from point coordinates. Evaluating at grid points or along an anatomical axis makes small and large features comparable across sections.

## How it works

The density is the mean of isotropic three-dimensional Gaussian kernels centred at the cells. Evaluate each held-out cell against all the others across a bandwidth grid and choose the bandwidth with the largest average log density.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/spatial-methods/098-kde-3d-density-bandwidth/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "098-kde-3d-density-bandwidth",
      "seed": 7,
      "bandwidth_candidates": [
        0.07,
        0.0922,
        0.1214,
        0.16,
        0.2107,
        0.2775,
        0.3655,
        0.4814,
        0.6341,
        0.8351,
        1.1
      ],
      "loo_mean_log_density": [
        -1.0489,
        -0.7237,
        -0.6156,
        -0.632,
        -0.7495,
        -0.9793,
        -1.3358,
        -1.8073,
        -2.3488,
        -2.9194,
        -3.5216
      ],
      "selected_bandwidth": 0.1214,
      "density_left_midpoint_right": [
        1.9361,
        0.0915,
        2.0701
      ]
    }

</details>

## Reading the result

The selected bandwidth is 0.1214 and the density between the two clusters is far below both cluster-centre values. The broadest bandwidths score worst on held-out cell locations.

## Use it in your own project

Call `select_bandwidth(cells, candidates)` with an (n, 3) cell array and then `density(cells, query, bandwidth)` for an (m, 3) query array. Use physical units in all three dimensions. scikit-learn's KernelDensity offers tree-backed evaluation.

## Limits

The estimate integrates to one across all space. Multiply by observed cell count for sample intensity, and account for tissue edges, missing regions and uneven sampling if you need absolute density.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
