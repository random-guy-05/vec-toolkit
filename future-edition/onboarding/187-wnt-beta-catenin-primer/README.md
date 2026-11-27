# Toolkit 187 — Wnt/β-catenin primer with a toy pathway model

**Area:** onboarding · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

Canonical Wnt signalling is one of the main pathways patterning the early embryo, including mesoderm and heart development. Without Wnt ligand, a destruction complex (Axin, APC, GSK3, CK1) marks β-catenin for degradation. Wnt binding to Frizzled and LRP5/6 receptors inhibits that complex, β-catenin accumulates, enters the nucleus and, with TCF/LEF factors, activates target genes. Axin2 is a widely used target readout, and because Axin2 is itself part of the destruction complex, it also feeds back negatively. This item turns that logic into a two-variable toy model.

## Why it matters for the next edition
Perturbation tasks ask how expression changes when a gene is knocked out. Pathway genes are typical knockout targets, so a mental model of a pathway helps you predict the response's direction and rough size. The toy shows three useful facts: target output saturates, negative feedback compresses the response to signal, and removing β-catenin removes target output even under strong Wnt. Which perturbations the challenge uses is on the official site.

## What the tool does
β-catenin level B and target level T (toy units):

    dB/dt = s - kd0 (1 + a T) / (1 + W / Kw) * B
    dT/dt = vmax B^n / (Kb^n + B^n) - kT T

W is the Wnt level, `a` the feedback strength (0 = none). Without feedback the steady state is `B* = s (1 + W/Kw) / kd0` (checked in the output). Steady states come from explicit Euler integration. A knockout sets production `s = 0`. The seed changes `kd0` and `Kb` slightly so you can see the shapes are robust.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/onboarding/187-wnt-beta-catenin-primer/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "parameters_toy": {
        "s": 1.0,
        "kd0": 1.0001,
        "Kw": 1.0,
        "a": 0.0,
        "vmax": 1.0,
        "Kb": 2.0607,
        "n": 2.0,
        "kT": 0.5
      },
      "dose_response": [
        {
          "W": 0.0,
          "B_no_feedback": 0.9999,
          "T_no_feedback": 0.3811,
          "B_with_feedback": 0.7943,
          "T_with_feedback": 0.2587
        },
        {
          "W": 0.5,
          "B_no_feedback": 1.4998,
          "T_no_feedback": 0.6926,
          "B_with_feedback": 1.0582,
          "T_with_feedback": 0.4173
        },
        {
          "W": 1.0,
          "B_no_feedback": 1.9998,
          "T_no_feedback": 0.97,
          "B_with_feedback": 1.283,
          "T_with_feedback": 0.5587
        },
        {
          "W": 2.0,
          "B_no_feedback": 2.9996,
          "T_no_feedback": 1.3588,
          "B_with_feedback": 1.672,
          "T_with_feedback": 0.794
        },
        {
          "W": 5.0,
          "B_no_feedback": 5.9993,
          "T_no_feedback": 1.7889,
          "B_with_feedback": 2.6646,
          "T_with_feedback": 1.2515
        }
      ],
      "B_fold_change_W5_vs_W0": {
        "no_feedback": 6.0,
        "with_feedback": 3.354
      },
      "closed_form_check_B_W5_no_feedback": 5.9993,
      "knockout_s0_at_W5": {
        "B": 0.0,
        "T": 0.0
      }
    }

## Reading the result
- Without feedback, β-catenin rises linearly with Wnt: 0.9999 at W = 0 to 5.9993 at W = 5 (a 6.0-fold change), matching the closed form 5.9993.
- The target saturates: T goes from 0.3811 to 1.7889 and cannot exceed `vmax / kT` = 2.
- With feedback (`a = 1`), β-catenin rises only 3.354-fold (0.7943 to 2.6646) and the target reaches 1.2515. The same signal gives a smaller, compressed response.
- With β-catenin production removed (`s = 0`), B and T go to 0.0 even at W = 5. Knocking out the effector removes target output whatever the ligand level.

## Use it on your own predictions
    from tool import steady_state, PARAMS
    B, T = steady_state(W=2.0, p=dict(PARAMS, a=0.5))
Change the feedback strength or the Hill coefficient to see how a target's fold change can be much smaller than the change in signal. Use it as intuition, not as a predictor of real expression.

## Limits
- A two-variable toy with invented parameters. No receptor dynamics, no separate cytoplasmic and nuclear pools, no other feedback loops, no cell-type specificity.
- β-catenin also has a structural role at adherens junctions, which a real knockout disrupts too; the toy ignores it.
- Explicit Euler with a fixed step and run length; the result is close to, not exactly at, the steady state.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
