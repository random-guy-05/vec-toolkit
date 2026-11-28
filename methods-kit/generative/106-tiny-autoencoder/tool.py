#!/usr/bin/env python3
"""Methods Kit 106: a tiny autoencoder in NumPy with hand-written backprop.

An autoencoder compresses x (genes) to a small code z and reconstructs x from z. With linear
layers it recovers the PCA subspace; with a tanh hidden layer it can follow curved structure,
such as a developmental trajectory that bends through expression space, using a single latent
coordinate. This item writes the forward pass, the backward pass and Adam by hand, checks the
gradients against finite differences in the tests, and compares a 1D autoencoder with 1D PCA on
a bent trajectory.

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


def make_trajectory(rng, n=400, g=12, noise=0.08):
    """A bent 1D trajectory: gene j = amplitude_j * sin(pi * t * freq_j + phase_j), t in [0, 1]."""
    t = rng.random(n)
    amp = rng.uniform(0.6, 1.5, g)
    freq = rng.uniform(0.7, 2.2, g)
    phase = rng.uniform(0.0, np.pi, g)
    x = amp * np.sin(np.pi * t[:, None] * freq + phase) + rng.normal(0, noise, (n, g))
    return x, t


class Autoencoder:
    """Encoder g -> h -> k, decoder k -> h -> g, tanh hidden units, linear code and output."""

    def __init__(self, g, k, h, rng):
        self.enc = mlp_init(rng, [g, h, k])
        self.dec = mlp_init(rng, [k, h, g])
        self.ne = len(self.enc)

    @property
    def params(self):
        return self.enc + self.dec

    def encode(self, x):
        return mlp_forward(self.enc, x)[0]

    def decode(self, z):
        return mlp_forward(self.dec, z)[0]

    def loss_and_grads(self, x, params=None):
        params = self.params if params is None else params
        enc, dec = params[:self.ne], params[self.ne:]
        z, c1 = mlp_forward(enc, x)
        xh, c2 = mlp_forward(dec, z)
        n = len(x)
        loss = 0.5 * np.sum((xh - x) ** 2) / n
        gd, gz = mlp_backward(dec, c2, (xh - x) / n)
        ge, _ = mlp_backward(enc, c1, gz)
        return float(loss), ge + gd


def train(ae, x, epochs=1500, lr=0.01):
    opt = Adam(ae.params, lr=lr)
    hist = []
    for _ in range(epochs):
        loss, grads = ae.loss_and_grads(x)
        opt.step(ae.params, grads)
        hist.append(loss)
    return hist


def pca_reconstruction_loss(x, k):
    xc = x - x.mean(0)
    s = np.linalg.svd(xc, compute_uv=False)
    return float(0.5 * np.sum(s[k:] ** 2) / len(x))


def rank_corr(a, b):
    ra, rb = np.argsort(np.argsort(a)), np.argsort(np.argsort(b))
    return float(abs(np.corrcoef(ra, rb)[0, 1]))


def run_demo(seed):
    rng = np.random.default_rng(seed)
    x, t = make_trajectory(rng)
    xtr, xte, ttr, tte = x[:300], x[300:], t[:300], t[300:]
    ae = Autoencoder(x.shape[1], 1, 16, rng)
    hist = train(ae, xtr)
    test_loss = float(0.5 * np.sum((ae.decode(ae.encode(xte)) - xte) ** 2) / len(xte))
    mean = xtr.mean(0)
    vt = np.linalg.svd(xtr - mean, full_matrices=False)[2]
    pc_test = float(0.5 * np.sum(((xte - mean) @ vt[:1].T @ vt[:1] + mean - xte) ** 2) / len(xte))
    noise_floor = 0.5 * x.shape[1] * 0.08 ** 2
    return {"item": "106-tiny-autoencoder", "seed": seed, "cells": int(len(x)), "genes": int(x.shape[1]),
            "train_loss_first_last": [round(hist[0], 4), round(hist[-1], 4)],
            "test_reconstruction_loss": {"autoencoder_1d": round(test_loss, 4), "pca_1d": round(pc_test, 4),
                                         "noise_floor": round(noise_floor, 4)},
            "latent_vs_true_pseudotime_abs_spearman": round(rank_corr(ae.encode(xte)[:, 0], tte), 3)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
