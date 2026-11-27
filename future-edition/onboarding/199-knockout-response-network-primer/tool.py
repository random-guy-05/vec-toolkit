"""Toolkit 199: why two knockouts share (or don't share) responses - a toy linear network.

A perturbation task asks you to predict one knockout from another. Whether
that can work depends on how much of the two genes' downstream networks
overlap. This TOY uses a linear gene-regulatory network at steady state,

    x = W x + b   ->   x* = (I - W)^-1 b,

and models a knockout of gene k by removing its production (row k of W and
b_k set to zero, so x_k = 0). The response is delta = x*_KO - x*_control.
Exact facts the toy demonstrates: genes not downstream of k do not move at
all, the knocked-out gene moves by -x*_k, and the similarity of two
knockouts' responses grows with the regulatory overlap of the two genes.
Real networks are non-linear, cell-type specific and noisy.
"""
import argparse
import json
from collections import deque

import numpy as np

REG_A, REG_B = 0, 1
SHARED = list(range(2, 12))
A_ONLY = list(range(12, 22))
B_ONLY = list(range(22, 32))
BACKGROUND = list(range(32, 60))
N = 60


def _r(x, d=4):
    return float(round(float(x), d))


def build_network(rng, shared_strength=0.5):
    """W[i, j] = effect of gene j on gene i. Regulators sit upstream of modules."""
    W = np.zeros((N, N))
    w = lambda size: rng.uniform(0.3, 0.6, size) * rng.choice([-1, 1], size)
    W[SHARED, REG_A] = w(len(SHARED))
    W[SHARED, REG_B] = shared_strength * np.abs(W[SHARED, REG_A]) * np.sign(W[SHARED, REG_A])
    W[A_ONLY, REG_A] = w(len(A_ONLY))
    W[B_ONLY, REG_B] = w(len(B_ONLY))
    for mod in (SHARED, A_ONLY, B_ONLY):  # short feed-forward chains inside modules
        for a, b in zip(mod[:-1], mod[1:]):
            W[b, a] = 0.3 * rng.choice([-1, 1])
    bg = np.array(BACKGROUND)
    mask = rng.random((bg.size, bg.size)) < 0.08
    Wbg = np.where(mask, rng.normal(0, 0.3, mask.shape), 0.0)
    np.fill_diagonal(Wbg, 0.0)
    rho = max(abs(np.linalg.eigvals(Wbg)))
    if rho > 0.5:
        Wbg *= 0.5 / rho
    W[np.ix_(bg, bg)] = Wbg
    W[np.ix_(SHARED, bg[:5])] = rng.normal(0, 0.1, (len(SHARED), 5))  # background feeds in, not back
    b = rng.uniform(2.0, 4.0, N)
    return W, b


def steady_state(W, b):
    return np.linalg.solve(np.eye(len(b)) - W, b)


def iterate_steady_state(W, b, tol=1e-12, max_iter=10000):
    x = np.zeros_like(b)
    for _ in range(max_iter):
        nx = W @ x + b
        if np.max(np.abs(nx - x)) < tol:
            return nx
        x = nx
    return x


def knockout(W, b, k):
    W2, b2 = W.copy(), b.copy()
    W2[k, :] = 0.0
    b2[k] = 0.0
    return steady_state(W2, b2) - steady_state(W, b)


def descendants(W, k):
    seen, q = {k}, deque([k])
    while q:
        j = q.popleft()
        for i in np.flatnonzero(W[:, j]):
            if i not in seen:
                seen.add(int(i))
                q.append(int(i))
    return seen


def cosine(u, v):
    nu, nv = np.linalg.norm(u), np.linalg.norm(v)
    return float(u @ v / (nu * nv)) if nu > 0 and nv > 0 else 0.0


def compare(W, b):
    dA, dB = knockout(W, b, REG_A), knockout(W, b, REG_B)
    keep = np.ones(N, bool)
    keep[[REG_A, REG_B]] = False  # the knocked-out genes' own drop is trivial
    u, v = dA[keep], dB[keep]
    return {"cosine_A_vs_B": cosine(u, v),
            "naive_transfer_rel_error": float(np.linalg.norm(v - u) / np.linalg.norm(v)),
            "genes_moved_A": int(np.sum(np.abs(dA) > 1e-9)),
            "genes_moved_B": int(np.sum(np.abs(dB) > 1e-9))}


def run(seed):
    sweep = {}
    for s in (0.0, 0.5, 1.0, 2.0):
        W, b = build_network(np.random.default_rng(seed), shared_strength=s)
        c = compare(W, b)
        sweep[str(s)] = {k: (_r(v) if isinstance(v, float) else v) for k, v in c.items()}
    W, b = build_network(np.random.default_rng(seed))
    x = steady_state(W, b)
    dA = knockout(W, b, REG_A)
    outside = [i for i in range(N) if i not in descendants(W, REG_A)]
    return {"seed": seed,
            "solve_vs_iteration_max_diff_below_1e-8": bool(np.max(np.abs(x - iterate_steady_state(W, b))) < 1e-8),
            "knocked_out_gene_change_equals_minus_control": bool(abs(dA[REG_A] + x[REG_A]) < 1e-9),
            "genes_not_downstream_of_A": len(outside),
            "max_abs_change_outside_A_descendants": _r(np.max(np.abs(dA[outside])), 12),
            "shared_strength_sweep": sweep}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
