# Adding an example

Check the [catalog](catalog.json) for an existing example that answers the same question. A change in parameter values alone belongs in the original example.

Compare the design with the [reliability lessons](../guides/reliability-lab/resources/). Use fictional teams for leaderboard examples. Label approximations to the [official metrics](https://github.com/aristoteleo/veckit) and explain where they differ.

## Files

Create `future-edition/<area>/<NNN>-<slug>/` with a unique three-digit ID.

- `meta.json` records `id`, `slug`, `area`, `title`, `kind` (`build` or `teach`), `summary` and `run`. Follow a neighboring example for the exact format.
- `tool.py` generates synthetic data with `np.random.default_rng(seed)` and prints one finite JSON object. Use only Python 3.10+ and NumPy. Keep the example offline and independent of challenge data.
- `test_tool.py` checks a known result or invariant across several seeds. Aim for under ten seconds per example.

## Reference outputs

Run from the repository root. The collection’s `seed7.json` stores one JSON result per example. Run `run_all.py --check-reference` with the original NumPy version for exact comparisons. Floating-point results can vary across platforms.

```sh
python3 -m pip install -r future-edition/requirements.txt
item='future-edition/<area>/<NNN>-<slug>'
python3 -m unittest discover -s "$item"
python3 future-edition/fill_outputs.py "$item"
python3 future-edition/build_index.py
```
