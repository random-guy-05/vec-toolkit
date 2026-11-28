#!/usr/bin/env python3
"""Methods Kit 109: a small affine-coupling normalising flow.

A normalising flow models a density by pushing data x through an invertible map z = f(x) to a
simple base density (a standard normal). The change-of-variables formula gives an exact
likelihood,

    log p(x) = log N(f(x); 0, I) + log |det df/dx|,

so the flow is trained by plain maximum likelihood and also samples exactly: draw z, apply
f^-1. An affine coupling layer keeps some coordinates fixed and scales and shifts the others by
amounts computed from the fixed ones; its Jacobian is triangular, so the log-determinant is a
sum and the inverse is closed form. This item implements stacked coupling layers with
hand-written backprop on a two-moons toy population.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json
import math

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

S_SCALE = 2.0                      # s = S_SCALE * tanh(raw) keeps each layer's scaling bounded


def moons(rng, n, noise=0.1):
    t = rng.random(n) * np.pi
    up = rng.random(n) < 0.5
    x = np.where(up[:, None], np.stack([np.cos(t), np.sin(t)], 1), np.stack([1.0 - np.cos(t), 0.5 - np.sin(t)], 1))
    return x + rng.normal(0, noise, (n, 2))


class Flow:
    """Stack of affine coupling layers with alternating binary masks on d dimensions."""

    def __init__(self, d, n_layers, hidden, rng):
        self.d = d
        self.masks = []
        for l in range(n_layers):
            m = np.zeros(d)
            m[(np.arange(d) + l) % 2 == 0] = 1.0              # alternate which half is fixed
            self.masks.append(m)
        self.nets = [mlp_init(rng, [d, hidden, hidden, 2 * d], out_scale=0.01) for _ in range(n_layers)]

    @property
    def params(self):
        return [p for net in self.nets for p in net]

    def _st(self, net, mask, x):
        out, cache = mlp_forward(net, x * mask)
        raw_s, t = out[:, :self.d], out[:, self.d:]
        s = S_SCALE * np.tanh(raw_s) * (1 - mask)
        return s, t * (1 - mask), raw_s, cache

    def forward(self, x):
        """Data -> base. Returns z, log|det| per row, and caches for backprop."""
        z, logdet, caches = x, np.zeros(len(x)), []
        for net, mask in zip(self.nets, self.masks):
            s, t, raw_s, cache = self._st(net, mask, z)
            caches.append((z, s, raw_s, cache))
            z = mask * z + (1 - mask) * (z * np.exp(s) + t)
            logdet += s.sum(1)
        return z, logdet, caches

    def inverse(self, z):
        for net, mask in zip(reversed(self.nets), reversed(self.masks)):
            s, t, _, _ = self._st(net, mask, z)                  # the fixed coordinates are unchanged
            z = mask * z + (1 - mask) * ((z - t) * np.exp(-s))
        return z

    def log_prob(self, x):
        z, logdet, _ = self.forward(x)
        return -0.5 * np.sum(z ** 2, 1) - 0.5 * self.d * math.log(2 * math.pi) + logdet

    def loss_and_grads(self, x, nets=None):
        """Mean negative log-likelihood and its gradients."""
        if nets is not None:
            saved, self.nets = self.nets, nets
        try:
            z, logdet, caches = self.forward(x)
            n = len(x)
            loss = float(np.mean(0.5 * np.sum(z ** 2, 1) + 0.5 * self.d * math.log(2 * math.pi) - logdet))
            g = z / n                                            # d loss / d z_final
            grads = [None] * len(self.nets)
            for l in range(len(self.nets) - 1, -1, -1):
                xin, s, raw_s, cache = caches[l]
                mask, net = self.masks[l], self.nets[l]
                inv = 1 - mask
                gx = mask * g + inv * g * np.exp(s)
                g_s = inv * (g * xin * np.exp(s)) - inv / n          # coupling term minus the log-det term
                g_t = inv * g
                g_raw = g_s * S_SCALE * (1.0 - np.tanh(raw_s) ** 2)
                gnet, gin = mlp_backward(net, cache, np.hstack([g_raw, g_t]))
                grads[l] = gnet
                g = gx + gin * mask
            return loss, [p for gl in grads for p in gl]
        finally:
            if nets is not None:
                self.nets = saved

    def sample(self, n, rng):
        return self.inverse(rng.normal(size=(n, self.d)))


def train(flow, x, epochs=1500, lr=0.003):
    opt = Adam(flow.params, lr=lr)
    hist = []
    for _ in range(epochs):
        loss, grads = flow.loss_and_grads(x)
        opt.step(flow.params, grads)
        hist.append(loss)
    return hist


def gaussian_nll(train_x, test_x):
    """Mean NLL of a single full-covariance Gaussian fitted on train_x."""
    mu, cov = train_x.mean(0), np.cov(train_x.T)
    d = test_x - mu
    return float(np.mean(0.5 * np.einsum("ij,jk,ik->i", d, np.linalg.inv(cov), d) + 0.5 * np.linalg.slogdet(cov)[1]
                         + 0.5 * test_x.shape[1] * math.log(2 * math.pi)))


def numerical_logdet(flow, x, eps=1e-6):
    """log|det J| per row by central differences on the forward map."""
    d = x.shape[1]
    J = np.zeros((len(x), d, d))
    for j in range(d):
        e = np.zeros(d)
        e[j] = eps
        J[:, :, j] = (flow.forward(x + e)[0] - flow.forward(x - e)[0]) / (2 * eps)
    return np.linalg.slogdet(J)[1]


def run_demo(seed):
    rng = np.random.default_rng(seed)
    xtr, xte = moons(rng, 500), moons(rng, 500)
    flow = Flow(2, 6, 32, rng)
    nll0 = float(-flow.log_prob(xte).mean())
    hist = train(flow, xtr)
    nll1 = float(-flow.log_prob(xte).mean())
    xs = flow.sample(1000, rng)
    # distance of generated points to the nearest real training point, against real-to-real
    dgen = np.sqrt(((xs[:, None, :] - xtr[None]) ** 2).sum(2)).min(1)
    dreal = np.sqrt(((xte[:, None, :] - xtr[None]) ** 2).sum(2)).min(1)
    chk = xte[:50]
    return {"item": "109-affine-coupling-flow", "seed": seed, "coupling_layers": 6,
            "test_nll_per_cell": {"before_training": round(nll0, 3), "after_training": round(nll1, 3),
                                  "single_gaussian": round(gaussian_nll(xtr, xte), 3)},
            "invertibility_max_abs_error": float("%.2e" % np.abs(flow.inverse(flow.forward(chk)[0]) - chk).max()),
            "logdet_vs_numerical_jacobian_max_abs_error": float("%.2e" % np.abs(flow.forward(chk)[1] - numerical_logdet(flow, chk)).max()),
            "median_distance_to_nearest_training_point": {"generated": round(float(np.median(dgen)), 4),
                                                         "held_out_real": round(float(np.median(dreal)), 4)}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
