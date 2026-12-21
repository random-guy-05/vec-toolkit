# Testing the Python tools

Use synthetic or shareable fixtures. Keep restricted challenge records and held-out targets out of commits and bug reports.

From the package directory, run

```sh
python -m pip install -e '.[dev]'
python -m pytest -q
python -m compileall -q src tests
```

For packages with Ruff in the development dependencies, run `ruff check src tests`. To test a source checkout with dependencies already installed, use `PYTHONPATH=src python -m pytest -q`.

- **BatchRank** distinguishes official formulas from community ranking heuristics. Label new measures accordingly.
- **Diff** relies on documented scorer invariances. Include a minimal example for any new equivalence claim.
- **ReproBox** uses Docker. Run the following checks in `tools/reprobox` instead of installing an editable package.

```sh
python -m pip install pytest
python -m pytest -q
docker build -t vec-reprobox:test .
docker run --rm vec-reprobox:test python scripts/smoke_test.py
```

See the [challenge reference](challenge-reference.md) for board definitions and scoring sources.
