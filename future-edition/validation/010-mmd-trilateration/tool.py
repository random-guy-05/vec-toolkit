"""Toolkit 010: estimate a new file's real MMD from its local distances to anchors whose real
MMD is known, by trilateration in the kernel mean-embedding space, with a rigorous bound.

MMD^2 (V-statistic) is a squared distance between kernel mean embeddings: MMD^2(P, T) =
||mu_P - mu_T||^2. You cannot compute the distance to the hidden truth T, but for anchors
you know r_k = MMD^2(A_k, T), and you can compute every anchor-anchor and candidate-anchor
inner product locally. Write the candidate as an affine combination p = sum_k w_k mu_k (sum w = 1)
plus an orthogonal remainder q. Then exactly
    ||p - mu_T||^2 = sum_k w_k r_k - 1/2 sum_jk w_j w_k D_jk,      D = anchor MMD^2 matrix
    MMD^2(C, T)   = ||q||^2 + ||p - mu_T||^2 + 2 <q, p - mu_T>,
and |2 <q, p - mu_T>| <= 2 ||q|| ||p - mu_T||. Illustrative reimplementation with a Gaussian
kernel; check veckit for the official MMD definition, kernel and bandwidth.
"""
import argparse
import json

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


def gram_mean(A, B, bandwidth):
    """<mu_A, mu_B> = mean_ij k(a_i, b_j) for a Gaussian kernel."""
    d2 = np.sum(A ** 2, 1)[:, None] + np.sum(B ** 2, 1)[None, :] - 2 * A @ B.T
    return float(np.mean(np.exp(-np.maximum(d2, 0) / (2 * bandwidth ** 2))))


def mmd2(A, B, bandwidth):
    return gram_mean(A, A, bandwidth) + gram_mean(B, B, bandwidth) - 2 * gram_mean(A, B, bandwidth)


def inner_products(sets, bandwidth):
    k = len(sets)
    G = np.empty((k, k))
    for i in range(k):
        for j in range(i, k):
            G[i, j] = G[j, i] = gram_mean(sets[i], sets[j], bandwidth)
    return G


def trilaterate(G, r, ridge=1e-10):
    """G: inner products, candidate first then K anchors ((K+1) x (K+1)). r: anchors' real MMD^2.
    Returns estimate, lower/upper bound, affine weights and remainder norm^2."""
    gcc, g, Ga = G[0, 0], G[0, 1:], G[1:, 1:]
    K = len(r)
    A = np.zeros((K + 1, K + 1))
    A[:K, :K] = 2 * Ga + ridge * np.eye(K)
    A[:K, K] = 1.0
    A[K, :K] = 1.0
    w = np.linalg.solve(A, np.r_[2 * g, 1.0])[:K]
    d = np.diag(Ga)
    D = d[:, None] + d[None, :] - 2 * Ga
    p_t = float(w @ r - 0.5 * w @ D @ w)
    q2 = float(max(gcc - 2 * w @ g + w @ Ga @ w, 0.0))
    p_t_pos = max(p_t, 0.0)
    est = q2 + p_t_pos
    slack = 2 * np.sqrt(q2 * p_t_pos)
    return {"estimate": est, "lower": max(est - slack, 0.0), "upper": est + slack,
            "weights": w.tolist(), "remainder_sq": q2, "anchor_part": p_t}


def make_set(rng, means, props, n, shift, sd=0.6):
    t = rng.choice(len(props), n, p=props)
    return means[t] + shift + rng.normal(0, sd, (n, means.shape[1]))


def simulate(seed, n_cells=150, dims=5, n_anchors=6, bandwidth=1.5):
    rng = np.random.default_rng(seed)
    means = rng.normal(0, 1.5, (4, dims))
    p_true = np.array([0.4, 0.3, 0.2, 0.1])
    truth = make_set(rng, means, p_true, 400, 0.0)
    anchors, r = [], []
    for _ in range(n_anchors):
        anchors.append(make_set(rng, means, rng.dirichlet(np.full(4, 2.0)), n_cells, rng.normal(0, 0.3, dims)))
        r.append(mmd2(anchors[-1], truth, bandwidth))
    r = np.array(r)
    results = {}
    cands = {
        "mixture_of_anchors_0_1": np.vstack([anchors[0], anchors[1]]),
        "new_file_near_truth": make_set(rng, means, np.array([0.35, 0.3, 0.25, 0.1]), n_cells, rng.normal(0, 0.15, dims)),
        "new_file_far": make_set(rng, means, np.array([0.1, 0.1, 0.2, 0.6]), n_cells, rng.normal(0, 0.5, dims)),
    }
    for name, c in cands.items():
        G = inner_products([c] + anchors, bandwidth)
        tri = trilaterate(G, r)
        d_ca = np.array([mmd2(c, a, bandwidth) for a in anchors])
        nearest = float(r[np.argmin(d_ca)])
        results[name] = {"hidden_true_mmd2": mmd2(c, truth, bandwidth), "trilateration": tri["estimate"],
                         "bound": [tri["lower"], tri["upper"]], "remainder_sq": tri["remainder_sq"],
                         "nearest_anchor_guess": nearest}
    return {"anchors_real_mmd2": r.tolist(), "candidates": results}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    args = p.parse_args(argv)
    print(json.dumps(_clean({"seed": args.seed, "bandwidth": 1.5, **simulate(args.seed)}, 5), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
