# Methods Kit 164 — Clock and wavefront: somite size from clock period and wavefront speed

**Area:** Developmental models · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

Vertebrate segments (somites) form one after another as a determination front moves down the body axis while cells carry an oscillating clock. This item simulates a row of clocks and a moving front, freezes each cell's phase when the front passes, and shows that segment length is clock period times front speed, how a phase wave along the axis changes that, and how noise in individual clocks makes boundaries ragged when cells are not coupled.

**Background:** The clock and wavefront model; Cooke and Zeeman, Journal of Theoretical Biology, 1976. The oscillator itself was found later (for example Palmeirim et al., Cell, 1997, cyclic gene expression in chick presomitic mesoderm). This is a minimal NumPy toy of the idea, not a model of a gene network.

## Where it helps
Predicting how segment size should change when the clock period or the speed of axis extension changes (temperature, mutants, species comparison), and why segment number scales with body length. Reading a live-reporter kymograph: the slope of the front and the period give the expected segment length, and any phase wave along the axis corrects it. The same frozen-phase idea underlies models of periodic gene expression read out by a travelling threshold.

## How it works
- The front is at `x_f(t) = v t`. A cell at `x_j` freezes when `x_f ≥ x_j`, i.e. at time `x_j/v`, with the phase it has reached then.
- All clocks in phase, period `T`: the frozen phase in cycles is `x/(vT)`, so the integer part changes every `vT`: segment length `v T`.
- A phase wave `φ(x, t) = 2π(t − x/c)/T`: the frozen phase is `x(1/v − 1/c)/T`, so the length is `v T/(1 − v/c)`. A wave moving with the front (`c > 0`) lengthens segments; a wave moving against it (`c < 0`) shortens them.
- Simulation: phases are time-stepped (`dt = T/400`, so the front time is found to within `dt` and a segment edge to within `v dt`), each cell stops when the front reaches it, and boundaries are placed where the cycle number (the integer part of the frozen phase) changes.
- Independent period noise between neighbouring cells moves the frozen phase by up to (number of cycles passed) × (relative period sd), so cells near a boundary fall on either side of it at random.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/developmental-models/164-clock-and-wavefront-somites/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "164-clock-and-wavefront-somites",
      "seed": 7,
      "period_min": 30.0,
      "front_speed_um_per_min": 2.0,
      "cell_size_um": 0.25,
      "axis_um": 600.0,
      "segment_length": {
        "base": {
          "mean_length_um": 59.958,
          "predicted_um": 60.0,
          "n_segments": 8
        },
        "front_twice_as_fast": {
          "mean_length_um": 120.0,
          "predicted_um": 120.0,
          "n_segments": 4
        },
        "clock_period_halved": {
          "mean_length_um": 29.984,
          "predicted_um": 30.0,
          "n_segments": 18
        },
        "wave_with_front_c=+10": {
          "mean_length_um": 74.938,
          "predicted_um": 75.0,
          "n_segments": 6
        },
        "wave_against_front_c=-10": {
          "mean_length_um": 50.0,
          "predicted_um": 50.0,
          "n_segments": 10
        }
      },
      "period_variation_between_uncoupled_cells": {
        "sd_period=0.000": {
          "mean_edges_found": 9.0,
          "ideal_edges": 9
        },
        "sd_period=0.005": {
          "mean_edges_found": 68.0,
          "ideal_edges": 9
        },
        "sd_period=0.020": {
          "mean_edges_found": 266.4,
          "ideal_edges": 9
        },
        "sd_period=0.050": {
          "mean_edges_found": 649.9,
          "ideal_edges": 9
        }
      }
    }

</details>

## Reading the result
With T = 30 min and v = 2 µm/min the segment length is 59.958 µm (predicted 60). A front twice as fast gives 120 µm, a clock with half the period gives 29.984 µm (predicted 30): both follow v·T. A phase wave travelling with the front at c = +10 µm/min gives 74.938 µm (predicted 75) and one travelling against it at c = −10 gives 50.0 µm (predicted 50). Without noise there are 9 boundaries in the 600 µm axis, as expected. Even a 0.5% period difference between neighbouring cells gives 68 detected boundaries instead of 9, 2% gives 266 and 5% gives 650: independent clocks cannot make clean boundaries, which is why real segmentation needs neighbouring cells to synchronise.

## Use it in your own project
- `simulate_frozen_phases(rng, n_cells, dx, T, v, c=None, sd_period=0, dt=None)` returns the frozen phase in cycles for each cell; replace the phase update with your own oscillator (a limit-cycle ODE, or a Notch-coupled network) and keep the freeze rule.
- `segment_edges` and `segment_lengths` turn frozen phases into boundaries; `predicted_somite_length(T, v, c)` gives the closed form to check against.
- Make `v` depend on time or position to model slowing extension (segments then change size along the axis), or make `T` slow toward the anterior end.
- For realistic oscillators with coupling, fit a delay Notch–Delta model in a general ODE or agent-based framework.

## Limits
Toy model: oscillators have no coupling and no amplitude, the front is a sharp moving line, there is no cell movement or growth, and boundary formation is reduced to a change in cycle number. It illustrates the scaling law and the phase-wave correction; it does not predict real somite sizes.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
