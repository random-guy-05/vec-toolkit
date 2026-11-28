# Methods Kit 148 — Toggle-switch bistability and noise-driven fate choice

**Area:** Gene regulatory networks · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

A pair of genes that repress each other is the simplest circuit that can hold a cell in one of two states, which makes it the standard minimal model of a binary fate decision. This item finds the fixed points and their stability exactly, derives where the two-state regime begins, and simulates noisy cells to show fate choice, the effect of a small bias and noise-driven switching.

**Background:** The genetic toggle switch, Gardner, Cantor & Collins, Nature 2000. The symmetric analysis follows the usual dimensionless two-gene model; this is a minimal NumPy implementation of that model, not of the published circuit.

## Where it helps
- Reasoning about two competing lineage regulators in a progenitor cell: when does mutual repression give two stable fates, and what decides which cell takes which?
- Interpreting a small bias (a signal, a gene-dosage difference) as a shift in the fraction of cells choosing each fate.
- Understanding why noise matters: it breaks the symmetry at the decision point and can flip a committed cell.

## How it works
Dimensionless model: dx/dt = a(1 + beta)/(1 + y^n) - x and dy/dt = a/(1 + x^n) - y. Fixed points satisfy y = f(x), x = (1 + beta) f(y) with f(u) = a/(1 + u^n); this reduces to one equation, solved by a sign-change scan and bisection. At a fixed point the Jacobian is [[-1, -s_y], [-s_x, -1]] with s = a n u^(n-1)/(1 + u^n)^2, so its eigenvalues are -1 +/- sqrt(s_x s_y) and the point is stable when s_x s_y < 1. In the symmetric case (beta = 0) the middle fixed point has x(1 + x^n) = a and loop gain n x^n/(1 + x^n); it turns unstable when the gain passes 1, at x_c^n = 1/(n - 1), so a_c = x_c (1 + x_c^n). For n = 2 this is exactly a = 2. Noise is added as Euler-Maruyama steps with a constant noise amplitude sigma.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/gene-networks/148-toggle-switch-bistability-fate-choice/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "148-toggle-switch-bistability-fate-choice",
      "seed": 7,
      "hill_coefficient": 2.0,
      "critical_a_closed_form": 2.0,
      "fixed_points": {
        "a=1.5": [
          {
            "x": 0.861,
            "y": 0.861,
            "stable": true
          }
        ],
        "a=2.5": [
          {
            "x": 0.5,
            "y": 2.0,
            "stable": true
          },
          {
            "x": 1.115,
            "y": 1.115,
            "stable": false
          },
          {
            "x": 2.0,
            "y": 0.5,
            "stable": true
          }
        ],
        "a=4.0": [
          {
            "x": 0.268,
            "y": 3.732,
            "stable": true
          },
          {
            "x": 1.379,
            "y": 1.379,
            "stable": false
          },
          {
            "x": 3.732,
            "y": 0.268,
            "stable": true
          }
        ]
      },
      "fate_choice_from_symmetric_state_a=3": {
        "fraction_x_high": 0.487,
        "mean_gap_abs_x_minus_y": 1.914,
        "fraction_undecided_gap_below_0.5": 0.042
      },
      "fraction_x_high_by_bias": {
        "beta=-0.10": 0.057,
        "beta=-0.03": 0.328,
        "beta=+0.00": 0.527,
        "beta=+0.03": 0.657,
        "beta=+0.10": 0.91
      },
      "monostable_a=1.5_mean_abs_gap": 0.449,
      "fraction_switched_after_t_100_from_x_high": {
        "sigma=0.1": 0.0,
        "sigma=0.2": 0.03,
        "sigma=0.3": 0.312,
        "sigma=0.4": 0.465
      }
    }

## Reading the result
With Hill coefficient 2 the closed-form critical production rate is 2.0. At a = 1.5 there is one stable state with x = y = 0.861. At a = 2.5 there are three fixed points: two stable states (x, y) = (0.5, 2.0) and (2.0, 0.5), and the unstable symmetric point at 1.115. At a = 4 the states are (0.268, 3.732) and (3.732, 0.268), with the saddle at 1.379.

For a = 3 and noise amplitude 0.25, 600 cells that start at the symmetric point split 0.487 into the x-high fate (mean absolute gap between x and y is 1.914, and only 0.042 of cells remain undecided). A small bias in production of x moves the split: 0.057 at beta = -0.10, 0.328 at -0.03, 0.527 at 0, 0.657 at +0.03 and 0.91 at +0.10. In the monostable case (a = 1.5) cells stay near each other (mean gap 0.449). Starting from the x-high state, the fraction that has switched to y-high by t = 100 is 0.0 at sigma = 0.1, 0.03 at 0.2, 0.312 at 0.3 and 0.465 at 0.4.

## Use it in your own project
`fixed_points(a, n, beta)` returns (x, y, stable) triples; `critical_strength(n)` the bifurcation value; `simulate_cells(a, n, beta, sigma, n_cells, t_end, dt, rng, start)` returns end states for independent noisy cells. To use it on data, fit a and n from the high and low levels of the two genes (the stable levels are 'a/(1 + high^n)' and so on) and read the fraction of cells in each state as a function of a signal that shifts beta. Larger circuits are better handled by a general simulator (see item 147) or by a bifurcation package such as AUTO or PyDSTool.

## Limits
- The model has no cooperativity beyond the Hill coefficient, no promoter states and no bursty transcription; noise is additive and Gaussian.
- The fate fractions depend on the noise amplitude and decision time, so the numbers are illustrative.
- Real fate decisions also involve division, signalling and chromatin, which this circuit leaves out.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
