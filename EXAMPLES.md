# NumPy examples

Edit the [methods](methods-kit/catalog.json) or [future edition](future-edition/catalog.json) catalog. Each entry needs a three-digit `id`, `title`, `kind` (`build` or `teach`) and `summary`. The indexer derives paths, commands and file checksums.

Each `<area>/<id>-<slug>/` contains `tool.py` and `test_tool.py`. Use synthetic data, cite the method and distinguish approximations from [official scores](https://github.com/aristoteleo/veckit). Baselines share `future-edition/baselines/devsim.py`.

```sh
kit=methods-kit
item="$kit/preprocessing/001-size-factors-compared"
python3 -m pip install -r "$kit/requirements.txt"
python3 -m unittest discover -s "$item"
python3 "$kit/build_index.py"
```

After reviewing a changed result, run `python3 "$kit/fill_outputs.py" "$item"` to update its seed-7 snapshot. Exact comparisons with `run_all.py --check-reference` can vary by platform and NumPy version.
