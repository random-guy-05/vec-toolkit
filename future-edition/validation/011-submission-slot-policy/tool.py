"""Toolkit 011: when to spend a scarce submission slot: expected improvement and a dynamic
programme over future candidates, compared with greedy and save-for-last rules.

Setting: you will produce one new candidate per round for T rounds and may submit at most Q
of them. A submission reveals that file's real score exactly and your result is the best
real score revealed (best-of-submissions rule). Before deciding you only have a calibrated
local estimate E of the candidate's real score X:
    X ~ N(m_t, tau^2) (m_t rises as you improve),   E = X + N(0, s^2).
One-shot value of submitting with posterior N(mu, v) and current best b (expected improvement):
    EI = (mu - b) Phi(z) + sqrt(v) phi(z),   z = (mu - b) / sqrt(v).
With several rounds left, a slot also has option value; the DP gives the submit threshold.
"""
import argparse
import json
import math

import numpy as np


def _clean(o, nd=4):
    if isinstance(o, dict):
        return {k: _clean(v, nd) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v, nd) for v in o]
    if isinstance(o, np.ndarray):
        return _clean(o.tolist(), nd)
    if isinstance(o, (bool, np.bool_)):
        return bool(o)
    if isinstance(o, (int, np.integer)):
        return int(o)
    if isinstance(o, (float, np.floating)):
        return round(float(o), nd)
    return o


SQ2PI = math.sqrt(2 * math.pi)


def norm_pdf(z):
    return math.exp(-0.5 * z * z) / SQ2PI


def norm_cdf(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def expected_improvement(mu, sd, best):
    if sd <= 0:
        return max(mu - best, 0.0)
    z = (mu - best) / sd
    return (mu - best) * norm_cdf(z) + sd * norm_pdf(z)


def posterior(e, m, tau, s):
    k = tau ** 2 / (tau ** 2 + s ** 2)
    return m + k * (e - m), math.sqrt(k) * s


class SlotProblem:
    def __init__(self, T=8, Q=2, b0=70.0, m0=68.0, drift=0.8, tau=2.0, s=1.5, nodes=24, grid=401):
        self.T, self.Q, self.b0, self.tau, self.s = T, Q, b0, tau, s
        self.m = m0 + drift * np.arange(T)
        self.zn, w = np.polynomial.hermite_e.hermegauss(nodes)
        self.w = w / w.sum()
        self.grid = np.linspace(b0, self.m.max() + 6 * tau, grid)
        self._solve()

    def _submit_value(self, Vnext, mu, sd):
        """E[Vnext(max(b, X))] over X ~ N(mu, sd^2), as a vector over the b grid."""
        X = mu + sd * self.zn
        M = np.maximum(self.grid[:, None], X[None, :])
        return np.interp(M, self.grid, Vnext) @ self.w

    def _solve(self):
        T, Q = self.T, self.Q
        V = np.zeros((T + 1, Q + 1, self.grid.size))
        V[:] = self.grid
        for t in range(T - 1, -1, -1):
            es = self.m[t] + math.sqrt(self.tau ** 2 + self.s ** 2) * self.zn
            for q in range(1, Q + 1):
                cont = V[t + 1, q]
                acc = np.zeros_like(cont)
                for e, we in zip(es, self.w):
                    mu, sd = posterior(e, self.m[t], self.tau, self.s)
                    acc += we * np.maximum(cont, self._submit_value(V[t + 1, q - 1], mu, sd))
                V[t, q] = acc
        self.V = V

    def value(self, t, q, b):
        return float(np.interp(b, self.grid, self.V[t, q]))

    def should_submit(self, t, q, b, e):
        if q == 0:
            return False
        mu, sd = posterior(e, self.m[t], self.tau, self.s)
        sub = np.interp(b, self.grid, self._submit_value(self.V[t + 1, q - 1], mu, sd))
        return bool(sub >= np.interp(b, self.grid, self.V[t + 1, q]) - 1e-12)

    def threshold(self, t, q, b):
        """Smallest local estimate E at which the DP submits, searched on [b - 10, b + 15].
        Returns "always" if it submits even at b - 10, "never" if not even at b + 15."""
        grid = np.linspace(b - 10, b + 15, 501)
        for i, e in enumerate(grid):
            if self.should_submit(t, q, b, e):
                return "always" if i == 0 else float(e)
        return "never"

    def simulate(self, rng, policy, reps=3000):
        tot = 0.0
        for _ in range(reps):
            X = self.m + self.tau * rng.standard_normal(self.T)
            E = X + self.s * rng.standard_normal(self.T)
            b, q = self.b0, self.Q
            for t in range(self.T):
                if q == 0:
                    break
                mu, _ = posterior(E[t], self.m[t], self.tau, self.s)
                if policy == "dp":
                    go = self.should_submit(t, q, b, E[t])
                elif policy == "greedy":
                    go = mu > b
                elif policy == "save_for_last":
                    go = t >= self.T - q
                elif policy == "first_q":
                    go = True
                else:
                    raise ValueError(policy)
                if go:
                    b, q = max(b, X[t]), q - 1
            tot += b
        return tot / reps


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    args = p.parse_args(argv)
    sp = SlotProblem()
    out = {"seed": args.seed, "setup": {"T": sp.T, "Q": sp.Q, "current_best": sp.b0, "trend_start": 68.0,
                                        "trend_per_round": 0.8, "tau": sp.tau, "estimate_sd": sp.s},
           "dp_expected_best": sp.value(0, sp.Q, sp.b0),
           "thresholds_on_local_estimate_at_best_70": {f"q={q}": [sp.threshold(t, q, 70.0) for t in range(sp.T)]
                                                       for q in range(1, sp.Q + 1)},
           "one_shot_EI_example": {"mu": 71.0, "sd": 1.2, "best": 70.0,
                                   "EI": expected_improvement(71.0, 1.2, 70.0)},
           "simulated_expected_best": {}}
    for pol in ("dp", "greedy", "save_for_last", "first_q"):
        out["simulated_expected_best"][pol] = sp.simulate(np.random.default_rng(args.seed), pol)
    print(json.dumps(_clean(out), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
