# VEC Participation Workbench

Offline-first tools and interactive learning simulations for joining, analyzing, and contributing to the Virtual Embryo Challenge community. The tools support submission planning, team coordination, study-record audits, community onboarding, safe help requests, compute planning, data handling, paired prediction diagnostics, spatial graph diagnostics, and task-metric interpretation.

Each tool runs in a browser with no account, server, analytics, dependency install, or data upload. User-entered information stays in the page until exported. The tools are planning aids; the official Challenge pages control if a rule or date changes.

The 21 core analysis cards in the catalog and the 29 original analysis pages offer Spanish and Simplified Chinese titles, descriptions, labels, and input guidance. Result summaries, validation messages, table columns, and data values remain in English to preserve stable technical identifiers; each page explains this before analysis. The selected interface language appears in the URL, and changing it does not clear entered inputs. The eight additional research-audit cards are listed in English in the catalog; their controls offer Spanish and Simplified Chinese. The Reference Match-Set Auditor, Scored Submission Budget Tracker, and Agent Run Lock & Evidence Record also have English, Spanish, and Simplified Chinese interfaces. The eight paired prediction diagnostics, eight spatial graph diagnostics, and Task Metric Lab are currently English-only.

## Tools

| Tool | Workflow it supports |
|---|---|
| [Board Coverage Planner](docs/tools/board-coverage/index.html) | Apply the published per-task mean and zero-for-unattempted-board rule to a team's own board list. |
| [Generality Architecture Mapper](docs/tools/generality-map/index.html) | Check a proposed shared architecture against the Generality Award's stated structure and draft its method description. |
| [Team Contribution Ledger](docs/tools/team-ledger/index.html) | Keep an exportable record of who made substantive decisions, code, data, and artifacts. |
| [Compute Budget Estimator](docs/tools/compute-budget/index.html) | Estimate the raw float32 size of a prediction matrix and plan for overhead before choosing a machine. |
| [Sparse Matrix Footprint Estimator](docs/tools/sparse-memory/index.html) | Compare dense, CSR, CSC, and COO matrix-array sizes from shape, stored nonzero count, dtypes, and a chosen simultaneous-copy scenario. |
| [Compute Access Route Planner](docs/tools/compute-route-planner/index.html) | Choose low-setup next steps from your available compute, data access, and software experience without promising runtime or recommending paid services. |
| [Deadline Calendar Exporter](docs/tools/calendar/index.html) | Download the Challenge's published schedule as all-day `.ics` events. |
| [Community Time-Zone Overlap Planner](docs/tools/timezone-overlap/index.html) | Find meeting starts that fit multiple participant-provided local windows on one date, with IANA daylight-saving handling; interface in English, Spanish, and Simplified Chinese. |
| [VEC Scored Submission Budget Tracker](docs/tools/submission-attempts/index.html) | Keep a local count of scored attempts by phase, task, board, and UTC day while separating free format checks and rejected uploads; interface in English, Spanish, or Simplified Chinese. |
| [Experiment Plan Card](docs/tools/experiment-card/index.html) | Record a falsifiable hypothesis, permitted inputs, evaluation plan, and selection rule before running an experiment. |
| [Model Sweep Matrix Planner](docs/tools/sweep-matrix/index.html) | Expand task, configuration, split, and seed labels into a Cartesian run CSV and estimate sequential and ideal parallel time from a measured pilot; interface in English, Spanish, and Simplified Chinese. |
| [VEC Agent Run Lock & Evidence Record](docs/tools/agent-run-record/index.html) | Record one Agent Team run's locked configuration and check trajectory-plus-evidence completeness and self-reported file limits; interface in English, Spanish, or Simplified Chinese. |
| [Team Eligibility Checklist](docs/tools/team-check/index.html) | Walk through the main team formation and track eligibility questions without entering personal details. |
| [Data-use Readiness Checklist](docs/tools/data-use/index.html) | Track disclosure, acknowledgement, and written-approval steps before using Challenge data in public work. |
| [External Data Eligibility Checker](docs/tools/external-data-eligibility/index.html) | Screen a source's stage and genotype against published held-out data boundaries; uncertain mappings remain for organizer review. |
| [Permutation Monte Carlo Precision Planner](docs/tools/permutation-precision/index.html) | Summarize add-one tail estimates and plan independent random shuffles for a target Monte Carlo standard error; does not assess test validity or scientific uncertainty. |
| [Sample-Level Pseudobulk Matrix Builder](docs/tools/pseudobulk-builder/index.html) | Aggregate long-form cell-by-gene values within samples, reject duplicate records, and keep zero-filling assumptions explicit before downstream sample-level analysis. |
| [Sample-to-Cell Crosswalk Auditor](docs/tools/sample-crosswalk/index.html) | Join a one-row-per-sample manifest to cell assignments, find missing or unmatched sample IDs, and optionally flag repeated globally unique cell IDs. |
| [CSV Join Cardinality Auditor](docs/tools/join-cardinality/index.html) | Estimate exact-key coverage, duplicate-key multiplication, unmatched rows, and join output size from two pasted CSV samples without displaying raw key values; interface in English, Spanish, and Simplified Chinese. |
| [CSV Row Stack & Provenance Builder](docs/tools/csv-stack/index.html) | Append two same-schema CSV tables by matching header names even when order differs, with an optional per-row source label; all processing stays local and the interface is available in English, Spanish, and Simplified Chinese. |
| [Notebook Share-Ready Cleaner](docs/tools/notebook-cleaner/index.html) | Prepare a separate Jupyter notebook copy with code-cell outputs and execution counts cleared, optionally remove saved widget state, and review the limits before sharing; browser-local interface in English, Spanish, and Simplified Chinese. |
| [Notebook Execution Order Auditor](docs/tools/notebook-order-audit/index.html) | Flag decreasing or repeated execution counters, saved output without a counter, and cell-ID anomalies without displaying source or output text; interface in English, Spanish, and Simplified Chinese. |
| [Python Dependency Pinning Review](docs/tools/requirements-audit/index.html) | Triage requirement lines for exact pins, ranges, editable or direct installs, local paths, pip options, and duplicate names without network lookup; interface in English, Spanish, and Simplified Chinese. |
| [P-Value Adjustment Calculator](docs/tools/pvalue-adjuster/index.html) | Compute Bonferroni, Benjamini–Hochberg, and Benjamini–Yekutieli adjusted values for an explicitly chosen test family; interface in English, Spanish, and Simplified Chinese. |
| [Dataset Checksum Manifest Builder](docs/tools/sha256-manifest/index.html) | Generate a standard-library Python script that streams file hashes and sizes into a sorted CSV manifest without uploading dataset files; interface in English, Spanish, and Simplified Chinese. |
| [CSV Header Harmonizer](docs/tools/csv-header-harmonizer/index.html) | Apply explicit column renames to a CSV, reject case-insensitive collisions, preview rows, and export the values unchanged; interface in English, Spanish, and Simplified Chinese. |
| [Pearson Correlation Interval Calculator](docs/tools/correlation-interval/index.html) | Calculate a Fisher z interval from Pearson r, independent-pair count, and a selected confidence level, with assumptions stated; interface in English, Spanish, and Simplified Chinese. |
| [Notebook Revision Delta Auditor](docs/tools/notebook-delta-audit/index.html) | Compare two Jupyter notebooks by stable cell ID or fallback position and report source, type, movement, and output-count changes without showing content; interface in English, Spanish, and Simplified Chinese. |
| [Dataset Transfer Receipt Builder](docs/tools/data-transfer-receipt/index.html) | Record artifact transfer roles, method, dates, optional SHA-256 and size comparisons in a local Markdown receipt; interface in English, Spanish, and Simplified Chinese. |
| [CSV Intake Inspector](docs/tools/csv-intake/index.html) | Identify likely CSV delimiter, UTF-8 BOM, line endings, quote errors, and row-width inconsistencies without displaying cell values; interface in English, Spanish, and Simplified Chinese. |
| [Annotation Agreement and Kappa Auditor](docs/tools/annotation-kappa/index.html) | Calculate nominal Cohen's kappa, raw agreement, and per-label precision/recall for matched annotations; interface in English, Spanish, and Simplified Chinese. |
| [Welch Mean Difference Interval Calculator](docs/tools/welch-interval/index.html) | Calculate an unequal-variance independent-groups mean difference and Student t interval from summary statistics; interface in English, Spanish, and Simplified Chinese. |
| [Paired Difference Interval Calculator](docs/tools/paired-interval/index.html) | Calculate a within-pair mean difference and Student t interval from complete-pair difference summaries; interface in English, Spanish, and Simplified Chinese. |
| [Two-Proportion Difference Interval Calculator](docs/tools/proportion-difference/index.html) | Calculate a Newcombe–Wilson interval for the difference of two independent proportions from event counts; interface in English, Spanish, and Simplified Chinese. |
| [Independent Correlation Difference Comparator](docs/tools/correlation-difference/index.html) | Compare independent Pearson correlations on the Fisher z scale with a stated normal approximation; interface in English, Spanish, and Simplified Chinese. |
| [Data Transformation Lineage Builder](docs/tools/transformation-lineage/index.html) | Turn ordered input, operation, version, output, and validation notes into a portable Markdown provenance record; interface in English, Spanish, and Simplified Chinese. |
| [Research Figure Palette Advisor](docs/tools/figure-palette/index.html) | Choose categorical, sequential, or diverging palettes and generate Matplotlib/ggplot2 snippets with accessibility guidance; interface in English, Spanish, and Simplified Chinese. |
| [Pearson, Spearman, and Kendall Association Comparator](docs/tools/rank-association/index.html) | Compare linear and tie-aware rank associations on paired numeric values without row-level exports; interface in English, Spanish, and Simplified Chinese. |
| [Probability of Superiority and Rank-Biserial Effect Size](docs/tools/rank-effect/index.html) | Summarize cross-group wins and ties as a probability of superiority and rank-biserial effect; interface in English, Spanish, and Simplified Chinese. |
| [Fisher Exact 2×2 Table Calculator](docs/tools/fisher-exact/index.html) | Calculate a stated probability-ordering two-sided exact p-value with raw odds ratio and risk difference; interface in English, Spanish, and Simplified Chinese. |
| [Median Bootstrap Interval Planner](docs/tools/median-bootstrap/index.html) | Estimate a seeded percentile-bootstrap interval for a sample median from independent numeric observations; interface in English, Spanish, and Simplified Chinese. |
| [Multiple-Testing P-Value Adjuster](docs/tools/pvalue-adjust/index.html) | Apply Holm, Bonferroni, Benjamini–Hochberg, or Benjamini–Yekutieli adjustment to a labeled family of p-values; interface in English, Spanish, and Simplified Chinese. |
| [Matched Binary Outcome Comparator](docs/tools/mcnemar-pairs/index.html) | Compare matched 0/1 outcomes with an exact McNemar test and paired rate difference; interface in English, Spanish, and Simplified Chinese. |
| [Binary Confusion-Matrix Metrics](docs/tools/confusion-metrics/index.html) | Calculate sensitivity, specificity, predictive values, F1, balanced accuracy, and MCC from four counts; interface in English, Spanish, and Simplified Chinese. |
| [Paired Median-Difference Bootstrap](docs/tools/paired-median-bootstrap/index.html) | Estimate a seeded percentile-bootstrap interval for a median within-pair difference while resampling complete pairs; interface in English, Spanish, and Simplified Chinese. |
| [Locale Coverage and Placeholder Auditor](docs/tools/locale-parity/index.html) | Compare nested JSON locale files for missing/extra keys, blank strings, and placeholder mismatches without displaying translation text; interface in English, Spanish, and Simplified Chinese. |
| [CSV Schema Contract Validator](docs/tools/csv-schema-contract/index.html) | Validate a pasted CSV against explicit required columns, types, and allowed values while reporting row/column issue codes without cell values; interface in English, Spanish, and Simplified Chinese. |
| [Reproducible Run Card Builder](docs/tools/run-repro-card/index.html) | Export a local Markdown execution record with version, environment, command, seed, artifacts, and checks; interface in English, Spanish, and Simplified Chinese. |
| [Pooled Versus Equal-Sample Mean Comparator](docs/tools/sample-weighting/index.html) | Compare observation-weighted and equal-sample means from per-sample counts and means to make sample-size weighting visible; interface in English, Spanish, and Simplified Chinese. |
| [Classification Threshold Trade-Off Table](docs/tools/threshold-sweep/index.html) | Compare sensitivity, specificity, precision, F1, and positive-call fraction across participant-chosen thresholds; interface in English, Spanish, and Simplified Chinese. |
| [Probability Calibration Summary](docs/tools/calibration-summary/index.html) | Summarize binary probability predictions with Brier score and equal-width reliability bins; interface in English, Spanish, and Simplified Chinese. |
| [Prevalence-Shift Predictive Value Planner](docs/tools/prevalence-shift/index.html) | Recalculate PPV and NPV under stated target prevalence scenarios while keeping sensitivity and specificity assumptions visible; interface in English, Spanish, and Simplified Chinese. |
| [Multiclass Confusion-Matrix Metrics](docs/tools/multiclass-metrics/index.html) | Calculate classwise precision, recall, F1, accuracy, macro recall, and support-weighted F1 from an explicit matrix; interface in English, Spanish, and Simplified Chinese. |
| [Prediction Interval Coverage Auditor](docs/tools/interval-coverage/index.html) | Summarize interval coverage, width, and Winkler score from paired outcomes and bounds; interface in English, Spanish, and Simplified Chinese. |
| [Quantile Prediction Pinball Loss Auditor](docs/tools/quantile-loss/index.html) | Compare quantile forecasts with mean pinball loss and empirical coverage; interface in English, Spanish, and Simplified Chinese. |
| [Groupwise Missingness Auditor](docs/tools/group-missingness/index.html) | Compare missing-value rates by a user-selected group without exposing nonmissing cell values; interface in English, Spanish, and Simplified Chinese. |
| [Cross-Validation Fold Metric Summary](docs/tools/fold-metrics/index.html) | Describe fold-level metric spread and compare unweighted with sample-size-weighted averages; interface in English, Spanish, and Simplified Chinese. |
| [ROC AUC Bootstrap Interval Planner](docs/tools/auc-bootstrap/index.html) | Estimate tie-aware AUC and a seeded stratified percentile-bootstrap interval from binary labels and scores; interface in English, Spanish, and Simplified Chinese. |
| [Differential-Expression Table Readiness Auditor](docs/tools/de-table-audit/index.html) | Check a gene-level results table for blank or repeated IDs and malformed effects or p-values without altering rows or claiming to validate the model. |
| [Sample-Level Cell-State Prevalence Intervals](docs/tools/state-prevalence-intervals/index.html) | Calculate within-sample Wilson intervals for a state-cell fraction and contrast equal-sample and pooled point estimates without implying cross-sample confidence. |
| [Pilot Intraclass Correlation Estimator](docs/tools/pilot-icc/index.html) | Estimate one-way random-effects variance components and an ICC from a continuous pilot table grouped by sample; assumptions and negative estimates remain visible. |
| [H5AD Structure Profiler](docs/tools/h5ad-structure/index.html) | Download a read-only local HDF5 metadata profiler for H5AD dimensions, encodings, array keys, and table columns without emitting cell identifiers or matrix values. |
| [CSV Codebook Builder](docs/tools/csv-codebook/index.html) | Create a browser-local data dictionary from a pasted CSV sample, with heuristic types, missingness, distinct counts, and editable descriptions; exports omit raw cell values and the interface is available in English, Spanish, and Simplified Chinese. |
| [Chronological Holdout Split Auditor](docs/tools/temporal-split-audit/index.html) | Verify strict user-defined stage order across train, validation, and test partitions, with an optional check for correlated groups crossing partitions. |
| [Stage Order Map Builder](docs/tools/stage-order-map/index.html) | Sort user-supplied stage labels by verified numeric chronology, preserve ties, and export a rank map; it does not infer stage ages or validate a split and is available in English, Spanish, and Simplified Chinese. |
| [Reference Match-Set Auditor](docs/tools/reference-match-audit/index.html) | Compare exact user-selected metadata keys for target and reference samples, reporting shared, one-sided, multi-sample, and incomplete sets without forcing pairs; interface in English, Spanish, or Simplified Chinese. |
| [Good First Contribution Finder](docs/tools/contribution-finder/index.html) | Match available time, interests, and resources to small tasks with a concrete finish. |
| [Help Request Builder](docs/tools/help-request/index.html) | Prepare a reproducible public support request and check it for sensitive content. |
| [Contribution Brief Builder](docs/tools/contribution-brief/index.html) | Scope a community barrier into a deliverable, acceptance checks, and access plan. |
| [Community Resource Review](docs/tools/resource-review/index.html) | Record the conditions, outcome, blocker, and proposed fix when reviewing a public resource. |
| [Accessibility Review Checklist](docs/tools/accessibility-review/index.html) | Capture accessibility checks and actionable findings for a public artifact or event. |
| [Markdown Accessibility Quick Scan](docs/tools/markdown-accessibility/index.html) | Scan pasted Markdown for heading hierarchy, vague link labels, empty image alt text, and unclosed code fences; findings omit source text, and the interface is available in English, Spanish, and Simplified Chinese. |
| [Peer Session Agenda Builder](docs/tools/workshop-agenda/index.html) | Generate a time-budgeted peer walkthrough agenda with a low-setup access plan. |
| [Discussion-to-Action Notes](docs/tools/decision-actions/index.html) | Separate decisions, open questions, and agreed tasks after a community discussion. |
| [Project Handoff Card](docs/tools/handoff-card/index.html) | Give the next contributor a clean start, known limits, and a clear first action. |
| [Synthetic Data Lab](docs/tools/synthetic-data-lab/index.html) | Generate deterministic toy expression, metadata, and a local AnnData loader for safe software examples. |
| [Prediction Schema Fixture Generator](docs/tools/schema-fixture/index.html) | Download a local Python script that checks the selected task's gene-panel size and writes a synthetic AnnData file with the expected spatial key for smoke testing. |
| [Source Overlap Audit](docs/tools/source-overlap-audit/index.html) | Flag exact repeated sample or cell identifiers within and across named sources before dataset integration; reports review candidates without deleting rows or inferring aliases. |
| [Hierarchical Replicate Bootstrap](docs/tools/hierarchical-bootstrap/index.html) | Estimate a two-group mean difference with sample-level resampling followed by within-sample resampling; compare equal-sample and pooled-observation estimands. |
| [Unequal Cluster Design Effect Explorer](docs/tools/unequal-clusters/index.html) | Compare balanced- and unequal-cluster design-effect approximations from sample observation counts and a user-assumed within-sample ICC. |
| [Cell-Label Ontology Crosswalk Curator](docs/tools/ontology-crosswalk/index.html) | Attach evidence and team review status to proposed CURIE mappings, inspect unmapped vocabulary coverage and many-to-one targets, and export a crosswalk without guessing cell identities. |
| [Grouped Validation Walkthrough](docs/tutorials/grouped-validation.html) | A runnable synthetic scikit-learn example contrasting a row-wise cell split with GroupKFold that holds out complete biological samples. |
| [Independent Replicate Precision Planner](docs/tools/replicate-precision/index.html) | Use sample-level pilot values and a target confidence-interval half-width to estimate a rough independent replicate count; not a power calculation. |
| [Minimal Reproducer Builder](docs/tools/minimal-reproducer/index.html) | Locally select fields, pseudonymize chosen identifiers, deterministically sample a small number of rows, and preview a CSV support example before export. |
| [Compositional Closure Demonstrator](docs/simulations/composition-closure/index.html) | Simulate independent population counts and compare their correlations with the correlations after converting them to proportions that sum to 100%. |
| [Holdout Split Auditor](docs/tools/split-audit/index.html) | Audit a user-defined split manifest for sample groups assigned to multiple partitions or exact cell identifiers reused across splits. |
| [Training Seed Stability Report](docs/tools/seed-stability/index.html) | Summarize repeated model scores and inspect paired candidate-minus-baseline differences for seeds present in both run sets. |
| [Matched Reference Coverage Auditor](docs/tools/reference-coverage/index.html) | Check row and distinct-sample counts for two user-selected groups within each stage; flags stages with a missing comparison side. |
| [Count Dispersion Explorer](docs/simulations/count-dispersion/index.html) | Compare synthetic Poisson and negative-binomial counts at the same mean, including their theoretical/observed variance and zero fraction. |
| [Library-Size Normalization Demonstrator](docs/simulations/library-size/index.html) | Simulate one feature at different per-cell depths, then compare raw counts, counts-per-10,000, and log1p values. |
| [Dataset Provenance Manifest Builder](docs/tools/data-provenance/index.html) | Export dataset-level source, version, stable identifier, license, access date, checksum, and use notes in Markdown and JSON. |
| [Gene Panel Intersection Planner](docs/tools/panel-intersection/index.html) | Compare exact identifier membership across multiple panels, calculate pairwise Jaccard overlap, and export the shared set or full membership matrix. |
| [Gene Rank Stability Reporter](docs/tools/rank-stability/index.html) | Compare replicate-level effect rankings with pairwise Spearman, top-k Jaccard, and nonzero sign agreement. |
| [Feature-Selection Leakage Walkthrough](docs/tutorials/feature-selection-leakage.html) | Runnable synthetic scikit-learn demo contrasting global supervised feature selection with a train-only pipeline. |
| [Quickstart Guide Builder](docs/tools/quickstart-builder/index.html) | Draft exact first-run steps, expected output, recovery, and low-setup routes. |
| [Micro-Lesson Blueprint](docs/tools/lesson-blueprint/index.html) | Structure a short lesson around an outcome, worked example, practice, and answer. |
| [Scientific Figure Description Builder](docs/tools/figure-caption/index.html) | Prepare concise alt text and a longer, evidence-bounded description for a scientific visual. |
| [Claim–Evidence Matrix Builder](docs/tools/claim-evidence/index.html) | Draft up to 20 claims with supporting observations, methods, limitations, and reproduction checks; export a reviewable Markdown matrix in English, Spanish, or Simplified Chinese. |
| [Source Freshness Tracker](docs/tools/source-freshness/index.html) | Set a local reminder to recheck a time-sensitive claim against its source. |
| [Feedback Triage Planner](docs/tools/feedback-prioritizer/index.html) | Compare reported barriers with a transparent impact/frequency/urgency/effort heuristic. |
| [Community Project Starter](docs/tools/project-starter/index.html) | Generate a README, contributor guide, and citation metadata files for a new public artifact. |
| [Community Release Notes Builder](docs/tools/release-notes/index.html) | Explain user-visible changes, migration steps, evidence, and limits for an update. |
| [HPC Job Log Doctor](docs/tools/job-log-doctor/index.html) | Triage common Slurm, PBS, LSF, accelerator, storage, and environment errors from a pasted log excerpt, locally. |
| [Environment Snapshot Builder](docs/tools/env-snapshot/index.html) | Generate a small Python script that reports selected package versions and basic runtime details without printing paths or environment variables; interface in English, Spanish, and Simplified Chinese. |
| [Runtime Forecast Planner](docs/tools/runtime-forecast/index.html) | Fit a simple scaling curve to measured runs, add a buffer, and compare the projection with a queue wall-time limit. |
| [Verified Download Script Builder](docs/tools/verified-download/index.html) | Generate a resumable HTTPS Bash downloader that refuses to overwrite files and can check supplied SHA-256 digests. |
| [VEC Task Metric Lab](docs/metric-lab/index.html) | Explore the published metric transformations, hierarchical score weights, gene-change diagnostics, and spatial score components with small browser-local examples. |
| [Metric Invariance Audit Sheet](docs/tools/metric-invariance-audit/index.html) | Record paired synthetic-control results and compare them with a user-specified expectation and tolerance. |
| [Pseudobulk Aggregator](docs/tools/pseudobulk/index.html) | Aggregate cell-level numeric measurements within user-selected sample, condition, and cell-state columns. |
| [Design Confounding Auditor](docs/tools/design-confounding/index.html) | Build a categorical one-hot design from a sample manifest and calculate its matrix rank. |
| [Sample Covariate Balance Auditor](docs/tools/covariate-balance/index.html) | Compare two groups' sample-level continuous and categorical covariates, missingness, and standardized differences; the interface is available in English, Spanish, and Simplified Chinese. |
| [Rare-State Sampling Planner](docs/tools/rare-state-sampling/index.html) | Calculate binomial probabilities that a cell state at a chosen prevalence is captured at least a target number of times in one sample, every replicate, or any replicate. |
| [Cell Composition Distance Explorer](docs/tools/composition-distance/index.html) | Convert per-sample cell-type counts to proportions and compare all sample pairs using Bray–Curtis dissimilarity and Jensen–Shannon distance. |
| [Composition–Expression Decomposer](docs/tools/composition-expression/index.html) | Apply a symmetric Shapley decomposition to separate a two-condition overall mean-expression change into cell-composition and within-cell-type components. |
| [Gene Signature Coverage Auditor](docs/tools/signature-coverage/index.html) | Compare a candidate marker or gene signature with a supplied assay panel, report exact present/missing identifiers, and flag duplicates. |
| [Gene Set Enrichment Calculator](docs/tools/gene-set-enrichment/index.html) | Run a one-sided hypergeometric over-representation analysis on user-supplied gene sets and a clearly specified assay universe, then calculate Benjamini–Hochberg adjusted values. |
| [Replicate-Aware Contrast Reporter](docs/tools/contrast-reporter/index.html) | Summarize sample-level gene differences for two conditions, including paired direction agreement where sample IDs match. |
| [Single-Cell QC Threshold Explorer](docs/tools/cell-qc/index.html) | Apply user-chosen count, detected-gene, and mitochondrial-fraction thresholds to a small cell-level QC table, displaying every pass/fail decision and all exclusion reasons. |
| [Per-Cell Signature Scorer](docs/tools/signature-score/index.html) | Compute mean gene-wise z-scores for an exact supplied signature on a small already-normalized cell-by-gene matrix. |
| [Stage Trend & Forecast Explorer](docs/tools/stage-trend/index.html) | Fit linear and quadratic models to replicate-level values across numeric stages, compare training and leave-one-stage-out RMSE, and project to a chosen stage. |
| [Cell-Label Transition Explorer](docs/tools/label-transition/index.html) | Summarize supplied source-to-target label counts with row and column fractions, making refinement, splitting, and merging visible without inventing a biological mapping. |
| [Cell-Label Mapping Auditor](docs/tools/label-harmonizer/index.html) | Review participant-proposed mappings and compare cell composition across stages while preserving unresolved labels. |
| [VEC Data Release Map](docs/tools/data-release-map/index.html) | Visualize the released and held-out stages and conditions for each task and setting. |
| [Gene Detection Rate Analyzer](docs/tools/gene-detection/index.html) | For each group and gene in a small matrix, calculate the fraction of cells above zero separately from mean expression among detected cells. |
| [Replicate Concordance Reporter](docs/tools/replicate-concordance/index.html) | Calculate pairwise Pearson and Spearman correlations of sample-level gene profiles within each condition, report shared feature counts, and highlight limited coverage without recommending replicate deletion. |
| [3D Coordinate Alignment Explorer](docs/tools/coordinate-alignment/index.html) | Center a point cloud and rotate it onto its principal axes using an eigendecomposition. |
| [Spatial Neighborhood Radius Explorer](docs/tools/neighborhood-radius/index.html) | For each point, count neighbors within a selected Euclidean radius and report its nearest-neighbor distance. |
| [Spatial Occupancy Grid Comparator](docs/tools/occupancy-comparison/index.html) | Compare two point clouds in a shared coordinate frame using occupied-voxel Jaccard and Dice scores at four resolutions. |
| [3D Spatial Autocorrelation Explorer](docs/tools/spatial-autocorrelation/index.html) | Calculate descriptive global Moran’s I for one feature on a 3D directed k-nearest-neighbor graph and report its randomization reference expectation. |
| [Metric Contract Diff](docs/tools/metric-contract-diff/index.html) | Compare two JSON panel or scorer snapshots by nested key path, value, and missing key. |
| [Metadata Schema & Drift Comparator](docs/tools/metadata-drift/index.html) | Compare metadata snapshots for changed columns, inferred types, missingness, and categorical levels. |
| [Challenge Service Incident Packet](docs/tools/service-incident-packet/index.html) | Draft a privacy-conscious support report for sign-in, upload, scoring, or service incidents. |
| [Replicate Influence Explorer](docs/tools/replicate-influence/index.html) | Recompute two-group sample-level contrasts after omitting each biological replicate to expose effect sensitivity without recommending exclusions. |
| [Spatial Cell-Contact Explorer](docs/tools/spatial-contact/index.html) | Summarize labeled 3D neighbor contacts, pairwise contact frequencies, and per-label neighborhood density at a user-defined radius. |
| [Perturbation Dose Consistency Explorer](docs/tools/dose-consistency/index.html) | Compare per-replicate dose rank trends and between-replicate dose means for one user-selected perturbation. |
| [Gene-Set Redundancy Explorer](docs/tools/gene-set-overlap/index.html) | Calculate exact Jaccard and overlap-coefficient measures to identify connected groups of overlapping gene sets. |
| [Cross-Species Mapping Audit](docs/tools/orthology-audit/index.html) | Audit user-supplied gene mappings for missing source IDs, one-to-many mappings, shared targets, and duplicate pairs. |
| [Sample Manifest Integrity Auditor](docs/tools/manifest-integrity/index.html) | Find duplicated sample IDs, contradictory metadata assignments, blank values, and repeated records without exposing row contents in duplicate summaries. |
| [Stage-by-Condition Coverage Planner](docs/tools/stage-coverage/index.html) | Make expected developmental stages and conditions explicit, then flag combinations below a chosen independent-sample minimum. |
| [Cell Annotation Concordance Auditor](docs/tools/annotation-concordance/index.html) | Compare paired annotations with adjusted Rand agreement, contingency counts, and majority-label purity without judging biological correctness. |

## Run locally

Clone the repository and open `docs/index.html` or any `docs/tools/<name>/index.html` in a modern browser. The apps use only local HTML, CSS, and JavaScript. They do not fetch Challenge data or send form contents anywhere.

## Task Metric Lab

The [Task Metric Lab](docs/metric-lab/index.html) currently contains twelve small calculators for per-metric skill scaling, weight checks, task-score aggregation, DES, DCS, MMD, CSS, PSS, TSR, SDD, ODS, and neighborhood fidelity. Each calculator links back to the official scoring reference and states where its small-data preview differs from the full scorer. Use synthetic or permitted data; the lab runs in the browser and does not upload inputs.

## Sources and maintenance

The current source links and the facts each tool uses are collected in [`SOURCES.md`](SOURCES.md). Recheck those official pages before relying on date- or rules-sensitive output. Last checked: 14 October 2026.

The analysis tools’ distinct purposes and neighboring community resources are mapped in [NOVELTY_MAP.md](NOVELTY_MAP.md).

## Interactive learning simulations

These deterministic, browser-local demonstrations make assumptions visible and help participants reason about common design and interpretation choices. They are not analyses of Challenge data, fitted biological models, or replacements for the official scoring rules.

| Simulation | Concept it demonstrates |
|---|---|
| [Pseudoreplication Visualizer](docs/simulations/pseudoreplication/index.html) | How within-replicate correlation affects an approximate effective cell count, and why it cannot replace biological replication. |
| [Validation Leakage Playground](docs/simulations/validation-leakage/index.html) | The probability that a random cell split places related cells on both sides, compared with group-held-out splitting. |
| [Multiple Testing Expectation Explorer](docs/simulations/multiple-testing/index.html) | Expected false-positive counts versus family-wise risk under stated independence assumptions. |
| [Composition Shift Demonstrator](docs/simulations/composition-shift/index.html) | How subgroup means and changing proportions combine into an aggregate mean, with a symmetric decomposition. |
| [Metric Behavior Playground](docs/simulations/metric-behavior/index.html) | How correlation, rank correlation, and RMSE respond to offsets, scaling, and one outlier. |
| [Batch Confounding Playground](docs/simulations/batch-confounding/index.html) | Exact treatment–batch aliasing in a two-factor design and the limits of a full-rank check. |
| [Dose Response Shape Explorer](docs/simulations/dose-shape/index.html) | How measurement range can make synthetic linear, saturating, and transient responses harder to distinguish. |
| [Spatial Neighborhood Scale Playground](docs/simulations/spatial-scale/index.html) | How a radius-defined spatial graph changes in density and label mixing as the scale changes. |


### Additional methods-literacy simulations

These eight deterministic demonstrations focus on selection, missingness, measurement, and transformation assumptions. Each uses synthetic values only and explains the limits of its model.

| Simulation | Concept it demonstrates |
|---|---|
| [Regression-to-the-Mean Playground](docs/simulations/regression-to-mean/index.html) | Why a group selected for an extreme noisy baseline can move toward the average at follow-up without an intervention effect. |
| [Range Restriction Correlation Explorer](docs/simulations/range-restriction/index.html) | How narrowing the observed predictor range changes correlation even when the underlying relationship is unchanged. |
| [Winner’s Curse Selection Simulator](docs/simulations/winner-curse/index.html) | How choosing the best of many noisy validation estimates creates selection optimism. |
| [Optional Stopping Demonstrator](docs/simulations/optional-stopping/index.html) | How repeatedly checking accumulating null data can increase the chance of crossing a nominal threshold. |
| [Missing-Data Bias Playground](docs/simulations/missing-data/index.html) | How complete-case and zero-filled group differences respond to random, group-dependent, and outcome-dependent missingness. |
| [Measurement Error Attenuation Explorer](docs/simulations/measurement-error/index.html) | Why classical noise in a predictor tends to pull its estimated slope toward zero. |
| [Batch Adjustment Trade-off Playground](docs/simulations/batch-adjustment/index.html) | How treatment–batch overlap affects identifiability and the stability of a batch-adjusted effect. |
| [Log-Transform Compression Explorer](docs/simulations/log-compression/index.html) | How the same fold change appears on raw-count and log2(1 + count) scales. |

## Prediction agreement and error diagnostics

These eight tools analyze small user-supplied paired tables with `reference,predicted` columns. They run entirely in the browser, include synthetic examples, and distinguish descriptive metrics from official Challenge scoring.

| Tool | Workflow it supports |
|---|---|
| [Agreement Limits Analyzer](docs/tools/agreement-limits/index.html) | Summarize signed paired bias, approximate limits of agreement, and difference-versus-mean association. |
| [Concordance Correlation Calculator](docs/tools/concordance-correlation/index.html) | Compare Lin’s concordance correlation with Pearson association when means and scales can differ. |
| [Prediction Calibration Fitter](docs/tools/prediction-calibration/index.html) | Fit a descriptive reference-on-prediction line and inspect its intercept, slope, and fit error. |
| [Error-by-Range Profiler](docs/tools/error-range/index.html) | Find changes in signed bias, MAE, and RMSE across rank-based reference bands. |
| [Replicate Error Stability Auditor](docs/tools/replicate-error-stability/index.html) | Compare prediction error by biological sample or replicate group without pooling away variation. |
| [Tolerance Coverage Analyzer](docs/tools/tolerance-coverage/index.html) | Calculate the observed fraction within explicitly user-selected absolute-error tolerances. |
| [Bias–Variance Error Decomposer](docs/tools/bias-variance/index.html) | Verify the empirical identity between MSE, squared mean bias, and error variance. |
| [Prediction Distribution Shift Comparator](docs/tools/distribution-shift/index.html) | Compare empirical marginal distributions with CDF and Wasserstein distances while preserving the pairing caveat. |

## Spatial graph diagnostics

These eight browser-local tools work with small 3D point tables (`cell_id,x,y,z`, plus `label` where required). They make coordinate units and graph choices explicit, export their result tables as CSV, and describe the limits of each summary.

| Tool | Workflow it supports |
|---|---|
| [Spatial Graph Connectivity Auditor](docs/tools/spatial-components/index.html) | Identify radius-graph components, component membership, degrees, and isolated points. |
| [Spatial kNN Distance Profiler](docs/tools/spatial-knn/index.html) | Summarize per-point k-th-neighbor distances to inspect local scale variation. |
| [Spatial Radius Stability Auditor](docs/tools/spatial-radius-stability/index.html) | Compare edge counts, isolates, degrees, and edge-set changes across increasing radii. |
| [Spatial Label Mixing Permutation Explorer](docs/tools/spatial-label-permutation/index.html) | Compare cross-label edge fraction with fixed-graph label shuffles that preserve label totals. |
| [Spatial Coordinate Collision Auditor](docs/tools/coordinate-collisions/index.html) | Find distinct cell IDs with exact or near-duplicate coordinates for source-data review. |
| [Spatial Nearest Different-Label Distance Reporter](docs/tools/label-boundary-distance/index.html) | Summarize each point’s distance to its nearest differently labeled point. |
| [Spatial Axis-Scale Sensitivity Auditor](docs/tools/axis-scale-sensitivity/index.html) | Measure how physical spacing factors change k-nearest-neighbor identities. |
| [Spatial Axis Slice Profiler](docs/tools/spatial-axis-slices/index.html) | Profile point counts and label composition across equal-width coordinate-axis slices. |

## Scope

These utilities do not submit predictions, contact the Challenge, decide eligibility, give legal advice, or guarantee a score or award. The Board Coverage Planner computes only the formula in the Rules from the board rows entered by the user. The Generality mapper is an explanation aid, not an organiser ruling. The compute estimator reports matrix storage arithmetic, not actual peak RAM or runtime. Data-use requirements can depend on facts the checklist cannot assess.

## License

MIT. See [`LICENSE`](LICENSE).
