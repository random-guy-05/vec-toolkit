# Methods Kit 147 — Simulating expression from a regulatory network with Hill-function ODEs

**Area:** Gene regulatory networks · **Kind:** build · **Runtime:** ~2 s · **Dependencies:** NumPy

A regulatory network drawn as arrows says little about the levels it produces. Writing one ordinary differential equation per gene, with Hill functions for regulation, turns the wiring into predicted expression, knockouts and time courses. This item gives a small, readable simulator with AND or OR logic, a Runge-Kutta integrator and checks against closed forms.

**Background:** Hill-type dynamical models of gene regulation, as in Alon, "An Introduction to Systems Biology" (Chapman & Hall/CRC, 2006); the Hill equation is from A. V. Hill (1910). A minimal NumPy implementation of that modelling idea.

## Where it helps
- Generating synthetic expression with known ground-truth wiring to test network-inference methods.
- Asking what a proposed circuit in an embryo (a transcription factor cascade, a signal-response module) predicts for time courses and knockouts before looking at data.
- Fitting K, n and rates to time-series data of a handful of genes.

## How it works
For gene i: dx_i/dt = a_i (leak_i + (1 - leak_i) R_i(x)) - gamma_i x_i. Each activator j contributes x_j^n / (K_ij^n + x_j^n) and each repressor K_ij^n / (K_ij^n + x_j^n). With AND logic the activator terms multiply; with OR logic they combine as 1 - prod(1 - term). Repressor terms always multiply. The solution stays between 0 and a_i / gamma_i. Integration is classical RK4. A constitutive gene has x(t) = (a / gamma)(1 - exp(-gamma t)), which the tests use to check accuracy; halving the step lowers the error by about 16 times. Steady states are found by integrating until the derivative vanishes. A knockout sets the gene's production to zero.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/gene-networks/147-hill-function-ode-network-simulator/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "147-hill-function-ode-network-simulator",
      "seed": 7,
      "steady_state_reached_at_time": 49.12,
      "steady_states": {
        "wild_type": {
          "Inp": 1.0,
          "Ta": 1.2351,
          "Tb": 2.8415,
          "Tc": 1.4207,
          "Out": 0.7158
        },
        "knockout_Inp": {
          "Inp": 0.0,
          "Ta": 0.04,
          "Tb": 0.0898,
          "Tc": 0.0449,
          "Out": 0.0964
        },
        "knockout_Ta": {
          "Inp": 1.0,
          "Ta": 0.0,
          "Tb": 0.08,
          "Tc": 0.04,
          "Out": 0.089
        },
        "knockout_Tb": {
          "Inp": 1.0,
          "Ta": 1.2351,
          "Tb": 0.0,
          "Tc": 1.4207,
          "Out": 0.06
        },
        "knockout_Tc": {
          "Inp": 1.0,
          "Ta": 1.2351,
          "Tb": 2.8415,
          "Tc": 0.0,
          "Out": 2.7841
        }
      },
      "spread_of_end_states_from_20_random_starts": 4e-10,
      "ta_time_to_half_maximum": 1.68,
      "rk4_error_vs_closed_form_dt_0.1": 7.99e-08
    }

</details>

## Reading the result
The demo network is Inp -> Ta -> {Tb, Tc}, with Tb activating Out and Tc repressing it. The wild-type steady state is Inp 1.0, Ta 1.2351, Tb 2.8415, Tc 1.4207, Out 0.7158 (reached at t = 49.12 for the derivative tolerance used). Twenty random starting points end within 4e-10 of one another, so there is a single attractor. Ta takes 1.68 time units to reach half its final level. Knockouts behave as the wiring says: losing the repressor Tc raises Out to 2.7841, while losing the activator Tb drops it to 0.06 (only the small leak is left). Losing Inp or Ta leaves every downstream gene at its leak level (for example Tb 0.0898 and 0.08). The last line shows the integrator error against the closed form of a constitutive gene: 8e-08 at dt = 0.1.

## Use it in your own project
`HillNetwork(names, A, R, a, gamma, K, n, leak, logic)` with boolean (genes, genes) matrices `A` and `R` where entry [i, j] means gene j regulates gene i. `rk4(net, x0, t_end, dt)` returns times and a (steps, genes) trajectory, `steady_state(net)` the fixed point, `net.knockout(gene)` a knockout copy. To make data for an inference method, run several knockouts or initial conditions and add measurement noise. For stiff or large systems, move to SciPy's solve_ivp, or to a modelling package such as Tellurium or COPASI.

## Limits
- Deterministic: no intrinsic noise, so a bistable circuit stays in whichever basin it starts in (see item 148).
- A shared Hill coefficient and half-activation constants are simplifications; real promoters are fitted case by case.
- No transcription or translation delay, no spatial transport.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
