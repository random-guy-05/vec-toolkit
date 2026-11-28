#!/usr/bin/env python3
"""Methods Kit 032: potential-distance embedding of a branching process (PHATE-style).

Differentiating cells form continuous branches, and a 2D picture should show
which branch is which and how far along each cell is. PHATE builds a diffusion
operator from an adaptive alpha-decay kernel, runs it for t steps, takes the
log of the diffused probabilities (the "potential") and embeds distances
between potential vectors with MDS. The log is the distinctive choice: plain
diffusion distances between cells whose diffused neighbourhoods barely overlap
all saturate at the same value, while potential distances keep growing with
separation as long as the diffused probabilities stay above the numerical
floor. This item implements the kernel, the von Neumann entropy rule for t,
the potential distance and classical + metric (SMACOF) MDS; it shows the
saturation on a chain of cells and measures on a simulated three-branch tree
how well each distance and the final 2D map track the true tree distance.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=3):
    return float(round(float(x), d))


def sq_dists(X):
    s = (X * X).sum(1)
    return np.maximum(s[:, None] + s[None, :] - 2 * X @ X.T, 0.0)


# ---------------------------------------------------------------- operator

def alpha_decay_kernel(X, knn=5, alpha=10.0):
    """K(x, y) = 0.5 exp(-(d/eps_k(x))^alpha) + 0.5 exp(-(d/eps_k(y))^alpha), eps_k(x) = distance from x to its
    knn-th nearest neighbour. Large alpha makes it close to a kNN indicator; the heavy-ish tail at small alpha
    keeps the graph connected across sparse regions."""
    D = np.sqrt(sq_dists(X))
    eps = np.sort(D, axis=1)[:, knn]                            # column 0 is the cell itself
    A = np.exp(-(D / eps[:, None]) ** alpha)
    return 0.5 * (A + A.T)


def diffusion_operator(K):
    """Row-stochastic P = D^-1 K."""
    return K / K.sum(1, keepdims=True)


def von_neumann_entropy(K, ts):
    """VNE(t) = -sum_i p_i log p_i with p_i proportional to |lambda_i|^t, lambda the eigenvalues of P computed from
    the symmetric conjugate D^-1/2 K D^-1/2. Non-increasing in t: dH/dt = -t Var_p(log|lambda|)."""
    d = K.sum(1)
    lam = np.abs(np.linalg.eigvalsh(K / np.sqrt(d[:, None] * d[None, :])))
    lam = lam[lam > 1e-12]
    out = []
    for t in ts:
        w = lam ** t
        p = w / w.sum()
        out.append(float(-np.sum(p * np.log(p))))
    return np.array(out)


def knee_point(x, y):
    """Point of a decreasing curve furthest from the straight line joining its ends (a simple knee rule)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    xn, yn = (x - x[0]) / (x[-1] - x[0]), (y - y[-1]) / (y[0] - y[-1])
    return int(x[np.argmax(np.abs(1 - xn - yn))])


def choose_t(K, t_max=60):
    ts = np.arange(1, t_max + 1)
    return knee_point(ts, von_neumann_entropy(K, ts))


def potential_distance(P, t, eps=1e-7):
    """Rows of U = -log(P^t + eps); returns the (n, n) Euclidean distance between rows of U."""
    Pt = np.linalg.matrix_power(P, t)
    U = -np.log(Pt + eps)
    return np.sqrt(sq_dists(U))


def diffusion_distance(P, t):
    """Euclidean distance between rows of P^t (no log), for comparison."""
    return np.sqrt(sq_dists(np.linalg.matrix_power(P, t)))


# ---------------------------------------------------------------- MDS

def classical_mds(D, k=2):
    n = len(D)
    J = np.eye(n) - 1.0 / n
    B = -0.5 * J @ (D ** 2) @ J
    w, V = np.linalg.eigh(B)
    idx = np.argsort(w)[::-1][:k]
    return V[:, idx] * np.sqrt(np.maximum(w[idx], 0))


def stress(D, Y):
    iu = np.triu_indices(len(D), 1)
    return float(np.sqrt(np.sum((D[iu] - np.sqrt(sq_dists(Y))[iu]) ** 2) / np.sum(D[iu] ** 2)))


def smacof(D, Y0, n_iter=100):
    """Metric MDS by stress majorisation (Guttman transform, unit weights), started from Y0."""
    n = len(D)
    Y = Y0.copy()
    for _ in range(n_iter):
        E = np.sqrt(sq_dists(Y))
        with np.errstate(divide="ignore", invalid="ignore"):
            Bm = np.where(E > 1e-12, -D / E, 0.0)
        np.fill_diagonal(Bm, 0.0)
        np.fill_diagonal(Bm, -Bm.sum(1))
        Y = Bm @ Y / n
    return Y


def phate(X, knn=5, alpha=10.0, t=None, n_mds_iter=100):
    """Returns (Y (n, 2), info dict with the chosen t and the potential-distance matrix)."""
    K = alpha_decay_kernel(X, knn, alpha)
    t = choose_t(K) if t is None else t
    Dp = potential_distance(diffusion_operator(K), t)
    Y = smacof(Dp, classical_mds(Dp), n_mds_iter)
    return Y, {"t": t, "potential_distance": Dp}


# ---------------------------------------------------------------- simulated tree

def make_tree(rng, n_per=100, d=50, noise=1.0, branch_len=1.0):
    """A root branch that splits into two daughter branches. Each branch is a random walk direction in gene space
    with a smooth bend; returns (X, branch label, position along branch in [0, 1], true tree distance matrix)."""
    def branch(start):
        a, b = rng.standard_normal(d), rng.standard_normal(d)
        a *= 8 / np.linalg.norm(a)
        b *= 4 / np.linalg.norm(b)
        s = np.sort(rng.uniform(0, 1, n_per))
        path = start + np.outer(s, a) + np.outer(np.sin(np.pi * s), b)
        return path, s, start + a                             # end point at s = 1
    root, s0, end0 = branch(np.zeros(d))
    b1, s1, _ = branch(end0)
    b2, s2, _ = branch(end0)
    X = np.vstack([root, b1, b2]) + noise * rng.standard_normal((3 * n_per, d))
    lab = np.repeat(np.arange(3), n_per)
    s = np.concatenate([s0, s1, s2])
    # tree distance with each branch of length branch_len: depth from the root tip
    depth = np.where(lab == 0, s, 1 + s)
    same_or_ancestor = (lab[:, None] == lab[None, :]) | (lab[:, None] == 0) | (lab[None, :] == 0)
    G = np.where(same_or_ancestor, np.abs(depth[:, None] - depth[None, :]), (s[:, None] + s[None, :]))
    return X, lab, s, branch_len * G


def spearman(a, b):
    ra = np.argsort(np.argsort(a)).astype(float)
    rb = np.argsort(np.argsort(b)).astype(float)
    return float(np.corrcoef(ra, rb)[0, 1])


def far_pair_spearman(D, G, quantile=0.5):
    """Rank correlation with the tree distance using only pairs whose tree distance is above the quantile:
    the regime where diffusion distances saturate."""
    iu = np.triu_indices(len(D), 1)
    m = G[iu] > np.quantile(G[iu], quantile)
    return spearman(D[iu][m], G[iu][m])


def chain(n=80, spacing=1.0):
    """Cells evenly spaced along a line: the simplest trajectory, where the true distance is the separation."""
    return np.c_[spacing * np.arange(n, dtype=float), np.zeros(n)]


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    out = {"item": "032-phate-potential-distance", "seed": seed}

    # 1. why the log: a chain of 80 cells, distances from the middle cell
    Xc = chain(80)
    Pc = diffusion_operator(alpha_decay_kernel(Xc, knn=4, alpha=2.0))
    seps = (5, 10, 15, 20, 30)
    mid = 40
    ch = {}
    for t in (5, 20):
        Dd, Dp = diffusion_distance(Pc, t), potential_distance(Pc, t)
        Dfree = potential_distance(Pc, t, eps=1e-300)
        sel = np.arange(20, 61)
        sel = sel[sel != mid]
        ch["t_%d" % t] = {
            "separations": list(seps),
            "diffusion_distance": [_r(Dd[mid, mid + k], 3) for k in seps],
            "potential_distance": [_r(Dp[mid, mid + k], 2) for k in seps],
            "ratio_sep30_over_sep10_diffusion": _r(Dd[mid, mid + 30] / Dd[mid, mid + 10]),
            "ratio_sep30_over_sep10_potential": _r(Dp[mid, mid + 30] / Dp[mid, mid + 10]),
            "pearson_with_separation_potential_without_floor": _r(np.corrcoef(Dfree[mid, sel], np.abs(sel - mid))[0, 1], 4)}
    out["1_chain_80_cells_from_middle_cell"] = ch

    # 2. a branching tree
    X, lab, s, G = make_tree(rng)
    out["2_tree"] = {"data": "root branch splitting into two daughters, 100 cells each, 50 genes, noise sd 1"}
    K = alpha_decay_kernel(X, knn=5, alpha=10)
    ts = np.arange(1, 61)
    vne = von_neumann_entropy(K, ts)
    t = knee_point(ts, vne)
    out["2_tree"]["von_neumann_entropy"] = {"t_1": _r(vne[0]), "t_5": _r(vne[4]), "t_20": _r(vne[19]),
                                            "t_60": _r(vne[59]), "knee_t": t}

    P = diffusion_operator(K)
    iu = np.triu_indices(len(X), 1)
    De = np.sqrt(sq_dists(X))
    dist = {"euclidean_genes": {"spearman_all_pairs": _r(spearman(De[iu], G[iu])),
                                "spearman_far_half_of_pairs": _r(far_pair_spearman(De, G))}}
    for tt in (3, t, 4 * t):
        Dd, Dp = diffusion_distance(P, tt), potential_distance(P, tt)
        dist["t_%d" % tt] = {
            "diffusion_spearman_all_pairs": _r(spearman(Dd[iu], G[iu])),
            "potential_spearman_all_pairs": _r(spearman(Dp[iu], G[iu])),
            "diffusion_spearman_far_half": _r(far_pair_spearman(Dd, G)),
            "potential_spearman_far_half": _r(far_pair_spearman(Dp, G))}
    out["2_tree"]["distance_vs_true_tree_distance"] = dist

    Dp = potential_distance(P, t)
    Y0 = classical_mds(Dp)
    Y = smacof(Dp, Y0, 100)
    Ypca = classical_mds(De)                                    # classical MDS on Euclidean distances = PCA
    emb = {}
    for name, Z in (("pca_2d", Ypca), ("phate_2d", Y)):
        Dz = np.sqrt(sq_dists(Z))
        nn = np.argsort(Dz + np.diag(np.full(len(Z), np.inf)), 1)[:, :10]
        emb[name] = {"spearman_map_distance_vs_tree_distance": _r(spearman(Dz[iu], G[iu])),
                     "knn10_same_branch_fraction": _r(np.mean(lab[nn] == lab[:, None]))}
    emb["phate_2d"]["stress_classical_mds"] = _r(stress(Dp, Y0))
    emb["phate_2d"]["stress_after_smacof"] = _r(stress(Dp, Y))
    out["2_tree"]["embeddings_2d"] = emb
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
