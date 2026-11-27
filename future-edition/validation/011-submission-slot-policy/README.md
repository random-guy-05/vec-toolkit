# Toolkit 011 — When to spend a scarce submission slot

**Area:** Local validation and score prediction · **Kind:** build · **Runtime:** ~2 s · **Dependencies:** NumPy

If a challenge allows only a few scored submissions, each slot is an option. Spending it on the first decent file wastes it; saving every slot for the last day wastes the information it would have given. This item solves a small dynamic programme for the submit rule and compares it with simple policies by simulation.

## Why it matters for the next edition
Boards in this kind of challenge limit uploads per phase. A team that produces a better candidate each week has to decide, without seeing the real score, which candidates are worth a slot. A rule that depends on the calibrated local estimate, the current best, the rounds left and the slots left is easy to follow and easy to audit.

## What the tool does
Setting: one new candidate per round for `T` rounds, at most `Q` submissions; a submission reveals that file's real score `X` exactly, and the result is the best revealed score (best-of-submissions rule, an assumption). The prior for round `t` is `X ~ N(m_t, tau^2)` with `m_t` rising by a fixed drift. You see only a calibrated estimate `E = X + N(0, s^2)`. The posterior is normal: mean `m + k (E - m)`, `k = tau^2/(tau^2 + s^2)`, sd `sqrt(k) s`.

- One-shot expected improvement over the current best `b`: `EI = (mu - b) Phi(z) + sd phi(z)`, `z = (mu - b)/sd`.
- With rounds left, the value `V[t, q, b]` is computed backwards on a grid of `b` by Gauss-Hermite quadrature: submit if the expected continuation after submitting beats the continuation without it.
- `threshold(t, q, b)`: the smallest estimate `E` at which the programme submits.
- Policies compared by Monte Carlo with common random numbers: `dp`, `greedy` (submit if posterior mean exceeds the best), `save_for_last`, `first_q`.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/validation/011-submission-slot-policy/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "setup": {
        "T": 8,
        "Q": 2,
        "current_best": 70.0,
        "trend_start": 68.0,
        "trend_per_round": 0.8,
        "tau": 2.0,
        "estimate_sd": 1.5
      },
      "dp_expected_best": 74.5803,
      "thresholds_on_local_estimate_at_best_70": {
        "q=1": [
          77.5,
          77.05,
          76.6,
          76.15,
          75.65,
          75.05,
          74.1,
          "always"
        ],
        "q=2": [
          76.1,
          75.65,
          75.2,
          74.7,
          74.1,
          73.2,
          "always",
          "always"
        ]
      },
      "one_shot_EI_example": {
        "mu": 71.0,
        "sd": 1.2,
        "best": 70.0,
        "EI": 1.136
      },
      "simulated_expected_best": {
        "dp": 74.5682,
        "greedy": 72.9226,
        "save_for_last": 74.4082,
        "first_q": 70.4973
      }
    }

## Reading the result
- Setup: 8 rounds, 2 slots, current best 70, prior mean 68 rising 0.8 per round, tau 2.0, estimate error 1.5. The programme's expected final best is 74.58.
- Thresholds with one slot left (current best 70): 77.5 in round 1, falling to 75.05 in round 6, 74.1 in round 7, and "always" in round 8 (a spare slot on the last round is free). With two slots left the thresholds are lower: 76.1 in round 1, 73.2 in round 6, "always" in the last two rounds. The rule is therefore: be picky early, relax as the deadline and the spare slots make a miss cheaper.
- Simulated expected best (3000 runs, same random draws for every policy): dp 74.57, save_for_last 74.41, greedy 72.92, first_q 70.50. Greedy loses 1.6 points to the programme because it uses slots on the first files that look better than 70. save_for_last is close in this setting because the prior mean keeps rising.
- `one_shot_EI_example` shows the building block: posterior 71.0 +/- 1.2 against a best of 70 has expected improvement 1.14.

## Use it on your own predictions
    from tool import SlotProblem, expected_improvement, posterior
    sp = SlotProblem(T=8, Q=2, b0=70.0, m0=68.0, drift=0.8, tau=2.0, s=1.5)
    sp.should_submit(t, q, b, e)      # bool: t = round index from 0, q = slots left, b = best real so far, e = local estimate
    sp.threshold(t, q, b)             # smallest estimate to submit; or "always" / "never"
    sp.value(0, Q, b0)                # expected final best
    sp.simulate(rng, "dp", reps=3000) # also "greedy", "save_for_last", "first_q"
Set `s` from your LOO calibration error (item 001 or 004), `tau` from the spread of your candidates, and `m0` and `drift` from your own expectation. The numbers in the demo are invented.

## Limits
- Assumes a normal prior, exactly revealed submitted scores, independent candidates, and one candidate per round. Real candidates are correlated, which makes later files carry less new information.
- Assumes the result is the best real score submitted. If the real rule is different (for example the last submission, or a designated final), the optimal rule changes (see item 012 for designated finals).
- Needs the estimate error `s` to be right. An optimistic `s` makes the programme submit too early.
- Gauss-Hermite quadrature with 24 nodes and a 401-point grid; coarser settings change the thresholds in the second decimal.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
