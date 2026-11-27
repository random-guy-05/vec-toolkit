"""Static hazard scan of agent-written Python: network, subprocess, clock, unseeded randomness, unsorted listings.

Agent-generated pipelines often contain lines that make a run
non-reproducible or break the rules of an offline audit: a network call, a
shell-out, ``datetime.now()`` in an output name, ``np.random.default_rng()``
with no seed, iteration over ``os.listdir`` without sorting, absolute home
paths, ``pickle.load`` of untrusted files. This scanner parses each file
with ``ast`` (no code is executed), applies a rule table, and reports rule,
severity, file and line. Each rule has a safe counterpart that does not fire
(for example ``sorted(os.listdir(d))``, ``default_rng(seed)``).
"""
from __future__ import annotations

import argparse
import ast
import json
import pathlib
import re
import tempfile

NETWORK_MODULES = {"socket", "urllib", "http", "requests", "httpx", "aiohttp", "ftplib", "smtplib",
                   "telnetlib", "paramiko", "boto3", "urllib3", "websocket"}
LEGACY_NP_RANDOM = {"rand", "randn", "randint", "random", "choice", "shuffle", "permutation", "normal",
                    "poisson", "uniform", "binomial", "seed", "random_sample"}
STDLIB_RANDOM = {"random", "randint", "choice", "shuffle", "uniform", "sample", "gauss"}
ABS_PATH = re.compile(r"^(/Users/|/home/|/root/|[A-Za-z]:\\\\Users\\\\|~/)")

RULES = {
    "network_import": "high", "subprocess_or_shell": "high", "dynamic_code": "high",
    "pickle_load": "medium", "wall_clock": "medium", "unseeded_numpy_rng": "medium",
    "legacy_global_numpy_random": "medium", "stdlib_random_unseeded": "medium",
    "unsorted_directory_listing": "medium", "absolute_user_path": "low", "environment_read": "low",
    "set_iteration": "low",
}


def _dotted(node) -> str:
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr); node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
    return ".".join(reversed(parts))


class _Visitor(ast.NodeVisitor):
    def __init__(self):
        self.findings, self.parents = [], {}
        self.stdlib_random_seeded = False

    def add(self, rule, node, detail):
        self.findings.append({"rule": rule, "severity": RULES[rule], "line": node.lineno, "detail": detail})

    def visit_Import(self, node):
        for a in node.names:
            root = a.name.split(".")[0]
            if root in NETWORK_MODULES:
                self.add("network_import", node, a.name)
            if root == "subprocess":
                self.add("subprocess_or_shell", node, "import subprocess")
        self.generic_visit(node)

    def visit_ImportFrom(self, node):
        root = (node.module or "").split(".")[0]
        if root in NETWORK_MODULES:
            self.add("network_import", node, node.module)
        if root == "subprocess":
            self.add("subprocess_or_shell", node, "from subprocess")
        self.generic_visit(node)

    def visit_Call(self, node):
        name = _dotted(node.func)
        last = name.split(".")[-1]
        if name in ("os.system", "os.popen") or name.startswith("subprocess."):
            self.add("subprocess_or_shell", node, name)
        if name in ("eval", "exec", "compile", "__import__"):
            self.add("dynamic_code", node, name)
        if name in ("pickle.load", "pickle.loads", "joblib.load"):
            self.add("pickle_load", node, name)
        if last in ("load", "loadtxt") and name.split(".")[0] in ("np", "numpy") and any(
                k.arg == "allow_pickle" and isinstance(k.value, ast.Constant) and k.value.value is True
                for k in node.keywords):
            self.add("pickle_load", node, name + "(allow_pickle=True)")
        if name in ("time.time", "datetime.now", "datetime.datetime.now", "datetime.today",
                    "date.today", "datetime.date.today", "datetime.utcnow", "datetime.datetime.utcnow"):
            self.add("wall_clock", node, name)
        if last == "default_rng" and not node.args and not node.keywords:
            self.add("unseeded_numpy_rng", node, name + "()")
        if name.startswith(("np.random.", "numpy.random.")) and last in LEGACY_NP_RANDOM:
            self.add("legacy_global_numpy_random", node, name)
        if name == "random.seed":
            self.stdlib_random_seeded = True
        elif name.startswith("random.") and last in STDLIB_RANDOM:
            self.add("stdlib_random_unseeded", node, name)
        if name in ("os.listdir", "os.scandir", "glob.glob", "glob.iglob", "os.walk") or \
                (last in ("glob", "rglob", "iterdir") and isinstance(node.func, ast.Attribute)
                 and name not in ("glob.glob",)):
            parent = self.parents.get(node)
            if not (isinstance(parent, ast.Call) and _dotted(parent.func) == "sorted"):
                self.add("unsorted_directory_listing", node, name)
        if name in ("os.getenv", "os.environ.get"):
            self.add("environment_read", node, name)
        self.generic_visit(node)

    def visit_Subscript(self, node):
        if _dotted(node.value) == "os.environ":
            self.add("environment_read", node, "os.environ[...]")
        self.generic_visit(node)

    def visit_For(self, node):
        it = node.iter
        if isinstance(it, (ast.Set, ast.SetComp)) or (isinstance(it, ast.Call) and _dotted(it.func) in ("set", "frozenset")):
            self.add("set_iteration", node, "for ... in set(...)")
        self.generic_visit(node)

    def visit_Constant(self, node):
        if isinstance(node.value, str) and ABS_PATH.match(node.value):
            self.add("absolute_user_path", node, "string literal path")


def scan_source(src: str) -> list[dict]:
    tree = ast.parse(src)
    v = _Visitor()
    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            v.parents[child] = parent
    v.visit(tree)
    if v.stdlib_random_seeded:
        v.findings = [f for f in v.findings if f["rule"] != "stdlib_random_unseeded"]
    return sorted(v.findings, key=lambda f: (f["line"], f["rule"]))


def scan_tree(root) -> dict:
    root = pathlib.Path(root)
    out = {}
    for p in sorted(root.rglob("*.py")):
        try:
            out[p.relative_to(root).as_posix()] = scan_source(p.read_text())
        except SyntaxError as e:
            out[p.relative_to(root).as_posix()] = [{"rule": "syntax_error", "severity": "high",
                                                     "line": e.lineno or 0, "detail": str(e.msg)}]
    return out


HAZARDOUS = '''import os, glob, pickle, random, datetime
import numpy as np
import requests
import subprocess

def build():
    rng = np.random.default_rng()
    noise = np.random.normal(size=10)
    files = [f for f in os.listdir("data")]
    for g in set(["Hand1", "Gata4", "Nkx2-5"]):
        pass
    stamp = datetime.datetime.now().strftime("%H%M")
    out = "/Users/someone/preds_" + stamp + ".npz"
    model = pickle.load(open("model.pkl", "rb"))
    subprocess.run(["sh", "-c", "ls"])
    n = int(os.environ["N_CELLS"])
    pick = random.choice(files)
    requests.get("http://example.invalid/upload")
    return eval("1+1")
'''

SAFE = '''import os, glob, random, pathlib
import numpy as np

def build(seed, data_dir):
    random.seed(seed)
    rng = np.random.default_rng(seed)
    noise = rng.normal(size=10)
    files = sorted(os.listdir(data_dir))
    paths = sorted(pathlib.Path(data_dir).glob("*.npy"))
    for g in sorted({"Hand1", "Gata4", "Nkx2-5"}):
        pass
    pick = random.choice(files)
    return noise, files, paths, pick
'''


def demo(seed: int = 7) -> dict:
    import numpy as np
    rng = np.random.default_rng(seed)
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        (root / "agent").mkdir()
        # the seed only permutes the file names; the findings must not depend on it
        names = [f"step_{i}.py" for i in rng.permutation(3)]
        (root / "agent" / names[0]).write_text(HAZARDOUS)
        (root / "agent" / names[1]).write_text(SAFE)
        (root / "agent" / names[2]).write_text("def broken(:\n    pass\n")
        res = scan_tree(root)
    per_file = {}
    for f, items in res.items():
        kind = "hazardous" if f.endswith(names[0]) else "safe" if f.endswith(names[1]) else "broken"
        per_file[kind] = {"findings": len(items), "rules": sorted({i["rule"] for i in items}),
                          "high": sum(i["severity"] == "high" for i in items)}
    return {"seed": seed, "rules_available": len(RULES), "files": per_file,
            "hazardous_rules_not_triggered": sorted(set(RULES) - set(per_file["hazardous"]["rules"]))}


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--scan", help="scan a directory of .py files instead of the demo")
    args = ap.parse_args(argv)
    out = scan_tree(args.scan) if args.scan else demo(args.seed)
    print(json.dumps(out, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
