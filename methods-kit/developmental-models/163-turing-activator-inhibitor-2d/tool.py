#!/usr/bin/env python3
"""Methods Kit 163: Turing patterns from an activator-inhibitor system in 2D.

A homogeneous steady state that is stable without diffusion can become
unstable once a fast-diffusing inhibitor and a slow-diffusing activator are
coupled (Turing 1952). Linear stability gives the band of unstable wave
numbers and the fastest-growing wavelength before any simulation is run. This
item uses the Schnakenberg kinetics,

    u_t = Du lap(u) + a - u + u^2 v        (activator u)
    v_t = Dv lap(v) + b - u^2 v            (substrate / inhibitor-like v)

on a periodic square, integrated with a semi-implicit Fourier scheme, and
compares the wavelength of the simulated pattern with the linear prediction.

Toy model: abstract two-species kinetics, periodic domain, no growth. It
shows how a wavelength can arise from reaction and diffusion rates alone; it
is not a model of any particular tissue. All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def steady_state(a, b):
    """Homogeneous steady state of the Schnakenberg system."""
    u0 = a + b
    return u0, b / u0 ** 2


def jacobian(a, b):
    """Kinetic Jacobian at the homogeneous steady state (no diffusion)."""
    u0, v0 = steady_state(a, b)
    return np.array([[-1 + 2 * u0 * v0, u0 ** 2], [-2 * u0 * v0, -u0 ** 2]])


def growth_rate(k2, J, Du, Dv):
    """Largest real part of the eigenvalues of J - k2 diag(Du, Dv)."""
    k2 = np.atleast_1d(np.asarray(k2, float))
    out = np.empty(len(k2))
    for i, q in enumerate(k2):
        out[i] = np.max(np.linalg.eigvals(J - q * np.diag([Du, Dv])).real)
    return out


def turing_conditions(J, Du, Dv):
    """The four standard conditions for a diffusion-driven instability."""
    tr, det = np.trace(J), np.linalg.det(J)
    h = Dv * J[0, 0] + Du * J[1, 1]
    return {"stable_without_diffusion": bool(tr < 0 and det > 0),
            "activator_self_enhancing": bool(J[0, 0] > 0),
            "diffusion_condition_dv_j11_plus_du_j22_positive": bool(h > 0),
            "discriminant_positive": bool(h * h > 4 * Du * Dv * det),
            "all": bool(tr < 0 and det > 0 and h > 0 and h * h > 4 * Du * Dv * det)}


def unstable_band(J, Du, Dv):
    """(k_min, k_max, k_fastest) of the unstable band, from the roots of
    Du Dv k^4 - (Dv J11 + Du J22) k^2 + det J = 0. Returns None if no band."""
    det = np.linalg.det(J)
    h = Dv * J[0, 0] + Du * J[1, 1]
    disc = h * h - 4 * Du * Dv * det
    if h <= 0 or disc <= 0:
        return None
    k2a = (h - math.sqrt(disc)) / (2 * Du * Dv)
    k2b = (h + math.sqrt(disc)) / (2 * Du * Dv)
    k2 = np.linspace(k2a, k2b, 4001)
    kf = math.sqrt(k2[np.argmax(growth_rate(k2, J, Du, Dv))])
    return math.sqrt(k2a), math.sqrt(k2b), kf


def critical_diffusion_ratio(J, Du=1.0):
    """Smallest Dv/Du for which the discriminant condition holds (Du = 1 scale):
    the larger root of J11^2 d^2 + (2 J11 J22 - 4 det J) d + J22^2 = 0."""
    det = np.linalg.det(J)
    A, B, C = J[0, 0] ** 2, 2 * J[0, 0] * J[1, 1] - 4 * det, J[1, 1] ** 2
    return float((-B + math.sqrt(B * B - 4 * A * C)) / (2 * A))


def simulate(a, b, Du, Dv, L, n, t_end, dt, rng, noise=0.01, init=None):
    """Semi-implicit (IMEX) Euler with a Fourier-space diffusion step.

    u_hat^{n+1} = (u_hat^n + dt * N_hat(u^n)) / (1 + dt D k^2): diffusion is
    treated implicitly, so there is no diffusive CFL limit; the reaction terms
    are explicit and need dt * (largest reaction rate) < 1 (rates here are O(1)
    and dt = 0.05). Periodic box [0, L)^2 on an n x n grid.
    """
    u0, v0 = steady_state(a, b)
    k1 = 2 * np.pi * np.fft.fftfreq(n, d=L / n)
    k2 = k1[:, None] ** 2 + k1[None, :] ** 2
    if init is None:
        u = u0 * (1 + noise * rng.standard_normal((n, n)))
        v = v0 * (1 + noise * rng.standard_normal((n, n)))
    else:
        u, v = init
    du, dv = 1.0 + dt * Du * k2, 1.0 + dt * Dv * k2
    steps = int(round(t_end / dt))
    for _ in range(steps):
        f = a - u + u * u * v
        g = b - u * u * v
        u = np.fft.ifft2((np.fft.fft2(u) + dt * np.fft.fft2(f)) / du).real
        v = np.fft.ifft2((np.fft.fft2(v) + dt * np.fft.fft2(g)) / dv).real
    return u, v


def dominant_wave_number(field, L):
    """Power-weighted mean wave number of the radially binned power spectrum
    (mean removed), using only the peak bin and its neighbours."""
    n = field.shape[0]
    P = np.abs(np.fft.fft2(field - field.mean())) ** 2
    k1 = 2 * np.pi * np.fft.fftfreq(n, d=L / n)
    kr = np.sqrt(k1[:, None] ** 2 + k1[None, :] ** 2)
    dk = 2 * np.pi / L
    bins = np.rint(kr / dk).astype(int)
    power = np.bincount(bins.ravel(), P.ravel())
    peak = int(np.argmax(power[1:]) + 1)
    lo, hi = max(peak - 1, 1), peak + 2
    idx = np.arange(len(power))
    sel = (idx >= lo) & (idx < hi)
    return float(dk * np.sum(idx[sel] * power[sel]) / np.sum(power[sel]))


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    a, b = 0.1, 0.9
    Du, Dv = 1.0, 20.0
    J = jacobian(a, b)
    band = unstable_band(J, Du, Dv)
    kmin, kmax, kf = band
    out = {"item": "163-turing-activator-inhibitor-2d", "seed": seed, "a": a, "b": b, "Du": Du, "Dv": Dv,
           "steady_state_u_v": [_r(x, 4) for x in steady_state(a, b)],
           "jacobian": [[_r(x, 4) for x in row] for row in J],
           "eigenvalues_without_diffusion_real_parts": [_r(x, 4) for x in sorted(np.linalg.eigvals(J).real)],
           "turing_conditions": turing_conditions(J, Du, Dv),
           "critical_Dv_over_Du": _r(critical_diffusion_ratio(J, Du), 3),
           "unstable_band_k": [_r(kmin, 4), _r(kmax, 4)],
           "fastest_growing_k": _r(kf, 4), "fastest_growing_wavelength": _r(2 * np.pi / kf, 3),
           "max_growth_rate": _r(growth_rate([kf ** 2], J, Du, Dv)[0], 4)}

    T_END = 300.0
    L, n, dt = 40.0, 64, 0.05
    u, v = simulate(a, b, Du, Dv, L, n, T_END, dt, rng)
    ks = dominant_wave_number(u, L)
    out["simulation"] = {"L": L, "grid": n, "dt": dt, "t_end": T_END,
                         "u_min": _r(u.min(), 3), "u_max": _r(u.max(), 3),
                         "u_std_over_mean": _r(u.std() / u.mean(), 3),
                         "dominant_k": _r(ks, 4), "wavelength": _r(2 * np.pi / ks, 3),
                         "wavelength_ratio_simulated_to_linear": _r(kf / ks, 3)}

    Dv_low = 4.0                               # below the Turing threshold
    Jl = jacobian(a, b)
    ul, _ = simulate(a, b, Du, Dv_low, L, n, T_END, dt, rng)
    out["no_pattern_when_Dv_too_small"] = {"Dv": Dv_low,
                                           "turing_conditions_all": turing_conditions(Jl, Du, Dv_low)["all"],
                                           "u_std_over_mean": _r(ul.std() / ul.mean(), 6)}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
