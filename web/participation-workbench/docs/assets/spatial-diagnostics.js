(function () {
  "use strict";
  const $ = (id) => document.getElementById(id),
    round = (x) => (Number.isFinite(x) ? Number(x.toFixed(5)) : "NA");
  const mean = (xs) => (xs.length ? xs.reduce((s, x) => s + x, 0) / xs.length : NaN);
  const quantile = (xs, p) => {
    const a = xs.slice().sort((x, y) => x - y),
      h = (a.length - 1) * p,
      i = Math.floor(h),
      f = h - i;
    return a[i] + (a[Math.min(i + 1, a.length - 1)] - a[i]) * f;
  };
  function parseCSV(text) {
    const matrix = [];
    let row = [],
      cell = "",
      quoted = false;
    for (let i = 0; i < text.length; i++) {
      const c = text[i];
      if (quoted) {
        if (c === '"' && text[i + 1] === '"') {
          cell += '"';
          i++;
        } else if (c === '"') quoted = false;
        else cell += c;
      } else if (c === '"') quoted = true;
      else if (c === ",") {
        row.push(cell);
        cell = "";
      } else if (c === "\n" || c === "\r") {
        row.push(cell);
        cell = "";
        if (row.some((v) => v.trim())) matrix.push(row);
        row = [];
        if (c === "\r" && text[i + 1] === "\n") i++;
      } else cell += c;
    }
    row.push(cell);
    if (row.some((v) => v.trim())) matrix.push(row);
    if (quoted) throw new Error("A quoted CSV field is not closed.");
    if (matrix.length < 2) throw new Error("Add a header row and at least two spatial points.");
    const headers = matrix.shift().map((x) => x.trim());
    if (headers.some((x) => !x) || new Set(headers).size !== headers.length)
      throw new Error("Column names must be non-blank and unique.");
    return matrix.map((r, i) => {
      if (r.length !== headers.length)
        throw new Error("Row " + (i + 2) + " has " + r.length + " fields; expected " + headers.length + ".");
      return Object.fromEntries(headers.map((h, j) => [h, r[j].trim()]));
    });
  }
  function parsePoints(rows, labels = false) {
    if (!rows.every((r) => ["cell_id", "x", "y", "z"].every((k) => k in r)))
      throw new Error("CSV must contain cell_id,x,y,z columns.");
    const hasLabelColumn = rows.every((r) => "label" in r);
    if (labels && !hasLabelColumn) throw new Error("CSV must include a label column.");
    const ids = new Set(),
      points = rows.map((r, i) => {
        const id = r.cell_id.trim(),
          p = [Number(r.x), Number(r.y), Number(r.z)];
        if (!id) throw new Error("Cell IDs cannot be blank (row " + (i + 2) + ").");
        if (ids.has(id)) throw new Error("Cell IDs must be unique; duplicate: " + id + ".");
        ids.add(id);
        if (p.some((x) => !Number.isFinite(x)))
          throw new Error("Coordinates must be finite numbers (row " + (i + 2) + ").");
        const label = hasLabelColumn ? (r.label || "").trim() : "";
        if (labels && !label) throw new Error("Label values cannot be blank (row " + (i + 2) + ").");
        return { id, p, label };
      });
    if (points.length < 2) throw new Error("At least two points are required.");
    if (points.length > 1000)
      throw new Error("Use at most 1,000 points in this browser tool; summarize larger files locally first.");
    return points;
  }
  const distance = (a, b, scale = [1, 1, 1]) =>
    Math.hypot((a.p[0] - b.p[0]) * scale[0], (a.p[1] - b.p[1]) * scale[1], (a.p[2] - b.p[2]) * scale[2]);
  function graph(points, radius) {
    const edges = [],
      degree = Array(points.length).fill(0);
    for (let i = 0; i < points.length; i++)
      for (let j = i + 1; j < points.length; j++)
        if (distance(points[i], points[j]) <= radius) {
          edges.push(i + ":" + j);
          degree[i]++;
          degree[j]++;
        }
    return { edges, degree };
  }
  function table(title, columns, rows) {
    return { title, columns, rows };
  }
  const sample = "cell_id,x,y,z,label\na,0,0,0,A\nb,0.5,0,0,A\nc,1,0,0,A\nd,5,0,0,B\ne,5.5,0,0,B\nf,10,0,0,A";
  const configs = {
    components: {
      title: "Spatial Graph Connectivity Auditor",
      eyebrow: "Spatial graph topology",
      description: "Count connected components and isolated points in an undirected 3D radius graph.",
      scope:
        "Edges connect pairs whose Euclidean distance is at most the chosen radius, in the coordinate units supplied. Connectivity depends on the radius and coordinate scale; it is a geometry diagnostic, not a tissue segmentation or biological conclusion.",
      example: sample,
      fields: [
        {
          id: "radius",
          label: "Connection radius (coordinate units)",
          type: "number",
          value: "0.75",
          min: "0",
          step: "any",
        },
      ],
      run: (pts, v) => {
        const r = Number(v.radius);
        if (!Number.isFinite(r) || r < 0) throw new Error("Radius must be a non-negative finite number.");
        const g = graph(pts, r),
          parent = pts.map((_, i) => i),
          find = (x) => (parent[x] === x ? x : (parent[x] = find(parent[x]))),
          join = (a, b) => {
            const x = find(a),
              y = find(b);
            if (x !== y) parent[y] = x;
          };
        g.edges.forEach((e) => {
          const [a, b] = e.split(":").map(Number);
          join(a, b);
        });
        const groups = new Map();
        pts.forEach((p, i) => {
          const root = find(i);
          if (!groups.has(root)) groups.set(root, []);
          groups.get(root).push(p.id);
        });
        const sizes = Array.from(groups.values())
          .map((ids) => ({ cells: ids.length, cell_ids: ids.join(" | ") }))
          .sort((a, b) => b.cells - a.cells);
        return {
          summary:
            pts.length +
            " points, " +
            g.edges.length +
            " edges, " +
            groups.size +
            " connected components, and " +
            g.degree.filter((d) => d === 0).length +
            " isolated points at radius " +
            r +
            ".",
          tables: [
            table("Component sizes", ["cells", "cell_ids"], sizes),
            table(
              "Degree by point",
              ["cell_id", "degree"],
              pts.map((p, i) => ({ cell_id: p.id, degree: g.degree[i] })),
            ),
          ],
        };
      },
    },
    knn: {
      title: "Spatial kNN Distance Profiler",
      eyebrow: "Spatial scale diagnostics",
      description:
        "Profile each point’s k-th nearest-neighbor distance to help choose a scale from the observed point spacing.",
      scope:
        "Distances are three-dimensional Euclidean distances in the coordinate units supplied. The k-th distance is a scale diagnostic, not a neighborhood boundary recommendation; dense and sparse regions can differ substantially.",
      example: sample,
      fields: [{ id: "k", label: "Neighbor rank k", type: "number", value: "2", min: "1", step: "1" }],
      run: (pts, v) => {
        const k = Number(v.k);
        if (!Number.isInteger(k) || k < 1 || k >= pts.length)
          throw new Error("k must be an integer from 1 to point count minus one.");
        const ds = pts.map(
          (p, i) =>
            pts
              .filter((_, j) => j !== i)
              .map((q) => distance(p, q))
              .sort((a, b) => a - b)[k - 1],
        );
        return {
          summary:
            "k = " +
            k +
            " neighbor distances: median " +
            round(quantile(ds, 0.5)) +
            ", 10th–90th percentile " +
            round(quantile(ds, 0.1)) +
            "–" +
            round(quantile(ds, 0.9)) +
            ".",
          tables: [
            table(
              "k-th neighbor distance summary",
              ["quantity", "value"],
              [
                { quantity: "points", value: pts.length },
                { quantity: "k", value: k },
                { quantity: "minimum", value: round(Math.min(...ds)) },
                { quantity: "10th percentile", value: round(quantile(ds, 0.1)) },
                { quantity: "median", value: round(quantile(ds, 0.5)) },
                { quantity: "90th percentile", value: round(quantile(ds, 0.9)) },
                { quantity: "maximum", value: round(Math.max(...ds)) },
              ],
            ),
            table(
              "Distance by point",
              ["cell_id", "kth_neighbor_distance"],
              pts.map((p, i) => ({ cell_id: p.id, kth_neighbor_distance: round(ds[i]) })),
            ),
          ],
        };
      },
    },
    stability: {
      title: "Spatial Radius Stability Auditor",
      eyebrow: "Neighborhood sensitivity",
      description:
        "Compare radius-defined graphs across several scales using edge counts, isolated points, and adjacent-radius Jaccard similarity.",
      scope:
        "The edge Jaccard score compares two undirected pair sets. A rising radius usually adds edges, so similarity measures how much the graph changes between adjacent choices, not whether a particular graph is biologically correct. Radii must use the same coordinate units.",
      example: sample,
      fields: [
        { id: "radii", label: "Increasing radii (comma separated)", type: "text", value: "0.5,0.75,1,2" },
      ],
      run: (pts, v) => {
        const rs = v.radii
          .split(/[;,\s]+/)
          .filter(Boolean)
          .map(Number);
        if (rs.length < 2 || rs.some((r) => !Number.isFinite(r) || r < 0))
          throw new Error("Enter at least two non-negative numeric radii.");
        const radii = Array.from(new Set(rs)).sort((a, b) => a - b);
        if (radii.length < 2) throw new Error("Enter at least two distinct radii.");
        let prev = null;
        const rows = radii.map((r) => {
          const g = graph(pts, r),
            set = new Set(g.edges),
            union = prev ? new Set([...prev, ...set]).size : 0,
            intersection = prev ? [...set].filter((e) => prev.has(e)).length : 0,
            j = prev ? (union ? intersection / union : 1) : "";
          prev = set;
          return {
            radius: r,
            edges: set.size,
            isolated_points: g.degree.filter((d) => d === 0).length,
            mean_degree: round(mean(g.degree)),
            edge_jaccard_vs_previous_radius: j === "" ? "baseline" : round(j),
          };
        });
        return {
          summary:
            "The table shows graph changes across " +
            radii.length +
            " radii. A low adjacent-radius Jaccard means many edges change between those choices.",
          tables: [
            table(
              "Radius sensitivity",
              ["radius", "edges", "isolated_points", "mean_degree", "edge_jaccard_vs_previous_radius"],
              rows,
            ),
          ],
        };
      },
    },
    permutation: {
      title: "Spatial Label Mixing Permutation Explorer",
      eyebrow: "Spatial label baseline",
      description:
        "Compare observed cross-label edges with a label-shuffle reference that preserves the point coordinates, graph, and label counts.",
      scope:
        "The randomization keeps the graph and label totals fixed, then shuffles labels uniformly. Its reference is meaningful only when exchangeability under that shuffle is defensible; spatially structured labels, covariates, and sampling design can invalidate it. The Monte Carlo tail fraction is not an official Challenge metric.",
      example: sample,
      needsLabels: true,
      fields: [
        {
          id: "radius",
          label: "Graph radius (coordinate units)",
          type: "number",
          value: "1.5",
          min: "0",
          step: "any",
        },
        {
          id: "permutations",
          label: "Label shuffles (99–499)",
          type: "number",
          value: "199",
          min: "99",
          max: "499",
          step: "1",
        },
        { id: "seed", label: "Random seed", type: "number", value: "42", min: "1", step: "1" },
      ],
      run: (pts, v) => {
        const radius = Number(v.radius),
          B = Number(v.permutations),
          seed = Number(v.seed);
        if (!Number.isFinite(radius) || radius < 0) throw new Error("Radius must be non-negative.");
        if (!Number.isInteger(B) || B < 99 || B > 499) throw new Error("Use 99–499 permutations.");
        if (pts.length > 300) throw new Error("Use at most 300 points for this permutation calculation.");
        if (!Number.isInteger(seed) || seed < 1) throw new Error("Seed must be a positive integer.");
        const labs = pts.map((p) => p.label);
        if (new Set(labs).size < 2) throw new Error("At least two labels are required.");
        const e = graph(pts, radius).edges.map((s) => s.split(":").map(Number));
        if (!e.length) throw new Error("This radius creates no edges; increase it to define a graph.");
        const frac = (ls) => e.filter(([a, b]) => ls[a] !== ls[b]).length / e.length,
          observed = frac(labs),
          values = [];
        let state = seed >>> 0;
        const rand = () => {
          state ^= state << 13;
          state ^= state >>> 17;
          state ^= state << 5;
          return (state >>> 0) / 4294967296;
        };
        for (let b = 0; b < B; b++) {
          const perm = labs.slice();
          for (let i = perm.length - 1; i > 0; i--) {
            const j = Math.floor(rand() * (i + 1));
            [perm[i], perm[j]] = [perm[j], perm[i]];
          }
          values.push(frac(perm));
        }
        const ge = values.filter((x) => x >= observed).length,
          p = (ge + 1) / (B + 1);
        return {
          summary:
            "Observed cross-label edge fraction = " +
            round(observed) +
            "; shuffled-label mean = " +
            round(mean(values)) +
            "; one-sided Monte Carlo tail fraction = " +
            round(p) +
            " (" +
            B +
            " shuffles). Interpret only if label exchangeability is defensible.",
          tables: [
            table(
              "Observed and shuffled-label reference",
              ["quantity", "value"],
              [
                { quantity: "points", value: pts.length },
                { quantity: "graph edges", value: e.length },
                {
                  quantity: "label counts",
                  value: Array.from(new Set(labs))
                    .map((x) => x + ": " + labs.filter((y) => y === x).length)
                    .join("; "),
                },
                { quantity: "observed cross-label edge fraction", value: round(observed) },
                { quantity: "shuffle mean", value: round(mean(values)) },
                { quantity: "shuffle 2.5th percentile", value: round(quantile(values, 0.025)) },
                { quantity: "shuffle 97.5th percentile", value: round(quantile(values, 0.975)) },
                { quantity: "Monte Carlo tail fraction, ≥ observed", value: round(p) },
              ],
            ),
          ],
        };
      },
    },
    duplicates: {
      title: "Spatial Coordinate Collision Auditor",
      eyebrow: "Coordinate data quality",
      description:
        "Find distinct cell identifiers that occupy the same or nearly the same 3D coordinate within a chosen tolerance.",
      scope:
        "A coordinate collision may reflect rounding, duplicated records, segmentation behavior, or a valid projection. Review each pair against the source and coordinate precision; the tool does not delete or merge cells.",
      example: "cell_id,x,y,z,label\na,0,0,0,A\nb,0,0,0,A\nc,1,0,0,A\nd,5,0,0,B\ne,5.5,0,0,B",
      fields: [
        {
          id: "tolerance",
          label: "Collision tolerance (coordinate units)",
          type: "number",
          value: "0",
          min: "0",
          step: "any",
        },
      ],
      run: (pts, v) => {
        const tol = Number(v.tolerance);
        if (!Number.isFinite(tol) || tol < 0) throw new Error("Tolerance must be non-negative.");
        const matches = [];
        for (let i = 0; i < pts.length; i++)
          for (let j = i + 1; j < pts.length; j++) {
            const d = distance(pts[i], pts[j]);
            if (d <= tol) matches.push({ cell_id_a: pts[i].id, cell_id_b: pts[j].id, distance: round(d) });
          }
        return {
          summary:
            matches.length +
            " point pairs are within " +
            tol +
            " coordinate units. A zero tolerance detects exact duplicate coordinates.",
          tables: [
            table(
              "Coordinate collisions",
              ["cell_id_a", "cell_id_b", "distance"],
              matches.length ? matches : [{ cell_id_a: "none", cell_id_b: "none", distance: "none" }],
            ),
          ],
        };
      },
    },
    boundary: {
      title: "Spatial Nearest Different-Label Distance Reporter",
      eyebrow: "Spatial interface diagnostics",
      description:
        "Measure each point’s distance to its nearest differently labeled point and summarize those distances by label.",
      scope:
        "This is a nearest unlike-label distance profile, not a contact-enrichment statistic. The result depends on label resolution, cell density, coordinate units, and the field of view; it does not infer a biological boundary or interaction.",
      example: sample,
      needsLabels: true,
      run: (pts) => {
        if (pts.some((p) => !p.label)) throw new Error("Add a non-blank label column to the CSV.");
        const distinct = new Set(pts.map((p) => p.label));
        if (distinct.size < 2) throw new Error("At least two labels are required.");
        const d = pts.map((p, i) => {
          const alt = pts.filter((q) => q.label !== p.label).map((q) => distance(p, q));
          return { cell_id: p.id, label: p.label, nearest_other_label_distance: Math.min(...alt) };
        });
        const sums = Array.from(distinct).map((label) => {
          const vals = d.filter((x) => x.label === label).map((x) => x.nearest_other_label_distance);
          return {
            label,
            points: vals.length,
            median_distance: round(quantile(vals, 0.5)),
            "90th_percentile_distance": round(quantile(vals, 0.9)),
            mean_distance: round(mean(vals)),
          };
        });
        return {
          summary:
            "Computed nearest differently labeled point for " +
            d.length +
            " points across " +
            distinct.size +
            " labels.",
          tables: [
            table(
              "Distance by label",
              ["label", "points", "median_distance", "90th_percentile_distance", "mean_distance"],
              sums,
            ),
            table("Distance by point", ["cell_id", "label", "nearest_other_label_distance"], d),
          ],
        };
      },
    },
    axisScale: {
      title: "Spatial Axis-Scale Sensitivity Auditor",
      eyebrow: "Coordinate calibration",
      description:
        "Compare k-nearest-neighbor identities before and after applying physical spacing factors to each coordinate axis.",
      scope:
        "The scale factors convert coordinate units to a common physical scale, such as micrometers per voxel along each axis. If axis units or voxel spacing differ, raw Euclidean neighbors may change. This tool does not rotate or register the coordinate frame.",
      example: sample,
      fields: [
        { id: "k", label: "Neighbor rank k", type: "number", value: "3", min: "1", step: "1" },
        { id: "sx", label: "X spacing factor", type: "number", value: "1", min: "0.000001", step: "any" },
        { id: "sy", label: "Y spacing factor", type: "number", value: "1", min: "0.000001", step: "any" },
        { id: "sz", label: "Z spacing factor", type: "number", value: "1", min: "0.000001", step: "any" },
      ],
      run: (pts, v) => {
        const k = Number(v.k),
          scale = [Number(v.sx), Number(v.sy), Number(v.sz)];
        if (!Number.isInteger(k) || k < 1 || k >= pts.length)
          throw new Error("k must be an integer from 1 to point count minus one.");
        if (scale.some((x) => !Number.isFinite(x) || x <= 0))
          throw new Error("Spacing factors must be positive finite numbers.");
        const neighbors = (i, s) =>
            pts
              .map((p, j) => ({ j, d: j === i ? Infinity : distance(pts[i], p, s) }))
              .sort((a, b) => a.d - b.d || a.j - b.j)
              .slice(0, k)
              .map((x) => x.j),
          rows = pts.map((p, i) => {
            const a = new Set(neighbors(i, [1, 1, 1])),
              b = new Set(neighbors(i, scale)),
              overlapCount = [...a].filter((j) => b.has(j)).length,
              overlap = overlapCount / k;
            return { cell_id: p.id, neighbors_changed: k - overlapCount, overlap_fraction: round(overlap) };
          });
        return {
          summary:
            "Mean k-neighbor identity overlap = " +
            round(mean(rows.map((r) => r.overlap_fraction))) +
            " across " +
            pts.length +
            " points after axis factors x=" +
            scale[0] +
            ", y=" +
            scale[1] +
            ", z=" +
            scale[2] +
            ".",
          tables: [
            table(
              "Neighbor identity sensitivity",
              ["cell_id", "neighbors_changed", "overlap_fraction"],
              rows,
            ),
          ],
        };
      },
    },
    slices: {
      title: "Spatial Axis Slice Profiler",
      eyebrow: "Spatial distribution profile",
      description:
        "Bin points into equal-width slices along one coordinate axis and report the count and label composition in each slice.",
      scope:
        "Slices follow the supplied coordinate axis and are equal width across its observed min–max range. This profile is descriptive, depends on axis orientation and field of view, and does not model boundaries, spatial autocorrelation, or sampling effort.",
      example: sample,
      fields: [
        {
          id: "axis",
          label: "Coordinate axis",
          type: "select",
          value: "x",
          options: [
            ["x", "X"],
            ["y", "Y"],
            ["z", "Z"],
          ],
        },
        {
          id: "bins",
          label: "Number of equal-width slices",
          type: "number",
          value: "4",
          min: "2",
          max: "20",
          step: "1",
        },
      ],
      run: (pts, v) => {
        const axis = ["x", "y", "z"].indexOf(v.axis),
          bins = Number(v.bins);
        if (axis < 0) throw new Error("Choose x, y, or z.");
        if (!Number.isInteger(bins) || bins < 2 || bins > 20) throw new Error("Choose 2–20 slices.");
        const vals = pts.map((p) => p.p[axis]),
          lo = Math.min(...vals),
          hi = Math.max(...vals);
        if (!(hi > lo)) throw new Error("The selected coordinate axis has no variation.");
        const counts = Array.from({ length: bins }, () => new Map());
        pts.forEach((p) => {
          const b = Math.min(bins - 1, Math.floor(((p.p[axis] - lo) / (hi - lo)) * bins)),
            label = p.label || "all";
          counts[b].set(label, (counts[b].get(label) || 0) + 1);
        });
        const labels = Array.from(new Set(pts.map((p) => p.label || "all"))),
          rows = [];
        for (let b = 0; b < bins; b++)
          for (const label of labels) {
            const n = counts[b].get(label) || 0,
              total = Array.from(counts[b].values()).reduce((s, x) => s + x, 0),
              width = (hi - lo) / bins;
            rows.push({
              slice: b + 1,
              axis: ["X", "Y", "Z"][axis],
              coordinate_min: round(lo + b * width),
              coordinate_max: round(b === bins - 1 ? hi : lo + (b + 1) * width),
              label,
              points: n,
              fraction_of_slice_percent: total ? round((100 * n) / total) : "NA",
            });
          }
        return {
          summary:
            pts.length +
            " points assigned to " +
            bins +
            " equal-width " +
            ["X", "Y", "Z"][axis] +
            " slices; zero-count labels remain visible in the table.",
          tables: [
            table(
              "Axis slice counts and label composition",
              [
                "slice",
                "axis",
                "coordinate_min",
                "coordinate_max",
                "label",
                "points",
                "fraction_of_slice_percent",
              ],
              rows,
            ),
          ],
        };
      },
    },
  };
  const config = configs[document.body.dataset.spatial],
    form = $("spatial-inputs");
  if (!config) return;
  document.title = config.title + " · VEC";
  $("eyebrow").textContent = config.eyebrow;
  $("title").textContent = config.title;
  $("description").textContent = config.description;
  $("scope").textContent = config.scope;
  const dataWrap = document.createElement("div"),
    dataLabel = document.createElement("label"),
    data = document.createElement("textarea");
  dataLabel.htmlFor = "data";
  dataLabel.textContent = "Spatial points as CSV (cell_id,x,y,z; include label where shown)";
  data.id = "data";
  data.rows = 8;
  data.spellcheck = false;
  data.placeholder = "cell_id,x,y,z\nc1,0,0,0\nc2,1,0,0";
  dataWrap.append(dataLabel, data);
  form.append(dataWrap);
  (config.fields || []).forEach((f) => {
    const w = document.createElement("div"),
      l = document.createElement("label");
    l.htmlFor = f.id;
    l.textContent = f.label;
    let x;
    if (f.type === "select") {
      x = document.createElement("select");
      f.options.forEach(([v, t]) => {
        const o = document.createElement("option");
        o.value = v;
        o.textContent = t;
        x.append(o);
      });
    } else {
      x = document.createElement("input");
      x.type = f.type || "text";
      if (f.min !== undefined) x.min = f.min;
      if (f.max !== undefined) x.max = f.max;
      if (f.step !== undefined) x.step = f.step;
    }
    x.id = f.id;
    x.value = f.value;
    w.append(l, x);
    form.append(w);
  });
  const out = $("result");
  function render(result) {
    out.replaceChildren();
    out.className = "output";
    const p = document.createElement("p");
    p.textContent = result.summary;
    out.append(p);
    (result.tables || []).forEach((t) => {
      const sec = document.createElement("section"),
        h = document.createElement("h3"),
        wrap = document.createElement("div"),
        table = document.createElement("table"),
        head = document.createElement("thead"),
        hr = document.createElement("tr"),
        body = document.createElement("tbody");
      h.textContent = t.title;
      wrap.className = "table-wrap";
      t.columns.forEach((c) => {
        const th = document.createElement("th");
        th.scope = "col";
        th.textContent = c;
        hr.append(th);
      });
      head.append(hr);
      table.append(head);
      t.rows.slice(0, 1000).forEach((r) => {
        const tr = document.createElement("tr");
        t.columns.forEach((c) => {
          const td = document.createElement("td");
          td.textContent = String(r[c] === undefined ? "" : r[c]);
          tr.append(td);
        });
        body.append(tr);
      });
      table.append(body);
      wrap.append(table);
      sec.append(h, wrap);
      const b = document.createElement("button");
      b.className = "secondary";
      b.textContent = "Download " + t.title + " CSV";
      b.addEventListener("click", () => {
        const csv = [t.columns.join(",")]
            .concat(
              t.rows.map((r) =>
                t.columns
                  .map((c) => '"' + String(r[c] === undefined ? "" : r[c]).replace(/"/g, '""') + '"')
                  .join(","),
              ),
            )
            .join("\r\n"),
          a = document.createElement("a");
        a.href = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" }));
        a.download = t.title.toLowerCase().replace(/[^a-z0-9]+/g, "-") + ".csv";
        a.click();
        URL.revokeObjectURL(a.href);
      });
      sec.append(b);
      out.append(sec);
    });
  }
  $("example").addEventListener("click", () => {
    data.value = config.example;
    $("analyze").click();
  });
  $("clear").addEventListener("click", () => {
    data.value = "";
    (config.fields || []).forEach((f) => {
      $(f.id).value = f.value;
    });
    out.className = "output";
    out.textContent = "Inputs cleared. This page does not save them.";
  });
  $("analyze").addEventListener("click", () => {
    try {
      const rows = parseCSV(data.value),
        pts = parsePoints(rows, Boolean(config.needsLabels)),
        values = Object.fromEntries((config.fields || []).map((f) => [f.id, $(f.id).value]));
      render(config.run(pts, values));
    } catch (e) {
      out.className = "output error";
      out.textContent = e.message || String(e);
    }
  });
})();
