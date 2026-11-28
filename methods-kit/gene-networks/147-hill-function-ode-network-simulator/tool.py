#!/usr/bin/env python3
"""Methods Kit 147: simulating expression from a regulatory network with Hill-function ODEs.

A mechanistic way to ask "what would this network do?" is to write one ordinary differential
equation per gene:
    dx_i/dt = a_i * (leak_i + (1 - leak_i) * R_i(x)) - gamma_i * x_i
where R_i in [0, 1] combines Hill functions of the regulators of gene i. Activators contribute
x^n / (K^n + x^n), repressors K^n / (K^n + x^n). This item implements the network object, the
rate function with AND or OR logic for activators, a fourth-order Runge-Kutta integrator,
steady states and knockouts, and checks them against closed forms.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def hill_act(x, K, n):
    x = np.maximum(x, 0.0)
    return x ** n / (K ** n + x ** n)


def hill_rep(x, K, n):
    return 1.0 - hill_act(x, K, n)


class HillNetwork:
    """Genes with activation matrix A and repression matrix R (A[i, j]: gene j activates gene i).

    a: maximal production rates, gamma: decay rates, K: (G, G) half-activation levels,
    n: Hill coefficient, leak: fraction of the maximal rate produced with no activation,
    logic: "and" (all activators needed) or "or" (any activator is enough). Repressors always
    multiply. A gene with no activators is expressed at full rate unless repressed.
    """

    def __init__(self, names, A, R, a=None, gamma=None, K=None, n=2.0, leak=0.0, logic="and"):
        G = len(names)
        self.names = list(names)
        self.A = np.asarray(A, bool)
        self.R = np.asarray(R, bool)
        self.a = np.ones(G) if a is None else np.asarray(a, float)
        self.gamma = np.ones(G) if gamma is None else np.asarray(gamma, float)
        self.K = np.ones((G, G)) if K is None else np.asarray(K, float)
        self.n = n
        self.leak = leak
        self.logic = logic

    def regulation(self, x):
        xs = np.broadcast_to(x[None, :], self.A.shape)
        act = hill_act(xs, self.K, self.n)
        rep = hill_rep(xs, self.K, self.n)
        if self.logic == "and":
            ra = np.where(self.A, act, 1.0).prod(1)
        elif self.logic == "or":
            ra = np.where(self.A.any(1), 1.0 - np.where(self.A, 1.0 - act, 1.0).prod(1), 1.0)
        else:
            raise ValueError("logic must be 'and' or 'or'")
        return ra * np.where(self.R, rep, 1.0).prod(1)

    def rhs(self, x):
        return self.a * (self.leak + (1.0 - self.leak) * self.regulation(x)) - self.gamma * x

    def knockout(self, gene):
        """Copy of the network in which one gene is never produced."""
        k = HillNetwork(self.names, self.A, self.R, self.a.copy(), self.gamma, self.K, self.n, self.leak, self.logic)
        k.a[self.names.index(gene) if isinstance(gene, str) else gene] = 0.0
        return k


def rk4(net, x0, t_end, dt=0.01, record_every=1):
    """Fourth-order Runge-Kutta. Returns times and trajectory (steps, genes)."""
    steps = int(round(t_end / dt))
    x = np.array(x0, float)
    ts, xs = [0.0], [x.copy()]
    for s in range(1, steps + 1):
        k1 = net.rhs(x)
        k2 = net.rhs(x + 0.5 * dt * k1)
        k3 = net.rhs(x + 0.5 * dt * k2)
        k4 = net.rhs(x + dt * k3)
        x = x + dt / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)
        if s % record_every == 0:
            ts.append(s * dt)
            xs.append(x.copy())
    return np.array(ts), np.array(xs)


def steady_state(net, x0=None, dt=0.02, t_max=400.0, tol=1e-10):
    """Integrate until max |dx/dt| < tol (or t_max). Returns (x, time reached)."""
    x = np.zeros(len(net.names)) if x0 is None else np.array(x0, float)
    t = 0.0
    while t < t_max:
        k1 = net.rhs(x)
        if np.abs(k1).max() < tol:
            break
        k2 = net.rhs(x + 0.5 * dt * k1)
        k3 = net.rhs(x + 0.5 * dt * k2)
        k4 = net.rhs(x + dt * k3)
        x = x + dt / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)
        t += dt
    return x, t


def demo_network():
    """Inp -> Ta -> {Tb, Tc}; Tb activates Out and Tc represses it (an incoherent
    feed-forward arrangement). Invented genes."""
    names = ["Inp", "Ta", "Tb", "Tc", "Out"]
    G = len(names)
    A = np.zeros((G, G), bool)
    R = np.zeros((G, G), bool)
    A[1, 0] = A[2, 1] = A[3, 1] = A[4, 2] = True
    R[4, 3] = True
    K = np.full((G, G), 0.8)
    a = np.array([1.0, 2.0, 2.0, 2.0, 3.0])
    gamma = np.array([1.0, 1.0, 0.5, 1.0, 1.0])
    return HillNetwork(names, A, R, a=a, gamma=gamma, K=K, n=2.0, leak=0.02, logic="and")


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    net = demo_network()
    wt, t_ss = steady_state(net)
    table = {"wild_type": {g: _r(v, 4) for g, v in zip(net.names, wt)}}
    for g in net.names[:4]:
        x, _ = steady_state(net.knockout(g))
        table["knockout_" + g] = {h: _r(v, 4) for h, v in zip(net.names, x)}
    # trajectories from random initial states all reach the same steady state (single attractor here)
    ends = [steady_state(net, rng.uniform(0, 3, len(net.names)))[0] for _ in range(20)]
    # rise time of Ta in the wild type after switching on from zero
    ts, xs = rk4(net, np.zeros(len(net.names)), 20.0, dt=0.01)
    ta = xs[:, 1]
    t_half = ts[np.argmax(ta >= 0.5 * ta[-1])]
    # accuracy: RK4 against the closed form for a constitutive gene
    one = HillNetwork(["g"], np.zeros((1, 1), bool), np.zeros((1, 1), bool), a=[2.0], gamma=[0.5])
    t1, x1 = rk4(one, [0.0], 5.0, dt=0.1)
    exact = 4.0 * (1 - np.exp(-0.5 * t1))
    return {"item": "147-hill-function-ode-network-simulator", "seed": seed,
            "steady_state_reached_at_time": _r(t_ss, 2), "steady_states": table,
            "spread_of_end_states_from_20_random_starts": _r(np.max(np.ptp(np.array(ends), axis=0)), 10),
            "ta_time_to_half_maximum": _r(t_half, 2),
            "rk4_error_vs_closed_form_dt_0.1": _r(np.abs(x1[:, 0] - exact).max(), 10)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
