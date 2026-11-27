"""Toolkit 197: gastrulation and germ layers primer with a toy Markov model.

TOY MODEL. Epiblast cells either stay epiblast, become ectoderm, or pass
through the primitive streak and leave it as mesoderm or definitive
endoderm. With a fixed transition matrix per quarter day, the expected
composition after t steps is p_t = p_0 P^t (closed form); sampled cells
follow it up to multinomial noise. Rates are invented and proliferation,
extra-embryonic tissues and cell death are ignored. The point: composition
changes fast across gastrulation, and the order of appearance follows the
lineage graph.
"""
import argparse
import json

import numpy as np

STATES = ["epiblast", "primitive_streak", "mesoderm", "definitive_endoderm", "ectoderm"]
MARKERS = {
    "epiblast": "Pou5f1 (Oct4), Sox2 (also in neuroectoderm)",
    "primitive_streak": "T (Brachyury), Mixl1",
    "mesoderm": "Mesp1 (early, incl. cardiac), later many lineage-specific genes",
    "definitive_endoderm": "Foxa2, Sox17 (Sox17 also in visceral endoderm and endothelium)",
    "ectoderm": "Sox2, Sox1 (neuroectoderm); surface ectoderm has no single clean marker this early",
}


def transition_matrix(to_streak=0.18, to_ecto=0.10, streak_to_meso=0.55, streak_to_endo=0.15):
    P = np.zeros((5, 5))
    P[0] = [1 - to_streak - to_ecto, to_streak, 0, 0, to_ecto]
    P[1] = [0, 1 - streak_to_meso - streak_to_endo, streak_to_meso, streak_to_endo, 0]
    P[2, 2] = P[3, 3] = P[4, 4] = 1.0
    return P


def expected_composition(P, steps, p0=None):
    p = np.array([1.0, 0, 0, 0, 0]) if p0 is None else np.asarray(p0, float)
    out = [p]
    for _ in range(steps):
        p = p @ P
        out.append(p)
    return np.array(out)


def simulate_cells(rng, P, steps, n=2000):
    state = np.zeros(n, int)
    hist = [np.bincount(state, minlength=5) / n]
    cum = np.cumsum(P, 1)
    for _ in range(steps):
        u = rng.random(n)
        state = (u[:, None] > cum[state]).sum(1)
        hist.append(np.bincount(state, minlength=5) / n)
    return np.array(hist)


def first_appearance(comp, days, thresh=0.05):
    out = {}
    for j, s in enumerate(STATES):
        hit = np.flatnonzero(comp[:, j] >= thresh)
        out[s] = float(days[hit[0]]) if hit.size else None
    return out


def run(seed, start_day=6.5, steps=8, dt=0.25):
    rng = np.random.default_rng(seed)
    P = transition_matrix()
    E = expected_composition(P, steps)
    S = simulate_cells(rng, P, steps)
    days = start_day + dt * np.arange(steps + 1)
    table = [{"day": float(d), **{s: round(float(E[i, j]), 3) for j, s in enumerate(STATES)}}
             for i, d in enumerate(days) if i % 2 == 0]
    return {"seed": seed, "toy_rates_per_quarter_day": {"epiblast->streak": 0.18, "epiblast->ectoderm": 0.10,
                                                         "streak->mesoderm": 0.55, "streak->endoderm": 0.15},
            "expected_composition": table,
            "simulated_vs_expected_max_abs_diff": round(float(np.abs(S - E).max()), 4),
            "first_day_above_5pct": first_appearance(E, days),
            "markers_general": MARKERS}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
