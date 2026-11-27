# Future Edition Toolkit

200 self-contained items for participants and organisers of the next Virtual Embryo Challenge. Each item is a folder with a runnable tool, mechanism tests, a write-up and its real seed-7 output.

Everything runs on Python 3.10+ and NumPy, on synthetic data. No item reads challenge data, calls a challenge API, or claims to reproduce the official scorer ([veckit](https://github.com/aristoteleo/veckit) holds the official metric code). Independent community work; no affiliation or endorsement.

## Start

```sh
git clone https://github.com/random-guy-05/vec-toolkit.git
cd vec-toolkit
python3 -m venv .venv && . .venv/bin/activate
python3 -m pip install -r future-edition/requirements.txt
python3 future-edition/validation/001-anchor-linear-calibration/tool.py --seed 7
python3 future-edition/run_all.py          # every item: CLI + tests
```

Item contract: [CONTRACT.md](CONTRACT.md).

## Local validation and score prediction (001–020)

Calibrate local proxies on known anchors, report honest errors, and decide what to submit.

- **001** [Calibrating a local proxy score onto board scores with leave-one-out error](validation/001-anchor-linear-calibration/README.md) · build
- **002** [Isotonic versus linear calibration of a proxy, by number of anchors](validation/002-isotonic-calibration/README.md) · teach
- **003** [Calibrate each metric separately, then aggregate](validation/003-per-metric-calibration/README.md) · teach
- **004** [Jackknife+ prediction intervals for a calibrated score](validation/004-jackknife-plus-intervals/README.md) · build
- **005** [Choosing a candidate by expected score over plausible truths](validation/005-truth-ensemble-choice/README.md) · teach
- **006** [How small a score gap can a local proxy still order correctly?](validation/006-proxy-resolution/README.md) · build
- **007** [Detecting where a proxy flattens near the top](validation/007-proxy-saturation/README.md) · build
- **008** [The sampling noise floor of a local proxy truth](validation/008-split-half-noise-floor/README.md) · build
- **009** [Detecting calibration drift as new anchors arrive](validation/009-calibration-drift/README.md) · build
- **010** [Estimating a new file's MMD to the hidden truth from anchors](validation/010-mmd-trilateration/README.md) · build
- **011** [When to spend a scarce submission slot](validation/011-submission-slot-policy/README.md) · build
- **012** [Choosing K final files when their real scores are correlated](validation/012-final-pick-portfolio/README.md) · build
- **013** [Winner's curse when picking the best of N variants on a noisy proxy](validation/013-best-of-n-optimism/README.md) · teach
- **014** [Combining several proxies: pseudo-BMA and stacking, with nested LOO](validation/014-proxy-stacking/README.md) · build
- **015** [A held-out-stage backtest for interpolation, and why its gap must match the task](validation/015-interpolation-backtest-gap/README.md) · teach
- **016** [A rolling-origin backtest for extrapolation: the origins you test on decide the winner](validation/016-rolling-origin-backtest/README.md) · teach
- **017** [Do separately measured improvements add up? A factorial check](validation/017-lever-interaction-check/README.md) · build
- **018** [Correcting a proxy truth's flattery with analog problems of known truth](validation/018-known-truth-analog/README.md) · build
- **019** [Calibrating a proxy that changes with subsample or seed](validation/019-noisy-proxy-calibration/README.md) · build
- **020** [Which files to turn into calibration anchors](validation/020-anchor-selection/README.md) · build

## Metric reimplementations and their behaviour (021–040)

Illustrative versions of distribution, spatial, shape and DE metrics, and what each can and cannot see.

- **021** [Which prediction is worse under MMD can depend on the Gaussian bandwidth](metrics/021-mmd-bandwidth-sensitivity/README.md) · teach
- **022** [Which differences an MMD kernel can and cannot see](metrics/022-mmd-kernel-blind-spots/README.md) · teach
- **023** [Energy distance versus Gaussian MMD: scale, bandwidth and saturation](metrics/023-energy-distance-vs-mmd/README.md) · teach
- **024** [Which genes a distance-based metric actually listens to](metrics/024-gene-scaling-in-kernels/README.md) · teach
- **025** [Sliced Wasserstein distance between 3D point clouds, and what it needs from the coordinate frame](metrics/025-sliced-wasserstein-point-clouds/README.md) · build
- **026** [Variogram distance: separating amplitude (sill) from spatial scale (range)](metrics/026-variogram-sill-and-range/README.md) · build
- **027** [The D2 shape distribution: what it is blind to by construction](metrics/027-d2-shape-distribution/README.md) · teach
- **028** [Occupancy Dice depends on voxel size and grid origin](metrics/028-occupancy-dice-voxel-size/README.md) · teach
- **029** [Radius-neighbourhood composition: what it sees and what density changes do to it](metrics/029-radius-neighbourhood-composition/README.md) · teach
- **030** [DE direction concordance: how zeros are scored, and the ceiling from finite cells](metrics/030-de-direction-concordance/README.md) · teach
- **031** [DE gene-set overlap: ceiling, chance level and threshold flips](metrics/031-de-set-overlap/README.md) · teach
- **032** [Severity slope: why a perfect prediction can score below 1](metrics/032-severity-slope/README.md) · teach
- **033** [Correlating perturbation changes, not raw profiles](metrics/033-delta-vs-raw-correlation/README.md) · teach
- **034** [An invariance test suite for spatial-transcriptomics metrics](metrics/034-metric-invariance-suite/README.md) · build
- **035** [Gene-gene co-variation: what per-gene checks cannot see](metrics/035-gene-covariation-distance/README.md) · teach
- **036** [Cell-state composition distance (Jensen-Shannon) and its resolution floor](metrics/036-composition-js-distance/README.md) · teach
- **037** [Scale log ratio: which size estimator, and how outliers move it](metrics/037-scale-log-ratio-robustness/README.md) · teach
- **038** [Variance collapse: the best per-cell guess is the worst population](metrics/038-variance-collapse/README.md) · teach
- **039** [Precision and recall for generated cell populations](metrics/039-distribution-precision-recall/README.md) · build
- **040** [Metric response curves: which metric can see which error](metrics/040-metric-response-curves/README.md) · build

## Benchmark robustness and scorer design (041–060)

Design issues for organisers, each with a synthetic demonstration and a recommended mitigation.

- **041** [A fixed-seed row subsample tells everyone which rows are scored](benchmark-design/041-fixed-seed-subsample-predictability/README.md) · build
- **042** [Overlap metrics on a k/n lattice: ties, a decodable truth-set size, and one-flip probes](benchmark-design/042-lattice-metric-ties-and-reveals/README.md) · build
- **043** [A 100-point cap at a split-half ceiling saturates the top of the board](benchmark-design/043-ceiling-cap-saturation/README.md) · build
- **044** [Upload size changes plug-in scores, and head-truncation drops cell types](benchmark-design/044-upload-size-and-truncation-policy/README.md) · build
- **045** [Per-metric score reveals multiply what each submission leaks](benchmark-design/045-per-metric-reveal-leak/README.md) · build
- **046** [Submission quota versus leak: the boosting attack on a public score](benchmark-design/046-quota-boosting-attack/README.md) · build
- **047** [Choosing the public/private split of a fixed truth budget](benchmark-design/047-public-private-split-fraction/README.md) · build
- **048** [A sanity suite of degenerate submissions that a scorer must not reward](benchmark-design/048-degenerate-submission-sanity-suite/README.md) · build
- **049** [Monotonicity probes: degrading a prediction must not raise its score](benchmark-design/049-hackability-monotonicity-probes/README.md) · build
- **050** [Coordinate-frame policy for 3D spatial scoring: declare the frame, or align inside the scorer](benchmark-design/050-coordinate-frame-policy/README.md) · build
- **051** [Scorer noise from random subsampling: how many repeats, and common random numbers](benchmark-design/051-scorer-noise-repeat-averaging/README.md) · build
- **052** [Tie-breaking rules for rounded leaderboard scores](benchmark-design/052-tie-breaking-rules/README.md) · build
- **053** [Truth-collection planning: more cells or more specimens?](benchmark-design/053-truth-collection-size-planning/README.md) · build
- **054** [The Ladder mechanism as a leaderboard release rule](benchmark-design/054-ladder-mechanism/README.md) · build
- **055** [Score rounding as a defence: how many decimals, and why a floor clip is not enough](benchmark-design/055-score-rounding-defence/README.md) · build
- **056** [Thresholdout: a reusable holdout for a validation endpoint](benchmark-design/056-thresholdout-reusable-holdout/README.md) · build
- **057** [Gene-panel mismatch policy: which rule for missing genes removes the incentive to omit?](benchmark-design/057-gene-panel-mismatch-policy/README.md) · build
- **058** [Versioned scorer releases with golden-fixture regression tests](benchmark-design/058-versioned-scorer-regression/README.md) · build
- **059** [Anchor choice sets each metric's effective weight and can flip winners](benchmark-design/059-anchor-choice-rank-effects/README.md) · build
- **060** [Robust aggregation of per-metric skills: what each aggregator costs and what it resists](benchmark-design/060-robust-metric-aggregation/README.md) · build

## Leaderboard analytics and integrity (061–080)

Rank stability, board agreement and evidence-graded integrity checks, all on invented leaderboards.

- **061** [How stable is each leaderboard rank under score noise?](leaderboard/061-rank-stability-bootstrap/README.md) · build
- **062** [How rare is an exact metric tie? Evidence bits and a birthday bound](leaderboard/062-exact-tie-rarity/README.md) · build
- **063** [The base rate of k-or-more exact ties before flagging pairs](leaderboard/063-tie-base-rate/README.md) · build
- **064** [Do two accounts submit minutes apart, in a fixed order, again and again?](leaderboard/064-submission-cadence/README.md) · build
- **065** [Model-name templates and version counters that run across accounts](leaderboard/065-model-name-templates/README.md) · build
- **066** [Finding rows that copy another row and change exactly one metric](leaderboard/066-single-metric-probe/README.md) · build
- **067** [Full-row copies across accounts, and late jumps onto someone's earlier row](leaderboard/067-row-copy-late-jump/README.md) · build
- **068** [Shared recipe or shared account? What public rows can and cannot tell](leaderboard/068-recipe-vs-account/README.md) · teach
- **069** [One overall ranking from several boards: the aggregation rule picks the winner](leaderboard/069-board-rank-aggregation/README.md) · teach
- **070** [Do two boards rank teams the same way?](leaderboard/070-kendall-tau-boards/README.md) · build
- **071** [Diff two saved leaderboard snapshots](leaderboard/071-snapshot-diff/README.md) · build
- **072** [Model each team's score trajectory and flag steps it cannot explain](leaderboard/072-score-trajectory/README.md) · build
- **073** [A team's best row is inflated by how many times it submitted](leaderboard/073-best-of-k-inflation/README.md) · build
- **074** [Which teams are really above the baseline row?](leaderboard/074-above-baseline-test/README.md) · build
- **075** [Pareto fronts across metrics: who is best at something](leaderboard/075-pareto-front/README.md) · build
- **076** [Cluster accounts by pooled evidence with an explicit bit threshold](leaderboard/076-evidence-union-find/README.md) · build
- **077** [Set the flag threshold from a permutation null, not by intuition](leaderboard/077-permutation-flag-fpr/README.md) · build
- **078** [Dependency-free SVG plots of a leaderboard](leaderboard/078-svg-leaderboard-plot/README.md) · build
- **079** [See which prize decisions depend on which integrity flag](leaderboard/079-prize-tier-sensitivity/README.md) · build
- **080** [An anonymised, evidence-graded integrity report from pairwise flags](leaderboard/080-anonymised-integrity-report/README.md) · build

## Submission tooling and data hygiene (081–100)

Validators, panel alignment, subsampling, unit checks and a one-command pre-submission checklist.

- **081** [Validating a prediction matrix, its names and its 3D coordinates before upload](io/081-submission-array-validator/README.md) · build
- **082** [Aligning prediction gene columns to the required panel by name](io/082-gene-panel-align/README.md) · build
- **083** [Mapping messy gene identifiers onto a target panel with an auditable rule per name](io/083-gene-symbol-normalise/README.md) · build
- **084** [Validating obs/var metadata tables against a declarative schema](io/084-table-schema-validator/README.md) · build
- **085** [Reducing a prediction to a cell cap while keeping cell-type composition and spatial density](io/085-stratified-cell-cap/README.md) · build
- **086** [Subsampling cells by hashing their ids so the choice survives reordering](io/086-hash-stable-subsample/README.md) · build
- **087** [What float32 and float16 storage do to expression values and 3D coordinates](io/087-precision-downcast/README.md) · teach
- **088** [Checking the structure of a CSR sparse matrix before it is written to an h5ad](io/088-csr-structure-check/README.md) · build
- **089** [Guessing the unit of 3D cell coordinates from nearest-neighbour spacing](io/089-coord-unit-detect/README.md) · build
- **090** [Identifying whether an expression matrix is raw, normalised, log-transformed or z-scored](io/090-expression-state-detect/README.md) · build
- **091** [Finding duplicated cells in a prediction and classifying the duplication](io/091-duplicate-cell-detect/README.md) · build
- **092** [Parsing embryonic-stage labels written in many styles](io/092-stage-label-parse/README.md) · build
- **093** [Planning the on-disk size of a prediction and the largest cell count that fits](io/093-size-budget-planner/README.md) · build
- **094** [Exact per-gene statistics over a matrix too large for memory](io/094-chunked-gene-stats/README.md) · build
- **095** [Checking whether predicted cells are copies or near-copies of a reference set](io/095-reference-copy-check/README.md) · build
- **096** [Explaining what changed between two versions of a prediction](io/096-submission-diff/README.md) · build
- **097** [A self-describing .npz bundle for predictions, with an embedded schema and checksums](io/097-npz-bundle-schema/README.md) · build
- **098** [Detecting when expression rows and coordinate rows have fallen out of alignment](io/098-row-desync-detect/README.md) · build
- **099** [Catching string problems that make identical-looking names unequal](io/099-string-column-hygiene/README.md) · build
- **100** [One-command pre-submission checklist built from the other io items](io/100-submission-checklist/README.md) · build

## 3D spatial geometry (101–120)

Alignment, registration, volume, occupancy, optimal transport and growth tools for 3D cell clouds.

- **101** [Similarity alignment with a residual report, rotation uncertainty and a scale-bias check](geometry/101-umeyama-alignment-report/README.md) · build
- **102** [Rigid ICP for cell clouds with multi-start, trimming and a runner-up ambiguity check](geometry/102-trimmed-icp/README.md) · build
- **103** [Choosing a size estimator for a cell cloud: robustness to debris and outliers](geometry/103-robust-scale-estimators/README.md) · teach
- **104** [Resolving the sign of principal axes: shape skewness versus a marker gene](geometry/104-axis-sign-resolution/README.md) · build
- **105** [Consensus occupancy masks from replicate specimens: choosing the threshold](geometry/105-consensus-occupancy/README.md) · build
- **106** [Tissue volume from a cell cloud: convex hull, Efron correction and the effect of bending](geometry/106-hull-volume/README.md) · teach
- **107** [Entropic optimal transport between cell clouds: choosing epsilon and debiasing the cost](geometry/107-sinkhorn-matching/README.md) · build
- **108** [Filling a predicted shape with the local cell density of a reference specimen](geometry/108-density-matching/README.md) · build
- **109** [Finding surface cells and cell depth without a mesh](geometry/109-boundary-cells/README.md) · build
- **110** [Sampling cells uniformly in and on an ellipsoid, and checking against closed forms](geometry/110-uniform-ellipsoid-sampling/README.md) · teach
- **111** [Interpolating a 3D shape between stages without shrinking it](geometry/111-displacement-interpolation/README.md) · build
- **112** [Extrapolating a shape past the last stage with a fractional matrix power](geometry/112-matrix-power-extrapolation/README.md) · build
- **113** [Estimate a local strain field from matched cell positions](geometry/113-local-strain-field/README.md) · build
- **114** [Detect and correct z-sectioning artefacts in serial-section 3D data](geometry/114-z-section-artifacts/README.md) · build
- **115** [Build an exact fixed-radius neighbour graph with a NumPy grid hash](geometry/115-grid-hash-radius-graph/README.md) · build
- **116** [Moran's I per gene: exact null moments and a spatial-coherence check for predictions](geometry/116-morans-i/README.md) · build
- **117** [Detect a mirror-image prediction without alignment or cell correspondence](geometry/117-chirality-check/README.md) · build
- **118** [Landmark registration error: why a small residual does not mean a good alignment](geometry/118-registration-error-tre/README.md) · build
- **119** [How much coordinate jitter can a 3D prediction take?](geometry/119-coordinate-jitter/README.md) · teach
- **120** [Procrustes mean shape from several specimens](geometry/120-procrustes-mean-shape/README.md) · build

## Temporal and perturbation baselines (121–140)

Runnable baselines for interpolation, extrapolation and knockout transfer, scored against synthetic truth.

- **121** [Copy-last-stage and pooled-train-mean floors, with their exact bias](baselines/121-trivial-floors/README.md) · build
- **122** [Choosing an interpolation stencil for an unseen middle stage](baselines/122-interp-stencils/README.md) · build
- **123** [Interpolating a middle stage with optimal-transport midpoints, and what they shrink](baselines/123-ot-midpoint-interp/README.md) · build
- **124** [Extrapolating cell-type composition: raw fractions, log-ratios or multinomial likelihood](baselines/124-composition-extrap/README.md) · build
- **125** [Within-stage pseudotime and the leading-edge-cells extrapolation](baselines/125-pseudotime-leading-edge/README.md) · teach
- **126** [Ensembling two cell-level predictions: pool the cells or average them?](baselines/126-ensemble-mixture-vs-average/README.md) · teach
- **127** [Calibrating the effective stage of specimens with noisy stage labels](baselines/127-stage-calibration/README.md) · build
- **128** [Transfer a knockout effect to a new stage type by type, with composition in log-odds](baselines/128-typewise-ko-transfer/README.md) · build
- **129** [Predict a knockout of a new gene from a training knockout through gene modules](baselines/129-module-ko-transfer/README.md) · build
- **130** [Rescale a knockout effect by the knocked-out gene's dose at the new stage](baselines/130-ko-dose-scaling/README.md) · build
- **131** [Transfer a mosaic knockout as a mixture of responders, not as a mean shift](baselines/131-mosaic-ko-transfer/README.md) · build
- **132** [Velocity-transport extrapolation from OT-matched stage pairs](baselines/132-velocity-transport-extrap/README.md) · build
- **133** [Weighting training stages by time: Nadaraya-Watson vs local-linear](baselines/133-local-linear-time-kernel/README.md) · build
- **134** [Low-rank temporal model: when shared programmes beat per-gene trends](baselines/134-lowrank-temporal/README.md) · build
- **135** [Predicting for a spread of stages instead of a single stage](baselines/135-stage-jitter-integration/README.md) · build
- **136** [Turning predicted type means into cells: residual resampling vs independent noise](baselines/136-residual-resampling-generator/README.md) · build
- **137** [Sampling count cells from predicted means: Poisson vs a moment-fitted negative binomial](baselines/137-nb-dropout-sampler/README.md) · build
- **138** [Filling a target 3D geometry with types and expression from a reference stage](baselines/138-spatial-expression-transfer/README.md) · build
- **139** [Error budget of a composite prediction: temporal control plus transferred knockout effect](baselines/139-composite-error-budget/README.md) · teach
- **140** [A harness that scores simple temporal baselines across scenarios, relative to copy-last](baselines/140-baseline-harness/README.md) · build

## Statistics and experimental design (141–160)

Sound testing, intervals, power and tuning practice for noisy proxies and limited submissions.

- **141** [Mann–Whitney U on zero-heavy expression needs the tie-corrected variance](statistics/141-mwu-tie-correction/README.md) · build
- **142** [Mann–Whitney U is not a test of the mean, so DE rules add a mean-shift threshold](statistics/142-mwu-is-not-a-mean-test/README.md) · teach
- **143** [Benjamini–Hochberg, Holm, Bonferroni and Benjamini–Yekutieli: what each one controls](statistics/143-bh-step-up/README.md) · teach
- **144** [Estimating how many genes are truly changed, not just how many pass BH](statistics/144-storey-null-fraction/README.md) · build
- **145** [How many cells does a MWU + BH + mean-shift DE rule need to call a real fold change?](statistics/145-de-power-analysis/README.md) · build
- **146** [How stable is a thresholded DE call? Bootstrap call frequencies](statistics/146-threshold-call-stability/README.md) · build
- **147** [Cells are not independent replicates: pseudoreplication versus specimen-level tests](statistics/147-pseudoreplication-cells-vs-specimens/README.md) · teach
- **148** [Permutation tests done right: the +1 rule and stratified shuffles](statistics/148-permutation-test-exchangeability/README.md) · build
- **149** [Is your test calibrated? Diagnostics for a vector of null p-values](statistics/149-pvalue-calibration-diagnostics/README.md) · build
- **150** [Comparing two methods across the same seeds: paired tests and how many seeds you need](statistics/150-paired-seed-comparison/README.md) · build
- **151** [Bootstrap interval for the score difference of two predictions on one truth](statistics/151-paired-bootstrap-score-difference/README.md) · build
- **152** [Which interval to report from 3 to 8 seeds? A coverage harness](statistics/152-small-n-interval-coverage/README.md) · build
- **153** [Where does score variance come from? Truth versus seed components and how to spend a run budget](statistics/153-variance-components-allocation/README.md) · build
- **154** [The accept-if-better ratchet: tuning against a noisy score](statistics/154-noisy-hill-climb-ratchet/README.md) · teach
- **155** [Forking paths: trying many pipelines and reporting the best, and the max-T fix](statistics/155-forking-paths-maxt/README.md) · build
- **156** [Peeking after every seed: how much it inflates false positives, and boundaries that allow it](statistics/156-sequential-peeking-boundaries/README.md) · build
- **157** [How many independent tests are seven correlated metrics? The effective number of tests](statistics/157-effective-number-of-metrics/README.md) · build
- **158** [Empirical-Bayes shrinkage of noisy per-gene effects](statistics/158-empirical-bayes-gene-effects/README.md) · build
- **159** [Nested cross-validation: the CV score of the configuration you picked is optimistic](statistics/159-nested-cross-validation/README.md) · build
- **160** [Factorial ablations: test method choices together, not one at a time](statistics/160-factorial-ablation-design/README.md) · build

## Agent-track reproducibility and engineering (161–180)

Seeding, manifests, locked prompts, provenance, leakage scans and byte-identical rebuild checks.

- **161** [Seeding every source of randomness, including Python's per-process string-hash order](reproducibility/161-seed-every-source/README.md) · teach
- **162** [Non-identifying environment fingerprint with a numeric behaviour probe](reproducibility/162-environment-fingerprint/README.md) · build
- **163** [Run manifest: hashes of every input and output, parameter hash and a verifier](reproducibility/163-run-manifest/README.md) · build
- **164** [Byte-identical rebuild checker that tells you where the first difference is](reproducibility/164-byte-identical-rebuild/README.md) · build
- **165** [Locked agent prompt: fixed text, declared slots and a diff of any drift](reproducibility/165-locked-prompt-check/README.md) · build
- **166** [Crash-safe, hash-chained JSONL experiment log with a verifier](reproducibility/166-hash-chained-jsonl-log/README.md) · build
- **167** [Canonical config hashing: same settings give the same run id, real changes give a new one](reproducibility/167-canonical-config-hash/README.md) · build
- **168** [Content-addressed result cache keyed by code, config and input bytes](reproducibility/168-content-addressed-cache/README.md) · build
- **169** [Floating-point summation order: how far a float32 sum moves and when it flips a decision](reproducibility/169-summation-order-drift/README.md) · teach
- **170** [Results that do not depend on the number of workers: fixed chunks, per-chunk seed streams, ordered reduction](reproducibility/170-worker-count-invariance/README.md) · teach
- **171** [Provenance lineage: link steps by file hash and prove what a submission depends on](reproducibility/171-provenance-lineage/README.md) · build
- **172** [Agent action log: a minimal schema and a validator for audits](reproducibility/172-agent-action-log-validator/README.md) · build
- **173** [Stepwise replay: record every intermediate once, find the first step that stops reproducing](reproducibility/173-stepwise-replay/README.md) · build
- **174** [Deterministic .npz, .gz and .tar writers: same arrays, same bytes](reproducibility/174-deterministic-archives/README.md) · build
- **175** [Agent-track disclosure bundle: a machine-checkable checklist with cross-file checks](reproducibility/175-agent-disclosure-bundle-check/README.md) · build
- **176** [Held-out identifier scanner: find stages, specimens and barcodes in code, logs and arrays](reproducibility/176-heldout-identifier-scanner/README.md) · build
- **177** [Compute budget guard: per-stage ledger, ETA and a stop rule that finishes inside the budget](reproducibility/177-compute-budget-guard/README.md) · build
- **178** [Snapshots without git: a content-addressed store with diff, restore and verify](reproducibility/178-snapshot-store/README.md) · build
- **179** [Static hazard scan of agent-written Python: network, shell, clock, unseeded randomness, unsorted listings](reproducibility/179-agent-code-hazard-scan/README.md) · build
- **180** [Graded reproduction report: byte-identical, value-identical, within tolerance or not reproduced](reproducibility/180-graded-reproduction-report/README.md) · build

## Onboarding tutorials and biology primers (181–200)

Walkthroughs and accurate, modest biology primers that get a newcomer to a first sound submission.

- **181** [A first submission, end to end, on a toy embryo](onboarding/181-first-submission-walkthrough/README.md) · teach
- **182** [A glossary of challenge terms, each with a runnable demo](onboarding/182-glossary-with-code/README.md) · teach
- **183** [What an embryonic-day label does and does not tell you](onboarding/183-embryonic-day-staging/README.md) · teach
- **184** [What 3D MERFISH-style data look like: a synthetic generator and a describer](onboarding/184-merfish-data-anatomy/README.md) · build
- **185** [Reading a scRNA counts matrix: depth, detection and where the zeros come from](onboarding/185-scrna-count-basics/README.md) · teach
- **186** [Heart development primer with a toy two-field lineage model](onboarding/186-heart-development-primer/README.md) · teach
- **187** [Wnt/β-catenin primer with a toy pathway model](onboarding/187-wnt-beta-catenin-primer/README.md) · teach
- **188** [Cre/loxP conditional knockouts: who is actually knocked out](onboarding/188-cre-flox-knockout-concepts/README.md) · teach
- **189** [Reading per-metric leaderboard columns: which defect moves which column](onboarding/189-reading-per-metric-columns/README.md) · teach
- **190** [Translating a 50–100 skill score back into raw-metric terms](onboarding/190-skill-score-translation/README.md) · teach
- **191** [A marker-gene cell-type classifier, and when it fails](onboarding/191-marker-cell-type-classifier/README.md) · build
- **192** [Anatomy of the three task types on toy data: what you get, what you predict](onboarding/192-task-anatomy/README.md) · teach
- **193** [Four modelling mistakes newcomers make, each with a check that catches it](onboarding/193-modelling-mistakes-catalogue/README.md) · build
- **194** [Planning memory and compute before you run](onboarding/194-compute-budget-planning/README.md) · build
- **195** [Anatomical axes primer: find anterior-posterior, dorsal-ventral and left-right from genes](onboarding/195-anatomical-axes-primer/README.md) · teach
- **196** [Writing a 2D SVG projection of a 3D cell cloud (no plotting library)](onboarding/196-svg-embryo-projection/README.md) · build
- **197** [Gastrulation and germ layers primer with a toy Markov model](onboarding/197-gastrulation-germ-layers-primer/README.md) · teach
- **198** [Reading a differential-expression table without fooling yourself](onboarding/198-reading-de-results/README.md) · teach
- **199** [Why two knockouts share (or don't share) responses: a toy linear network](onboarding/199-knockout-response-network-primer/README.md) · teach
- **200** [A newcomer FAQ where every answer is a runnable check](onboarding/200-faq-runnable-answers/README.md) · teach
