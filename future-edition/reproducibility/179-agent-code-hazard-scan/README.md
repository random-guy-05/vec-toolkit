# Toolkit 179 — Static hazard scan of agent-written Python: network, shell, clock, unseeded randomness, unsorted listings

**Area:** Agent-track reproducibility and engineering · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Agent-generated pipelines often contain lines that make a run irreproducible or break the rules of an offline audit: a network call, a shell-out, a timestamp in an output name, `default_rng()` with no seed, iteration over `os.listdir` without sorting. They are easy to write and easy to miss in a long script.

## Why it matters for the next edition
Agent-track entries are rebuilt from a locked prompt on another machine, and rules about data and network access matter. A quick static scan of the code the agent wrote reports where such hazards are, by file and line, before an auditor does. It turns reproducibility review from reading everything into reading findings.

## What the tool does
`scan_source(src)` parses the source with `ast` and visits imports, calls, subscripts, loops and string constants. `scan_tree(root)` applies it to every `.py` file under a directory and reports syntax errors as `syntax_error`.

The 12 rules, by severity:
- high: `network_import`, `subprocess_or_shell`, `dynamic_code` (eval, exec, compile);
- medium: `pickle_load` (including `np.load(..., allow_pickle=True)`), `wall_clock`, `unseeded_numpy_rng`, `legacy_global_numpy_random`, `stdlib_random_unseeded`, `unsorted_directory_listing`;
- low: `absolute_user_path`, `environment_read`, `set_iteration`.

The safe forms do not fire: `sorted(os.listdir(d))`, `default_rng(seed)`, `random.seed(...)` anywhere in the file, `sorted({...})`. The demo scans a synthetic hazardous file, a safe file and a file with a syntax error; names are shuffled by the seed, and the findings do not depend on it.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/reproducibility/179-agent-code-hazard-scan/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "rules_available": 12,
      "files": {
        "hazardous": {
          "findings": 13,
          "rules": [
            "absolute_user_path",
            "dynamic_code",
            "environment_read",
            "legacy_global_numpy_random",
            "network_import",
            "pickle_load",
            "set_iteration",
            "stdlib_random_unseeded",
            "subprocess_or_shell",
            "unseeded_numpy_rng",
            "unsorted_directory_listing",
            "wall_clock"
          ],
          "high": 4
        },
        "broken": {
          "findings": 1,
          "rules": [
            "syntax_error"
          ],
          "high": 1
        },
        "safe": {
          "findings": 0,
          "rules": [],
          "high": 0
        }
      },
      "hazardous_rules_not_triggered": []
    }

## Reading the result
- The hazardous file triggers all 12 rules with 13 findings (the subprocess rule fires on both the import and the call), 4 of them high: the network import, the subprocess import, the subprocess call and `eval`. `hazardous_rules_not_triggered` is empty.
- The safe file, written with the counterpart of each hazard, has 0 findings.
- The file with a syntax error produces a single high-severity `syntax_error` finding instead of crashing the scan.
- The scan is static: nothing in the scanned files was run.

## Use it on your own predictions
    from tool import scan_source, scan_tree
    scan_tree("agent_code/")                 # {relative path: [{"rule", "severity", "line", "detail"}]}
    python3 future-edition/reproducibility/179-agent-code-hazard-scan/tool.py --scan agent_code/
Treat findings as prompts for review, not verdicts: a seeded `default_rng(seed)` is fine, a network import in an unused module may be too.

## Limits
- Only the patterns in the rule table are found. Aliased imports other than `np` and `numpy`, calls built from strings, code in notebooks or non-Python files, and hazards inside third-party libraries are missed.
- `random.seed` anywhere in a file silences `stdlib_random_unseeded` for the whole file, even if it comes after the use.
- The `glob`, `rglob` and `iterdir` method check matches any object with that attribute name, so it can flag unrelated code.
- A clean scan is not a proof of reproducibility; it is a cheap first filter.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
