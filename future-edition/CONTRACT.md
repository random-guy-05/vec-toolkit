# Adding an example

Check the [catalog](README.md) for an existing example that answers the same question. A change in parameter values alone belongs in the original example.

Compare the design with the [reliability lessons](../guides/reliability-lab/). Use fictional teams for leaderboard examples. Label approximations to the [official metrics](https://github.com/aristoteleo/veckit) and explain where they differ.

## Files

Create `future-edition/<area>/<NNN>-<slug>/` with a unique three-digit ID.

- `meta.json` records `id`, `slug`, `area`, `title`, `kind` (`build` or `teach`), `summary` and `run`. Follow a neighboring example for the exact format.
- `tool.py` generates synthetic data with `np.random.default_rng(seed)` and prints one finite JSON object. Use only Python 3.10+ and NumPy. Keep the example offline and independent of challenge data.
- `test_tool.py` checks a known result or invariant across several seeds. Aim for under ten seconds per example.
- `README.md` explains the question, assumptions, array shapes, command, results and limits. Describe what readers can reproduce. Avoid claims of endorsement, awards or official scores.

## Check the example

In the README, put `<!-- REFERENCE_OUTPUT -->` on its own line under `## Reference output (seed 7)`. Generate the output from the repository root and check any numbers quoted in the text.

```sh
python3 -m pip install -r future-edition/requirements.txt
item='future-edition/<area>/<NNN>-<slug>'
python3 -m unittest discover -s "$item"
python3 future-edition/fill_outputs.py "$item"
python3 future-edition/build_index.py
```
