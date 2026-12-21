# Methods Kit 175 — Dose versus duration: temporal integration of morphogen signals

**Area:** Developmental models · **Kind:** teach · **Runtime:** < 1 s · **Dependencies:** NumPy

Compare a short high cue and a prolonged weaker cue with equal total exposure. A saturating response with memory can distinguish their duration above a response threshold.

**Background** A minimal first-order temporal response motivated by work on morphogen dynamics in Dessaud et al., Nature (2007).

## Where it helps

Explore time-resolved reporters when a tissue's interpretation may depend on both amplitude and duration. The demo provides a baseline for comparing exposure histories.

## How it works

The response tends toward C/(K+C) with time constant τ. For a time bin of constant input the response at its end is y + (1−exp(−Δt/τ))(C/(K+C)−y). The demo records the peak and duration above a fixed response threshold.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/developmental-models/175-dose-versus-duration/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "response_threshold": 0.45,
      "pulses": {
        "brief_high": {
          "dose": 6.1251,
          "peak_response": 0.48605,
          "time_above_threshold": 0.2
        },
        "sustained_low": {
          "dose": 6.1251,
          "peak_response": 0.58336,
          "time_above_threshold": 2.7
        }
      }
    }

</details>

## Reading the result

The integrated input is the same for both pulses. The responses have different time above threshold because saturation and relaxation both depend on the pulse shape.

## Use it in your own project

Provide binned concentrations or consistently scaled reporter inputs to receptor_response. Use a positive half-saturation and fit the lag from time-resolved data. Measure threshold duration at a sampling interval fine enough to resolve threshold crossings. SciPy's solve_ivp can integrate responses with additional dynamical states.

## Limits

This phenomenological filter omits receptor desensitization, feedback, cell-to-cell variability and multistage transcriptional decisions.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
