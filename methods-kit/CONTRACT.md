# Adding an example

Check the [catalog](README.md) for an existing example that answers the same question. A change in parameter values alone belongs in the original example.

Cite the original paper with author, year and venue. Explain which parts of the method the NumPy version implements, what it omits and when to switch to a production library.

## Files

Create `methods-kit/<area>/<NNN>-<slug>/` with a unique three-digit ID.

- `meta.json` records `id`, `slug`, `area`, `title`, `kind` (`build` or `teach`), `summary` and `run`. Follow a neighboring example for the exact format.
- `tool.py` generates synthetic data with `np.random.default_rng(seed)` and prints one finite JSON object. Use only Python 3.10+ and NumPy. Keep the example offline and independent of challenge data.
- `test_tool.py` checks a known result or invariant across several seeds. Aim for under ten seconds per example.
- `README.md` explains the question, assumptions, array shapes, command, results and limits. Describe what readers can reproduce. Avoid claims of endorsement, awards or official scores.

## Check the example

In the README, put `<!-- REFERENCE_OUTPUT -->` on its own line under `## Reference output (seed 7)`. Generate the output from the repository root and check any numbers quoted in the text.

```sh
python3 -m pip install -r methods-kit/requirements.txt
item='methods-kit/<area>/<NNN>-<slug>'
python3 -m unittest discover -s "$item"
python3 methods-kit/fill_outputs.py "$item"
python3 methods-kit/build_index.py
```
