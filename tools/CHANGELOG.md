# Tool release history

## Version 1.0.0

### [batchrank](batchrank/) — 2026-09-30

- Batch `veckit` scoring across candidates and seeds.
- Published validation-board score reproduction.
- Candidate-relative consensus mode for arbitrary pseudo-targets.
- Stability-penalized ranking, Pareto frontier, caching, and reports.

### [bootstrap](bootstrap/) — 2026-10-01

- One-model and paired A/B cell bootstrap scoring.
- Percentile intervals, SDs and direction-aware improvement probabilities.
- Real `veckit==0.1.2` integration test with synthetic AnnData.

### [cohort-audit](cohort-audit/)

- Add a backed, metadata-only AnnData cohort audit.
- Add composition, metadata-coverage, sample-composition, JSON, and Markdown outputs.
- Add adjacent-stage total-variation and Jensen–Shannon summaries with interpretation limits.
- Replace sample identifiers with per-report codes in sample-composition output.

### [collapsecheck](collapsecheck/) — 2026-10-01

- Duplicate-cell, variance, effective-rank and cell-distance diagnostics.
- JSON output and CI-friendly exit codes.
- Synthetic H5AD integration tests.

### [determinism](determinism/) — 2026-10-01

- Repeated isolated exporter runs.
- Byte and scorer-content fingerprints.
- Synthetic deterministic/nondeterministic CLI integration tests.

### [diff](diff/) — 2026-09-30

- Scorer-style float32 expression comparison.
- Exact row- and paired-cell multiset hashing.
- Row-order-only and rigid-frame-only detection.
- Pseudobulk, top-gene, tissue-scale, Kabsch, and pairwise-distance diagnostics.
- JSON/Markdown reports and CI-friendly exit codes.

### [envcheck](envcheck/) — 2026-10-01

- Standardized environment report.
- JSON output and optional required-package checks.

### [logcheck](logcheck/) — 2026-09-30

- Initial public release of vec-logcheck.

### [methodcard](methodcard/) — 2026-10-01

- Structured JSON method cards.
- Artifact hashing, environment capture, validation and Markdown rendering.
- Agent-track evidence checks.

### [metriclens](metriclens/) — 2026-10-01

- Real veckit scoring plus metric-question/direction/weight lens.
- Current published validation-anchor contribution accounting.
- Chunked transcriptome-wide gene-change attribution.
- Translation-invariant T2/T3 geometry diagnostics.

### [p3-freeze](p3-freeze/) — 2026-09-30

- Initial public release of vec-p3-freeze.

### [panelguard](panelguard/) — 2026-09-30

- Initial public release of vec-panelguard.

### [profile](profile/) — 2026-10-01

- Process-tree RSS tracking.
- Repeated-run timing summaries.
- Deadlock-safe stdout/stderr spooling.

### [reprobox](reprobox/) — 2026-10-01

- Initial Docker/devcontainer environment.
- Exact `veckit==0.1.2` scorer pin and bounded scientific stack.
- Real synthetic T1 scorer smoke test.
- Docker Compose, Makefile and resolved-version reporter.

### [resource-link-audit](resource-link-audit/)

- Add a low-concurrency public URL checker for JSON catalogs.
- Add conservative response categories and safe report URL redaction.
- Add Markdown, CSV, and JSON outputs plus optional strict mode.

### [runlog](runlog/) — 2026-10-01

- Append-only JSONL run ledger.
- SHA-256 verification and Markdown rendering.

### [samplecheck](samplecheck/) — 2026-09-30

- Initial public release of vec-samplecheck.

### [score-delta](score-delta/) — 2026-10-01

- Direction-aware ranking-metric comparison.
- Validation-board official-skill reproduction from published anchors.
- Diagnostic metrics kept separate from ranking metrics.

### [slim](slim/) — 2026-09-30

- Initial public release of vec-slim.

### [spatialqc](spatialqc/) — 2026-10-01

- Rank, duplicate, anisotropy, nearest-neighbor and outlier diagnostics.
- Synthetic H5AD CLI integration tests.

### [splitforge](splitforge/) — 2026-10-01

- P2/P3 phase-aware held-out-data audit.
- T1/T2 extrapolation, T2 interpolation and T3 perturbation pseudo-fold construction.
- Exact fold manifests, train-file lists and local scorer commands.
