# Toolkit 177 — Compute budget guard: per-stage ledger, ETA and a stop rule that finishes inside the budget

**Area:** Agent-track reproducibility and engineering · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Overnight sweeps and agent runs often have a hard limit (job time limit, paid compute cap, deadline). The usual pattern, "check after each iteration whether we are over budget", overshoots by up to one iteration, and a job killed at the limit loses the checkpoint it was about to save.

## Why it matters for the next edition
Rebuilds and sweeps for the next edition run under fixed budgets, and an unfinished run leaves no usable file. A stop rule that predicts the next iteration's cost and reserves time for saving makes it likely that the run ends with a saved result, and the ledger documents where the time went.

## What the tool does
`Budget(wall_s, clock)` keeps the start time, a per-stage ledger (`with b.stage("name"):`) and a list of iteration times (`record_iteration`). `eta(done, total)` is elapsed per iteration times the iterations remaining. `may_start_iteration(q=0.9, safety=1.2, min_obs=3, prior_s=None, reserve_s=0.0)` returns true only if

`elapsed + safety * quantile_q(iteration times) + reserve_s <= wall_s`.

With fewer than `min_obs` observations it uses `prior_s` (default 10% of the budget). `FakeClock` makes everything deterministic.

`simulate(policy, costs, budget_s, setup_s, save_s)` runs 500 variable iteration costs (log-normal, median about 58 s) with a 3,600 s budget, 120 s setup and a 90 s checkpoint save under three policies: `check_after` (stop when elapsed exceeds the budget), `check_after_with_reserve` (stop when elapsed plus the save time exceeds it) and `predictive`. A job that overruns is treated as killed before saving.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/reproducibility/177-compute-budget-guard/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "budget_s": 3600.0,
      "setup_s": 120.0,
      "checkpoint_save_s": 90.0,
      "iteration_cost_median_s": 57.94,
      "policies": {
        "check_after": {
          "iterations_done": 60,
          "elapsed_s": 3717.823,
          "overshoot_s": 117.823,
          "finished_in_time": false,
          "iterations_saved": 0,
          "unused_budget_s": 0.0,
          "ledger": {
            "setup": 120.0,
            "iterations": 3507.823,
            "save_checkpoint": 90.0
          }
        },
        "check_after_with_reserve": {
          "iterations_done": 59,
          "elapsed_s": 3670.459,
          "overshoot_s": 70.459,
          "finished_in_time": false,
          "iterations_saved": 0,
          "unused_budget_s": 0.0,
          "ledger": {
            "setup": 120.0,
            "iterations": 3460.459,
            "save_checkpoint": 90.0
          }
        },
        "predictive": {
          "iterations_done": 58,
          "elapsed_s": 3571.191,
          "overshoot_s": 0.0,
          "finished_in_time": true,
          "iterations_saved": 58,
          "unused_budget_s": 28.809,
          "ledger": {
            "setup": 120.0,
            "iterations": 3361.191,
            "save_checkpoint": 90.0
          }
        }
      },
      "eta_after_10_of_50_s": 2298.6
    }

## Reading the result
- `check_after` does 60 iterations and finishes at 3,717.8 s, 117.8 s over budget, so `iterations_saved` is 0: the work is lost.
- `check_after_with_reserve` does 59 iterations and ends at 3,670.5 s (70.5 s over); it also loses everything, because it reserves the save time but not the cost of the iteration it is about to start.
- `predictive` does 58 iterations, ends at 3,571.2 s, has no overshoot, and saves all 58. The price is 2 iterations fewer than the unsafe rule and 28.8 s of unused budget.
- The ledger sums to the elapsed time: setup 120 s, iterations 3,361.2 s and save 90 s for the predictive run.
- `eta_after_10_of_50_s` is 2,298.6 s, a linear estimate from the first 10 iterations.

## Use it on your own predictions
    from tool import Budget
    b = Budget(wall_s=8 * 3600)
    while work_left:
        if not b.may_start_iteration(q=0.9, safety=1.2, prior_s=600, reserve_s=300):
            break
        t0 = b.clock(); run_one_iteration(); b.record_iteration(b.clock() - t0)
    with b.stage("save"): save_results()
Pass your own `clock` if your scheduler counts something other than wall time.

## Limits
- It predicts from past iteration times. A sudden slowdown (memory pressure, a noisy neighbour) can still cause an overrun; raise `safety` or `q`.
- The simulated comparison uses the first cost to set the prior (`prior_s = 2 * costs[0]`), which a real run would not know in advance; use a conservative guess.
- Budgets are wall-clock only; CPU time, memory and paid-credit accounting are not modelled.
- The treatment of an overrun as "killed, nothing saved" is an assumption of the simulation; some schedulers send a warning signal first.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
