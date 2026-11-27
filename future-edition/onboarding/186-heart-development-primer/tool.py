"""Toolkit 186: heart development primer with a toy two-field lineage model.

TOY MODEL. Two progenitor pools - a first heart field (FHF) that differentiates
early and a second heart field (SHF) that keeps proliferating and adds
cardiomyocytes later - feed a growing heart. The rates are invented to show
the qualitative pattern only: the source mix of cardiomyocytes changes over
time, so composition is a moving target for temporal and spatial prediction.
"""
import argparse
import json

import numpy as np

PARAMS = {
    "dt_days": 0.25, "start_day": 7.5, "steps": 12,
    "fhf_P0": 100.0, "fhf_growth": 0.05, "fhf_diff": 0.40,
    "shf_P0": 100.0, "shf_growth": 0.30, "shf_diff": 0.15, "shf_start_day": 8.0,
}

# Commonly used markers; none is perfectly specific (see README).
MARKERS = {
    "Nkx2-5": "cardiac progenitors and cardiomyocytes (both fields)",
    "Tbx5": "biased to FHF-derived left ventricle and atria",
    "Hcn4": "early FHF/cardiac crescent; later conduction-system cells",
    "Isl1": "enriched in SHF progenitors (also expressed outside the heart)",
    "Tnnt2": "cardiomyocyte sarcomere (troponin T)",
    "Myl7": "early/atrial myocardium",
    "Nppa": "chamber (working) myocardium",
}


def _r(x, d=4):
    return float(round(float(x), d))


def simulate(params=PARAMS):
    """Deterministic expected counts per step.

    Each step: P <- P (1 + g - d); CM += d P (using P before the update).
    The SHF only differentiates (and grows) from shf_start_day onward.
    """
    p = params
    PF, PS, CF, CS = p["fhf_P0"], p["shf_P0"], 0.0, 0.0
    rows = []
    for t in range(p["steps"] + 1):
        day = p["start_day"] + t * p["dt_days"]
        rows.append({"day": day, "fhf_prog": PF, "shf_prog": PS, "cm_from_fhf": CF, "cm_from_shf": CS})
        CF, PF = CF + p["fhf_diff"] * PF, PF * (1 + p["fhf_growth"] - p["fhf_diff"])
        if day >= p["shf_start_day"]:
            CS, PS = CS + p["shf_diff"] * PS, PS * (1 + p["shf_growth"] - p["shf_diff"])
    return rows


def fhf_closed_form(t, params=PARAMS):
    """CM_F(t) = d P0 (r^t - 1) / (r - 1), with r = 1 + g - d."""
    p = params
    r = 1 + p["fhf_growth"] - p["fhf_diff"]
    return p["fhf_diff"] * p["fhf_P0"] * (r ** t - 1) / (r - 1)


def sample_cells(rng, row, n=500):
    """Multinomial sample of cell identities at one time point."""
    names = ["fhf_prog", "shf_prog", "cm_from_fhf", "cm_from_shf"]
    w = np.array([row[k] for k in names], float)
    c = rng.multinomial(n, w / w.sum())
    return dict(zip(names, c.tolist()))


def run(seed):
    rng = np.random.default_rng(seed)
    rows = simulate()
    table = []
    for row in rows[::2]:
        cm = row["cm_from_fhf"] + row["cm_from_shf"]
        table.append({"day": row["day"],
                      "cardiomyocytes": _r(cm, 1),
                      "shf_share_of_cm": _r(row["cm_from_shf"] / cm if cm > 0 else 0.0, 3),
                      "progenitor_fraction": _r((row["fhf_prog"] + row["shf_prog"]) /
                                                (row["fhf_prog"] + row["shf_prog"] + cm), 3)})
    return {"seed": seed, "parameters_toy": PARAMS, "trajectory": table,
            "sampled_500_cells_first_and_last": [sample_cells(rng, rows[0]), sample_cells(rng, rows[-1])],
            "markers_general": MARKERS}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
