"""Toolkit 196: write a 2D SVG projection of a 3D cell cloud, coloured by category (stdlib only).

Looking at a prediction is the fastest sanity check there is, and the
challenge's T2 outputs are 3D point clouds. This writer projects cells onto
two chosen axes (orthographic), keeps the aspect ratio, flips y so up is up,
draws far cells first (painter's order along the dropped axis), subsamples
deterministically if asked, and adds a legend. Output is a plain SVG string
you can open in any browser; no plotting library needed.
"""
import argparse
import hashlib
import json
from xml.sax.saxutils import escape

import numpy as np

# Okabe-Ito colour-blind-safe palette (black omitted)
PALETTE = ["#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7", "#999999"]
VIEWS = {"xy": (0, 1, 2), "xz": (0, 2, 1), "yz": (1, 2, 0)}


def layout(xyz, view="xy", width=640, height=480, margin=30, legend_w=140):
    """Return pixel coords (px, py), depth, scale, plot box."""
    i, j, k = VIEWS[view]
    P = np.asarray(xyz, float)
    u, v, depth = P[:, i], P[:, j], P[:, k]
    plot_w, plot_h = width - 2 * margin - legend_w, height - 2 * margin
    span_u = max(np.ptp(u), 1e-12)
    span_v = max(np.ptp(v), 1e-12)
    scale = min(plot_w / span_u, plot_h / span_v)
    ox = margin + (plot_w - span_u * scale) / 2
    oy = margin + (plot_h - span_v * scale) / 2
    px = ox + (u - u.min()) * scale
    py = oy + (v.max() - v) * scale  # flip so +v points up
    return px, py, depth, scale


def write_svg(xyz, labels, view="xy", width=640, height=480, radius=2.0,
              max_points=None, seed=0, title="cells"):
    xyz = np.asarray(xyz, float)
    labels = np.asarray(labels).astype(str)
    idx = np.arange(len(labels))
    if max_points is not None and len(idx) > max_points:
        idx = np.sort(np.random.default_rng(seed).choice(idx, max_points, replace=False))
    px, py, depth, _ = layout(xyz[idx], view, width, height)
    cats = sorted(set(labels.tolist()))
    colour = {c: PALETTE[n % len(PALETTE)] for n, c in enumerate(cats)}
    order = np.argsort(depth, kind="stable")  # far (small depth) first
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}">',
           f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
           f'<title>{escape(title)}</title>']
    for o in order:
        lab = labels[idx[o]]
        out.append(f'<circle cx="{px[o]:.2f}" cy="{py[o]:.2f}" r="{radius}" '
                   f'fill="{colour[lab]}" fill-opacity="0.8" data-label="{escape(lab, {chr(34): "&quot;"})}"/>')
    lx = width - 130
    for n, c in enumerate(cats):
        y = 40 + 18 * n
        out.append(f'<rect class="legend" x="{lx}" y="{y - 9}" width="10" height="10" fill="{colour[c]}"/>')
        out.append(f'<text x="{lx + 16}" y="{y}" font-family="sans-serif" font-size="12" fill="#222">'
                   f'{escape(c)}</text>')
    axes = view
    out.append(f'<text x="30" y="{height - 8}" font-family="sans-serif" font-size="11" fill="#555">'
               f'projection {axes[0]} (right) vs {axes[1]} (up); far cells drawn first</text>')
    out.append("</svg>")
    return "\n".join(out)


def toy_embryo(rng, n=2500):
    pts = rng.uniform(-1, 1, (n * 3, 3))
    pts = pts[(pts ** 2).sum(1) <= 1][:n] * np.array([300.0, 160.0, 120.0])
    lab = np.where(pts[:, 0] > 120, "posterior_tissue",
                   np.where(pts[:, 1] < -60, "ventral_tissue", "other"))
    lab = lab.astype(object)
    heart = ((pts[:, 0] + 150) ** 2 / 60 ** 2 + (pts[:, 1] + 90) ** 2 / 50 ** 2) < 1
    lab[heart] = "heart_like"
    return pts, lab.astype(str)


def run(seed, out=None, view="xy", max_points=2000):
    rng = np.random.default_rng(seed)
    xyz, lab = toy_embryo(rng)
    svg = write_svg(xyz, lab, view=view, max_points=max_points, seed=seed, title="toy embryo")
    if out:
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(svg)
    cats, counts = np.unique(lab, return_counts=True)
    return {"seed": seed, "view": view, "cells": int(len(lab)),
            "circles_drawn": svg.count("<circle"),
            "categories": dict(zip(cats.tolist(), counts.tolist())),
            "svg_bytes": len(svg.encode()), "svg_sha256_16": hashlib.sha256(svg.encode()).hexdigest()[:16],
            "written_to": out}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", default=None, help="write the SVG here")
    ap.add_argument("--view", default="xy", choices=sorted(VIEWS))
    a = ap.parse_args(argv)
    print(json.dumps(run(a.seed, a.out, a.view), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
