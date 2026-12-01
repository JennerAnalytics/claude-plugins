# Choosing procedures

Use the current procedure for each task. The legacy procedures in the right-hand column
still run on Jenner, so existing programs keep working, but don't choose them for new code.
If the user's organization standardizes on a procedure, use theirs. If you are changing an
existing program, keep its procedures unless the user asks you to modernize it.

Every procedure name in backticks on this page is available in Jenner.

## Data preparation and reporting

| Task | Use | Instead of |
|---|---|---|
| Join, filter, aggregate, create tables (code that must also run in SAS) | `SQL` or the DATA step | many sort-and-merge passes |
| SQL in new code where SAS compatibility is not required: window functions, CTEs, large tables | `FSQL` (Apache DataFusion SQL) | `SQL` |
| One query across several sources (data sets, Parquet/CSV files, databases, cloud storage) | `FSQL` | `FEDSQL` (not available in Jenner) |
| Read CSV, Excel, JSON files | `IMPORT`, the JSON libname engine, `JSON` to write | hand-written INFILE for simple files |
| Write files | `EXPORT`, ODS EXCEL | `DLMZEXPORT` unless asked |
| Manage tables | `DATASETS` (delete, rename, modify, append) | `DELETE`, `COPY` for many members |
| Sort, transpose, rank, standardize | `SORT`, `TRANSPOSE`, `RANK`, `STDIZE` | `STANDARD` |
| Formats and user functions | `FORMAT`, `FCMP` | long IF/THEN chains, repeated macro code |
| Compare two tables | `COMPARE` | eyeballing printed output |
| Describe data | `CONTENTS`, `MEANS`, `FREQ`, `UNIVARIATE` | `SUMMARY` only when no printed output is wanted |
| Report tables | `REPORT`, `TABULATE`, ODS HTML/PDF/RTF/EXCEL | `PRINT` for anything beyond a peek |

## Graphs

Use ODS Graphics. Turn it on with `ods graphics on;`, and many analysis procedures then
draw their standard plots themselves (`plots=` options).

| Task | Use | Instead of |
|---|---|---|
| Any single-cell chart | `SGPLOT` | `GPLOT`, `GCHART`, `PLOT`, `CHART`, `GBARLINE`, `TIMEPLOT` |
| Panels by group | `SGPANEL` | `GREPLAY` layouts |
| Scatter-plot matrix, comparisons | `SGSCATTER` | |
| Pie charts (if asked) | `SGPIE` | `GCHART` PIE |
| Maps | `SGMAP` | `GMAP` |
| Custom graph templates | `TEMPLATE` with `SGRENDER` | `GANNO` annotation |
| Box plots, control charts | `SGPLOT` VBOX, `SHEWHART` | `BOXPLOT` for new work |
| 3D surfaces, contours | `SGPLOT` (HEATMAP, CONTOUR via templates) | `G3D`, `GCONTOUR` |

## Statistics

| Task | Use | Instead of |
|---|---|---|
| Linear models, ANOVA, ANCOVA | `GLM`, or `MIXED` when there are random effects | `ANOVA` (balanced data only) |
| Regression diagnostics for OLS | `REG` | |
| Variable selection (linear) | `GLMSELECT` (LASSO, elastic net, stepwise with SBC or validation) or `REGSELECT` | `REG` SELECTION=STEPWISE |
| Logistic regression | `LOGISTIC` (with FIRTH or EXACT for small data or separation); `LOGSELECT` or `HPLOGISTIC` for selection on many effects in large data | `PROBIT` unless a probit model is asked for, `CATMOD` |
| Generalized linear models | `GENMOD`; `GENSELECT` or `HPGENSELECT` for selection | |
| Mixed and multilevel models | `MIXED` (normal), `GLIMMIX` (non-normal) | `VARCOMP`, `NESTED` |
| Correlated responses, population averaged | `GEE` | `GENMOD` REPEATED for new work |
| Nonlinear models | `NLIN`, `NLMIXED` for random effects | |
| Least-squares means, contrasts after the fit | the LSMEANS, SLICE and LSMESTIMATE statements in the procedure, or `PLM` with a stored model | hand-built ESTIMATE coefficients |
| Multiple comparisons | ADJUST= options, `MULTTEST` | unadjusted pairwise tests |
| Robust and quantile regression | `ROBUSTREG`, `QUANTREG`, `QUANTSELECT` | |
| Smooth and additive models | `GAMPL`, `LOESS`, `TPSPLINE`, `ADAPTIVEREG` | `GAM` |
| Count data | `GENMOD` (Poisson, negative binomial), `COUNTREG`, `FMM` for mixtures | |
| Survival | `PHREG`, `LIFETEST`, `LIFEREG`, `ICPHREG` and `ICLIFETEST` for interval censoring, `QUANTLIFE`, `RMSTREG` | |
| Causal inference | `PSMATCH`, `CAUSALTRT`, `CAUSALMED` | hand-coded propensity weights |
| Missing data | `MI` then `MIANALYZE` | complete-case analysis without saying so |
| Survey data (weights, strata, clusters) | `SURVEYMEANS`, `SURVEYFREQ`, `SURVEYREG`, `SURVEYLOGISTIC`, `SURVEYPHREG`, `SURVEYSELECT` for sampling | ordinary procedures with a WEIGHT statement |
| Power and sample size | `POWER`, `GLMPOWER`, `SEQDESIGN` and `SEQTEST` for group-sequential designs | |
| Nonparametric tests | `NPAR1WAY`, `FREQ` exact tests | |
| t tests, correlations, tables | `TTEST`, `CORR`, `FREQ` | |
| Bayesian models | `MCMC`, `BGLIMM`, BAYES statements in `GENMOD` and `PHREG` | |
| Structural equations, factor analysis | `CALIS`, `FACTOR` | |
| Item response | `IRT` | |

## Multivariate and machine learning

| Task | Use | Instead of |
|---|---|---|
| Principal components | `PRINCOMP` or `PCA` | |
| Clustering | `FASTCLUS` or `KCLUS` (k-means), `CLUSTER` (hierarchical), `HPCLUS` | |
| Variable reduction | `VARCLUS`, `VARREDUCE` | |
| Discriminant analysis | `DISCRIM`, `CANDISC`, `STEPDISC` | |
| Decision trees | `HPSPLIT` or `TREESPLIT` | |
| Ensembles | `GRADBOOST`, `FOREST` (or `HPFOREST`), `LIGHTGRADBOOST` | |
| Neural networks, SVM, k-NN | `NNET`, `SVMACHINE`, `FASTKNN` | `HPNEURAL`, `HPSVM` for new work |
| Model explanation | `SHAPLEY`, `LIME`, `PARTIALDEPEND` | |
| Partition data for validation | `PARTITION`, or `SURVEYSELECT` | ad hoc RANUNI splits |
| Score new data | `ASTORE`, `PLM`, `SCORE`, the CODE statement | re-typing coefficients |
| Text mining | `TEXTMINE` | |
| Embeddings and dimension reduction | `TSNE`, `KPCA`, `ICA`, `NMF` | |

## Time series and econometrics

| Task | Use | Instead of |
|---|---|---|
| Accumulate and align series | `TIMESERIES`, `TIMEDATA`, `EXPAND` | DATA step loops over dates |
| Exponential smoothing forecasts | `ESM` | `FORECAST` |
| ARIMA and transfer functions | `ARIMA` | |
| Unobserved components | `UCM` | |
| Regression with autocorrelated errors | `AUTOREG` | `PDLREG` unless distributed lags are asked for |
| Seasonal adjustment | `X13` | `X11`, `X12` |
| Vector autoregression, cointegration | `VARMAX` | |
| Panel data | `PANEL` | `TSCSREG` |
| Simultaneous equations | `SYSLIN`, `MODEL` | |
| Qualitative and limited dependent variables | `QLIM` | |
| State space models | `SSM` | `STATESPACE` |
| Loss and severity distributions | `SEVERITY`, `HPSEVERITY` | |
| Similarity of series | `SIMILARITY` | |

## Optimization and operations research

| Task | Use | Instead of |
|---|---|---|
| Linear, integer, quadratic, nonlinear programs | `OPTMODEL` | `LP`, `NLP`, `INTPOINT`, `NETFLOW`, `TRANS`, `ASSIGN` |
| Network and graph algorithms | `OPTNET` or `NETWORK` | `NETFLOW` |
| Black-box optimization | `OPTLSO`, `GA` | |
| Constraint programming | `CLP` | |
| Projects and schedules | `CPM` | `PM` for new work |
| Design of experiments | `FACTEX`, `OPTEX`, `PLAN` | |

## Quality control

| Task | Use | Instead of |
|---|---|---|
| Control charts | `SHEWHART`, `CUSUM`, `MACONTROL` | |
| Process capability | `CAPABILITY` | |
| Analysis of means | `ANOM` | |
| Multivariate process monitoring | `MVPMODEL`, `MVPMONITOR`, `MVPDIAGNOSE` | |
| Pareto and cause-and-effect diagrams | `PARETO`, `ISHIKAWA` | |
| Reliability | `RELIABILITY` | |

## Matrix work and other languages

- Matrix programming: `IML`.
- Call Python or R from a program, for example to use a package with no SAS counterpart:
  `PYTHON`, `R`. Pass data as SAS tables and bring results back as tables, so the rest of the
  work stays in SAS.
- Web and cloud: `HTTP`, `S3`, `JSON`.
