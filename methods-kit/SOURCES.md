# Methods by catalog ID

**001** Library-size scaling; median-of-ratios, Anders & Huber, Genome Biology 2010 (DESeq); pooled deconvolution, Lun, Bach & Marioni, Genome Biology 2016 (scran). This is a minimal NumPy implementation of the idea in each, not the published software (scran also clusters cells first).

**002** Analytic Pearson residuals, Lause, Berens & Kobak, Genome Biology 2021 (building on Hafemeister & Satija, Genome Biology 2019, who used regularised negative-binomial regression). This is a minimal NumPy implementation of the idea in the first paper.

**003** Delta-method variance-stabilising transforms for the negative binomial (as used for count data in DESeq, Anders & Huber, Genome Biology 2010); shifted-log pseudo-count 1/(4 alpha) and transformation comparison, Ahlmann-Eltze & Huber, Nature Methods 2023; Pearson residuals, Lause et al., Genome Biology 2021. This is a teaching comparison, not a reimplementation of those papers' benchmarks.

**004** Mean-binned normalised dispersion, as in Satija et al., Nature Biotechnology 2015 (Seurat); variance of analytic Pearson residuals, Lause, Berens & Kobak, Genome Biology 2021. Minimal NumPy implementations of the ideas, not the published software.

**005** Binomial deviance feature selection and deviance residuals, Townes, Hicks, Aryee & Irizarry, Genome Biology 2019 (multinomial model for scRNA-seq). Minimal NumPy implementation of the idea, not their R package.

**006** Scrublet, Wolock, Lopez & Klein, Cell Systems 2019. A minimal NumPy implementation of the neighbour-fraction idea; it does not reproduce Scrublet's score rescaling or automatic threshold.

**007** Ambient RNA estimation from empty droplets and silent marker genes, as in SoupX, Young & Behjati, GigaScience 2020. This is a minimal NumPy implementation of that idea, not the published software; it uses a simpler thinning step to remove counts.

**008** Knee-point filtering as in the rank plot used by Cell Ranger and DropletUtils (barcodeRanks); empty-droplet test, Lun et al., Genome Biology 2019 (EmptyDrops). A minimal NumPy implementation of the idea, not their software; the ambient profile smoothing and the Dirichlet concentration fit are simpler.

**009** Marker-based cell-cycle scoring with expression-matched control genes follows Tirosh et al., Science (2016).

**010** Covariate regression of expression as offered in Seurat's scaling step (Satija et al., Nature Biotechnology 2015); the algebra is the Frisch–Waugh–Lovell theorem (Frisch & Waugh, Econometrica 1933; Lovell, JASA 1963). The related danger of correcting with an unbalanced design is discussed by Nygaard, Rødland & Hovig, Biostatistics 2016. This is a minimal NumPy illustration, not any package's code.

**011** Markov affinity-based graph imputation of cells (MAGIC), van Dijk et al., Cell 2018. The diffusion operator follows diffusion maps (Coifman & Lafon, Applied and Computational Harmonic Analysis 2006). This is a minimal NumPy implementation of the idea in MAGIC, not the published software.

**012** Depth bias of log-transformed normalised counts, Lun, bioRxiv 2018 ("Overcoming systematic errors caused by log-transformation of normalized single-cell RNA sequencing data"); binomial thinning of count data as a tool, Gerard, BMC Bioinformatics 2020; downsampling libraries to equal depth is also offered when combining runs in 10x Genomics' Cell Ranger (`aggr`). This is a minimal NumPy implementation of the idea, not any of those tools.

**013** ComBat parametric empirical Bayes, Johnson, Li & Rabinovic, Biostatistics (2007).

**014** MNN correction, Haghverdi, Lun, Morgan & Marioni, Nature Biotechnology 2018 (implemented in the batchelor package as `mnnCorrect`/`fastMNN`). This is a minimal NumPy implementation of the idea, not the published software (no PCA-space projection, orthogonalisation or multi-batch merge order).

**015** Harmony, Korsunsky et al., Nature Methods 2019. This is a minimal NumPy implementation of the idea, not the published software (no convergence on the full objective, no per-batch sigma or theta, simpler initialisation).

**016** kBET, Büttner, Miao, Wolf, Teichmann & Theis, Nature Methods 2019; LISI (iLISI/cLISI), Korsunsky et al., Nature Methods 2019 (the Harmony paper). Minimal NumPy implementations of the ideas, not the published packages (kBET's automatic choice of k and its subsampling defaults are not reproduced).

**017** Implicit centering is a rank-one operator identity. Randomized subspace iteration follows Halko, Martinsson & Tropp, SIAM Review (2011).

**018** Standardising variables before PCA, Jolliffe, *Principal Component Analysis*, Springer 2002; scaling with a maximum value as in Seurat (Satija et al., Nature Biotechnology 2015) and Scanpy's `pp.scale(max_value=...)` (Wolf, Angerer & Theis, Genome Biology 2018); the bound on a standardised value is Samuelson's inequality (Samuelson, JASA 1968). This is a teaching demonstration, not a reimplementation of either package.

**019** Dividing imaging counts by cell volume, as in MERFISH analyses such as Moffitt et al., Science 2018; mRNA numbers scaling with cell volume, Padovan-Merhar et al., Molecular Cell 2015; the attenuation of a slope fitted on a noisy regressor is classical regression dilution (e.g. Fuller, *Measurement Error Models*, Wiley 1987). This is a minimal NumPy illustration of the idea, not the processing pipeline of any of these papers.

**020** The nonnegative mixture fit uses accelerated projected gradient following Beck & Teboulle, SIAM Journal on Imaging Sciences (2009).

**021** randomised range finder and randomised SVD; Halko, Martinsson & Tropp, SIAM Review 2011. A minimal NumPy implementation of the idea in that paper.

**022** parallel analysis, Horn, Psychometrika 1965; Marchenko–Pastur law, Marchenko & Pastur, Mathematics of the USSR-Sbornik 1967; spiked-covariance detection threshold, Baik, Ben Arous & Péché, Annals of Probability 2005. A minimal NumPy implementation of these ideas.

**023** random-projection trees as a space-partitioning idea, Dasgupta & Freund, STOC 2008; the forest-of-trees approximate-neighbour recipe used by libraries such as Annoy and by the NN-descent initialisation in UMAP. A minimal NumPy implementation of the idea, not of those libraries.

**024** SNN graph weighting; Jarvis & Patrick, IEEE Transactions on Computers 1973 (shared-neighbour similarity); used for single-cell clustering with Jaccard weights in PhenoGraph, Levine et al., Cell 2015. A minimal NumPy implementation of the idea.

**025** diffusion maps; Coifman & Lafon, Applied and Computational Harmonic Analysis 2006. Use for single-cell trajectories and pseudotime: Haghverdi, Buettner & Theis, Bioinformatics 2015 (diffusion maps for single-cell data). A minimal NumPy implementation of the idea.

**026** Laplacian eigenmaps; Belkin & Niyogi, Neural Computation 2003. A minimal NumPy implementation of the idea. Spectral embedding of a kNN graph is the default initialisation of UMAP.

**027** classical scaling, Torgerson, Psychometrika 1952 (and Gower, Biometrika 1966); stress majorisation (SMACOF), de Leeuw, 1977, with the Guttman transform. A minimal NumPy implementation of these ideas.

**028** t-SNE; van der Maaten & Hinton, Journal of Machine Learning Research 2008. Learning-rate guidance of n / exaggeration: Belkina et al., Nature Communications 2019. A minimal NumPy implementation of the idea in the first paper, without the Barnes-Hut or FFT approximations.

**029** The attractive and repulsive force law follows Fruchterman & Reingold, Software: Practice and Experience (1991).

**030** trustworthiness and continuity; Venna & Kaski, ICANN 2001 (and Venna & Kaski, Neural Networks 2006). The co-ranking matrix view is from Lee & Verleysen, Neurocomputing 2009. A minimal NumPy implementation of these definitions.

**031** t-SNE; van der Maaten & Hinton, Journal of Machine Learning Research 2008. The pitfalls shown here are discussed in Wattenberg, Viégas & Johnson, Distill 2016 ("How to use t-SNE effectively") and, for single-cell data, in Chari & Pachter, PLoS Computational Biology 2023. This item is a minimal NumPy demonstration of those points, not a reproduction of either paper's analyses.

**032** PHATE follows Moon et al., Nature Biotechnology (2019). This teaching version uses a dense adaptive kernel and metric scaling.

**033** NMF with multiplicative updates; Lee & Seung, Nature 1999 and NeurIPS 2001. Choosing k by consensus over restarts: Brunet et al., PNAS 2004; dispersion coefficient: Kim & Park, Bioinformatics 2007; clustering programmes across restarts for stability: Kotliar et al., eLife 2019 (cNMF). A minimal NumPy implementation of these ideas, not the published software.

**034** FastICA; Hyvärinen, IEEE Transactions on Neural Networks 1999 (fixed-point algorithm and the log-cosh contrast); Hyvärinen & Oja, Neural Networks 2000 (review). ICA of expression data with genes as samples: Lee & Batzoglou, Genome Biology 2003. A minimal NumPy implementation of the idea in these papers.

**035** factor analysis fitted by EM; Rubin & Thayer, Psychometrika 1982. Probabilistic PCA and its closed-form solution; Tipping & Bishop, Journal of the Royal Statistical Society B 1999. A minimal NumPy implementation of these ideas.

**036** canonical correlation analysis, Hotelling, Biometrika 1936. Diagonal CCA on shared genes for single-cell integration: Butler et al., Nature Biotechnology 2018. A minimal NumPy implementation of these ideas, without the neighbour-matching and correction steps that follow CCA in published integration pipelines.

**037** kernel principal component analysis; Schölkopf, Smola & Müller, Neural Computation 1998. A minimal NumPy implementation of the method in that paper.

**038** Levina & Bickel, Advances in Neural Information Processing Systems (2004), and TwoNN from Facco et al., Scientific Reports (2017).

**039** Tenenbaum, de Silva & Langford, Science (2000), with a dense graph and classical metric scaling.

**040** Grid-based coverage inspired by geometric sketching in Hie et al., Cell Systems (2019). The example uses fixed-width boxes.

**041** Louvain community detection, Blondel et al., Journal of Statistical Mechanics 2008. The modularity resolution limit was formalised by Fortunato & Barthélemy, PNAS 2007. This example implements the core ideas in NumPy.

**042** Leiden, Traag, Waltman & van Eck, Scientific Reports 2019. This example implements the core ideas in NumPy.

**043** Subsampling for clustering stability, Ben-Hur, Elisseeff & Guyon, Pacific Symposium on Biocomputing 2002. This example implements the core ideas in NumPy.

**044** Normalised graph-Laplacian clustering, Ng, Jordan & Weiss, NeurIPS 2001. This example implements the core ideas in NumPy.

**045** Mixture fitting by EM, Dempster, Laird & Rubin, JRSS B 1977. BIC, Schwarz, Annals of Statistics 1978. This example implements the core ideas in NumPy.

**046** Consensus clustering, Monti et al., Machine Learning 2003. Proportion of ambiguous clustering, Şenbabaoğlu et al., Scientific Reports 2014. This example implements the core ideas in NumPy.

**047** Adjusted Rand index, Hubert & Arabie, Journal of Classification 1985. Adjusted mutual information, Vinh, Epps & Bailey, JMLR 2010. This example implements the core ideas in NumPy.

**048** The rank interpretation of AUROC follows Mann & Whitney, Annals of Mathematical Statistics 1947. Unequal-variance t statistics follow Welch, Biometrika 1947. This example implements the core ideas in NumPy.

**049** Inference after clustering for single-cell measurements, Zhang, Kamath & Tse, Cell Systems 2019. This example implements the core ideas in NumPy.

**050** Count splitting, Neufeld et al., Biostatistics 2024. Data thinning, Neufeld, Dharamshi, Gao & Witten, JMLR 2024. This example implements the core ideas in NumPy.

**051** Nearest-neighbour classification, Cover & Hart, IEEE Transactions on Information Theory 1967. Classification with rejection, Chow, IEEE Transactions on Information Theory 1970. This example implements the core ideas in NumPy.

**052** Reference correlation and fine-tuning, Aran et al., Nature Immunology 2019 (SingleR). This example implements the core ideas in NumPy.

**053** Hierarchical reference classification, Lin et al., Molecular Systems Biology 2020 (scClassify). This example implements the core ideas in NumPy.

**054** Local outlier factor, Breunig et al., ACM SIGMOD 2000. This example implements the core ideas in NumPy.

**055** SigClust, Liu et al., JASA 2008. This example implements the core ideas in NumPy.

**056** Neighbourhood differential abundance, Dann et al., Nature Biotechnology 2022 (Milo). Spatial FDR weighting, Lun, Richard & Marioni, Nature Methods 2017. This example implements the core ideas in NumPy.

**057** Metacells, Baran et al., Genome Biology 2019. This example implements the core ideas in NumPy.

**058** Hierarchical linkage updates, Lance & Williams, The Computer Journal 1967. This example implements the core ideas in NumPy.

**059** Gap statistic, Tibshirani, Walther & Hastie, JRSS B 2001. This example implements the core ideas in NumPy.

**060** Shannon entropy, Shannon, Bell System Technical Journal 1948. The soft assignments use Gaussian class likelihoods with equal priors. This example implements the core ideas in NumPy.

**061** Diffusion pseudotime; Haghverdi, Büttner, Wolf, Buettner & Theis, Nature Methods 2016, building on diffusion maps (Coifman & Lafon 2006) and the adaptive kernel of Haghverdi et al., Bioinformatics 2015. This is a minimal NumPy implementation of the idea, not the published software.

**062** Principal curves; Hastie & Stuetzle, Journal of the American Statistical Association 1989. A minimal NumPy implementation of the idea (local-linear smoother, polyline projection), not the published software.

**063** Shortest-path tree and tip detection on kNN graphs, as used in trajectory-inference tools; the branch rule here is in the spirit of the geodesic branching of Haghverdi et al., Nature Methods 2016, and of graph-based trajectory methods such as Monocle and Slingshot. A minimal NumPy implementation of the idea, not a reimplementation of any of them.

**064** RNA velocity, steady-state model; La Manno et al., Nature 2018. A minimal NumPy implementation of the idea (extreme-quantile line fit with optional offset), not the published software.

**065** RNA velocity, dynamical model; Bergen, Lange, Peidli, Wolf & Theis, Nature Biotechnology 2020 (scVelo). A minimal NumPy implementation of the idea (profile fit over latent time with `beta` fixed to 1), not the published software or its EM algorithm.

**066** Velocity projection onto embeddings by cosine transition probabilities, as introduced in La Manno et al., Nature 2018 and used in scVelo (Bergen et al., Nature Biotechnology 2020); kNN smoothing of velocity as in those tools. A minimal NumPy implementation of the idea, not the published software.

**067** Absorption probabilities of finite Markov chains (fundamental matrix; Kemeny & Snell, *Finite Markov Chains*, 1960). Used for cell fate in Palantir (Setty et al., Nature Biotechnology 2019) and CellRank (Lange et al., Nature Methods 2022). This is a minimal NumPy implementation of the idea, not either published package.

**068** Entropic unbalanced optimal transport and its scaling algorithm, Chizat, Peyré, Schmitzer & Vialard, Mathematics of Computation 2018; applied to developmental time courses with growth in Waddington-OT, Schiebinger et al., Cell 2019. This is a minimal NumPy implementation of the idea, not the published software.

**069** Signature scoring with expression-matched control genes, Tirosh et al., Science 2016 (the scheme behind Seurat's AddModuleScore and scanpy's score_genes); signature-derived birth and death rates as a growth prior for transport, Schiebinger et al., Cell 2019. This is a minimal NumPy implementation of the idea, not the published software.

**070** Clonal fate bias from barcodes sampled across time points, Weinreb, Rodriguez-Fraticelli, Camargo & Klein, Science 2020 (LARRY); the beta-binomial empirical-Bayes estimate is standard (e.g. Efron, *Large-Scale Inference*, 2010); multiple testing by Benjamini & Hochberg, JRSS B 1995. This is a minimal NumPy implementation of the idea, not the published analysis.

**071** Neighbour joining, Saitou & Nei, Molecular Biology and Evolution 1987. Tree comparison, Robinson & Foulds, Mathematical Biosciences 1981. This example implements the core ideas in NumPy.

**072** Circular latent coordinates for cell-cycle expression, Liang et al., Nature Communications 2020 (Cyclum). This implementation uses a direct trigonometric projection of paired programme scores. This example implements the core ideas in NumPy.

**073** Spline-based trajectory expression analysis, Van den Berge et al., Nature Communications 2020 (tradeSeq). This example implements the core ideas in NumPy.

**074** Dynamic time warping, Sakoe & Chiba, IEEE Transactions on Acoustics, Speech, and Signal Processing 1978. Single-cell trajectory alignment, Alpert et al., Cell Systems 2018. This example implements the core ideas in NumPy.

**075** Pool-adjacent-violators isotonic regression, Ayer et al., Annals of Mathematical Statistics 1955. This example implements the core ideas in NumPy.

**076** Aggregate transition estimation, Kalbfleisch & Lawless, Canadian Journal of Statistics 1984. Simplex projection follows Duchi et al., ICML 2008. This example implements the core ideas in NumPy.

**077** Markovian gene-product synthesis, Peccoud & Ycart, Theoretical Population Biology 1995. This example implements the core ideas in NumPy.

**078** Population-balance analysis for snapshot data, Weinreb et al., PNAS 2018. The numerical step is the conservative first-order finite-volume upwind method. This example implements the core ideas in NumPy.

**079** Perron cluster analysis, Deuflhard & Weber, Linear Algebra and its Applications 2005. Cell-state transition aggregation, Lange et al., Nature Methods 2022 (CellRank). This example implements the core ideas in NumPy.

**080** Waddington’s developmental landscape, The Strategy of the Genes, 1957. Potential landscapes of regulatory dynamics, Ferrell, Current Biology 2012. This example implements the core ideas in NumPy.

**081** K function and isotropic edge correction, Ripley, Journal of Applied Probability 1976 and J. Royal Statistical Society B 1977; L function, Besag 1977 (discussion of Ripley 1977); Monte Carlo tests, Besag & Diggle, Applied Statistics 1977. Thomas cluster process, Thomas, Biometrika 1949. This is a minimal NumPy implementation of these ideas, not a port of spatstat.

**082** Pair correlation function and its kernel estimator, as described in Stoyan & Stoyan, *Fractals, Random Shapes and Point Fields* (Wiley 1994) and Illian, Penttinen, Stoyan & Stoyan, *Statistical Analysis and Modelling of Spatial Point Patterns* (Wiley 2008); Ripley's isotropic edge correction (Ripley 1977). A minimal NumPy implementation of the idea.

**083** Cross-type K function and the toroidal-shift test of independence, Lotwick & Silverman, J. Royal Statistical Society B 1982; see also Diggle, *Statistical Analysis of Spatial and Spatio-Temporal Point Patterns* (CRC 2013). A minimal NumPy implementation of the idea.

**084** Kernel variance-component score test, as in SKAT (Wu et al., American Journal of Human Genetics 2011) and applied to spatial genes in SPARK (Sun, Zhu & Zhou, Nature Methods 2020); weighted chi-square tail by Imhof, Biometrika 1961; Cauchy combination, Liu & Xie, JASA 2020. A minimal NumPy implementation of the idea in SPARK, with Gaussian (not count) noise.

**085** Gaussian-process test for spatially variable genes, SpatialDE (Svensson, Teichmann & Stegle, Nature Methods 2018); boundary-mixture null for a variance component, Self & Liang, JASA 1987. A minimal NumPy implementation of the idea in SpatialDE.

**086** Neighbourhood-composition clustering ("cellular neighbourhoods"), Goltsev et al., Cell 2018 and Schürch et al., Cell 2020; k-means++ seeding, Arthur & Vassilvitskii, SODA 2007; silhouette, Rousseeuw, J. Computational and Applied Mathematics 1987; adjusted Rand index, Hubert & Arabie, J. Classification 1985. A minimal NumPy implementation of the idea.

**087** NNLS active-set algorithm, Lawson & Hanson, *Solving Least Squares Problems* (Prentice-Hall 1974); NNLS as a baseline for expression deconvolution, e.g. Abbas et al., PLoS ONE 2009 (bulk tissue). A minimal NumPy implementation of the idea, not a port of any deconvolution package.

**088** Poisson spot model with a per-gene platform effect, the idea behind RCTD (Cable et al., Nature Biotechnology 2022; RCTD also models lognormal overdispersion and restricts the types per spot) and related to cell2location (Kleshchevnikov et al., Nature Biotechnology 2022); EM for mixture weights, Dempster, Laird & Rubin, JRSS-B 1977. A minimal NumPy implementation of the idea.

**089** Ligand–receptor scoring with a cell-type label permutation, CellPhoneDB (Vento-Tormo et al., Nature 2018; Efremova et al., Nature Protocols 2020), also available in squidpy (Palla et al., Nature Methods 2022); restricting scores to spatial neighbours as in Giotto (Dries et al., Genome Biology 2021). A minimal NumPy implementation of these ideas, without a curated interaction database.

**090** Spatial proximity in transcript-based communication analysis, Dries et al., Genome Biology 2021, and Cang et al., Nature Methods 2023. This example uses an exponential weighting rule and profile least squares.

**091** Fixed-neighbour Gibbs image models, Besag, JRSS B 1986. Spatial transcriptomic domains with HMRFs, Zhu et al., Nature Biotechnology 2018. This example implements fixed unary costs and iterated conditional modes.

**092** Graph Laplacian regularisation, Belkin, Niyogi & Sindhwani, JMLR 2006. This example implements a quadratic objective on a spatial graph.

**093** Reference-based transcript prediction, Abdelaal et al., Genome Research 2020. This example implements Gaussian-weighted nearest-neighbour regression in a shared expression space.

**094** Entropic optimal transport, Cuturi, NeurIPS 2013. Expression-guided cell placement, Biancalani et al., Nature Methods 2021. This example solves a balanced transport problem with a fixed expression cost.

**095** Partial regression by residualisation, Frisch & Waugh, Econometrica 1933. Permutation inference with exchangeability blocks, Winkler et al., NeuroImage 2014. This example uses nearest polyline segments and a specimen fixed-effect model.

**096** Digital boundary geometry and topology, Rosenfeld, JACM 1970. This example sums shared pixel faces on a rectangular grid.

**097** The modifiable areal unit problem, Openshaw, Concepts and Techniques in Modern Geography 1984. This toy experiment implements two equal-area tessellations.

**098** Multivariate kernel density, Parzen, Annals of Mathematical Statistics 1962. Likelihood cross-validation for smoothing, Duin, IEEE Transactions on Computers 1976.

**099** Cross-validation for indexed data, Burman, Chow & Nolan, Biometrika 1994. Spatial validation strategies, Roberts et al., Ecography 2017.

**100** Categorical assortativity on networks, Newman, Physical Review Letters 2002. Spatial neighbourhood enrichment by label permutation, Palla et al., Nature Methods 2022.

**101** Negative-binomial gene-wise dispersion estimation as used in count-based expression models (for example Robinson & Smyth, Bioinformatics 2007; Anders & Huber, Genome Biology 2010). This is a minimal NumPy implementation of the idea, not a copy of any of those packages.

**102** Zero-inflated count models (Lambert, Technometrics 1992) and the likelihood-ratio test for a parameter on the boundary (Self & Liang, JASA 1987). This is a minimal NumPy implementation of those ideas; it is not the model of any single-cell package.

**103** Gamma-Poisson (negative-binomial) count simulators in the style of Splatter (Zappia, Phipson & Oshlack, Genome Biology 2017). This is a minimal NumPy sketch of that idea with far fewer features.

**104** Gaussian mixture models fitted by EM (Dempster, Laird & Rubin, Journal of the Royal Statistical Society B 1977) on principal components (Pearson 1901; Hotelling 1933). This is a minimal NumPy implementation of the classical recipe, not a copy of any package.

**105** Generalised PCA for exponential-family data (Collins, Dasgupta & Schapire, NIPS 2001) applied to single-cell counts as GLM-PCA (Townes, Hicks, Aryee & Irizarry, Genome Biology 2019). This is a minimal NumPy implementation of the Poisson case, not the published software.

**106** Autoencoders as nonlinear dimension reduction (Hinton & Salakhutdinov, Science 2006; the earlier linear-case link to PCA is Baldi & Hornik, Neural Networks 1989). This is a minimal NumPy implementation of the idea, not a copy of any single-cell autoencoder package.

**107** Variational autoencoders (Kingma & Welling, ICLR 2014) with a negative-binomial likelihood for single-cell counts, as in scVI (Lopez et al., Nature Methods 2018). This is a minimal NumPy implementation of those ideas; it has no batch covariates or library-size model, and is not equivalent to scVI.

**108** Vector arithmetic in the latent space of generative models (for example Radford, Metz & Chintala, ICLR 2016), used for perturbation prediction in single-cell autoencoders such as scGen (Lotfollahi, Wolf & Theis, Nature Methods 2019). This is a minimal NumPy illustration of the idea, not scGen.

**109** Normalising flows with affine coupling layers: NICE (Dinh, Krueger & Bengio, 2014, arXiv) and RealNVP (Dinh, Sohl-Dickstein & Bengio, ICLR 2017). This is a minimal NumPy implementation of the idea, with a bounded scale and no batch-norm layers.

**110** Flow matching (Lipman, Chen, Ben-Hamu, Nickel & Le, ICLR 2023); the closely related rectified flow (Liu, Gong & Liu, ICLR 2023); conditional flow matching with minibatch couplings (Tong et al., TMLR 2024). This is a minimal NumPy implementation of the basic conditional flow matching objective with independent couplings.

**111** Diffusion probabilistic models (Sohl-Dickstein, Weiss, Maheswaranathan & Ganguli, ICML 2015) and denoising diffusion probabilistic models with the noise-prediction loss (Ho, Jain & Abbeel, NeurIPS 2020). This is a minimal NumPy implementation of the DDPM training and sampling algorithms, with an MLP in place of a U-Net.

**112** The bootstrap (Efron, Annals of Statistics 1979); the smoothed bootstrap and its variance correction (Silverman & Young, Biometrika 1987); kernel density estimation and the normal-reference bandwidth rule (Silverman, *Density Estimation for Statistics and Data Analysis*, Chapman & Hall 1986). This is a minimal NumPy implementation of these ideas.

**113** Copulas and the split of a joint distribution into marginals plus a copula (Sklar, 1959, Publications de l'Institut de Statistique de l'Université de Paris); Gaussian-copula simulation of single-cell counts as in scDesign2 (Sun, Song, Li & Li, Genome Biology 2021). This is a minimal NumPy implementation of the idea, with moment-fitted NB marginals and a single cell population.

**114** Dempster, Laird & Rubin, Journal of the Royal Statistical Society Series B, 1977, for EM. Stone, Journal of the Royal Statistical Society Series B, 1974, for cross-validatory assessment.

**115** Bishop, Aston University technical report, 1994, introduced mixture density networks. This example uses linear output heads, with latent assignments fitted by EM.

**116** Fisher, Statistical Methods for Research Workers, 1925, for analysis of variance. Searle, Casella & McCulloch, Variance Components, 1992.

**117** Gelbrich, Mathematische Nachrichten, 1990, derived the Gaussian Wasserstein distance. McCann, Advances in Mathematics, 1997, introduced displacement interpolation.

**118** Rosenblatt, Annals of Mathematical Statistics, 1956, for kernel density estimation. Hyndman, Bashtannyk & Grunwald, Journal of Computational and Graphical Statistics, 1996, for conditional density displays.

**119** Mosimann, Biometrika, 1962, described the compound multinomial distribution. Gelfand & Smith, Journal of the American Statistical Association, 1990, developed Gibbs sampling applications.

**120** Vincent, Neural Computation, 2011, connected denoising and score matching. Song & Ermon, NeurIPS, 2019, used noise-conditional scores and annealed Langevin dynamics.

**121** a minimal NumPy implementation of count-mixture guide calling, in the spirit of the guide-assignment steps used in Perturb-seq pipelines (Dixit et al., Cell 2016; Norman et al., Science 2019). It is not a copy of any published software.

**122** linear-model deconvolution of multiple perturbations per cell, as used for high-MOI Perturb-seq (Dixit et al., Cell 2016). This is a minimal NumPy least-squares version, not their pipeline.

**123** a minimal NumPy implementation of the idea behind Mixscape (Papalexi et al., Nature Genetics 2021): nearest-control-neighbour signatures and a mixture to separate perturbed from non-perturbed guide-carrying cells. It does not reproduce the published software.

**124** a minimal NumPy implementation of the per-pair regression used to characterise genetic interactions in combinatorial Perturb-seq (Norman et al., Science 2019). It is not their full analysis.

**125** additive and prior-graph baselines for double-perturbation prediction, in the spirit of GEARS (Roohani et al., Nature Biotechnology 2023), which uses a gene-gene graph prior, and of the benchmark by Ahlmann-Eltze, Huber and Anders that found additive baselines hard to beat. This is a minimal smoothing baseline, not GEARS.

**126** energy distance (Szekely and Rizzo, 2004-2013) and its use as a perturbation-strength measure with a permutation test in scPerturb (Peidli et al., Nature Methods 2024); a minimal NumPy implementation of the statistic, not their package.

**127** the linear low-rank baseline model for unseen perturbations discussed in Ahlmann-Eltze, Huber and Anders (2024-2025), a benchmark of deep-learning perturbation predictors against simple linear models. This is a minimal NumPy version, not their code.

**128** hierarchical clustering of perturbation effect profiles by correlation, as used to group genes into functional modules in genome-scale and combinatorial Perturb-seq (Replogle et al., Cell 2022; Norman et al., Science 2019); average linkage is Sokal and Michener's UPGMA (1958). A minimal NumPy version, not their pipeline.

**129** Hedges, Gurevitch & Curtis, Ecology, 1999, discuss log response ratios. Efron & Tibshirani, An Introduction to the Bootstrap, 1993, describes resampling independent units.

**130** DerSimonian & Laird, Controlled Clinical Trials, 1986, introduced the method-of-moments variance estimate. Higgins & Thompson, Statistics in Medicine, 2002, developed I².

**131** instrumental variables and two-stage least squares (Angrist and Imbens, Journal of the American Statistical Association 1995 and 1996, for the causal interpretation), applied to perturbation screens by analogy with Mendelian randomisation. A minimal NumPy implementation for one scalar exposure.

**132** onset-latency ordering of responses in time-resolved perturbation experiments with a first-order response model; this is a general idea used with inducible degron and CRISPRi time courses, not tied to one paper. A minimal NumPy illustration.

**133** Fisher, The Design of Experiments, 1935, developed blocking. Frisch & Waugh, Econometrica, 1933, described partial regression for a fixed-effect adjustment.

**134** the standard two-sample sample-size formula for a Wald test (e.g. Cohen, Statistical Power Analysis for the Behavioral Sciences, 1988), with the negative-binomial (gamma-Poisson) variance commonly used for single-cell counts. A minimal NumPy implementation, not a published screen-design tool.

**135** the Brown-Forsythe test for equality of variances (Brown & Forsythe, Journal of the American Statistical Association 1974); the negative-binomial dispersion as a measure of cell-to-cell variability beyond Poisson noise, as in differential-variability analyses of single-cell data (e.g. Eling et al., Cell Systems 2018, BASiCS). This is a minimal moment-based NumPy test, not BASiCS.

**136** linear structural equation models and path analysis (Wright, Journal of Agricultural Research 1921) with the intervention (do) operator (Pearl, Causality, 2000; 2nd ed. 2009). Linear SEMs underlie many causal network methods for expression data. A minimal NumPy implementation with a known graph.

**137** latent-space vector arithmetic for perturbation response, as introduced by scGen (Lotfollahi, Wolf & Theis, Nature Methods 2019), which uses a variational autoencoder. This is a minimal NumPy version with a PCA encoder, not scGen.

**138** Jackson & Mudholkar, Technometrics, 1979, developed residual diagnostics for PCA. This example pairs a reconstruction residual with local neighbour distance.

**139** Schubert et al., Nature Communications, 2018, developed pathway responsive genes for activity inference (PROGENy). This example uses the idea of signed footprints with a simple permutation diagnostic.

**140** Bliss, Annals of Applied Biology, 1939, introduced the independent-action model.

**141** Proportionality as a measure of association for relative data; Lovell et al., "Proportionality: a valid alternative to correlation for relative data", PLoS Computational Biology 2015, and the rho_p form of Quinn et al., Scientific Reports 2017. The clr transform is from Aitchison's work on compositional data (1986). This is a minimal NumPy implementation of the idea, not of the published package.

**142** Ledoit & Wolf, "A well-conditioned estimator for large-dimensional covariance matrices", Journal of Multivariate Analysis 2004. Partial correlation networks are the standard Gaussian graphical model idea. This is a minimal NumPy implementation of that shrinkage formula, not of any published package.

**143** Friedman, Hastie & Tibshirani, "Sparse inverse covariance estimation with the graphical lasso", Biostatistics 2008; the penalised Gaussian likelihood formulation also appears in Banerjee, El Ghaoui & d'Aspremont (2008). A minimal NumPy implementation of the idea, not of the published glasso software.

**144** Neighbourhood selection by lasso, Meinshausen & Bühlmann, Annals of Statistics 2006; stability selection, Meinshausen & Bühlmann, Journal of the Royal Statistical Society B 2010. The one-regression-per-target scheme is also the idea behind tree-based GENIE3 (Huynh-Thu et al., PLoS ONE 2010). A minimal NumPy implementation of the lasso version.

**145** ARACNE, Margolin et al., BMC Bioinformatics 2006 (relevance networks: Butte & Kohane, Pacific Symposium on Biocomputing 2000). This is a minimal NumPy implementation of the idea with simpler MI estimators than the original kernel estimator.

**146** Precision-recall evaluation of network inference follows common practice in benchmark studies of network inference (for example Marbach et al., Nature Methods 2012) and the interpolation caveats of Davis & Goadrich, ICML 2006. The exact random-ranking expectation is given under How it works; this is a plain NumPy implementation.

**147** Hill-type dynamical models of gene regulation, as in Alon, "An Introduction to Systems Biology" (Chapman & Hall/CRC, 2006); the Hill equation is from A. V. Hill (1910). A minimal NumPy implementation of that modelling idea.

**148** The genetic toggle switch, Gardner, Cantor & Collins, Nature 2000. The symmetric analysis follows the usual dimensionless two-gene model; this is a minimal NumPy implementation of that model, not of the published circuit.

**149** The repressilator, Elowitz & Leibler, Nature 2000. This item uses a simplified protein-only, dimensionless version of their model (their model also tracks mRNA); it is a minimal NumPy implementation of the idea, not of the published circuit.

**150** Random Boolean network models of gene regulation, Kauffman, Journal of Theoretical Biology 1969; asynchronous logical models, Thomas, Journal of Theoretical Biology 1973. A minimal NumPy implementation of those ideas.

**151** The feed-forward loop network motif and its functions, Mangan & Alon, PNAS 2003 (see also Shen-Orr, Milo, Mangan & Alon, Nature Genetics 2002). A minimal NumPy implementation of the logic-approximation model used there.

**152** Network motifs, Milo, Shen-Orr, Itzkovitz, Kashtan, Chklovskii & Alon, Science 2002; degree-preserving edge-swap randomisation, Maslov & Sneppen, Science 2002. A minimal NumPy implementation of those ideas.

**153** Zhang & Horvath, Statistical Applications in Genetics and Molecular Biology, 2005, described weighted gene co-expression network analysis and soft thresholding.

**154** Hoerl & Kennard, Technometrics, 1970, introduced ridge regression. Garcia-Alonso et al., Genome Research, 2019, benchmarked activity inference using regulons.

**155** Granger, Econometrica, 1969, formalized a directional test based on gains in prediction from historical observations.

**156** Spirtes, Glymour & Scheines, Causation, Prediction, and Search, 1993, introduced the PC framework. Colombo & Maathuis, Journal of Machine Learning Research, 2014, described the order-independent skeleton variant.

**157** Bonacich, Journal of Mathematical Sociology, 1972, described eigenvector centrality. Efron, Annals of Statistics, 1979, introduced the bootstrap.

**158** Fisher, Biometrika, 1921, developed the correlation transform. Benjamini & Hochberg, Journal of the Royal Statistical Society Series B, 1995, developed the false discovery rate procedure.

**159** Page et al., Stanford InfoLab technical report, 1999, described PageRank with teleportation. Köhler et al., American Journal of Human Genetics, 2008, used network walks for gene prioritization.

**160** Elowitz, Levine, Siggia & Swain, Science, 2002, introduced the dual-reporter decomposition of expression noise.

**161** Source–diffusion–degradation gradient (the "synthesis, diffusion, degradation" model) as a quantitative form of positional information; Wolpert, Journal of Theoretical Biology, 1969 (positional information) and Crick, Nature, 1970 (diffusion in embryogenesis). This is a minimal NumPy implementation of the standard model, not of any specific published software.

**162** The French flag model of positional information; Wolpert, Journal of Theoretical Biology, 1969. Precision of read-out of an exponential gradient is discussed in, for example, Gregor, Tank, Wieschaus and Bialek, Cell, 2007 (Bicoid) — this item is a minimal NumPy toy and does not reproduce that analysis.

**163** Turing, Philosophical Transactions of the Royal Society B, 1952 (the chemical basis of morphogenesis); activator–inhibitor formulation by Gierer and Meinhardt, Kybernetik, 1972. The reaction terms are the Schnakenberg kinetics (Schnakenberg, Journal of Theoretical Biology, 1979), a common textbook example. This is a minimal NumPy implementation of the idea, not of any published code.

**164** The clock and wavefront model; Cooke and Zeeman, Journal of Theoretical Biology, 1976. The oscillator itself was found later (for example Palmeirim et al., Cell, 1997, cyclic gene expression in chick presomitic mesoderm). This is a minimal NumPy toy of the idea, not a model of a gene network.

**165** Collier, Monk, Maini and Lewis, Journal of Theoretical Biology, 1996, "Pattern formation by lateral inhibition with feedback". This is a minimal NumPy implementation of the idea in that model, not of any published code.

**166** The cellular Potts model follows Graner & Glazier, Physical Review Letters (1992), and Glazier & Graner, Physical Review E (1993).

**167** Neutral drift of equipotent progenitors in clonal lineage tracing; Clayton et al., Nature 2007 (epidermis, single-progenitor model); Lopez-Garcia et al., Science 2010 and Snippert et al., Cell 2010 (intestinal crypt stem cells); reviewed by Klein & Simons, Development 2011. The Moran process is from Moran, Proceedings of the Cambridge Philosophical Society, 1958. This is a minimal NumPy implementation of the ideas, not of any published software.

**168** Galton–Watson branching process calculations follow Harris, The Theory of Branching Processes (Springer, 1963). Developmental lineage interpretation follows Kretzschmar & Watt, Cell (2012).

**169** Correlated random walks following Kareiva & Shigesada, Oecologia (1983).

**170** Keller & Segel, Journal of Theoretical Biology (1971), reduced to a periodic one-dimensional teaching model.

**171** Nakamura et al., Developmental Cell (2006), demonstrated how self-enhancement and lateral inhibition can produce asymmetric Nodal activity. This is a phenomenological two-field model.

**172** Expansion–repression integral feedback; Ben-Zvi and Barkai, PNAS 2010, motivated by BMP gradient scaling in Xenopus embryos (Ben-Zvi, Shilo, Fainsod and Barkai, Nature 2008). This is a minimal NumPy implementation of the idea, with illustrative parameters.

**173** Temporal-to-spatial Hox collinearity is motivated by Iimura & Pourquié, Nature (2006). This model freezes activation state at growth-zone exit.

**174** Farhadifar et al., Current Biology (2007), simplified to a target-area and target-perimeter energy on fixed connectivity.

**175** A minimal first-order temporal response motivated by work on morphogen dynamics in Dessaud et al., Nature (2007).

**176** A Hill-feedback growth law for a population, motivated by the organ-size control discussion in Conlon & Raff, Cell (1999).

**177** Discrete Fourier analysis computed by the FFT, as in Cooley & Tukey, Mathematics of Computation (1965). The optional taper is a Hann window.

**178** Linear noise propagation in biochemical networks as in Paulsson, Nature (2004). This is a two-state Gaussian approximation.

**179** A minimal angle-alignment model inspired by cell-polarity feedback in Amonlirdviman et al., Science (2005).

**180** Steady morphogen gradient framework as discussed in Wartlick, Kicheva & González-Gaitán, Cold Spring Harbor Perspectives in Biology (2009).

**181** Classifier two-sample test, Lopez-Paz & Oquab, ICLR 2017. This example uses a logistic classifier and randomisation inference.

**182** Importance weighting under covariate shift, Shimodaira, Journal of Statistical Planning and Inference 2000. Density ratios from probabilistic classification are an application of Bayes' rule.

**183** Prior probability adjustment by EM, Saerens, Latinne & Decaestecker, Neural Computation 2002. Black-box shift estimation, Lipton, Wang & Smola, ICML 2018.

**184** Inductive conformal prediction, Papadopoulos et al., ECML 2002. Split-conformal regression, Lei et al., JASA 2018.

**185** Adaptive prediction sets, Romano, Sesia & Candès, NeurIPS 2020. This example includes a deterministic cumulative-mass score alongside one minus class probability.

**186** Mondrian conformal prediction, Vovk, Gammerman & Shafer, Algorithmic Learning in a Random World, Springer 2005. This example uses type-specific calibration strata.

**187** Correlation Alignment, Sun, Feng & Saenko, AAAI 2016. This example also supports optional mean matching.

**188** Ridge regression, Hoerl & Kennard, Technometrics 1970. Shrinkage toward an external coefficient vector follows by fitting ridge to residuals after the source prediction.

**189** Cross-dataset cell-type transfer, Stuart et al., Cell 2019. This example uses a nearest-centroid baseline and an empirical saturation curve.

**190** Model applicability domains and distance-based rules, Sahigara et al., Molecules 2012. This example implements range, leverage and neighbour-distance checks.

**191** Nonparametric bootstrap, Efron, Annals of Statistics 1979. This example resamples training rows to estimate prediction variability.

**192** Gaussian-process regression, Rasmussen & Williams, Gaussian Processes for Machine Learning, MIT Press 2006. This example implements exact Gaussian conditioning with a squared-exponential kernel.

**193** Multi-task learning with shared regularisation, Evgeniou & Pontil, KDD 2004. This example uses a joint design for common coefficients plus penalised type deviations.

**194** Invariant causal prediction, Peters, Bühlmann & Meinshausen, Journal of the Royal Statistical Society B 2016. This minimal example searches small feature sets under a linear residual model.

**195** Controlled distribution-shift evaluation in a related setting, Hendrycks & Dietterich, ICLR 2019. This example applies the idea to synthetic gene gain, missing measurements, noise, offsets and composition changes.

**196** Prototypical networks, Snell, Swersky & Zemel, NeurIPS 2017. This example uses mean prototypes and a covariance transform in place of a neural embedding.

**197** Open-set recognition, Scheirer et al., IEEE TPAMI 2013. Mahalanobis novelty scoring, Lee et al., NeurIPS 2018. This example fits an LDA classifier and thresholds novelty on held-out known cells.

**198** Learning-curve models in practice, Viering & Loog, IEEE TPAMI 2023. The irreducible floor is illustrated with analytically characterised ordinary least squares and two-class Gaussian classification.

**199** Kernel maximum mean discrepancy, Gretton et al., JMLR 2012. Classifier two-sample methods, Lopez-Paz & Oquab, ICLR 2017. This example uses them as feature-only validation-set selection rules.

**200** Contrast of technical effects and biological groups, Nygaard, Rødland & Hovig, Biostatistics 2016. This example uses held-out nearest-centroid batch classification as a feature audit.
