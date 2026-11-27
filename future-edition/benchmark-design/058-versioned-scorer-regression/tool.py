"""Versioned scorer releases with golden-fixture regression tests.

Fixtures are seeded synthetic (submission, truth) pairs, including edge cases (constant
genes, duplicate cells, tiny n). A golden record stores each fixture's content hash and
score under a released scorer version. A new scorer version is compared fixture by
fixture; any change beyond tolerance must come with a declared minor or major version
bump. Demo: a 'refactor' that changes the ddof of a standardisation is caught, a
summation-order change is not (within tolerance), and a declared change passes.
"""
import argparse
import hashlib
import json

import numpy as np


def fixture_set(seed=0):
    rng = np.random.default_rng(seed)
    fx = {}
    for i in range(4):
        t = rng.normal(size=(120, 6)); s = t + rng.normal(0, 0.5 + 0.2 * i, t.shape)
        fx[f"gaussian_{i}"] = (s, t)
    t = rng.normal(size=(80, 6)); t[:, 2] = 1.0
    fx["constant_gene"] = (t + rng.normal(0, 0.3, t.shape) * (np.arange(6) != 2), t)
    t = rng.normal(size=(60, 6)); fx["duplicate_cells"] = (np.repeat(t[:20], 3, axis=0), t)
    fx["tiny_n"] = (rng.normal(size=(5, 6)), rng.normal(size=(5, 6)))
    return fx


def array_hash(*arrays):
    h = hashlib.sha256()
    for a in arrays:
        a = np.ascontiguousarray(a, dtype=np.float64)
        h.update(str(a.shape).encode()); h.update(a.tobytes())
    return h.hexdigest()[:16]


def _standardise(x, ref, ddof):
    sd = ref.std(0, ddof=ddof); sd[sd == 0] = 1.0
    return (x - ref.mean(0)) / sd


def scorer_v1_0_0(sub, truth):
    a, b = _standardise(sub, truth, 0), _standardise(truth, truth, 0)
    return float(np.sqrt(((a.mean(0) - b.mean(0)) ** 2).sum()) + abs(a.std() - b.std()))


def scorer_v1_0_1_refactor_ddof(sub, truth):        # silent behaviour change
    a, b = _standardise(sub, truth, 1), _standardise(truth, truth, 1)
    return float(np.sqrt(((a.mean(0) - b.mean(0)) ** 2).sum()) + abs(a.std() - b.std()))


def scorer_v1_0_2_reordered_sum(sub, truth):        # harmless float-order change
    a, b = _standardise(sub[::-1], truth, 0), _standardise(truth[::-1], truth, 0)
    d = a.mean(0) - b.mean(0)
    return float(np.sqrt(np.sum(d[::-1] ** 2)) + abs(a.std() - b.std()))


def golden_record(scorer, version, fixtures):
    return {"version": version,
            "fixtures": {k: {"hash": array_hash(s, t), "score": scorer(s, t)} for k, (s, t) in fixtures.items()}}


def compare(golden, scorer, new_version, fixtures, rtol=1e-9, atol=1e-12):
    changed, hash_mismatch = {}, []
    for k, (s, t) in fixtures.items():
        g = golden["fixtures"][k]
        if array_hash(s, t) != g["hash"]:
            hash_mismatch.append(k); continue
        v = scorer(s, t)
        if abs(v - g["score"]) > atol + rtol * abs(g["score"]):
            changed[k] = {"old": round(g["score"], 10), "new": round(v, 10)}
    old = tuple(int(x) for x in golden["version"].split("."))
    new = tuple(int(x) for x in new_version.split("."))
    declared = new[:2] != old[:2]
    status = "PASS" if not changed and not hash_mismatch else ("PASS_DECLARED_CHANGE" if declared and not hash_mismatch else "FAIL")
    return {"from": golden["version"], "to": new_version, "status": status,
            "changed_fixtures": changed, "fixture_hash_mismatch": hash_mismatch}


def run_demo(seed):
    fx = fixture_set(seed)
    gold = golden_record(scorer_v1_0_0, "1.0.0", fx)
    reports = [
        compare(gold, scorer_v1_0_0, "1.0.0", fx),
        compare(gold, scorer_v1_0_2_reordered_sum, "1.0.2", fx),
        compare(gold, scorer_v1_0_1_refactor_ddof, "1.0.1", fx),
        compare(gold, scorer_v1_0_1_refactor_ddof, "1.1.0", fx),
    ]
    for r in reports:
        r["n_changed"] = len(r.pop("changed_fixtures"))
    tampered = dict(fx); s, t = fx["tiny_n"]; tampered["tiny_n"] = (s + 1e-3, t)
    rep = compare(gold, scorer_v1_0_0, "1.0.0", tampered)
    return {"fixtures": {k: v["hash"] for k, v in gold["fixtures"].items()}, "reports": reports,
            "tampered_fixture_report": {"status": rep["status"], "hash_mismatch": rep["fixture_hash_mismatch"]}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
