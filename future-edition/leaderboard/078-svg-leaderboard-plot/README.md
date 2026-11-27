# Toolkit 078 — Dependency-free SVG plots of a leaderboard

**Area:** Leaderboard analytics and integrity · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Two static SVG writers built from strings, with no plotting library: a dot-and-interval plot (one row per team, sorted by score, with a bar for a noise interval) and a per-metric percentile heatmap. Both follow light and dark colour schemes, escape team names and parse as XML. The demo draws a synthetic board of invented teams.

## Why it matters for the next edition
A board is more honest with its uncertainty on the page. A dot with an interval tells a reader that two close teams are not separated; a heatmap shows who is strong in which metric, which a single column hides. Plain SVG files can be saved, embedded in a report or a README, and opened in any browser without a plotting stack.

## What the tool does
- `dot_interval_svg(names, score, lo, hi, title)`: rows sorted by score, a dot at the score, a bar from `lo` to `hi`, and a `<title>` tooltip with the exact values and rank. Axis ticks come from `nice_ticks`.
- `metric_heatmap_svg(names, metrics, values, title)`: teams by metrics; each cell is coloured by the team's percentile inside that metric (`percentile_ranks`, ties averaged) on a seven-step single-hue ramp, with the value in a tooltip. Rows are sorted by mean score.
- Colours are CSS custom properties with a `prefers-color-scheme: dark` override, the ramp is reversed in dark mode so high values stay the most contrasting, and names are escaped (the demo has a team called `Dahlia & <Co>` to test it).
- `run(seed, out_dir)` builds both plots, checks that they parse as XML and optionally writes them.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/leaderboard/078-svg-leaderboard-plot/tool.py --seed 7
    python3 future-edition/leaderboard/078-svg-leaderboard-plot/tool.py --seed 7 --out-dir /tmp/lb_svg   # also writes the two .svg files

## Reference output (seed 7)
    {
      "seed": 7,
      "n_teams": 16,
      "metrics": [
        "de",
        "dir",
        "mmd",
        "vario",
        "d2",
        "dice",
        "nbhd"
      ],
      "svg": {
        "dot_interval": {
          "bytes": 6500,
          "sha256_12": "d43ff595907f",
          "circles": 16,
          "rects": 1,
          "parses_as_xml": true
        },
        "metric_heatmap": {
          "bytes": 19948,
          "sha256_12": "736b2ebee803",
          "circles": 0,
          "rects": 120,
          "parses_as_xml": true
        }
      },
      "top3": [
        "Hazel",
        "Kelp",
        "Maple"
      ]
    }

## Reading the result
- The 16-team board produces a dot-and-interval plot with 16 circles (6,500 bytes) and a heatmap with 120 rectangles (19,948 bytes). The count of 120 is 16 teams x 7 metrics = 112 cells, plus 1 background rectangle and 7 legend swatches.
- Both parse as XML (`parses_as_xml: true`), including the team name with `&` and `<`.
- The `sha256_12` values (`d43ff595907f`, `736b2ebee803`) change if any byte of the output changes, so the file can be checked for reproducibility. The `top3` teams on the board are `Hazel`, `Kelp`, `Maple`.
- Open the files written by `--out-dir` in a browser to see the plots; the CLI itself prints only the summary.

## Use it on your own predictions
    import numpy as np
    from tool import dot_interval_svg, metric_heatmap_svg
    svg = dot_interval_svg(names, score, score - half_width, score + half_width, "My board")
    open("board.svg", "w").write(svg)
    open("heat.svg", "w").write(metric_heatmap_svg(names, metric_names, values_teams_by_metrics))

Take the interval from a noise estimate (see the rank-stability item) and state how it was computed in the figure title or caption. Team names are escaped, so any string is safe.

## Limits
- Static images with tooltips only; no zoom, filtering or sorting.
- Fixed layout: row height 22 px and cell size 28 px. Boards with hundreds of teams need a different layout.
- The intervals are whatever you supply; the demo uses +/- 1.96 * sigma / sqrt(7) for an assumed noise sd of 1.
- Percentile colouring hides absolute differences: a team 0.01 above another and a team 10 above look the same.
- Colour is one hue, so the lightness ordering carries the meaning; a reader who cannot see the tooltips has to read the values elsewhere.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
