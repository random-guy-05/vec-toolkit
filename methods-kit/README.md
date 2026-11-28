# Open Methods Kit

200 small, self-contained implementations of methods for single-cell, spatial and developmental biology. Each item is a folder with a runnable NumPy tool, tests of the mechanism, a write-up and its real seed-7 output, written so you can copy it into your own project or build on it.

The examples run on Python 3.10+ and NumPy using synthetic data. The write-ups cite the underlying methods and describe the assumptions and array shapes to check before adapting them to your data.

## Start

```sh
python3 -m venv .venv && . .venv/bin/activate
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/preprocessing/001-size-factors-compared/tool.py --seed 7
python3 methods-kit/run_all.py          # every item: CLI + tests
```

Add `--check-reference` to compare the saved JSON with a fresh run. The references were generated with Python 3.12 and NumPy 2.3.5. Floating-point results can vary with the NumPy build.

[Catalog (JSON)](catalog.json) · [License (MIT)](LICENSE) · [Item contract](CONTRACT.md)

## Count preprocessing and data correction (001–020)

Normalisation, feature selection, droplet and doublet handling, batch correction and imaging-specific corrections.

- **001** [Size factors compared: library size, median-of-ratios and pooled deconvolution](preprocessing/001-size-factors-compared/README.md) · build
- **002** [Analytic Pearson residuals for negative-binomial counts](preprocessing/002-analytic-pearson-residuals/README.md) · build
- **003** [Variance-stabilising transforms compared: log1p, shifted log, acosh and residuals](preprocessing/003-variance-stabilising-transforms/README.md) · teach
- **004** [Highly variable genes: binned dispersion versus residual variance, scored on planted genes](preprocessing/004-highly-variable-genes/README.md) · build
- **005** [Binomial-deviance feature selection](preprocessing/005-binomial-deviance-feature-selection/README.md) · build
- **006** [Simulated doublets and a kNN doublet score](preprocessing/006-simulated-doublets-knn-score/README.md) · build
- **007** [Estimating the ambient RNA profile and subtracting contamination](preprocessing/007-ambient-rna-profile-and-subtraction/README.md) · build
- **008** [Calling cells versus empty droplets: knee point and a Dirichlet-multinomial test](preprocessing/008-calling-cells-vs-empty-droplets/README.md) · build
- **009** [Cell-cycle scoring and what regressing it out removes](preprocessing/009-cell-cycle-scoring-and-regression/README.md) · build
- **010** [Regressing out a covariate that is confounded with biology](preprocessing/010-regressing-confounded-covariate/README.md) · teach
- **011** [kNN diffusion imputation and the false gene-gene correlations it creates](preprocessing/011-knn-diffusion-imputation/README.md) · build
- **012** [Binomial thinning to equal depth versus normalising for depth](preprocessing/012-binomial-thinning-vs-normalising/README.md) · build
- **013** [Location/scale batch correction with empirical-Bayes shrinkage](preprocessing/013-empirical-bayes-location-scale-batch/README.md) · build
- **014** [Mutual-nearest-neighbour batch correction](preprocessing/014-mutual-nearest-neighbour-correction/README.md) · build
- **015** [Iterative soft-cluster batch integration](preprocessing/015-iterative-soft-cluster-integration/README.md) · build
- **016** [Measuring batch mixing: a kBET-style test and the local inverse Simpson index](preprocessing/016-batch-mixing-kbet-and-lisi/README.md) · build
- **017** [PCA on sparse counts without densifying: implicit centring](preprocessing/017-sparse-pca-implicit-centring/README.md) · build
- **018** [Scaling and clipping genes before PCA: what it does to rare-cell genes](preprocessing/018-scaling-and-clipping-before-pca/README.md) · teach
- **019** [Normalising imaging-based panels by cell volume](preprocessing/019-cell-volume-normalisation-imaging/README.md) · build
- **020** [Transcript spillover between neighbouring cells in imaging data: simulate and correct](preprocessing/020-transcript-spillover-correction/README.md) · build

## Embeddings and manifold learning (021–040)

Matrix factorisations, neighbour graphs, nonlinear embeddings and how to judge what an embedding preserves.

- **021** [Randomised SVD with an accuracy check against exact SVD](representation/021-randomised-svd/README.md) · build
- **022** [How many principal components: parallel analysis versus the Marchenko-Pastur edge](representation/022-pca-dimension-parallel-analysis-mp/README.md) · build
- **023** [Approximate kNN by random-projection trees, measured by recall](representation/023-random-projection-tree-knn/README.md) · build
- **024** [Shared-nearest-neighbour (Jaccard) graph weighting](representation/024-snn-jaccard-graph/README.md) · build
- **025** [Diffusion maps with density normalisation](representation/025-diffusion-maps-density-normalised/README.md) · build
- **026** [Laplacian eigenmaps (spectral embedding) of a cell graph](representation/026-laplacian-eigenmaps/README.md) · build
- **027** [Classical and stress-majorisation MDS](representation/027-classical-and-stress-mds/README.md) · build
- **028** [Exact t-SNE in NumPy and the effect of perplexity](representation/028-exact-tsne-perplexity/README.md) · build
- **029** [Force-directed layout of a kNN graph](representation/029-force-directed-layout/README.md) · build
- **030** [Trustworthiness and continuity of an embedding](representation/030-trustworthiness-continuity/README.md) · build
- **031** [What a 2D embedding distorts: global distances and cluster sizes](representation/031-embedding-distortions/README.md) · teach
- **032** [Potential-distance embedding of a branching process (PHATE-style)](representation/032-phate-potential-distance/README.md) · build
- **033** [Non-negative matrix factorisation for gene programmes, with k chosen by stability](representation/033-nmf-programmes-stability/README.md) · build
- **034** [FastICA for gene programmes](representation/034-fastica-gene-programmes/README.md) · build
- **035** [Factor analysis versus PCA under gene-specific noise](representation/035-factor-analysis-vs-pca/README.md) · build
- **036** [Canonical correlation analysis to integrate two datasets](representation/036-cca-integration/README.md) · build
- **037** [Kernel PCA with an RBF kernel](representation/037-kernel-pca-rbf/README.md) · build
- **038** [Intrinsic dimension: maximum-likelihood and two-nearest-neighbour estimators](representation/038-intrinsic-dimension-mle-twonn/README.md) · build
- **039** [Isomap geodesics and short-circuit edges](representation/039-isomap-geodesics/README.md) · build
- **040** [Geometric sketching versus uniform subsampling for rare states](representation/040-geometric-sketching-rare-states/README.md) · build

## Clustering and annotation (041–060)

Community detection, model-based clustering, marker ranking, label transfer and valid inference after clustering.

- **041** [Louvain modularity optimisation from scratch](cell-states/041-louvain-from-scratch/README.md) · build
- **042** [Leiden refinement and disconnected communities](cell-states/042-leiden-refinement/README.md) · build
- **043** [Choosing a clustering resolution by subsample stability](cell-states/043-resolution-by-subsample-stability/README.md) · build
- **044** [Spectral clustering with eigengap selection](cell-states/044-spectral-eigengap/README.md) · build
- **045** [Gaussian mixture models for cell states with BIC](cell-states/045-gmm-bic/README.md) · build
- **046** [Consensus clustering with a co-association matrix](cell-states/046-consensus-clustering/README.md) · build
- **047** [Comparing clusterings with ARI, NMI and AMI](cell-states/047-ari-nmi-ami/README.md) · teach
- **048** [Ranking marker genes by AUROC, effect size and specificity](cell-states/048-marker-gene-ranking/README.md) · build
- **049** [Double dipping in marker tests after clustering](cell-states/049-double-dipping/README.md) · teach
- **050** [Count splitting for inference after clustering](cell-states/050-count-splitting/README.md) · build
- **051** [kNN label transfer with confidence and rejection](cell-states/051-knn-label-transfer/README.md) · build
- **052** [Correlation-to-reference annotation with fine-tuning](cell-states/052-correlation-annotation-finetuning/README.md) · build
- **053** [Hierarchical annotation with fallback to parent cell types](cell-states/053-hierarchical-annotation/README.md) · build
- **054** [Finding rare cell states with local outlier scores](cell-states/054-rare-cells-lof/README.md) · build
- **055** [Detecting over-clustering with a significance-of-split test](cell-states/055-significance-of-split/README.md) · build
- **056** [Differential abundance on kNN neighbourhoods](cell-states/056-differential-abundance-knn/README.md) · build
- **057** [Metacells and the bias–variance trade-off](cell-states/057-metacell-aggregation/README.md) · build
- **058** [Hierarchical clustering by linkage and tree cuts](cell-states/058-hierarchical-linkage/README.md) · build
- **059** [Choosing the cluster count by the gap statistic](cell-states/059-gap-statistic/README.md) · build
- **060** [Soft assignments and entropy for annotation uncertainty](cell-states/060-soft-assignment-entropy/README.md) · build

## Trajectories, velocity and fate (061–080)

Pseudotime, RNA velocity, optimal transport over time, lineage reconstruction and stochastic transcription.

- **061** [Diffusion pseudotime from a root cell](dynamics/061-diffusion-pseudotime/README.md) · build
- **062** [Fitting a principal curve to a trajectory](dynamics/062-principal-curve/README.md) · build
- **063** [Detecting branch points on a kNN graph](dynamics/063-branch-points-knn-graph/README.md) · build
- **064** [RNA velocity: the steady-state model from spliced and unspliced counts](dynamics/064-rna-velocity-steady-state/README.md) · build
- **065** [RNA velocity: fitting the dynamical model for one gene](dynamics/065-rna-velocity-dynamical-model/README.md) · build
- **066** [Projecting velocity onto an embedding and the artefacts of kNN smoothing](dynamics/066-velocity-embedding-artefacts/README.md) · teach
- **067** [Fate probabilities from an absorbing Markov chain](dynamics/067-fate-probabilities-absorbing-chain/README.md) · build
- **068** [Unbalanced optimal transport with growth rates between time points](dynamics/068-unbalanced-ot-growth/README.md) · build
- **069** [Estimating proliferation and death rates from gene signatures for growth terms](dynamics/069-growth-rates-from-signatures/README.md) · build
- **070** [Clonal fate bias from lineage barcodes shared across time points](dynamics/070-clonal-fate-bias-barcodes/README.md) · build
- **071** [Reconstructing lineage trees from categorical readouts by neighbour joining](dynamics/071-lineage-neighbour-joining/README.md) · build
- **072** [Continuous cell-cycle position on a circle](dynamics/072-circular-cell-cycle/README.md) · build
- **073** [Testing genes for association with pseudotime using splines](dynamics/073-spline-pseudotime-association/README.md) · build
- **074** [Aligning two trajectories with dynamic time warping](dynamics/074-dynamic-time-warping/README.md) · build
- **075** [Mapping pseudotime to developmental time with monotone regression](dynamics/075-monotone-time-calibration/README.md) · build
- **076** [Estimating a state-transition matrix from compositions over time](dynamics/076-transition-from-compositions/README.md) · build
- **077** [The telegraph model of bursty transcription](dynamics/077-transcription-telegraph/README.md) · build
- **078** [Population balance on pseudotime with density, drift and birth–death](dynamics/078-pseudotime-population-balance/README.md) · build
- **079** [Metastable macrostates from a cell-state Markov chain](dynamics/079-metastable-markov-macrostates/README.md) · build
- **080** [Waddington-style landscape from stochastic activities](dynamics/080-stochastic-fate-landscape/README.md) · teach

## Spatial statistics and tissue structure (081–100)

Point-pattern statistics, spatially variable genes, niches, deconvolution, cell-cell communication and spatial domains.

- **081** [Ripley's K and L with edge correction and simulation envelopes](spatial-methods/081-ripley-k-l-envelopes/README.md) · build
- **082** [Pair correlation function for cell-type co-localisation](spatial-methods/082-pair-correlation-colocalisation/README.md) · build
- **083** [Cross-type K function with a toroidal-shift null](spatial-methods/083-cross-k-toroidal-shift/README.md) · build
- **084** [Spatially variable genes with a kernel covariance test](spatial-methods/084-svg-kernel-covariance-test/README.md) · build
- **085** [Spatially variable genes by Gaussian-process likelihood ratio](spatial-methods/085-svg-gp-likelihood-ratio/README.md) · build
- **086** [Cellular niches: clustering neighbourhood-composition vectors](spatial-methods/086-cellular-niches-composition-clustering/README.md) · build
- **087** [Spot deconvolution with non-negative least squares](spatial-methods/087-spot-deconvolution-nnls/README.md) · build
- **088** [Spot deconvolution with a Poisson likelihood and platform effects](spatial-methods/088-spot-deconvolution-poisson-platform/README.md) · build
- **089** [Ligand–receptor co-expression scores with a label-permutation null](spatial-methods/089-ligand-receptor-contact-permutation/README.md) · build
- **090** [Distance-weighted cell–cell communication scores](spatial-methods/090-distance-weighted-communication/README.md) · build
- **091** [Spatial domains with a Potts-model (HMRF) smoothing of labels](spatial-methods/091-potts-hmrf-spatial-domains/README.md) · build
- **092** [Graph-Laplacian smoothing of spatial expression and detecting over-smoothing](spatial-methods/092-laplacian-smoothing-oversmoothing/README.md) · build
- **093** [Imputing unmeasured genes in spatial data from a single-cell reference](spatial-methods/093-spatial-gene-imputation-reference/README.md) · build
- **094** [Placing dissociated cells into a tissue with entropic transport on expression similarity](spatial-methods/094-entropic-transport-cell-placement/README.md) · build
- **095** [Genes that change with distance to a tissue boundary](spatial-methods/095-genes-vs-boundary-distance/README.md) · build
- **096** [Detecting the interfaces between spatial domains](spatial-methods/096-domain-interfaces/README.md) · build
- **097** [Square versus hexagonal binning and the modifiable areal unit problem](spatial-methods/097-square-hex-binning-maup/README.md) · teach
- **098** [3D cell density by kernel estimation with bandwidth selection](spatial-methods/098-kde-3d-density-bandwidth/README.md) · build
- **099** [Spatially blocked cross-validation against spatial autocorrelation leakage](spatial-methods/099-spatially-blocked-cross-validation/README.md) · build
- **100** [Cell-type assortativity on a spatial graph](spatial-methods/100-cell-type-assortativity/README.md) · build

## Generative models of cells (101–120)

Count likelihoods, simulators, latent-variable models, flows, diffusion and score models, all small enough to read.

- **101** [Negative-binomial maximum likelihood per gene, with a moments start](generative/101-nb-mle-moments-start/README.md) · build
- **102** [Zero inflation: a likelihood-ratio test of ZINB against NB](generative/102-zinb-vs-nb-lrt/README.md) · build
- **103** [A count simulator with groups, paths and batch effects](generative/103-count-simulator-groups-paths-batches/README.md) · build
- **104** [Gaussian mixture in PCA space, decoded back to genes](generative/104-gmm-pca-decode/README.md) · build
- **105** [Poisson PCA (GLM-PCA) for count data](generative/105-glm-pca-poisson/README.md) · build
- **106** [A tiny autoencoder in NumPy with hand-written backprop](generative/106-tiny-autoencoder/README.md) · build
- **107** [A tiny variational autoencoder with a negative-binomial decoder](generative/107-vae-negative-binomial/README.md) · build
- **108** [Latent arithmetic for conditions, and when it fails (teach)](generative/108-latent-arithmetic-conditions/README.md) · teach
- **109** [A small affine-coupling normalising flow](generative/109-affine-coupling-flow/README.md) · build
- **110** [Conditional flow matching in low dimensions](generative/110-conditional-flow-matching/README.md) · build
- **111** [A denoising diffusion model on a 2D toy population](generative/111-ddpm-2d-toy/README.md) · build
- **112** [Smoothed bootstrap (kernel density) sampling of cells](generative/112-smoothed-bootstrap-kde/README.md) · build
- **113** [Gaussian-copula simulation of gene–gene dependence](generative/113-gaussian-copula-genes/README.md) · build
- **114** [Held-out likelihood for comparing count models](generative/114-held-out-likelihood-count-models/README.md) · build
- **115** [Mixture density networks for conditional outputs with several modes](generative/115-conditional-mixture-density-regression/README.md) · build
- **116** [Hierarchical model of cells within specimens: generating specimen variation](generative/116-hierarchical-specimen-simulation/README.md) · build
- **117** [Interpolating a generative model across a continuous condition](generative/117-gaussian-interpolation-continuous-condition/README.md) · build
- **118** [Conditional density by nearest neighbours in condition space](generative/118-local-conditional-density-neighbours/README.md) · build
- **119** [Gibbs sampling for a Dirichlet-multinomial composition model](generative/119-gibbs-dirichlet-multinomial-mixture/README.md) · build
- **120** [Denoising score matching on a toy density](generative/120-denoising-score-matching/README.md) · build

## Perturbation effects and uncertainty (121–140)

Measurement analysis, donor-level inference, combination effects and comparisons across independent cohorts.

- **121** [Assigning guides to cells with a two-component count mixture](perturbation-modelling/121-guide-assignment-count-mixture/README.md) · build
- **122** [Separating effects of multiple guides per cell with a linear model](perturbation-modelling/122-multi-guide-linear-model/README.md) · build
- **123** [Finding cells that escaped a perturbation with a posterior classifier](perturbation-modelling/123-escaped-cell-posterior/README.md) · build
- **124** [Additive versus epistatic double perturbations: fitting the interaction term](perturbation-modelling/124-double-perturbation-interaction/README.md) · build
- **125** [Predicting double perturbations from singles: additive and graph-prior baselines](perturbation-modelling/125-double-from-singles-baselines/README.md) · build
- **126** [E-distance between perturbed populations with a permutation test](perturbation-modelling/126-e-distance-permutation-test/README.md) · build
- **127** [Linear models on gene embeddings for unseen perturbations](perturbation-modelling/127-linear-gene-embedding-unseen-perturbation/README.md) · build
- **128** [Clustering perturbations into shared response programmes](perturbation-modelling/128-perturbation-programme-clustering/README.md) · build
- **129** [Donor-stratified response ratios with uncertainty](perturbation-modelling/129-donor-stratified-response-ratios/README.md) · build
- **130** [Comparing fixed and random effects when cohorts disagree](perturbation-modelling/130-cohort-heterogeneity-meta-analysis/README.md) · build
- **131** [Guides as instruments: instrumental-variable estimation of a gene's effect](perturbation-modelling/131-guides-as-instruments-iv/README.md) · build
- **132** [Direct versus indirect targets from a knockdown time course](perturbation-modelling/132-direct-indirect-targets-time-course/README.md) · build
- **133** [Estimating treatment effects with controls shared across batches](perturbation-modelling/133-within-batch-treatment-effects/README.md) · teach
- **134** [Power of a perturbation screen: cells per perturbation](perturbation-modelling/134-screen-power-cells-per-perturbation/README.md) · build
- **135** [Perturbations that change variability, not the mean](perturbation-modelling/135-variability-not-mean/README.md) · build
- **136** [In-silico knockouts by propagating through a linear structural equation model](perturbation-modelling/136-linear-sem-in-silico-knockout/README.md) · build
- **137** [Shared latent-shift counterfactuals and when they fail](perturbation-modelling/137-latent-shift-counterfactuals/README.md) · build
- **138** [Flagging predicted perturbation responses that leave the data manifold](perturbation-modelling/138-reference-support-for-response-profiles/README.md) · build
- **139** [Pathway-footprint activity scores for perturbations](perturbation-modelling/139-signed-pathway-footprint-activity/README.md) · build
- **140** [Bliss independence and synergy for combination perturbations](perturbation-modelling/140-bliss-independence-paired-readouts/README.md) · build

## Regulatory networks (141–160)

Network inference, evaluation against ground truth, circuit dynamics and network analysis.

- **141** [Proportionality versus correlation for compositional expression](gene-networks/141-proportionality-vs-correlation/README.md) · build
- **142** [Partial correlations with Ledoit–Wolf shrinkage](gene-networks/142-partial-correlation-ledoit-wolf/README.md) · build
- **143** [Graphical lasso from scratch by coordinate descent](gene-networks/143-graphical-lasso-coordinate-descent/README.md) · build
- **144** [Per-target lasso regression for network inference](gene-networks/144-per-target-lasso-network-inference/README.md) · build
- **145** [Mutual-information networks with data-processing-inequality pruning](gene-networks/145-mutual-information-network-dpi/README.md) · build
- **146** [Scoring an inferred network against ground truth: AUPR and the random baseline](gene-networks/146-aupr-network-evaluation-random-baseline/README.md) · teach
- **147** [Simulating expression from a regulatory network with Hill-function ODEs](gene-networks/147-hill-function-ode-network-simulator/README.md) · build
- **148** [Toggle-switch bistability and noise-driven fate choice](gene-networks/148-toggle-switch-bistability-fate-choice/README.md) · teach
- **149** [Repressilator oscillations and parameter sensitivity](gene-networks/149-repressilator-oscillations-parameter-sensitivity/README.md) · teach
- **150** [Boolean-network attractors for a toy developmental circuit](gene-networks/150-boolean-network-attractors-developmental-circuit/README.md) · build
- **151** [Feed-forward loop motifs: pulse and delay dynamics](gene-networks/151-feed-forward-loop-pulse-delay-dynamics/README.md) · teach
- **152** [Network motif enrichment against degree-preserving randomisation](gene-networks/152-network-motif-enrichment-degree-preserving/README.md) · build
- **153** [Co-expression modules with a soft threshold and topological overlap](gene-networks/153-coexpression-modules-soft-threshold-tom/README.md) · build
- **154** [Transcription-factor activity by regression on a prior network](gene-networks/154-transcription-factor-activity-prior-regression/README.md) · build
- **155** [Time-lagged dependence along pseudotime for edge direction](gene-networks/155-time-lagged-pseudotime-dependence/README.md) · build
- **156** [The PC algorithm skeleton with partial-correlation tests](gene-networks/156-pc-stable-skeleton-partial-correlations/README.md) · build
- **157** [Hub genes: centrality measures and their bootstrap stability](gene-networks/157-bootstrap-stability-of-network-hubs/README.md) · build
- **158** [Differential co-expression between two cell types](gene-networks/158-differential-coexpression-fisher-transform/README.md) · build
- **159** [Random walk with restart for gene prioritisation](gene-networks/159-random-walk-with-restart/README.md) · build
- **160** [Intrinsic versus extrinsic expression noise from dual reporters](gene-networks/160-intrinsic-extrinsic-noise-dual-readouts/README.md) · teach

## Mechanistic models of development (161–180)

Morphogen gradients, pattern formation, segmentation, cell sorting, clonal dynamics and tissue mechanics.

- **161** [Morphogen gradients from diffusion and degradation: decay length and scaling](developmental-models/161-morphogen-gradient-decay-length/README.md) · teach
- **162** [The French flag model and boundary precision under noise](developmental-models/162-french-flag-boundary-precision/README.md) · teach
- **163** [Turing patterns from an activator-inhibitor system in 2D](developmental-models/163-turing-activator-inhibitor-2d/README.md) · teach
- **164** [Clock and wavefront: somite size from clock period and wavefront speed](developmental-models/164-clock-and-wavefront-somites/README.md) · teach
- **165** [Notch-Delta lateral inhibition and salt-and-pepper patterns](developmental-models/165-notch-delta-lateral-inhibition/README.md) · teach
- **166** [Cell sorting by differential adhesion in a cellular Potts model](developmental-models/166-cellular-potts-cell-sorting/README.md) · teach
- **167** [Neutral clonal drift and clone-size distributions](developmental-models/167-neutral-clonal-drift/README.md) · teach
- **168** [Lineage trees with asymmetric divisions and timed fate commitment](developmental-models/168-asymmetric-lineage-trees/README.md) · build
- **169** [Persistent random walks and mean-squared displacement of migrating cells](developmental-models/169-persistent-random-walk-msd/README.md) · build
- **170** [Chemotaxis toward a gradient: a Keller–Segel toy](developmental-models/170-keller-segel-chemotaxis/README.md) · teach
- **171** [Nodal–Lefty reaction–diffusion and left–right symmetry breaking](developmental-models/171-nodal-lefty-symmetry-breaking/README.md) · teach
- **172** [Pattern scaling with tissue size: the expansion-repression model](developmental-models/172-expansion-repression-scaling/README.md) · teach
- **173** [Hox-like collinearity: sequential activation becoming spatial order](developmental-models/173-hox-collinearity-sequential-activation/README.md) · teach
- **174** [A 2D vertex model of an epithelium](developmental-models/174-vertex-model-epithelium/README.md) · teach
- **175** [Dose versus duration: temporal integration of morphogen signals](developmental-models/175-dose-versus-duration/README.md) · teach
- **176** [Organ size control by negative feedback on proliferation](developmental-models/176-organ-size-negative-feedback/README.md) · teach
- **177** [Counting periodic structures in a 1D expression profile by Fourier analysis](developmental-models/177-fourier-period-counting/README.md) · build
- **178** [Noise propagation in gene expression cascades](developmental-models/178-noise-propagation-cascades/README.md) · teach
- **179** [Planar cell polarity by local feedback alignment](developmental-models/179-planar-cell-polarity-feedback/README.md) · teach
- **180** [Fitting a reaction–diffusion model's parameters to a measured gradient](developmental-models/180-fit-reaction-diffusion-gradient/README.md) · build

## Making models transfer (181–200)

Shift detection, conformal uncertainty, domain adaptation, open-set rejection and learning curves.

- **181** [Classifier two-sample test for dataset shift](generalization/181-classifier-two-sample-test/README.md) · build
- **182** [Importance weighting for covariate shift with a logistic density ratio](generalization/182-importance-weighting-covariate-shift/README.md) · build
- **183** [Label shift: re-estimating class priors in a new dataset with EM](generalization/183-label-shift-em-priors/README.md) · build
- **184** [Split-conformal prediction intervals for expression regression](generalization/184-split-conformal-regression-intervals/README.md) · build
- **185** [Conformal prediction sets for cell-type annotation](generalization/185-conformal-sets-cell-type-annotation/README.md) · build
- **186** [Class-conditional (Mondrian) conformal coverage](generalization/186-class-conditional-mondrian-conformal/README.md) · build
- **187** [CORAL: aligning feature covariances across domains](generalization/187-coral-feature-covariance-alignment/README.md) · build
- **188** [Fine-tuning toward source weights with few target samples](generalization/188-fine-tuning-toward-source-weights/README.md) · build
- **189** [How many shared genes do you need to integrate two platforms?](generalization/189-shared-genes-needed-platform-integration/README.md) · build
- **190** [Applicability domain: flagging inputs outside the training data](generalization/190-applicability-domain/README.md) · build
- **191** [Bootstrap ensembles and uncertainty under shift](generalization/191-bootstrap-ensembles-uncertainty-under-shift/README.md) · build
- **192** [Gaussian-process regression over developmental time with honest uncertainty](generalization/192-gaussian-process-developmental-time/README.md) · build
- **193** [Multi-task shrinkage across cell types](generalization/193-multitask-shrinkage-across-cell-types/README.md) · build
- **194** [Invariant causal prediction: features whose relation holds across environments](generalization/194-invariant-causal-prediction/README.md) · build
- **195** [Controlled shift sweeps for stress-testing your own model](generalization/195-controlled-shift-sweeps/README.md) · build
- **196** [Few-shot annotation with class prototypes](generalization/196-few-shot-annotation-prototypes/README.md) · build
- **197** [Open-set rejection: refusing to label cells of an unseen type](generalization/197-open-set-rejection/README.md) · build
- **198** [Learning curves: fitting and extrapolating performance versus data size](generalization/198-learning-curves-extrapolation/README.md) · build
- **199** [Picking a validation set that looks like the target domain](generalization/199-target-like-validation-set/README.md) · build
- **200** [Removing features that identify the batch: a domain-classifier screen](generalization/200-domain-classifier-feature-screen/README.md) · build
