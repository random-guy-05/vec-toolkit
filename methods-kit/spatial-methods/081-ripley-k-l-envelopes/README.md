# Methods Kit 081 — Ripley's K and L with edge correction and simulation envelopes

**Area:** spatial-methods · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Ripley's K function asks whether cells are more clustered or more evenly spaced than random placement would give, at every distance scale at once. This item gives an exact isotropic edge correction for a rectangular window, the variance-stabilised L function, and a Monte Carlo test against complete spatial randomness (CSR) whose p-value is valid over all distances together, not just pointwise.

**Background:** K function and isotropic edge correction, Ripley, Journal of Applied Probability 1976 and J. Royal Statistical Society B 1977; L function, Besag 1977 (discussion of Ripley 1977); Monte Carlo tests, Besag & Diggle, Applied Statistics 1977. Thomas cluster process, Thomas, Biometrika 1949. This is a minimal NumPy implementation of these ideas, not a port of spatstat.

## Where it helps
Imaging-based spatial data (MERFISH, seqFISH, CODEX, light-sheet nuclei) where you want to know whether one cell type forms clusters, is spread evenly (as with lateral inhibition or contact repulsion), or is random, and at what length scale. It is also a quick check on simulated tissues: a model of an embryo that places cells uniformly will have L(r) − r ≈ 0, while real tissue usually does not. The same code works on any 2D section; for 3D use a box and a sphere-fraction correction (see Limits).

## How it works
For n points in a window of area A,

    K(r) = A / (n (n-1)) * sum_{i != j} w_ij 1[d_ij <= r],   L(r) = sqrt(K(r) / pi)

Under CSR K(r) = pi r^2, so L(r) − r = 0. Clustering gives L − r > 0, regular spacing L − r < 0.

- **Edge correction.** A cell near the edge has part of its circle of radius d_ij outside the window, so neighbours there are never seen. Ripley's weight w_ij is 1 / (fraction of that circle inside the window). `circle_fraction_inside` computes it exactly for a rectangle: each side closer than d removes an arc of half-angle arccos(a/d), and when a corner lies inside the circle the two arcs overlap by alpha1 + alpha2 − pi/2, which is added back. It is valid for r up to half the shorter side.
- **Envelopes and a global test.** Simulate CSR with the same n, compute L − r for each simulation, and report the pointwise min/max envelope. Checking "is the curve outside the envelope at some r" is not a valid test (it tests many r at once). Instead the statistic T = max_r |L(r) − r| is compared with the same statistic in the simulations: p = (1 + #{T_sim >= T_obs}) / (n_sim + 1).
- **Reference processes.** A Thomas process (Poisson parents, Poisson offspring with Gaussian spread sigma) has the closed form K(r) = pi r^2 + (1 − exp(−r^2 / 4 sigma^2)) / kappa, which checks the estimator. Random sequential inhibition gives a hard-core pattern with K(r) = 0 below the minimum distance.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/spatial-methods/081-ripley-k-l-envelopes/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "081-ripley-k-l-envelopes",
      "seed": 7,
      "window": [
        2.0,
        1.0
      ],
      "r": [
        0.02,
        0.05,
        0.08,
        0.11,
        0.14,
        0.17,
        0.2
      ],
      "patterns": {
        "csr": {
          "n": 300,
          "L_minus_r": [
            -0.0,
            -0.001,
            -0.0035,
            -0.005,
            -0.0023,
            -0.0021,
            -0.002
          ],
          "envelope_lo": [
            -0.0049,
            -0.0045,
            -0.0054,
            -0.0054,
            -0.0045,
            -0.0048,
            -0.0046
          ],
          "envelope_hi": [
            0.003,
            0.0031,
            0.0042,
            0.0048,
            0.0064,
            0.0046,
            0.0053
          ],
          "monte_carlo_p": 0.06
        },
        "clustered": {
          "n": 373,
          "L_minus_r": [
            0.0185,
            0.0405,
            0.0439,
            0.0364,
            0.0265,
            0.0182,
            0.0123
          ],
          "envelope_lo": [
            -0.0037,
            -0.0045,
            -0.0046,
            -0.0032,
            -0.0031,
            -0.0038,
            -0.004
          ],
          "envelope_hi": [
            0.0028,
            0.0024,
            0.005,
            0.0063,
            0.0057,
            0.0055,
            0.005
          ],
          "monte_carlo_p": 0.01
        },
        "regular": {
          "n": 300,
          "L_minus_r": [
            -0.02,
            -0.0066,
            -0.0074,
            -0.0037,
            -0.005,
            -0.0025,
            -0.0028
          ],
          "envelope_lo": [
            -0.0051,
            -0.0038,
            -0.0045,
            -0.0041,
            -0.0037,
            -0.0031,
            -0.004
          ],
          "envelope_hi": [
            0.0045,
            0.0046,
            0.0046,
            0.0059,
            0.0065,
            0.0056,
            0.0053
          ],
          "monte_carlo_p": 0.01
        }
      },
      "mean_K_over_pi_r2_for_CSR": {
        "r": [
          0.1,
          0.2,
          0.25
        ],
        "corrected_ratio": [
          1.005,
          1.01,
          1.012
        ],
        "naive_ratio": [
          0.945,
          0.888,
          0.858
        ]
      },
      "thomas_process_check": {
        "estimated_K": [
          0.0065,
          0.0325,
          0.0604,
          0.0842,
          0.1088,
          0.1389,
          0.1746
        ],
        "closed_form_K": [
          0.0065,
          0.0329,
          0.0617,
          0.0863,
          0.1114,
          0.1408,
          0.1757
        ]
      }
    }

## Reading the result
- **CSR (300 cells):** L − r stays inside the envelope at every r and the global test gives p = 0.06, so randomness is not rejected at 0.05.
- **Clustered (Thomas, 373 cells):** L − r peaks at 0.0439 at r = 0.08, far above the envelope maximum of about 0.005 there, and p = 0.01, the smallest value possible with 99 simulations.
- **Regular (hard core 0.035):** at r = 0.02 there are no pairs, so L − r = −0.02 = −r, below the envelope floor of −0.0051; p = 0.01.
- **Edge correction:** averaged over 60 CSR patterns, the corrected K / (pi r^2) is 1.005, 1.010 and 1.012 at r = 0.1, 0.2 and 0.25, while the naive count gives 0.945, 0.888 and 0.858. The naive bias grows with r because a larger share of each circle falls outside the window.
- **Thomas check:** the mean estimated K agrees with the closed form to within about 2–3% (for example 0.0604 against 0.0617 at r = 0.08).

## Use it in your own project
- `ripley_k(X, window, r, edge_correction=True)`: `X` is `(n, 2)` coordinates in `[0, W] x [0, H]`, `window = (W, H)`, `r` a 1D array with `max(r) <= min(W, H) / 2`. Returns K at each r.
- `l_function(K)`, `circle_fraction_inside(x, y, d, W, H)`.
- `envelope_test(X, window, r, n_sim, rng)` returns `obs` (L − r), `lo`, `hi` and the global `p`.
- `thomas(...)`, `thomas_k(...)`, `hard_core(...)`, `csr(...)` generate reference patterns.

For one cell type within a tissue of irregular shape, simulate the null by relabelling or by sampling within the tissue mask rather than the full rectangle, otherwise the tissue outline itself looks like clustering. The pair table is O(n^2) memory; above a few thousand cells use a grid or KD-tree neighbour search. For production work use spatstat (R) or pointpats / astropy's `RipleysKEstimator` (Python).

## Limits
Rectangular windows only (other shapes need a polygon-circle intersection). Stationarity and isotropy are assumed: a density gradient across the tissue also raises K. The envelope test is conditional on n. 3D data need the sphere analogue (surface fraction of a sphere inside a box), which is not implemented here.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
