"""Toolkit 187: Wnt/beta-catenin primer with a toy pathway model.

TOY MODEL of the canonical logic: without Wnt, a destruction complex keeps
beta-catenin (B) low; Wnt slows that destruction, B accumulates and drives
TCF/LEF target genes (T, an Axin2-like readout). Because Axin2 is itself part
of the destruction complex, the target feeds back to raise destruction. A
beta-catenin knockout (production s = 0) removes the signalling output.
All parameters are invented; the point is the shape of the responses.

    dB/dt = s - kd0 (1 + a T) / (1 + W / Kw) * B
    dT/dt = vmax B^n / (Kb^n + B^n) - kT T
"""
import argparse
import json

import numpy as np

PARAMS = {"s": 1.0, "kd0": 1.0, "Kw": 1.0, "a": 0.0, "vmax": 1.0, "Kb": 2.0,
          "n": 2.0, "kT": 0.5}


def _r(x, d=4):
    return float(round(float(x), d))


def derivatives(B, T, W, p):
    kd = p["kd0"] * (1 + p["a"] * T) / (1 + W / p["Kw"])
    hill = B ** p["n"] / (p["Kb"] ** p["n"] + B ** p["n"]) if B > 0 else 0.0
    return p["s"] - kd * B, p["vmax"] * hill - p["kT"] * T


def steady_state(W, p, B0=0.0, T0=0.0, dt=0.02, steps=6000):
    """Integrate with explicit Euler until (approximately) steady."""
    B, T = B0, T0
    for _ in range(steps):
        dB, dT = derivatives(B, T, W, p)
        B, T = max(B + dt * dB, 0.0), max(T + dt * dT, 0.0)
    return B, T


def no_feedback_B(W, p):
    """Closed form when a = 0: B* = s (1 + W/Kw) / kd0."""
    return p["s"] * (1 + W / p["Kw"]) / p["kd0"]


def dose_response(Ws, p):
    return [steady_state(W, p) for W in Ws]


def run(seed):
    rng = np.random.default_rng(seed)
    # seed only perturbs kinetic parameters a little so readers see robustness
    p0 = dict(PARAMS)
    p0["kd0"] *= float(np.exp(rng.normal(0, 0.1)))
    p0["Kb"] *= float(np.exp(rng.normal(0, 0.1)))
    pf = dict(p0, a=1.0)
    Ws = [0.0, 0.5, 1.0, 2.0, 5.0]
    nf = dose_response(Ws, p0)
    fb = dose_response(Ws, pf)
    ko = steady_state(5.0, dict(p0, s=0.0), B0=1.0, T0=1.0)
    table = [{"W": W, "B_no_feedback": _r(a[0]), "T_no_feedback": _r(a[1]),
              "B_with_feedback": _r(b[0]), "T_with_feedback": _r(b[1])}
             for W, a, b in zip(Ws, nf, fb)]
    return {
        "seed": seed,
        "parameters_toy": {k: _r(v) for k, v in p0.items()},
        "dose_response": table,
        "B_fold_change_W5_vs_W0": {"no_feedback": _r(nf[-1][0] / nf[0][0], 3),
                                   "with_feedback": _r(fb[-1][0] / fb[0][0], 3)},
        "closed_form_check_B_W5_no_feedback": _r(no_feedback_B(5.0, p0)),
        "knockout_s0_at_W5": {"B": _r(ko[0], 6), "T": _r(ko[1], 6)},
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
