"""devsim: a small synthetic developmental simulator (NumPy only).

Copied verbatim into every `baselines` item folder so each item is
self-contained. Everything here is invented; nothing is read from disk.

Model (natural-log "log-rate" expression space):
  type mean       mu_k(t)  = a_k + b_k * t + c_k * t**2           (K x G)
  composition     p(t)     = softmax(alpha + beta * t)            (K,)
  cell            x        = mu_k(t) + L_k z + s * eps            z ~ N(0, I_F), eps ~ N(0, I_G)
  knockout of j   x       += delta_kg(j, t)
                  delta_kg = -strength * resp_k * dose_k(j, t) * w_g * [module(g) == module(j)]
                  delta_kj = -ko_self (the knocked-out gene itself)
                  dose_k   = sigmoid(mu_kj(t))  (effect scales with how much j is expressed)
                  logits  += comp_shift[module(j)] * mean_k(dose_k)
  counts (opt.)   y ~ Poisson(depth * exp(x))
  spatial (opt.)  positions in an ellipsoid with semi-axes (2, 1, 1) * exp(growth * t);
                  type set by the normalised anterior-posterior coordinate u = x / (2 R(t));
                  expression gets an extra gradient grad_g * u.
"""
import numpy as np


class World:
    """Container for the simulator's fixed parameters."""

    def __init__(self, seed, n_genes=30, n_types=4, curvature=0.0, slope_sd=0.25,
                 comp_slope_sd=0.35, within_sd=0.35, n_factors=2, factor_sd=0.3,
                 n_modules=3, ko_strength=1.0, ko_self=3.0, growth=0.25):
        rng = np.random.default_rng(seed)
        G, K = n_genes, n_types
        self.G, self.K, self.F = G, K, n_factors
        self.a = rng.normal(0.5, 1.0, (K, G))
        self.b = rng.normal(0.0, slope_sd, (K, G))
        self.c = rng.normal(0.0, 1.0, (K, G)) * curvature
        self.alpha = rng.normal(0.0, 0.5, K)
        self.beta = rng.normal(0.0, comp_slope_sd, K)
        self.load = rng.normal(0.0, factor_sd, (K, G, n_factors))
        self.within_sd = within_sd
        self.module = rng.integers(0, n_modules, G)
        self.n_modules = n_modules
        self.w = rng.uniform(0.5, 1.5, G)
        self.resp = rng.uniform(0.5, 1.5, K)
        self.comp_shift = rng.normal(0.0, 0.6, (n_modules, K))
        self.ko_strength = ko_strength
        self.ko_self = ko_self
        self.growth = growth
        self.grad = rng.normal(0.0, 0.8, G)


def make_world(seed, **kw):
    return World(seed, **kw)


def softmax(v):
    v = np.asarray(v, float)
    e = np.exp(v - v.max())
    return e / e.sum()


def sigmoid(v):
    return 1.0 / (1.0 + np.exp(-np.asarray(v, float)))


def type_means(w, t):
    """K x G true type means at stage t (no knockout)."""
    return w.a + w.b * t + w.c * t * t


def ko_delta(w, gene, t):
    """K x G true knockout effect (log space) of knocking out `gene` at stage t."""
    if gene is None:
        return np.zeros((w.K, w.G))
    dose = sigmoid(type_means(w, t)[:, gene])
    mask = (w.module == w.module[gene]).astype(float) * w.w
    d = -w.ko_strength * (w.resp * dose)[:, None] * mask[None, :]
    d[:, gene] = -w.ko_self
    return d


def composition(w, t, ko=None):
    """True type proportions at stage t (optionally under knockout of gene `ko`)."""
    logit = w.alpha + w.beta * t
    if ko is not None:
        dose = sigmoid(type_means(w, t)[:, ko]).mean()
        logit = logit + w.comp_shift[w.module[ko]] * dose
    return softmax(logit)


def true_means(w, t, ko=None):
    return type_means(w, t) + ko_delta(w, ko, t)


def type_cov(w, k):
    """G x G true within-type covariance."""
    L = w.load[k]
    return L @ L.T + w.within_sd ** 2 * np.eye(w.G)


def population_mean(w, t, ko=None):
    return composition(w, t, ko) @ true_means(w, t, ko)


def sample_cells(w, t, n, rng, ko=None, labels=None):
    """Return (labels, X): n cells at stage t, X is n x G log-rate expression."""
    if labels is None:
        labels = rng.choice(w.K, size=n, p=composition(w, t, ko))
    labels = np.asarray(labels)
    mu = true_means(w, t, ko)[labels]
    z = rng.normal(size=(len(labels), w.F))
    noise = np.einsum('ngf,nf->ng', w.load[labels], z)
    X = mu + noise + w.within_sd * rng.normal(size=mu.shape)
    return labels, X


def to_counts(X, rng, depth=1.0):
    return rng.poisson(depth * np.exp(np.clip(X, -20, 20)))


def sample_spatial(w, t, n, rng, n_bands=None):
    """Return (pos, labels, X) for a 3D tissue at stage t (labels from AP bands)."""
    K = w.K if n_bands is None else n_bands
    R = np.exp(w.growth * t)
    pts = []
    while sum(len(p) for p in pts) < n:
        u = rng.uniform(-1, 1, (2 * n, 3))
        pts.append(u[(u ** 2).sum(1) <= 1])
    u = np.concatenate(pts)[:n]
    pos = u * np.array([2.0, 1.0, 1.0]) * R
    ap = u[:, 0]
    labels = np.minimum(((ap + 1) / 2 * K).astype(int), K - 1)
    mu = type_means(w, t)[labels] + w.grad[None, :] * ap[:, None]
    z = rng.normal(size=(n, w.F))
    X = mu + np.einsum('ngf,nf->ng', w.load[labels], z) + w.within_sd * rng.normal(size=mu.shape)
    return pos, labels, X


# ---------- illustrative evaluation helpers (not an official scorer) ----------

def fractions(labels, K):
    return np.bincount(np.asarray(labels), minlength=K) / max(len(labels), 1)


def type_mean_table(labels, X, K):
    """K x G per-type means; rows of absent types are NaN."""
    out = np.full((K, X.shape[1]), np.nan)
    for k in range(K):
        m = labels == k
        if m.any():
            out[k] = X[m].mean(0)
    return out


def type_mean_rmse(labels, X, truth_means, truth_comp):
    """Composition-weighted RMSE of predicted vs true type means (absent type -> use pooled mean)."""
    K = truth_means.shape[0]
    pred = type_mean_table(labels, X, K)
    pooled = X.mean(0)
    pred = np.where(np.isnan(pred), pooled[None, :], pred)
    per_type = np.sqrt(((pred - truth_means) ** 2).mean(1))
    return float(np.sqrt((truth_comp * per_type ** 2).sum()))


def comp_l1(labels, truth_comp):
    return float(np.abs(fractions(labels, len(truth_comp)) - truth_comp).sum())


def pseudobulk_rmse(X, truth_pop_mean):
    return float(np.sqrt(((X.mean(0) - truth_pop_mean) ** 2).mean()))


def energy_distance(A, B, rng, n=300):
    """V-statistic energy distance between two cell sets (illustrative)."""
    A = A[rng.choice(len(A), min(n, len(A)), replace=False)]
    B = B[rng.choice(len(B), min(n, len(B)), replace=False)]

    def md(P, Q):
        d = (P * P).sum(1)[:, None] + (Q * Q).sum(1)[None, :] - 2 * P @ Q.T
        return np.sqrt(np.maximum(d, 0)).mean()

    return float(2 * md(A, B) - md(A, A) - md(B, B))


def lap(cost):
    """Exact square assignment (Hungarian, O(n^3), vectorised inner step).

    Returns col such that row i is matched to column col[i]; minimises total cost.
    """
    C = np.asarray(cost, float)
    n = C.shape[0]
    assert C.shape == (n, n)
    INF = np.inf
    u = np.zeros(n + 1); v = np.zeros(n + 1)
    p = np.zeros(n + 1, int); way = np.zeros(n + 1, int)
    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = np.full(n + 1, INF)
        used = np.zeros(n + 1, bool)
        while True:
            used[j0] = True
            i0 = p[j0]
            free = ~used[1:]
            cur = C[i0 - 1] - u[i0] - v[1:]
            upd = free & (cur < minv[1:])
            minv[1:][upd] = cur[upd]
            way[1:][upd] = j0
            cand = np.where(free, minv[1:], INF)
            j1 = int(np.argmin(cand)) + 1
            delta = cand[j1 - 1]
            u[p[used]] += delta
            v[used] -= delta
            minv[1:][free] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break
    col = np.empty(n, int)
    for j in range(1, n + 1):
        col[p[j] - 1] = j - 1
    return col


def sqdist(A, B):
    return np.maximum((A * A).sum(1)[:, None] + (B * B).sum(1)[None, :] - 2 * A @ B.T, 0)
