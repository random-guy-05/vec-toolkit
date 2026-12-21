# Methods Kit 151 — Feed-forward loop motifs: pulse and delay dynamics

**Area:** Gene regulatory networks · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

The feed-forward loop, in which a regulator X controls a target Z both directly and through an intermediate Y, is one of the most common small circuits in transcription networks. Its two main forms do different jobs: the coherent loop with AND logic delays switch-on and ignores brief input pulses, and the incoherent loop makes a pulse and speeds up the response. This item simulates both exactly in the logic approximation and checks every delay and peak against its closed form.

**Background:** The feed-forward loop network motif and its functions, Mangan & Alon, PNAS 2003 (see also Shen-Orr, Milo, Mangan & Alon, Nature Genetics 2002). A minimal NumPy implementation of the logic-approximation model used there.

## Where it helps
- Interpreting a target gene that lags its activator in a time course, or that rises and falls although the activator stays on.
- Asking whether a developmental target should respond to a brief, noisy pulse of a signal or only to a sustained one.
- Designing time-resolved experiments: the closed forms say which measurement times separate the motifs.

## How it works
Each gene obeys dG/dt = beta - alpha G, with production beta set by logic: a regulator acts when above its threshold. Y is produced while the input X is active. Z production is beta_z·X (simple regulation), beta_z·X·[Y > K] (C1 with AND), beta_z·max(X, [Y > K]) (C1 with OR) or beta_z·X·(1 or a leak fraction when Y > K) (I1). Between switches production is constant, so the update G ← beta/alpha + (G - beta/alpha)·exp(-alpha·dt) is exact.

Key closed forms (Y starts at 0): Y crosses K at t_K = ln(1 / (1 - K alpha_y/beta_y)) / alpha_y. In the C1-AND loop Z starts at t_K, so its on half-time is t_K + ln2/alpha_z; on switch-off X shuts Z down at once. The OR loop mirrors this: Z waits for Y to decay below K before falling. In the I1 loop Z peaks at (beta_z/alpha_z)(1 - exp(-alpha_z t_K)) and settles at leak·beta_z/alpha_z. For a pulse of random length d ~ Exponential(mean m), simple Z exceeds a threshold c when d > -ln(1 - c), so the responding fraction is exp(ln(1 - c)/m); the AND loop needs d > t_K - ln(1 - c), giving exp(-(t_K - ln(1 - c))/m).

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/gene-networks/151-feed-forward-loop-pulse-delay-dynamics/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "151-feed-forward-loop-pulse-delay-dynamics",
      "seed": 7,
      "parameters": {
        "alpha_y": 1.0,
        "alpha_z": 1.0,
        "beta_y": 1.0,
        "beta_z": 1.0,
        "k_yz": 0.5,
        "i1_leak": 0.2
      },
      "closed_form_y_threshold_delay": 0.6931,
      "step_response_half_times": {
        "simple": {
          "on_half_time": 0.694,
          "off_half_time": 0.694
        },
        "c1_and": {
          "on_half_time": 1.387,
          "off_half_time": 0.694
        },
        "c1_or": {
          "on_half_time": 0.694,
          "off_half_time": 1.387
        },
        "i1": {
          "on_half_time": 0.105,
          "off_half_time": 0.694
        }
      },
      "closed_form_c1_and_on_half_time": 1.386,
      "i1_ffl": {
        "peak": 0.5,
        "closed_form_peak": 0.5,
        "steady_state": 0.2,
        "time_to_half_steady_state": 0.105,
        "simple_regulation_same_steady_state_time": 0.693
      },
      "peak_z_by_pulse_length": {
        "0.25": {
          "simple": 0.221,
          "c1_and": 0.0
        },
        "0.50": {
          "simple": 0.393,
          "c1_and": 0.0
        },
        "0.75": {
          "simple": 0.528,
          "c1_and": 0.054
        },
        "1.00": {
          "simple": 0.632,
          "c1_and": 0.264
        },
        "1.50": {
          "simple": 0.777,
          "c1_and": 0.553
        },
        "2.00": {
          "simple": 0.865,
          "c1_and": 0.729
        }
      },
      "spurious_pulse_filtering": {
        "n_pulses": 400,
        "mean_length": 0.4,
        "z_threshold": 0.2,
        "fraction_responding_simple": 0.58,
        "expected_simple": 0.572,
        "fraction_responding_c1_and": 0.098,
        "expected_c1_and": 0.101
      }
    }

</details>

## Reading the result
With all rates 1 and threshold 0.5, Y takes 0.6931 (= ln 2) to cross the threshold. Simple regulation has on and off half-times of 0.694. The coherent AND loop delays only the switch-on (1.387, against the closed form 1.386) and switches off as fast as simple regulation (0.694). The OR loop is the mirror image: on 0.694, off 1.387. The incoherent loop reaches half its final value in 0.105, against 0.693 for simple regulation with the same steady state, because it starts with full production and is cut back later; it peaks at 0.5 (closed form 0.5) and settles at 0.2.

Persistence detection: pulses of 0.25 and 0.5 produce no Z at all in the AND loop (simple regulation reaches 0.221 and 0.393), and a pulse must outlast the 0.693 delay before Z appears (0.054 at 0.75, 0.264 at 1.0). For 400 random spurious pulses with mean length 0.4, simple regulation crosses Z = 0.2 in 0.58 of cases (expected 0.572) and the AND loop in 0.098 (expected 0.101): the loop filters out most short pulses.

## Use it in your own project
`simulate(signal, kind, dt, alpha_y, alpha_z, beta_y, beta_z, k_yz, i1_leak)` takes a 0/1 input of shape (..., steps) and returns Y and Z of the same shape, so many inputs run at once. `threshold_crossing_time(alpha, beta, k)` and `half_time(t, z, t0)` give the delays. To compare with data, normalise time by the target's degradation rate (alpha = ln 2 / half-life) and fit K and the leak from the peak and steady state. For graded rather than logic regulation, replace the step functions with Hill functions (item 147) and integrate with RK4.

## Limits
- Step-function regulation gives sharp delays; Hill functions with moderate cooperativity smooth them out.
- X is assumed to respond instantly to the signal, and only the type-1 coherent and incoherent loops are covered (there are eight sign combinations).
- Deterministic; transcriptional noise also filters or passes pulses, and is not modelled here.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
