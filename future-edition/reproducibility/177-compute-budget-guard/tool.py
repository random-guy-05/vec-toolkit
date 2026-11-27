"""Compute budget guard: per-stage ledger, ETA, and a stop rule that finishes inside the budget.

Agent runs and overnight sweeps often have a hard limit (a job time limit, a
paid-compute cap, a deadline). The usual pattern, "check after each
iteration whether we are over budget", overshoots by up to one iteration
and can lose the last iteration's work. This item provides a budget ledger
(per-stage wall/CPU time with an injectable clock), an ETA, and a
predictive stop rule: start another iteration only if
elapsed + safety * q-quantile(iteration time) + save reserve <= budget. The demo
compares both policies under a simulated clock with variable costs, so the
result is deterministic and runs instantly.
"""
from __future__ import annotations

import argparse
import contextlib
import json
import time

import numpy as np


class FakeClock:
    """Deterministic clock for tests and demos; advance() simulates work."""

    def __init__(self):
        self.t = 0.0

    def __call__(self) -> float:
        return self.t

    def advance(self, dt: float) -> None:
        self.t += float(dt)


class Budget:
    def __init__(self, wall_s: float, clock=time.monotonic):
        self.wall_s, self.clock = float(wall_s), clock
        self.t0 = clock()
        self.ledger: list[dict] = []
        self.iter_times: list[float] = []

    def elapsed(self) -> float:
        return self.clock() - self.t0

    def remaining(self) -> float:
        return self.wall_s - self.elapsed()

    @contextlib.contextmanager
    def stage(self, name: str):
        s = self.clock()
        try:
            yield
        finally:
            self.ledger.append({"stage": name, "wall_s": self.clock() - s})

    def record_iteration(self, dt: float) -> None:
        self.iter_times.append(float(dt))

    def eta(self, done: int, total: int) -> float | None:
        if done == 0:
            return None
        return self.elapsed() / done * (total - done)

    def may_start_iteration(self, q: float = 0.9, safety: float = 1.2, min_obs: int = 3,
                            prior_s: float | None = None, reserve_s: float = 0.0) -> bool:
        """Predictive rule: elapsed + safety * q-quantile(iteration time) + reserve_s
        <= budget, where reserve_s is time kept back for saving results. Before
        min_obs observations, uses prior_s (default: 10% of the budget)."""
        if len(self.iter_times) < min_obs:
            need = prior_s if prior_s is not None else 0.1 * self.wall_s
        else:
            need = float(np.quantile(self.iter_times, q))
        return self.elapsed() + safety * need + reserve_s <= self.wall_s


def simulate(policy: str, costs: np.ndarray, budget_s: float, setup_s: float, save_s: float) -> dict:
    clk = FakeClock()
    b = Budget(budget_s, clock=clk)
    with b.stage("setup"):
        clk.advance(setup_s)
    done = 0
    with b.stage("iterations"):
        for c in costs:
            if policy == "check_after":
                if b.elapsed() > budget_s:
                    break
            elif policy == "check_after_with_reserve":
                if b.elapsed() + save_s > budget_s:
                    break
            elif policy == "predictive":
                if not b.may_start_iteration(prior_s=float(costs[0]) * 2, reserve_s=save_s):
                    break
            clk.advance(c)
            b.record_iteration(c)
            done += 1
    with b.stage("save_checkpoint"):
        clk.advance(save_s)
    finished_in_time = b.elapsed() <= budget_s
    # A job killed at the limit never writes its checkpoint, so nothing is saved.
    return {"iterations_done": done, "elapsed_s": round(b.elapsed(), 3),
            "overshoot_s": round(max(0.0, b.elapsed() - budget_s), 3),
            "finished_in_time": finished_in_time,
            "iterations_saved": done if finished_in_time else 0,
            "unused_budget_s": round(max(0.0, budget_s - b.elapsed()), 3),
            "ledger": {e["stage"]: round(e["wall_s"], 3) for e in b.ledger}}


def demo(seed: int = 7) -> dict:
    rng = np.random.default_rng(seed)
    costs = rng.lognormal(np.log(60.0), 0.35, 500)        # seconds per iteration, variable
    budget, setup, save = 3600.0, 120.0, 90.0
    res = {p: simulate(p, costs, budget, setup, save) for p in ("check_after", "check_after_with_reserve", "predictive")}
    clk = FakeClock(); b = Budget(budget, clock=clk)
    for c in costs[:10]:
        clk.advance(c); b.record_iteration(c)
    return {"seed": seed, "budget_s": budget, "setup_s": setup, "checkpoint_save_s": save,
            "iteration_cost_median_s": round(float(np.median(costs)), 2),
            "policies": res,
            "eta_after_10_of_50_s": round(b.eta(10, 50), 1)}


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
