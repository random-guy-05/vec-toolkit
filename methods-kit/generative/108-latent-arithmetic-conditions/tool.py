#!/usr/bin/env python3
"""Methods Kit 108: latent arithmetic for conditions, and when it fails (teach).

"Latent arithmetic" predicts a perturbed cell by encoding a control cell, adding the average
latent shift between treated and control cells, and decoding:  x_pred = dec(enc(x) + delta),
delta = mean enc(treated) - mean enc(control). It is the cheapest perturbation-prediction
model there is. This item shows the two situations that decide whether it works: an effect
that is the same in every cell type (works), and one that depends on cell type (a single
delta cannot work; per-type deltas are needed).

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


def simulate(rng, n_per=150, g=15, interaction=False):
    """Two cell types x two conditions. The treatment moves genes by `effect`; with
    interaction=True the effect has the opposite sign in cell type 1."""
    base = rng.normal(0, 1.0, g)
    type_shift = rng.normal(0, 1.5, g)
    effect = np.zeros(g)
    effect[:5] = rng.choice([-1.0, 1.0], 5) * 1.2
    sign_by_type = np.array([1.0, -1.0 if interaction else 1.0])
    rows, ctype, cond = [], [], []
    for t in (0, 1):
        for c in (0, 1):
            x = base + t * type_shift + c * sign_by_type[t] * effect + rng.normal(0, 0.3, (n_per, g))
            rows.append(x)
            ctype += [t] * n_per
            cond += [c] * n_per
    return np.vstack(rows), np.array(ctype), np.array(cond), effect * 1.0


class AE:
    def __init__(self, g, k, h, rng):
        self.enc = mlp_init(rng, [g, h, k])
        self.dec = mlp_init(rng, [k, h, g])

    def encode(self, x):
        return mlp_forward(self.enc, x)[0]

    def decode(self, z):
        return mlp_forward(self.dec, z)[0]

    def train(self, x, epochs=1200, lr=0.01):
        params = self.enc + self.dec
        ne = len(self.enc)
        opt = Adam(params, lr=lr)
        n = len(x)
        for _ in range(epochs):
            z, c1 = mlp_forward(self.enc, x)
            xh, c2 = mlp_forward(self.dec, z)
            gd, gz = mlp_backward(self.dec, c2, (xh - x) / n)
            ge, _ = mlp_backward(self.enc, c1, gz)
            opt.step(params, ge + gd)


def mse(a, b):
    return float(np.mean((a - b) ** 2))


def evaluate(rng, interaction):
    """Hold out treated cells of cell type 1 and predict them from control cells of type 1."""
    x, ctype, cond, _ = simulate(rng, interaction=interaction)
    ae = AE(x.shape[1], 3, 16, rng)
    train_mask = ~((ctype == 1) & (cond == 1))                       # treated type-1 cells are held out
    ae.train(x[train_mask])
    z = ae.encode(x)
    ctrl_target = (ctype == 1) & (cond == 0)
    truth = x[(ctype == 1) & (cond == 1)]
    # global delta, from all cell types seen treated (here: only type 0)
    delta_global = z[(ctype == 0) & (cond == 1)].mean(0) - z[(ctype == 0) & (cond == 0)].mean(0)
    pred_global = ae.decode(z[ctrl_target] + delta_global)
    # oracle: the type-specific delta, which needs treated type-1 cells and so is not available in practice
    delta_oracle = z[(ctype == 1) & (cond == 1)].mean(0) - z[ctrl_target].mean(0)
    pred_oracle = ae.decode(z[ctrl_target] + delta_oracle)
    recon_only = ae.decode(z[ctrl_target])                                 # no shift at all
    # compare mean profiles (the thing a condition effect changes)
    t_mean = truth.mean(0)
    return {"no_shift_error": mse(recon_only.mean(0), t_mean),
            "latent_arithmetic_error": mse(pred_global.mean(0), t_mean),
            "oracle_type_specific_error": mse(pred_oracle.mean(0), t_mean)}


def run_demo(seed):
    out = {}
    for name, inter in (("shared_effect", False), ("cell_type_dependent_effect", True)):
        runs = [evaluate(np.random.default_rng(seed * 100 + r), inter) for r in range(3)]
        out[name] = {k: round(float(np.mean([r[k] for r in runs])), 4) for k in runs[0]}
    return {"item": "108-latent-arithmetic-conditions", "seed": seed,
            "error_of_predicted_mean_profile_for_held_out_treated_type": out,
            "note": "mean squared error over genes of the predicted against the true mean profile; averaged over 3 runs"}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
