"""One-command pre-submission checklist that runs the other io toolkit items on your arrays.

Checks: array validity (081), gene panel alignment (082), coordinate units (089),
expression state (090), duplicates (091), size budget (093) and expression/coordinate
row alignment (098). Each check returns pass / warn / fail with a one-line reason; a missing
sibling item gives "unavailable" instead of crashing. Sibling items are found by id prefix,
so renaming a slug does not break it. NumPy + stdlib only. Nothing is uploaded anywhere.
"""
import argparse
import importlib.util
import json
import math
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent


def load_sibling(prefix, root=None):
    root = pathlib.Path(root) if root else HERE.parent
    hits = sorted(root.glob(f"{prefix}-*/tool.py"))
    if not hits:
        return None
    spec = importlib.util.spec_from_file_location(f"io_{prefix}_sibling", hits[0])
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _row(check, status, detail):
    return {"check": check, "status": status, "detail": detail}


def run_checklist(X, genes, cells, coords, panel, *, max_cells=None, byte_budget=None,
                  expected_states=None, expected_unit="um", dup_warn_frac=0.01, root=None):
    rows = []
    m = load_sibling("081", root)
    if m is None:
        rows.append(_row("arrays", "unavailable", "item 081 not found"))
    else:
        r = m.validate_arrays(X, genes, cells, coords, max_cells=max_cells)
        errs = [f"{i['code']}({i['count']})" for i in r["issues"] if i["severity"] == "error"]
        warns = [f"{i['code']}({i['count']})" for i in r["issues"] if i["severity"] == "warn"]
        rows.append(_row("arrays", "fail" if errs else ("warn" if warns else "pass"), ", ".join(errs + warns) or "ok"))
        if errs:   # later checks assume finite numeric arrays of matching shape
            return rows + [_row("remaining", "skipped", "fix array errors first")]
    m = load_sibling("082", root)
    if m is None:
        rows.append(_row("gene_panel", "unavailable", "item 082 not found"))
    else:
        try:
            _, _, rep = m.align_to_panel(X, genes, panel)
            st = "pass" if rep["order_was_identity"] else "warn"
            det = "identical order" if st == "pass" else f"reorder needed; {len(rep['extra'])} extra genes"
            rows.append(_row("gene_panel", st, det))
        except m.PanelError as e:
            rep = e.report
            rows.append(_row("gene_panel", "fail", f"missing {len(rep.get('missing', []))}, near-misses {len(rep.get('near_miss', {}))}, "
                                                   f"duplicates {len(rep['duplicate_input'])}"))
    m = load_sibling("090", root)
    if m is None:
        rows.append(_row("expression_state", "unavailable", "item 090 not found"))
    else:
        st = m.detect_state(X)["state"]
        ok = expected_states is None or st in expected_states
        rows.append(_row("expression_state", "pass" if ok else "warn", f"detected {st}"))
    if coords is not None:
        m = load_sibling("089", root)
        if m is None:
            rows.append(_row("coord_units", "unavailable", "item 089 not found"))
        else:
            r = m.detect_units(coords)
            flags = {a["axis"]: a["flags"] for a in r["axes"] if a["flags"]}
            if r["verdict"] == "none_plausible" or r["best_unit"] != expected_unit:
                st = "fail"
            else:
                st = "warn" if flags or r["verdict"] != "unambiguous" else "pass"
            rows.append(_row("coord_units", st, f"best {r['best_unit']} ({r['verdict']}), median NN {r['median_nn']:.4g}"
                                                + (f", axis flags {flags}" if flags else "")))
        m = load_sibling("098", root)
        if m is None:
            rows.append(_row("row_alignment", "unavailable", "item 098 not found"))
        else:
            r = m.desync_test(X, coords, n_perm=20)
            rows.append(_row("row_alignment", "pass" if r["verdict"] == "spatially_coherent" else "warn",
                             f"neighbour ratio {r['ratio']:.3f} (z {r['z']:.1f}); warn = no spatial coherence found"))
    m = load_sibling("091", root)
    if m is None:
        rows.append(_row("duplicates", "unavailable", "item 091 not found"))
    else:
        r = m.duplicate_report(X, coords)
        extra = r["extra_rows_same_expression"] + r.get("extra_rows_coordinate_collision", 0)
        rows.append(_row("duplicates", "warn" if extra > dup_warn_frac * len(X) else "pass",
                         f"{r['extra_rows_same_expression']} repeated expression rows, {r.get('extra_rows_same_coordinates', 0)} repeated coordinates"))
    if byte_budget is not None:
        m = load_sibling("093", root)
        if m is None:
            rows.append(_row("size", "unavailable", "item 093 not found"))
        else:
            n, g = X.shape
            dens = float((X != 0).mean())
            best = min(m.x_bytes(n, g, dens, s, X.dtype.itemsize) for s in ("dense", "csr")) + m.other_bytes(n, g)
            rows.append(_row("size", "pass" if best <= byte_budget else "fail",
                             f"uncompressed estimate {best / 2 ** 20:.1f} MiB vs budget {byte_budget / 2 ** 20:.1f} MiB"))
    return rows


def overall(rows):
    s = [r["status"] for r in rows]
    return "fail" if "fail" in s else ("warn" if "warn" in s or "unavailable" in s or "skipped" in s else "pass")


def make_submission(rng, n=1500, g=40):
    k = 16
    grid = np.stack(np.meshgrid(*[np.arange(k)] * 3, indexing="ij"), -1).reshape(-1, 3)
    C = (grid[rng.choice(len(grid), n, replace=False)] + rng.uniform(-0.2, 0.2, (n, 3))) * 10.0
    centres = rng.uniform(0, 160, (g, 3)); width = rng.uniform(30, 70, g)
    field = np.exp(-((C[:, None] - centres[None]) ** 2).sum(2) / (2 * width ** 2))
    X = rng.poisson(6 * field + 0.3).astype(np.float32)
    X[np.arange(g) % n, np.arange(g)] += 1
    X[:, 0] += 1
    genes = [f"Gn{j:03d}" for j in range(g)]
    cells = [f"c{i:05d}" for i in range(n)]
    return X, genes, cells, C.astype(np.float32)


def break_it(rng, X, genes, cells, C):
    """Three common mistakes at once: upper-cased genes, coordinates in mm, rows desynced."""
    g2 = list(genes)
    for j in rng.choice(len(genes), 3, replace=False):
        g2[j] = g2[j].upper()
    return X[rng.permutation(len(X))], g2, cells, C * 1e-3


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


def run(seed=7):
    rng = np.random.default_rng(seed)
    X, genes, cells, C = make_submission(rng)
    panel = list(genes)
    kw = dict(max_cells=2000, byte_budget=50 * 2 ** 20, expected_states={"raw_counts"})
    good = run_checklist(X, genes, cells, C, panel, **kw)
    bad = run_checklist(*break_it(rng, X, genes, cells, C), panel, **kw)
    Xn = X.copy(); Xn[0, 0] = np.nan
    nan = run_checklist(Xn, genes, cells, C, panel, **kw)
    return _j({"seed": seed, "clean": {"overall": overall(good), "rows": good},
               "broken": {"overall": overall(bad), "rows": bad},
               "nan_case": {"overall": overall(nan), "rows": nan}})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    print(json.dumps(run(p.parse_args().seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
