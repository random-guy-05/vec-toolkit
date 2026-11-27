"""Guess the unit of 3D cell coordinates from nearest-neighbour spacing, and flag odd axes.

Densely packed tissue has a typical cell-to-cell nearest-neighbour (NN) distance of order
ten micrometres. Comparing the observed median NN distance with an assumed plausible range
(default 4-30 µm, change it for your tissue) tells you whether the file is in µm, mm, m, nm
or an unknown pixel unit. Per-axis checks flag a constant axis (2D padded to 3D) and a z axis
that holds integer section indices. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np

# value stored in the file = value_in_µm * factor
UNITS = {"um": 1.0, "mm": 1e-3, "m": 1e-6, "nm": 1e3, "0.1um_px": 10.0}


def nn_distances(C, max_n=3000, rng=0):
    C = np.asarray(C, dtype=np.float64)
    rng = np.random.default_rng(rng)
    q = C if len(C) <= max_n else C[rng.choice(len(C), max_n, replace=False)]
    out = np.empty(len(q))
    for s in range(0, len(q), 256):
        b = q[s:s + 256]
        d = ((b[:, None, :] - C[None, :, :]) ** 2).sum(-1)    # direct differences: no cancellation
        d[d == 0] = np.inf                                      # skip self (and exact duplicates)
        out[s:s + 256] = np.sqrt(d.min(1))
    return out[np.isfinite(out)]


def axis_checks(C, section_max_levels=200):
    C = np.asarray(C, dtype=np.float64)
    res = []
    ext = np.ptp(C, 0)
    for a in range(C.shape[1]):
        x = C[:, a]
        u = np.unique(x)
        integer = bool(np.all(np.abs(x - np.round(x)) < 1e-9))
        flags = []
        if ext[a] == 0:
            flags.append("constant_axis")
        elif integer and len(u) <= section_max_levels and len(u) < 0.05 * len(x):
            flags.append("integer_levels_section_index?")
        others = [ext[b] for b in range(C.shape[1]) if b != a and ext[b] > 0]
        if ext[a] > 0 and others and ext[a] < 0.02 * min(others):
            flags.append("extent_tiny_vs_other_axes")
        res.append({"axis": a, "extent": float(ext[a]), "n_unique": int(len(u)), "flags": flags})
    return res


def detect_units(C, expected_nn_um=(4.0, 30.0)):
    """Return a dict with the median NN distance, per-unit implied spacing and a verdict."""
    d = float(np.median(nn_distances(C)))
    lo, hi = expected_nn_um
    mid = math.sqrt(lo * hi)
    rows = []
    for unit, f in UNITS.items():
        um = d / f
        rows.append({"unit": unit, "implied_nn_um": um, "in_range": bool(lo <= um <= hi),
                     "log10_off": abs(math.log10(um / mid))})
    inr = [r["unit"] for r in rows if r["in_range"]]
    best = min(rows, key=lambda r: r["log10_off"])
    return {"median_nn": d, "candidates": rows, "best_unit": best["unit"],
            "multiply_by_to_get_um": 1.0 / UNITS[best["unit"]],
            "verdict": "unambiguous" if len(inr) == 1 else ("none_plausible" if not inr else "ambiguous"),
            "pixel_size_um_if_pixels": mid / d,
            "axes": axis_checks(C)}


def make_tissue(rng, n=2500, spacing=10.0):
    """Jittered-lattice cells filling an ellipsoid, NN distance ~ spacing µm."""
    k = int(np.ceil((n * 6 / np.pi) ** (1 / 3) * 1.3))
    g = np.stack(np.meshgrid(*[np.arange(k)] * 3, indexing="ij"), -1).reshape(-1, 3) - k / 2
    g = g[((g / np.array([k / 2, k / 2.6, k / 3.2])) ** 2).sum(1) < 1]
    g = g[rng.choice(len(g), min(n, len(g)), replace=False)]
    return (g + rng.uniform(-0.2, 0.2, g.shape)) * spacing


def _j(o):
    if isinstance(o, dict):
        return {str(k): _j(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_j(v) for v in o]
    if isinstance(o, np.generic):
        o = o.item()
    if isinstance(o, float):
        return float(f"{o:.6g}") if math.isfinite(o) else None
    return o


def variants(rng):
    um = make_tissue(rng)
    zsec = um.copy(); zsec[:, 2] = np.floor((um[:, 2] - um[:, 2].min()) / 10.0)
    flat = um.copy(); flat[:, 2] = 0.0
    return [("um", um, "um"), ("mm", um * 1e-3, "mm"), ("m", um * 1e-6, "m"), ("nm", um * 1e3, "nm"),
            ("pixels_0.1um", um * 10.0, "0.1um_px"), ("z_section_index", zsec, None), ("flat_z", flat, None)]


def run(seed=7):
    rng = np.random.default_rng(seed)
    out = []
    for name, C, truth in variants(rng):
        r = detect_units(C)
        out.append({"variant": name, "true_unit": truth, "median_nn": r["median_nn"], "best_unit": r["best_unit"],
                    "verdict": r["verdict"], "axis_flags": {a["axis"]: a["flags"] for a in r["axes"] if a["flags"]}})
    return _j({"seed": seed, "assumed_nn_range_um": [4.0, 30.0], "variants": out})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    print(json.dumps(run(p.parse_args().seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
