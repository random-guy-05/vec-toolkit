#!/usr/bin/env python3
"""Methods Kit 110: conditional flow matching in low dimensions.

Flow matching learns a time-dependent velocity field v(x, t) whose ODE dx/dt = v(x, t) carries
noise at t = 0 to data at t = 1. Conditional flow matching makes the training target simple:
draw a noise point x0 ~ N(0, I), a data point x1 and a time t ~ U(0, 1), form the straight-line
interpolant x_t = (1 - t) x0 + t x1, and regress the network on the constant velocity of that
line,

    loss = E || v(x_t, t) - (x1 - x0) ||^2 .

The minimiser is the conditional mean E[x1 - x0 | x_t = x], a field whose ODE reproduces the
data distribution. No likelihood, no simulation during training. This item trains a small MLP
velocity field with hand-written backprop on a 2D three-state cell population and samples by
integrating the ODE.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json

import numpy as np


def mlp_init(rng, sizes, out_scale=1.0):
    """Flat parameter list [W0, b0, W1, b1, ...] for a tanh MLP with a linear output layer."""
    params = []
    for i in range(len(sizes) - 1):
        params.append(rng.normal(0.0, np.sqrt(1.0 / sizes[i]), (sizes[i], sizes[i + 1])))
        params.append(np.zeros(sizes[i + 1]))
    params[-2] = params[-2] * out_scale
    return params


def mlp_forward(params, x):
    """Return (output, cache). cache[l] is the input of layer l; cache[-1] is the output."""
    h = x
    cache = [x]
    n = len(params) // 2
    for l in range(n):
        z = h @ params[2 * l] + params[2 * l + 1]
        h = np.tanh(z) if l < n - 1 else z
        cache.append(h)
    return h, cache


def mlp_backward(params, cache, gout):
    """Backprop gout = dLoss/d(output). Returns (grads, grad_wrt_input)."""
    n = len(params) // 2
    grads = [None] * len(params)
    g = gout
    for l in range(n - 1, -1, -1):
        if l < n - 1:
            g = g * (1.0 - cache[l + 1] ** 2)
        grads[2 * l] = cache[l].T @ g
        grads[2 * l + 1] = g.sum(0)
        g = g @ params[2 * l].T
    return grads, g


class Adam:
    """Adam optimiser acting in place on a list of arrays."""

    def __init__(self, params, lr=1e-2, b1=0.9, b2=0.999, eps=1e-8):
        self.lr, self.b1, self.b2, self.eps, self.t = lr, b1, b2, eps, 0
        self.m = [np.zeros_like(p) for p in params]
        self.v = [np.zeros_like(p) for p in params]

    def step(self, params, grads):
        self.t += 1
        for i, (p, g) in enumerate(zip(params, grads)):
            self.m[i] = self.b1 * self.m[i] + (1 - self.b1) * g
            self.v[i] = self.b2 * self.v[i] + (1 - self.b2) * g * g
            mh = self.m[i] / (1 - self.b1 ** self.t)
            vh = self.v[i] / (1 - self.b2 ** self.t)
            p -= self.lr * mh / (np.sqrt(vh) + self.eps)


# ---------------------------------------------------------------- toy cell population
STATE_MEANS = np.array([[-2.0, 0.0], [2.0, 0.0], [0.0, 2.5]])
STATE_WEIGHTS = np.array([0.5, 0.3, 0.2])
STATE_SD = 0.35


def three_states(rng, n):
    """A 2D 'cell state' population: three Gaussian clusters with unequal sizes."""
    k = rng.choice(3, size=n, p=STATE_WEIGHTS)
    return STATE_MEANS[k] + rng.normal(0, STATE_SD, (n, 2))


# ---------------------------------------------------------------- flow matching
def features(x, t):
    """Network input: the position and the time, as one row per point."""
    return np.hstack([x, np.reshape(t, (-1, 1))])


def velocity(params, x, t):
    """v(x, t) for an array x (n, d) and scalar or (n,) time t."""
    t = np.broadcast_to(np.asarray(t, float), (len(x),))
    return mlp_forward(params, features(x, t))[0]


def cfm_batch(rng, x1, sigma=0.0):
    """One conditional-flow-matching batch: (x_t, t, target velocity)."""
    x0 = rng.normal(size=x1.shape)
    t = rng.random(len(x1))
    xt = (1 - t)[:, None] * x0 + t[:, None] * x1
    if sigma > 0:
        xt = xt + sigma * rng.normal(size=x1.shape)
    return xt, t, x1 - x0


def cfm_loss_and_grads(params, xt, t, target):
    """Mean over the batch of ||v(x_t, t) - target||^2, and its gradients."""
    out, cache = mlp_forward(params, features(xt, t))
    r = out - target
    loss = float(np.mean(np.sum(r ** 2, 1)))
    grads, _ = mlp_backward(params, cache, 2.0 * r / len(xt))
    return loss, grads


def train_cfm(x, rng, steps=8000, batch=256, hidden=64, lr=3e-3, sigma=0.0):
    """Fit a velocity MLP to data x (n, d) by conditional flow matching. Returns (params, losses)."""
    d = x.shape[1]
    params = mlp_init(rng, [d + 1, hidden, hidden, d])
    opt = Adam(params, lr=lr)
    losses = []
    for s in range(steps):
        opt.lr = lr * (0.1 ** (s / steps))                 # exponential decay to lr/10
        xb = x[rng.integers(len(x), size=batch)]
        loss, grads = cfm_loss_and_grads(params, *cfm_batch(rng, xb, sigma))
        opt.step(params, grads)
        losses.append(loss)
    return params, losses


def integrate(vfield, x0, steps=50, method="midpoint"):
    """Solve dx/dt = vfield(x, t) from t = 0 to 1 with fixed steps ('euler' or 'midpoint')."""
    x = np.array(x0, float)
    h = 1.0 / steps
    for i in range(steps):
        t = i * h
        if method == "euler":
            x = x + h * vfield(x, t)
        else:
            x = x + h * vfield(x + 0.5 * h * vfield(x, t), t + 0.5 * h)
    return x


def sample(params, n, rng, steps=50, method="midpoint", d=2):
    return integrate(lambda x, t: velocity(params, x, t), rng.normal(size=(n, d)), steps, method)


def gaussian_optimal_velocity(x, t, mu, s):
    """Exact minimiser of the CFM loss when x1 ~ N(mu, s^2 I) and x0 ~ N(0, I)."""
    var = (1 - t) ** 2 + t ** 2 * s ** 2
    return mu + (t * s ** 2 - (1 - t)) / var * (x - t * mu)


# ---------------------------------------------------------------- evaluation
def energy_distance(a, b):
    """Energy distance 2E|A-B| - E|A-A'| - E|B-B'| (V-statistic), >= 0, 0 iff same distribution."""
    def md(p, q):
        return float(np.sqrt(((p[:, None, :] - q[None]) ** 2).sum(2)).mean())
    return 2 * md(a, b) - md(a, a) - md(b, b)


def state_fractions(x):
    """Fraction of points nearest to each of the three state centres."""
    k = np.argmin(((x[:, None, :] - STATE_MEANS[None]) ** 2).sum(2), 1)
    return np.bincount(k, minlength=3) / len(x)


def run_demo(seed):
    rng = np.random.default_rng(seed)
    xtr, xte = three_states(rng, 2000), three_states(rng, 800)
    params, losses = train_cfm(xtr, rng)
    gauss = rng.multivariate_normal(xtr.mean(0), np.cov(xtr.T), 800)
    by_steps = {}
    z = rng.normal(size=(800, 2))
    for k in (1, 2, 4, 16, 64):
        xs = integrate(lambda x, t: velocity(params, x, t), z, k, "euler")
        by_steps[str(k)] = round(energy_distance(xs, xte), 4)
    xs = integrate(lambda x, t: velocity(params, x, t), z, 50, "midpoint")
    fr = state_fractions(xs)
    return {"item": "110-conditional-flow-matching", "seed": seed, "training_cells": 2000,
            "cfm_loss_first100_last100": [round(float(np.mean(losses[:100])), 3), round(float(np.mean(losses[-100:])), 3)],
            "energy_distance_to_held_out": {
                "flow_matching_midpoint_50_steps": round(energy_distance(xs, xte), 4),
                "single_gaussian": round(energy_distance(gauss, xte), 4),
                "fresh_real_cells_floor": round(energy_distance(three_states(rng, 800), xte), 4)},
            "energy_distance_by_euler_steps": by_steps,
            "state_fractions": {"true": STATE_WEIGHTS.tolist(), "generated": [round(float(f), 3) for f in fr]}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
