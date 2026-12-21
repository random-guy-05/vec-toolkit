# VEC Participation Workbench

Open [docs/index.html](docs/index.html) in a browser after cloning the repository. The catalog links to every tool. Inputs stay on your device.

- [Task Metric Lab](docs/metric-lab/index.html) shows how weights and scaling affect a score. Each calculator explains where it differs from the official scorer.
- Prediction diagnostics take a CSV with `reference,predicted` columns.
- Spatial diagnostics take `cell_id,x,y,z` and, for some tools, `label`. Check coordinate units before setting a radius.
- Simulations use synthetic data. The memory estimates cover array storage only.

Some tools have Spanish and Simplified Chinese controls. Results and validation messages remain in English.

Check the [official sources](SOURCES.md) for dates, eligibility and scoring rules. The workbench cannot submit predictions or determine eligibility. See the [tool comparisons](TOOL_GUIDE.md) for related community projects.

[MIT license](LICENSE)
