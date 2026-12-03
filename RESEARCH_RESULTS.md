# What the current production results answer

The connected next-day Methane-production experiment is now implemented separately: [COUPLED_TIMESERIES.md](COUPLED_TIMESERIES.md). Run `python -m hydrogen_gra.coupled` for chronological validation, upstream ablations, delay diagnostics, SHAP, individual figures and CSV results. Its current overall validation choice is persistence; UseFeature +HPR improves the final test comparator, but reliable minimal-measurement forecasting is not yet established. The retrospective results below retain their original evaluation scope.


The current workbook has stage 1, **Hydrogen production rate**, and stage 2, **Methane production rate**, with separately marked Feature and UseFeature groups. This file interprets the current grouped analysis. The [illustrated result guide](V2_RESULTS.md) links every current figure and CSV; the [README](README.md) defines the executable workflow.

## 1. Which analyses are completed?

| Question | Current evidence | Appropriate conclusion |
|---|---|---|
| Which variables resemble production patterns? | Separate mean-preprocessed GRA rankings per stage/group | Descriptive group-local associations |
| Which variables does the fitted model use? | Separate all-input RF SHAP plots, reconstruction-checked | Model reliance, not causal control |
| How does input count affect scores? | Five algorithms, every GRA prefix, identical random test rows | Observed feature-count tradeoff on this split |
| How do the five all-input models compare? | Separate test scatters, R² bar and full-precision CSVs | Comparable all-input retrospective test results |
| How do predictions follow cultivation time? | Separate experimental/predicted 3D ribbons | Full-series visualization containing fitted training observations |
| Does stage 1 improve future stage-2 MPR? | Implemented in the separate chronological coupled workflow | UseFeature +HPR improves the final test comparator; validation selects persistence; see COUPLED_TIMESERIES.md |
| What is the reliable minimum measurement set? | Best observed prefixes are identified on a reused test set | Candidates exist, but reliability/minimum sensor count is not established |

## 2. Data used and sample availability

The source actually read is `Data/Data.xlsx`; the V2-named file is absent. Each stage has 81 daily labeled observations. Interpolation/exclusion yields the same 79 retained days, 2–80, for both input groups. The random split is 63 training and 16 test observations. Both stages and all models use their own appropriate production Label. Stages are not joined by Excel-row number.

Feature and UseFeature are exact, disjoint marker groups. The former currently contains five stage-1 and six stage-2 inputs; the latter has seven inputs in each stage. These inputs include derived daily changes and residual/removal percentages, so column count does not equal independent measurement or sensor count. `COD` and `Sugar` in the figures are concise names for removal percentages, not concentrations.

Sparse COD/sugar assays contribute 35 genuine observed pairs per relevant variable, even though the prepared model cohort has 79 rows. The variable scatters retain that distinction; interpolated predictors are not drawn as extra measured assays.

## 3. Input-count tradeoffs and all-input comparisons

For each group, the GRA order determines candidate sets: first one input, first two inputs and so on. Every algorithm sees the same test dates. Higher R² and lower MSE are preferred, but more features can reduce performance. The tables bold the best observed count separately for each model. MSE is scored after returning predictions to physical production units.

The new five-model prediction images deliberately use all marked inputs, not the best observed count chosen separately for each model. Thus their scores correspond to the **last table row**. This isolates the comparison at a common input count; it must not be described as a comparison of independently optimized models. Each scatter's red regression line is a diagnostic of bias/trend, not a correction used before scoring.

### Current all-input comparison

| Stage / group | Descriptive lowest-MSE all-input model | Input count | Test R² | Test MSE |
|---|---|---:|---:|---:|
| 1st stage / Feature | KNN | 5 | 0.8368 | 2.3236 |
| 1st stage / UseFeature | RF | 7 | 0.7311 | 3.8286 |
| 2nd stage / Feature | KNN | 6 | 0.7346 | 0.0186 |
| 2nd stage / UseFeature | KNN | 7 | 0.7273 | 0.0191 |

These are descriptions of this experiment's fixed random split, not independently validated recommendations. The 3D timeline uses the corresponding all-input model and includes both fitted-training and random-test observations. A close-looking full-series ribbon alone does not establish future predictive performance.

## 4. Why the current random-test results need qualification

The full-series interpolation can use a later assay to fill an earlier gap, and GRA is calculated on all retained feature/response sequences before the split. Even though each model's scalers fit only training rows, the pipeline is not an untouched temporal forecasting evaluation. Reusing the same random test set to inspect many prefixes and select a displayed model further limits an independent selection claim.

A minimum measurement claim also needs grouping of derived quantities: pH, ΔpH1 and reference-pH deviation share pH measurements; gas fractions and their changes share gas measurements; residual COD and COD-removal percentages are complements. SHAP cannot show that independently adjusting those algebraically linked inputs will cause the desired change. Gas composition may also enter the formula defining the production response.

## 5. Implemented extension for future Methane production rate

At the end of day t, predict **Methane production rate at t+1**. Compare these candidates on identical future target dates, separately within scale and run:

| Candidate | Information available by day t |
|---|---|
| Persistence | Measured Methane production rate at t |
| Downstream history | Stage-2 process variables and Methane production history |
| Add upstream production | Downstream history plus measured Hydrogen production history |
| Add upstream liquid | Downstream history plus measured stage-1 outlet COD/sugar and other confirmed transferred-liquid properties |
| Combined upstream | Downstream history plus both upstream production and liquid histories |

Choose model, input groups and plausible transfer delays inside chronological training/validation. Keep a later run for confirmation. If Hydrogen production is unavailable at prediction time, generate its substitute using strictly earlier information; do not pass a model fitted on the entire experiment into downstream validation.

Verify actual transfer timing, liquid storage/dilution, flow/HRT, assay reporting times and controllable operating setpoints. Same-day cultivation alignment is only a provisional assumption. The separate coupled workflow now implements this combined future-target experiment; see [COUPLED_TIMESERIES.md](COUPLED_TIMESERIES.md). The retrospective same-observation scores below cannot answer it.

## 6. Reporting and reproducing the figures

Use the current [V2_RESULTS.md](V2_RESULTS.md) figures and CSV downloads, not numerical values from the reference paper or earlier removed result folders. Report source path/hash, measured versus imputed counts, target units, random split, GRA preprocessing, model parameters, prefix membership and the reused-test limitation. A truthful description is “retrospective GRA-ranked model comparison for measured Hydrogen and Methane production rates.” Reserve “future forecast,” “validated optimum” and “minimum sensor set” for separately designed and confirmed experiments.

The [paper audit](PAPER_METHOD_AUDIT.md) identifies reported reference steps and adaptations. The normal CLI generates the current outputs and the ML-only CLI regenerates tables, CSVs, all-input scatters, R² bars and 3D timelines. No combined figure panel or ZIP is required.
