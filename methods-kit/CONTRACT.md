# Adding an example

Check the [catalog](catalog.json) for an existing example that answers the same question. A change in parameter values alone belongs in the original example.

Cite the original paper with author, year and venue. Explain which parts of the method the NumPy version implements, what it omits and when to switch to a production library.

## Files

Create `methods-kit/<area>/<NNN>-<slug>/` with a unique three-digit ID.

- `meta.json` records `id`, `slug`, `area`, `title`, `kind` (`build` or `teach`), `summary` and `run`. Follow a neighboring example for the exact format.
- `tool.py` generates synthetic data with `np.random.default_rng(seed)` and prints one finite JSON object. Use only Python 3.10+ and NumPy. Keep the example offline and independent of challenge data.
- `test_tool.py` checks a known result or invariant across several seeds. Aim for under ten seconds per example.

## Reference outputs

Run from the repository root. The collection’s `seed7.json` stores one JSON result per example. Run `run_all.py --check-reference` with the original NumPy version for exact comparisons. Floating-point results can vary across platforms.

```sh
python3 -m pip install -r methods-kit/requirements.txt
item='methods-kit/<area>/<NNN>-<slug>'
python3 -m unittest discover -s "$item"
python3 methods-kit/fill_outputs.py "$item"
python3 methods-kit/build_index.py
```
