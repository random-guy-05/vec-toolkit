# Open Methods Kit plan: 10 areas × 20 items (ids 001–200)

Each builder owns one area folder and its id range. Implement each listed method as one item. Kind: `build` unless marked (teach).

## 1. `preprocessing` (001–020): count preprocessing and data correction
001 Size factors compared: library size, median-of-ratios and pooled deconvolution
002 Analytic Pearson residuals for negative-binomial counts
003 Variance-stabilising transforms compared: log1p, shifted log, acosh and residuals (teach)
004 Highly variable genes: binned dispersion versus residual variance, scored on planted genes
005 Binomial-deviance feature selection
006 Simulated doublets and a kNN doublet score
007 Estimating the ambient RNA profile and subtracting contamination
008 Calling cells versus empty droplets: knee point and a Dirichlet-multinomial test
009 Cell-cycle scoring and what regressing it out removes
010 Regressing out a covariate that is confounded with biology (teach)
011 kNN diffusion imputation and the false gene–gene correlations it creates
012 Binomial thinning to equal depth versus normalising for depth
013 Location/scale batch correction with empirical-Bayes shrinkage
014 Mutual-nearest-neighbour batch correction
015 Iterative soft-cluster batch integration
016 Measuring batch mixing: a kBET-style test and the local inverse Simpson index
017 PCA on sparse counts without densifying: implicit centring
018 Scaling and clipping genes before PCA: what it does to rare-cell genes (teach)
019 Normalising imaging-based panels by cell volume
020 Transcript spillover between neighbouring cells in imaging data: simulate and correct

## 2. `representation` (021–040): embeddings and manifold learning
021 Randomised SVD with an accuracy check against exact SVD
022 How many principal components: parallel analysis versus the Marchenko–Pastur edge
023 Approximate kNN by random-projection trees, measured by recall
024 Shared-nearest-neighbour (Jaccard) graph weighting
025 Diffusion maps with density normalisation
026 Laplacian eigenmaps (spectral embedding) of a cell graph
027 Classical and stress-majorisation MDS
028 Exact t-SNE in NumPy and the effect of perplexity
029 Force-directed layout of a kNN graph
030 Trustworthiness and continuity of an embedding
031 What a 2D embedding distorts: global distances and cluster sizes (teach)
032 Potential-distance embedding of a branching process (PHATE-style)
033 Non-negative matrix factorisation for gene programmes, with k chosen by stability
034 FastICA for gene programmes
035 Factor analysis versus PCA under gene-specific noise
036 Canonical correlation analysis to integrate two datasets
037 Kernel PCA with an RBF kernel
038 Intrinsic dimension: maximum-likelihood and two-nearest-neighbour estimators
039 Isomap geodesics and short-circuit edges
040 Geometric sketching versus uniform subsampling for rare states

## 3. `cell-states` (041–060): clustering and annotation
041 Louvain modularity optimisation from scratch
042 The Leiden refinement step and badly connected communities
043 Choosing a clustering resolution by subsample stability
044 Spectral clustering with eigengap selection of k
045 Gaussian mixture models with BIC for cell states
046 Consensus clustering with a co-association matrix
047 Comparing clusterings: ARI, NMI and AMI, with chance correction (teach)
048 Ranking marker genes: AUROC, t-statistics, log fold change and specificity
049 Double dipping: why DE p-values on data-derived clusters are invalid (teach)
050 Count splitting for valid inference after clustering
051 kNN label transfer with confidence and rejection
052 Correlation-to-reference annotation with fine-tuning rounds
053 Hierarchical annotation on a cell-type ontology with fall-back to the parent
054 Finding rare cell types with local-outlier scores
055 Detecting over-clustering with a significance-of-split test
056 Differential abundance on kNN neighbourhoods
057 Metacells: aggregating cells and the bias–variance trade-off
058 Hierarchical clustering: linkage choices and cutting the tree
059 Choosing k with the gap statistic
060 Soft assignments and entropy as an annotation-uncertainty measure

## 4. `dynamics` (061–080): trajectories, velocity and fate
061 Diffusion pseudotime from a root cell
062 Fitting a principal curve to a trajectory
063 Detecting branch points on a kNN graph
064 RNA velocity: the steady-state model from spliced and unspliced counts
065 RNA velocity: fitting the dynamical model for one gene
066 Projecting velocity onto an embedding and the artefacts of kNN smoothing (teach)
067 Fate probabilities from an absorbing Markov chain
068 Unbalanced optimal transport with growth rates between time points
069 Estimating proliferation and death rates from gene signatures for growth terms
070 Clonal fate bias from lineage barcodes shared across time points
071 Reconstructing lineage trees from categorical readouts by neighbour joining
072 Continuous cell-cycle position on a circle
073 Testing genes for association with pseudotime with spline fits
074 Aligning two trajectories with dynamic time warping
075 Calibrating pseudotime to real developmental time with monotone regression
076 Estimating a state-transition matrix from compositions over time
077 The telegraph model of bursty transcription: simulate and infer burst parameters
078 Population balance on pseudotime: density, drift and birth–death
079 Metastable macrostates from a cell-state Markov chain
080 Waddington-style landscape from a stochastic two-gene circuit (teach)

## 5. `spatial-methods` (081–100): spatial statistics and tissue structure
081 Ripley's K and L with edge correction and simulation envelopes
082 Pair correlation function for cell-type co-localisation
083 Cross-type K function with a toroidal-shift null
084 Spatially variable genes with a kernel covariance test
085 Spatially variable genes by Gaussian-process likelihood ratio
086 Cellular niches: clustering neighbourhood-composition vectors
087 Spot deconvolution with non-negative least squares
088 Spot deconvolution with a Poisson likelihood and platform effects
089 Ligand–receptor co-expression scores with a label-permutation null
090 Distance-weighted cell–cell communication scores
091 Spatial domains with a Potts-model (HMRF) smoothing of labels
092 Graph-Laplacian smoothing of spatial expression and detecting over-smoothing
093 Imputing unmeasured genes in spatial data from a single-cell reference
094 Placing dissociated cells into a tissue with entropic transport on expression similarity
095 Genes that change with distance to a tissue boundary
096 Detecting the interfaces between spatial domains
097 Square versus hexagonal binning and the modifiable areal unit problem (teach)
098 3D cell density by kernel estimation with bandwidth selection
099 Spatially blocked cross-validation against spatial autocorrelation leakage
100 Cell-type assortativity on a spatial graph

## 6. `generative` (101–120): generative models of cells
101 Negative-binomial maximum likelihood per gene, with a moments start
102 Zero inflation: a likelihood-ratio test of ZINB against NB
103 A count simulator with groups, paths and batch effects
104 Gaussian mixture in PCA space, decoded back to genes
105 Poisson PCA (GLM-PCA) for count data
106 A tiny autoencoder in NumPy with hand-written backprop
107 A tiny variational autoencoder with a negative-binomial decoder
108 Latent arithmetic for conditions, and when it fails (teach)
109 A small affine-coupling normalising flow
110 Conditional flow matching in low dimensions
111 A denoising diffusion model on a 2D toy population
112 Smoothed bootstrap (kernel density) sampling of cells
113 Gaussian-copula simulation of gene–gene dependence
114 Held-out likelihood for comparing count models
115 Mixture density networks for conditional outputs with several modes
116 Hierarchical model of cells within specimens: generating specimen variation
117 Interpolating a generative model across a continuous condition
118 Conditional density by nearest neighbours in condition space
119 Gibbs sampling for a Dirichlet-multinomial composition model
120 Denoising score matching on a toy density

## 7. `perturbation-modelling` (121–140): perturbation screens and effects
121 Assigning guides to cells with a two-component count mixture
122 Separating effects of multiple guides per cell with a linear model
123 Finding cells that escaped a perturbation with a posterior classifier
124 Additive versus epistatic double perturbations: fitting the interaction term
125 Predicting double perturbations from singles: additive and graph-prior baselines
126 E-distance between perturbed populations with a permutation test
127 Linear models on gene embeddings for unseen perturbations
128 Clustering perturbations into shared response programmes
129 Donor-stratified response ratios with uncertainty
130 Comparing fixed and random effects when cohorts disagree
131 Guides as instruments: instrumental-variable estimation of a gene's effect
132 Direct versus indirect targets from a knockdown time course
133 Estimating treatment effects with controls shared across batches (teach)
134 Power of a perturbation screen: cells per perturbation
135 Perturbations that change variability, not the mean
136 In-silico knockouts by propagating through a linear structural equation model
137 Shared latent-shift counterfactuals and when they fail
138 Flagging predicted perturbation responses that leave the data manifold
139 Pathway-footprint activity scores for perturbations
140 Bliss independence and synergy for combination perturbations

## 8. `gene-networks` (141–160): regulatory networks
141 Proportionality versus correlation for compositional expression
142 Partial correlations with Ledoit–Wolf shrinkage
143 Graphical lasso from scratch by coordinate descent
144 Per-target lasso regression for network inference
145 Mutual-information networks with data-processing-inequality pruning
146 Scoring an inferred network against ground truth: AUPR and the random baseline
147 Simulating expression from a regulatory network with Hill-function ODEs
148 Toggle-switch bistability and noise-driven fate choice (teach)
149 Repressilator oscillations and parameter sensitivity (teach)
150 Boolean-network attractors for a toy developmental circuit
151 Feed-forward loop motifs: pulse and delay dynamics (teach)
152 Network motif enrichment against degree-preserving randomisation
153 Co-expression modules with a soft threshold and topological overlap
154 Transcription-factor activity by regression on a prior network
155 Time-lagged dependence along pseudotime for edge direction
156 The PC algorithm skeleton with partial-correlation tests
157 Hub genes: centrality measures and their bootstrap stability
158 Differential co-expression between two cell types
159 Random walk with restart for gene prioritisation
160 Intrinsic versus extrinsic expression noise from dual reporters (teach)

## 9. `developmental-models` (161–180): mechanistic models of development (mostly teach)
161 Morphogen gradients from diffusion and degradation: decay length and scaling (teach)
162 The French flag model and boundary precision under noise (teach)
163 Turing patterns from an activator–inhibitor system in 2D (teach)
164 Clock and wavefront: somite size from clock period and wavefront speed (teach)
165 Notch–Delta lateral inhibition and salt-and-pepper patterns (teach)
166 Cell sorting by differential adhesion in a cellular Potts model (teach)
167 Neutral clonal drift and clone-size distributions (teach)
168 Lineage trees with asymmetric divisions and timed fate commitment
169 Persistent random walks and mean-squared displacement of migrating cells
170 Chemotaxis toward a gradient: a Keller–Segel toy (teach)
171 Nodal–Lefty reaction–diffusion and left–right symmetry breaking (teach)
172 Pattern scaling with tissue size: the expansion–repression model (teach)
173 Hox-like collinearity: sequential activation becoming spatial order (teach)
174 A 2D vertex model of an epithelium (teach)
175 Dose versus duration: temporal integration of morphogen signals (teach)
176 Organ size control by negative feedback on proliferation (teach)
177 Counting periodic structures in a 1D expression profile by Fourier analysis
178 Noise propagation in gene expression cascades (teach)
179 Planar cell polarity by local feedback alignment (teach)
180 Fitting a reaction–diffusion model's parameters to a measured gradient

## 10. `generalization` (181–200): making models transfer
181 Classifier two-sample test for dataset shift
182 Importance weighting for covariate shift with a logistic density ratio
183 Label shift: re-estimating class priors in a new dataset with EM
184 Split-conformal prediction intervals for expression regression
185 Conformal prediction sets for cell-type annotation
186 Class-conditional (Mondrian) conformal coverage
187 CORAL: aligning feature covariances across domains
188 Fine-tuning toward source weights with few target samples
189 How many shared genes do you need to integrate two platforms?
190 Applicability domain: flagging inputs outside the training data
191 Bootstrap ensembles and uncertainty under shift
192 Gaussian-process regression over developmental time with honest uncertainty
193 Multi-task shrinkage across cell types
194 Invariant causal prediction: features whose relation holds across environments
195 Controlled shift sweeps for stress-testing your own model
196 Few-shot annotation with class prototypes
197 Open-set rejection: refusing to label cells of an unseen type
198 Learning curves: fitting and extrapolating performance versus data size
199 Picking a validation set that looks like the target domain
200 Removing features that identify the batch: a domain-classifier screen
