#!/usr/bin/env python3
"""Toolkit 078: dependency-free SVG plots of a leaderboard (scores with intervals, metric heatmap).

Two static SVG writers built from strings, no plotting library:
  * dot_interval_svg  - one row per team, sorted by score, dot = score, bar = interval
                        (e.g. +-1.96 * noise sd), with a <title> tooltip per mark;
  * metric_heatmap_svg - teams x metrics, each cell coloured by the team's percentile
                        within that metric (one-hue sequential ramp, value in a tooltip).
Both use colour tokens with a dark-mode override via prefers-color-scheme, escape team
names, and parse as XML. The CLI draws a synthetic board; --out-dir writes the files.
"""
import argparse
import hashlib
import json
import os
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

import numpy as np

METRICS = ("de", "dir", "mmd", "vario", "d2", "dice", "nbhd")
WORDS = ("Aster", "Birch", "Cedar", "Dahlia", "Elm", "Fern", "Ginkgo", "Hazel", "Iris",
         "Juniper", "Kelp", "Larch", "Maple", "Nettle", "Olive", "Poppy")
RAMP = ("#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e")
STYLE = """<style>
  svg { --surface:#ffffff; --ink:#191919; --ink2:#666666; --grid:#e7e7e7; --axis:#c2c2c2; --mark:#2370cd; }
  @media (prefers-color-scheme: dark) {
    svg { --surface:#191919; --ink:#efefef; --ink2:#9c9c9c; --grid:#303030; --axis:#474747; --mark:#519ced; }
  }
  .bg { fill: var(--surface); } .t { fill: var(--ink); font: 12px sans-serif; }
  .s { fill: var(--ink2); font: 11px sans-serif; } .g { stroke: var(--grid); stroke-width: 1; }
  .ax { stroke: var(--axis); stroke-width: 1; } .iv { stroke: var(--mark); stroke-width: 2; stroke-linecap: round; }
  .dot { fill: var(--mark); stroke: var(--surface); stroke-width: 2; }
  .cell { stroke: var(--surface); stroke-width: 2; }
  .c0{fill:#cce3fd} .c1{fill:#9dc8f7} .c2{fill:#6aabf1} .c3{fill:#338ced} .c4{fill:#2370cd} .c5{fill:#1757ac} .c6{fill:#0e3d7e}
  @media (prefers-color-scheme: dark) {  /* high = most contrast against the dark surface */
    .c0{fill:#0e3d7e} .c1{fill:#1757ac} .c2{fill:#2370cd} .c3{fill:#338ced} .c4{fill:#6aabf1} .c5{fill:#9dc8f7} .c6{fill:#cce3fd}
  }
</style>"""


def lin(v, d0, d1, r0, r1):
    """Linear map of v from [d0, d1] to [r0, r1]."""
    return r0 + (v - d0) * (r1 - r0) / (d1 - d0)


def nice_ticks(lo, hi, n=6):
    step = 10 ** np.floor(np.log10((hi - lo) / n))
    for m in (1, 2, 5, 10):
        if (hi - lo) / (step * m) <= n:
            step *= m
            break
    return list(np.arange(np.ceil(lo / step) * step, hi + 1e-9, step))


def dot_interval_svg(names, score, lo, hi, title="Score with interval", width=640, row_h=22):
    order = np.argsort(-np.asarray(score), kind="stable")
    left, right, top = 110, 24, 44
    height = top + row_h * len(names) + 36
    d0, d1 = float(np.min(lo)), float(np.max(hi))
    pad = 0.05 * (d1 - d0)
    d0, d1 = d0 - pad, d1 + pad
    x = lambda v: lin(v, d0, d1, left, width - right)  # noqa: E731
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img">'
           % (width, height, width, height), "<title>%s</title>" % escape(title), STYLE,
           '<rect class="bg" width="100%" height="100%"/>',
           '<text class="t" x="%d" y="22" font-weight="600">%s</text>' % (left, escape(title))]
    for t in nice_ticks(d0, d1):
        out.append('<line class="g" x1="%.2f" x2="%.2f" y1="%d" y2="%d"/>' % (x(t), x(t), top - 6, height - 30))
        out.append('<text class="s" x="%.2f" y="%d" text-anchor="middle">%g</text>' % (x(t), height - 14, t))
    for r, i in enumerate(order):
        y = top + r * row_h + row_h / 2
        tip = "%s: %.4f (%.2f to %.2f), rank %d" % (names[i], score[i], lo[i], hi[i], r + 1)
        out.append('<text class="t" x="%d" y="%.2f" text-anchor="end" dominant-baseline="middle">%s</text>'
                   % (left - 10, y, escape(names[i])))
        out.append('<g><title>%s</title><line class="iv" x1="%.2f" x2="%.2f" y1="%.2f" y2="%.2f"/>'
                   '<circle class="dot" cx="%.2f" cy="%.2f" r="5"/></g>'
                   % (escape(tip), x(lo[i]), x(hi[i]), y, y, x(score[i]), y))
    out.append("</svg>")
    return "\n".join(out)


def percentile_ranks(col):
    """0..1 within-column percentile (ties averaged)."""
    col = np.asarray(col, float)
    n = len(col)
    return np.array([(np.sum(col < v) + (np.sum(col == v) - 1) / 2) / max(n - 1, 1) for v in col])


def metric_heatmap_svg(names, metrics, values, title="Per-metric percentile", cell=28):
    left, top = 110, 60
    pr = np.column_stack([percentile_ranks(values[:, j]) for j in range(values.shape[1])])
    order = np.argsort(-values.mean(1), kind="stable")
    width = left + cell * len(metrics) + 24
    height = top + cell * len(names) + 44
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img">'
           % (width, height, width, height), "<title>%s</title>" % escape(title), STYLE,
           '<rect class="bg" width="100%" height="100%"/>',
           '<text class="t" x="%d" y="22" font-weight="600">%s</text>' % (left, escape(title))]
    for j, m in enumerate(metrics):
        out.append('<text class="s" x="%.1f" y="%d" text-anchor="middle">%s</text>'
                   % (left + cell * j + cell / 2, top - 8, escape(m)))
    for r, i in enumerate(order):
        y = top + r * cell
        out.append('<text class="t" x="%d" y="%.1f" text-anchor="end" dominant-baseline="middle">%s</text>'
                   % (left - 10, y + cell / 2, escape(names[i])))
        for j, m in enumerate(metrics):
            step = min(int(pr[i, j] * len(RAMP)), len(RAMP) - 1)
            out.append('<rect class="cell c%d" x="%d" y="%d" width="%d" height="%d" rx="3" fill="%s">'
                       '<title>%s, %s: %.4f (percentile %.0f)</title></rect>'
                       % (step, left + cell * j, y, cell, cell, RAMP[step], escape(names[i]), escape(m),
                          values[i, j], 100 * pr[i, j]))
    ly = top + cell * len(names) + 16
    out.append('<text class="s" x="%d" y="%d" text-anchor="end" dominant-baseline="middle">low</text>' % (left - 6, ly + 6))
    for k, c in enumerate(RAMP):
        out.append('<rect class="c%d" x="%d" y="%d" width="14" height="12" rx="2" fill="%s"/>' % (k, left + 16 * k, ly, c))
    out.append('<text class="s" x="%d" y="%d" dominant-baseline="middle">high percentile</text>'
               % (left + 16 * len(RAMP) + 4, ly + 6))
    out.append("</svg>")
    return "\n".join(out)


def make_board(seed, n_teams=16, sigma=1.0):
    rng = np.random.default_rng(seed)
    lvl = rng.normal(68, 4, n_teams)
    vals = np.round(lvl[:, None] + rng.normal(0, 4, (n_teams, len(METRICS))), 4)
    names = list(WORDS[:n_teams])
    names[3] = "Dahlia & <Co>"  # exercises escaping
    half = 1.96 * sigma / np.sqrt(len(METRICS))
    s = vals.mean(1)
    return names, vals, s, s - half, s + half


def run(seed=7, out_dir=None):
    names, vals, s, lo, hi = make_board(seed)
    a = dot_interval_svg(names, s, lo, hi, "Synthetic board: mean score, 95% noise interval")
    b = metric_heatmap_svg(names, METRICS, vals, "Synthetic board: per-metric percentile")
    info = {}
    for key, svg in (("dot_interval", a), ("metric_heatmap", b)):
        root = ET.fromstring(svg)
        ns = "{http://www.w3.org/2000/svg}"
        info[key] = {"bytes": len(svg.encode()), "sha256_12": hashlib.sha256(svg.encode()).hexdigest()[:12],
                     "circles": len(root.findall(".//%scircle" % ns)),
                     "rects": len(root.findall(".//%srect" % ns)), "parses_as_xml": True}
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)
            path = os.path.join(out_dir, "%s_seed%d.svg" % (key, seed))
            with open(path, "w") as f:
                f.write(svg)
            info[key]["written_to"] = path
    return {"seed": seed, "n_teams": len(names), "metrics": list(METRICS), "svg": info,
            "top3": [names[i] for i in np.argsort(-s)[:3]]}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out-dir", default=None, help="write the two SVG files here")
    a = ap.parse_args()
    print(json.dumps(run(a.seed, a.out_dir), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
