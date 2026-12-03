# Experimental Label prediction and feature priorities

For a question-first explanation with figures, read [Research results: HPR, MPR and stage-1 information](RESEARCH_RESULTS.md). For the output directory map, use [Results: start here](results/README.md).

Predict the column marked **Label** from columns marked **Feature** in `Data/Data.xlsx`. Compare five regressors (SVM/SVR, DT, RF, XGBoost, KNN), identify a useful number of features, and examine which measurements deserve experimental attention.

The workflow exports **one chart per PNG** to `results/images/`. It does not create presentations, PDFs, ZIP archives, galleries, or CSV exports. Saved estimators and machine-readable evaluation metadata live separately in `.analysis/` so they can be reused for prediction.

## Paper-method benchmark: read separately from temporal prediction

The supplied [Wang et al. paper](Example-paper/1-s2.0-S0360319924015404-main.pdf) was reviewed in full. The [method audit](PAPER_METHOD_AUDIT.md) maps its sections/equations to the implementation and records unresolved details. This is an adaptation to our observations and production responses, not an exact reproduction of the authors' data or unspecified code.

| Method | What is implemented | What the result means |
|---|---|---|
| Paper-method benchmark | Within-run linear interpolation; min–max scaling; sequence-mean GRA; five regressors; KNN with five uniformly weighted neighbors; random 80/20 split | Retrospective estimation using a disclosed interpretation of the paper's preprocessing order |
| Chronological project extension | Earlier-data training, fold-local median/scaler/GRA fitting, model/prefix selection by validation; separate own-stage forecasting and same-day phase link | Assessment of later-time behavior under the stated input-availability assumptions; not a literal reproduction of the random-split paper |

The paper benchmark fits interpolation/scaling/GRA on the retained full series before the random split. Its test curves reuse that split to compare prefixes, so the apparent winner is descriptive rather than independently validated. The paper does not fully specify preprocessing scope, most model hyperparameters or its SHAP estimator; implementation choices are recorded rather than attributed to the authors.

| Experimental dataset | Predicted response | Retained / original observations | Random training / test observations | Descriptive best all-input model | Normalized MSE | MSE (L/L/day)² | R² |
|---|---|---|---|---|---:|---:|---:|
| Lab scale (2L) — stage 1 | Hydrogen production rate (L/L/day) | 79 / 81 | 63 / 16 | DT | 0.00514 | 1.01274 | 0.9289 |
| Lab scale (2L) — stage 2 | Methane production rate (L/L/day) | 79 / 81 | 63 / 16 | KNN | 0.00771 | 0.01461 | 0.7911 |
| Pilot scale — stage 1 | Hydrogen production rate (L/L/day) | 29 / 34 | 23 / 6 | RF | 0.01807 | 0.57072 | 0.5610 |
| Pilot scale — stage 2 | Methane production rate (L/L/day) | 29 / 34 | 23 / 6 | KNN | 0.01873 | 0.01084 | 0.4048 |

Rows with unresolved leading/all-missing run-level predictors are excluded after interpolation; production responses are not interpolated. This retains 79/81 lab rows and 29/34 pilot rows. Thus these scores also use different cohorts and model settings from the chronological extension. The larger random-split R² values do not prove better future prediction, nor can differences be attributed to GRA normalization alone.

All individual paper-method images are in `results/images/paper_benchmark/<dataset>/`. Physical production timelines explicitly include fitted training and random-test observations. Normalized MSE is dimensionless; do not compare it directly with physical-unit MSE or assume the same normalization range as the reference study.

## Direct names of the experimental measurements and responses

The figures display the actual measurement names, not Excel-letter prefixes or generic `Feature`/`Label` placeholders. Internal workbook keys remain unchanged for prediction-file compatibility. `COD removal (%)` is the readable interpretation of the verified `Total COD (%)` formula; `Daily pH change (×100)` and `Reference-pH deviation (×100)` describe the actual stored transformations.

### Lab scale (2L) — stage 1

**Predicted response:** Hydrogen production rate (L/L/day).

**Measured/derived predictors:** Hydrogen content (%); Daily hydrogen content change (%); Carbon dioxide content (%); Daily carbon dioxide content change (%); pH; Daily pH change (×100); Reference-pH deviation (×100); Daily oxidation–reduction potential change (mV); Residual total sugar (%); Total sugar removal (%); Residual COD (%); COD removal (%).

### Lab scale (2L) — stage 2

**Predicted response:** Methane production rate (L/L/day).

**Measured/derived predictors:** Hydrogen content (%); Daily hydrogen content change (%); Methane content (%); Daily methane content change (%); pH; Daily pH change (×100); Reference-pH deviation (×100); Oxidation–reduction potential (mV); Daily oxidation–reduction potential change (mV); Residual total sugar (%); Total sugar removal (%); Residual COD (%); COD removal (%).

### Pilot scale — stage 1

**Predicted response:** Hydrogen production rate (L/L/day).

**Measured/derived predictors:** Methane content (%); Daily methane content change (%); pH; Daily pH change (×100); Reference-pH deviation (×100); Oxidation–reduction potential (mV); Daily oxidation–reduction potential change (mV); Residual total sugar (%); Total sugar removal (%); Residual COD (%); COD removal (%).

### Pilot scale — stage 2

**Predicted response:** Methane production rate (L/L/day).

**Measured/derived predictors:** Methane content (%); Daily methane content change (%); pH; Daily pH change; Reference-pH deviation; Oxidation–reduction potential (mV); Daily oxidation–reduction potential change (mV); Residual total sugar (%); Total sugar removal (%); Residual COD (%); COD removal (%).

The pilot stage-1 gas-content headers still identify methane; their identity has not been redefined by correcting the response to Hydrogen production rate. Confirm those sensor headers before interpreting their biochemical effects.

### Actual inputs of the chronological selected same-day models

These names describe the existing validation-selected project models, not the paper benchmark or a causally optimized experimental setting. Negative held-out R² still limits their predictive reliability.

| Dataset and predicted response | Validation-selected model | Actual selected input names |
|---|---|---|
| Lab scale (2L) — stage 1; Hydrogen production rate (L/L/day) | KNN | Hydrogen content (%); Daily hydrogen content change (%); pH; COD removal (%); Residual COD (%); Reference-pH deviation (×100); Daily pH change (×100); Daily carbon dioxide content change (%); Residual total sugar (%); Carbon dioxide content (%); Total sugar removal (%); Daily oxidation–reduction potential change (mV) |
| Lab scale (2L) — stage 2; Methane production rate (L/L/day) | KNN | COD removal (%); pH; Residual total sugar (%); Methane content (%); Daily pH change (×100); Daily hydrogen content change (%); Daily oxidation–reduction potential change (mV); Daily methane content change (%); Total sugar removal (%); Residual COD (%); Reference-pH deviation (×100); Oxidation–reduction potential (mV) |
| Pilot scale — stage 1; Hydrogen production rate (L/L/day) | KNN | Methane content (%); Daily pH change (×100); Reference-pH deviation (×100); Daily oxidation–reduction potential change (mV); Daily methane content change (%) |
| Pilot scale — stage 2; Methane production rate (L/L/day) | DT | pH; Methane content (%); Daily oxidation–reduction potential change (mV) |

## Run

```bash
pip install -e .
python -m hydrogen_gra --protocol both
python -m unittest discover -s tests -v
```

Options:

```bash
python -m hydrogen_gra --data Data/Data.xlsx --output results/images --artifacts .analysis --test-fraction 0.2
```

`--protocol paper` runs only the paper-method retrospective benchmark. `--protocol chronological` runs only the temporal project extension. The default is `--protocol both`. `--test-fraction` applies to the chronological extension; the paper benchmark retains its reported 80/20 ratio.

`--skip-explanations` skips SHAP computations (and the optional chronological importance figures). CPU execution, project seed 42. Chronological configurations are fixed in `hydrogen_gra/models.py`; paper-benchmark configurations are explicit in `hydrogen_gra/paper.py`. Neither is a recovered author hyperparameter search. See [the audit](PAPER_METHOD_AUDIT.md) before describing methodological compliance.

## What the chronological project-extension analyses mean

### Current-observation prediction

Use the marked features from an observation to predict its Label. This answers “given these measurements, what production rate does the model predict?” It is distinct from forecasting production before those measurements exist.

Reserve the final 20% of observations in acquisition order. Within the earlier development rows, use three expanding training windows. Refit GRA, median imputation and scalers on each training window, then try the top 1 through top K GRA features. Select each model's prefix length by pooled validation MSE. Select the recommended model by that validation score, including the training-mean baseline. Evaluate the final candidates on held-out observations without using test scores to choose the winner.

Feature identities can change between validation folds; the search chooses a prefix **length**, then determines its actual features from the development-only ranking. The fold count and split are deliberately simple for these small datasets.

### Experimental feature priorities: GRA and SHAP

GRA (Deng coefficient, ξ = 0.5) measures similarity between independently min-max-normalized feature and Label sequences. A high grade is not a signed correlation or proof of causal control. Constant or wholly missing development features are excluded from the GRA ranking.

An all-feature RF provides a common explanatory comparator so that every marked feature can be examined. Its SHAP beeswarm and mean absolute SHAP chart identify the variables this RF relies on. This comparator is explicitly separate from the validation-selected predictor. The selected predictor also gets a held-out SHAP beeswarm that explains its full fitted preprocessing and predictions.

RF Tree SHAP contributions are converted back to Label units. Selected-model permutation SHAP uses development observations as background. Both explanations are checked numerically: base value plus contributions equals the fitted prediction. Ranking-stability plots show whether GRA priorities change across the three training windows. Sparse assays, correlated features and small sample sizes can make priorities unstable; these plots support experimental hypotheses, not automatic causal recommendations.

Gas composition and production rate may be linked by the production formula. Before using the model to plan an experiment, check whether each input is actually controllable and known at decision time. A feature's model contribution does not establish that independently changing it will produce the predicted gain.

### One-observation-ahead forecasting

Predict the next recorded Label from the preceding row's marked features and Label. Features never cross a reactor restart or a missing Excel-row gap. The supplied workbook has daily records within each run, so the eligible pairs are one day apart. For irregular future data, the code still defines the horizon as **one recorded observation**, not necessarily one day.

Training and selection follow the same chronological procedure. A persistence baseline repeats the last measured Label and competes with the learned models. During test evaluation, the previous actual observation is available at each step; this is rolling one-step prediction, not an unattended multi-step forecast. Production timelines keep pilot reactor runs separate and use acquisition-order tick labels with run and cultivation day.

### Phase 1 → phase 2

Lab and pilot scales are analyzed separately. As provisionally requested, align phases by `(run ID, cultivation day)`; duplicate keys are rejected. Matching days do not prove the physical transfer or residence-time relationship.

A fixed all-feature RF predicts phase-1 production at each time using only earlier phase-1 Labels for training and the current phase-1 features for prediction. The first eight observations provide startup history. Predictions are generated causally in acquisition order, never by fitting phase 1 on the whole dataset first.

Compare phase 2 alone against phase 2 plus that upstream predicted Label on **identical aligned observations and splits**. Both downstream candidates undergo their own validation-based model/prefix selection. The phase-link process assumes online updating: previously observed phase-1 Labels become available as time advances, including previous test observations. Current phase-1 and phase-2 features must be available. It is a provisional linked-input analysis, not an established physical reactor-transfer model or a frozen multi-day cascade.

## Individual image outputs

The paper benchmark has its own `paper_benchmark/<dataset>/` folder with named GRA/SHAP charts, separate MSE and R² random-test curves, one univariate scatter per predictor, five separate predicted-versus-measured scatters, five individual full-series timelines, and an all-input model-comparison table image.

The chronological extension keeps `current_observation/` and `one_observation_ahead/` folders for each dataset:

- MSE versus feature count and R² versus feature count, as separate charts, computed from pooled forward-validation predictions.
- Held-out MSE and held-out R² model comparisons, each in a separate image.
- Experimental production shown as a blue line/filled area with red predictions, separately for the full series and held-out observations. The full chart marks the fitted-development/test boundary.
- One predicted-versus-experimental scatter for the validation-selected predictor.
- Current-observation GRA ranking, GRA stability, all-feature RF SHAP beeswarm, SHAP importance bars, and selected-predictor held-out SHAP beeswarm.

Second-stage folders also contain `phase_link/`: separate evaluation charts for each input configuration plus a single comparison chart. R² can be negative and is not truncated to resemble the reference images. Chronological MSE uses `(L/L/day)²`; production and SHAP contributions use `L/L/day`. Paper-benchmark input-count MSE is instead computed on the normalized response and is dimensionless. All charts are generated from the current workbook; no reference scores are reused.

## Predict new observations

Use a saved, trusted model and a CSV containing its required named columns:

```bash
python -m hydrogen_gra.predict .analysis/lab_scale_2l_1st_stage/current_observation/selected_model.joblib new_observations.csv --output predictions.csv
```

This explicitly requested prediction command writes a CSV; the analysis/chart workflow does not. One-step artifacts require `previous: ...` input names. Phase-link artifacts require the upstream predicted Label if it was selected.

## Feature values for a desired Label

A forward regression cannot uniquely invert many features from one target. The target tool searches **jointly observed development profiles** for settings whose fitted predictions are closest to a numerical target. It exports individual candidate-table images containing the original feature values, observed production and model-predicted production.

```bash
python -m hydrogen_gra.target .analysis/lab_scale_2l_1st_stage/current_observation --target 2.0
```

`2.0` is a syntax example, not a chosen experimental objective. Supply your desired rate in L/L/d. The tool retains observed feature combinations rather than inventing arbitrary independent settings for correlated variables. Only complete observed profiles are offered as candidate settings; incomplete assay profiles are excluded. Candidates are restricted to previously recorded development profiles; it does not claim a continuous optimum, target attainability, or a guaranteed experimental result. High held-out errors should limit confidence in proposed settings.

## Target definitions and limitations

| Dataset | Labeled rows | Features | Analysis Label |
|---|---:|---:|---|
| Lab scale (2L), first stage | 81 | 12 | Hydrogen production rate (L/L/d) |
| Lab scale (2L), second stage | 81 | 13 | Methane production rate (L/L/d) |
| Pilot scale, first stage | 34 | 11 | Hydrogen production rate (L/L/d), corrected by experiment owner |
| Pilot scale, second stage | 34 | 11 | Methane production rate (L/L/d) |

The experiment owner clarified that every first-stage target is HPR and every second-stage target is MPR. The loader applies that definition to the Label description, while retaining original Label headers in internal provenance metadata. In particular, the pilot first-stage source header says methane; its target is now interpreted as HPR by explicit owner correction. Recorded numerical values, Feature names, and the original workbook are unchanged. Pilot first-stage Feature headers that say CH4 still require sensor-identity confirmation; correcting the target does not silently redefine those measurements.

In the chronological extension, no artificial observations or linear interpolation are introduced. Recorded zeros are retained, and missing predictors are median-filled using training rows. The separate paper benchmark uses the explicitly documented linear interpolation and unresolved-row exclusions; roughly 56% missingness in some assays limits their interpretation. Acquisition order is retained, including the pilot restart. Small test sets, changing operating regimes and repeated measurements limit generalization. Current-observation selected predictors have negative held-out R² in the supplied data; feature prioritization and target matching must not be mistaken for established predictive reliability.

The current phase link worsens the lab second-stage test MSE and only slightly improves pilot second-stage test MSE. These are exploratory comparisons, not evidence that the physical cascade relationship is established. Additional independent runs, explicit reactor-transfer metadata, and controllable-input definitions are needed before testing a causal optimization strategy. Multi-step forecasting, lag selection and lagged cross-correlation can follow once actual transfer delays and sampling intervals are established.

## Research question: which data answer it?

> Can stage-1 information improve future MPR prediction, and which minimum set of measurements provides reliable HPR and MPR predictions?

This contains two questions with different input tables and different conclusions. The same-day phase-link result and a high GRA/SHAP rank do not, by themselves, answer either question completely.

### 1. Experimental system, targets and time

The experimental sequence is wastewater/feed → stage 1 (hydrogen-producing reactor) → transferred liquid → stage 2 (methane-producing reactor). Stage 1 has target **HPR**, stage 2 has target **MPR**, both in L/L/d. A model predicts one target at a time. Lab and pilot scales are separate experiments; do not concatenate their days as one continuous reactor history.

The source is `Data/Data.xlsx`:

| Scale / stage | Exact worksheet | Time column | Label column | Usable observations | Cultivation days / runs |
|---|---|---|---|---:|---|
| Lab stage 1 | `Lab scale (2L)_1st stage` | A | G, HPR | 81 | One run, days 0–80 |
| Lab stage 2 | `Lab scale (2L)_2nd stage` | A | J, MPR | 81 | One run, days 0–80 |
| Pilot stage 1 | `Pilot scale_1st stage` | A | G, HPR after owner correction | 34 | Startup days 0–4, then a restart with days 0–28 |
| Pilot stage 2 | `Pilot scale_2nd stage` | A | G, MPR | 34 | Startup days 0–4, then a restart with days 0–28 |

All adjacent usable observations within these runs are one cultivation day apart. The loader remains written for a next-recorded-observation horizon; in the supplied workbook, eligible adjacent pairs are therefore one-day pairs. A future workbook with irregular sampling would need day-gap-aware forecasting.

`cultivation_day` is the experimental clock. `run_id` distinguishes the pilot restart. `excel_row` is an audit identifier, not a substitute for time. For example, lab day 10 is Excel row 13 in stage 1 and row 16 in stage 2, because the sheets contain different numbers of startup rows. Joining the two stages by Excel row would misalign the experiment. Join on scale, run and cultivation day instead. Matching day is the owner-approved provisional alignment; physical transfer delay is still not established.

### 2. Data for question A: does stage 1 improve future MPR?

The prediction decision is made at the end of cultivation day `t`. The target is measured stage-2 `MPR(t+1)`. Every predictor must have been available by the end of day `t`; same-day sampling does not guarantee same-day laboratory reporting. Establish assay availability before claiming an operational forecast.

Use the following matched forecasting comparisons separately for lab and pilot:

| Candidate | Inputs available through day t | Target | What the comparison tests |
|---|---|---|---|
| Persistence | Measured MPR(t) | MPR(t+1) | Whether repeating today's production is already sufficient |
| A: stage-2 history | MPR(t), stage-2 features at t, optionally a small training-selected history window | MPR(t+1) | What stage 2 can predict on its own |
| B: A + upstream production | A plus measured HPR(t) and plausible earlier HPR values | MPR(t+1) | Whether upstream production adds predictive information |
| C: A + upstream liquid | A plus stage-1 outlet COD, outlet sugar and other confirmed transferred-liquid measurements available through t | MPR(t+1) | Whether the material supplied to stage 2 adds information |
| D: combined upstream information | A plus upstream production and liquid measurements | MPR(t+1) | Whether the two information sources are complementary |

For example, for a day-10 decision, combine the permitted day-10/history records from both stages and use **stage-2 day-11 MPR** as the answer. Do not use stage-2 day-11 gas composition, pH or COD to predict that same day-11 MPR. At a pilot restart, discard any lag pair that crosses the run boundary.

The measured HPR version answers the monitoring question when HPR(t) is available. A predicted HPR version answers a different deployment question: can an upstream prediction replace a missing or unavailable HPR measurement? For that version, generate upstream predictions using only information available at each historical decision time, then pass them downstream. Do not train stage 1 on the whole dataset and feed its fitted predictions into validation rows. Compare measured-versus-predicted HPR only under explicitly stated availability assumptions.

Candidate delays can begin with same-day upstream information and a small number of earlier days. Select delays/history length inside chronological training/validation, using HRT and transfer records to restrict plausible choices. Do not select the best delay on the final test period. A lagged association alone does not establish residence time or a causal effect.

**Current implementation boundary:** `phase_link/` currently predicts same-day MPR(t) from stage-2 features at t and a causally generated phase-1 estimate at t. `one_observation_ahead/` predicts each stage from its own preceding features and Label. The code does **not yet combine upstream history with next-day MPR targets**, add raw transferred-liquid columns, or search transfer delays. Thus the existing outputs are preliminary evidence and do not yet fully answer the proposed future-MPR paper question. The A–D table is the specific next analysis to implement, not a description of already completed analyses.

### 3. Available liquid-transfer and operating measurements

The workbook contains useful raw measurements beyond the columns marked Feature. They are **not automatically used by the current models**. Add them only through a documented input-schema revision and fold-local evaluation.

| Measurement | Lab stage 1 | Lab stage 2 | Pilot stage 1 | Pilot stage 2 |
|---|---|---|---|---|
| Inlet total sugar, g/L | T | X | Q | O |
| Outlet total sugar, g/L | U | Y | R | P |
| Inlet COD, g/L | X | AB | U | S |
| Outlet COD, g/L | Y | AC | V | T |
| HRT, hours | R | V | No HRT column found | No HRT column found |
| Temperature, unit not specified in header | No temperature column found | No temperature column found | O | M |
| VSS, mg/L | No VSS column found | No VSS column found | P | N |

For the stage-link analysis, stage-1 **outlet** values are the first candidate measurements of the transferred stream. Compare them with the stage-2 inlet records, but do not assume identity: verify whether dilution, storage, feed additions, sample timing or transfer delay intervened. HPR is an upstream process response, not a complete description of the liquid entering stage 2. The importance of reactor connection and HRT allocation is also illustrated in [Luo et al. (2011), two-stage hydrogen/methane experiments](https://backend.orbit.dtu.dk/ws/files/5754141/manuscript-1-30.pdf).

Data availability restricts this analysis:

- Raw inlet/outlet COD and sugar each have 35 observed values among the 81 labeled lab observations per stage. Their derived percentage fields therefore have 46 missing values each (56.8%).
- Pilot COD and sugar each have 15 observed values among 34 labeled observations per stage; their derived percentage fields have 19 missing values each (55.9%).
- Lab stage-1 HRT is recorded on all 81 labeled rows but has only one distinct value. Its influence cannot be estimated within that run. Lab stage-2 HRT has three distinct recorded values; inspect when they change and whether they coincide with other interventions.
- Pilot temperature is recorded for 33 of 34 labeled rows in each stage. Pilot VSS has 15 observations per stage. Confirm temperature units before use.

For sparse assays, compare a daily sensor/history model against an assay-augmented model on matched evaluation dates. A historical assay may be carried forward only after its measurement/result is available; record its age. Do not interpolate using a future assay result. A complete-case analysis is a useful sensitivity check, but its smaller and potentially nonrepresentative sample must be reported. Median imputation does not create new independent laboratory measurements.

Additional metadata worth collecting are transfer timestamps, transfer/feed volume or flow, reactor working volumes, feed changes, sampling/result-availability timestamps, operating setpoints and independent experimental run IDs. These distinguish a statistical same-day association from an operationally meaningful coupled-reactor forecast.

### 4. Data for question B: what is the minimum measurement set?

Analyze HPR and MPR separately at each scale, and state whether the task is same-day estimation or one-day-ahead forecasting. For same-day models, the candidates are that stage's marked Feature columns. For forecasts, they are their past values and the past Label. For the proposed coupled MPR forecast, add the upstream groups described above. Use the current target Label as the response, never as an input from the prediction day.

The exact marked-feature dictionary is listed below. Workbook spelling is retained to keep the code schema unambiguous.

#### Lab scale (2L) 1st stage: HPR candidates

| Column | Exact marked Feature name | Observed / labeled rows |
|---|---|---:|
| D | H2 conetnt (%) | 81 / 81 |
| E | ΔH2 conetnt (%) | 80 / 81 |
| H | CO2 conetnt (%) | 81 / 81 |
| I | ΔCO2 conetnt (%) | 80 / 81 |
| K | pH | 81 / 81 |
| M | ΔpH1_normalization | 80 / 81 |
| O | ΔpH2_normalization | 80 / 81 |
| Q | ΔORP | 80 / 81 |
| V | Residual total sugar (%) | 35 / 81 |
| W | Total sugar removal (%) | 35 / 81 |
| Z | Residual COD (%) | 35 / 81 |
| AA | Total COD (%) | 35 / 81 |

#### Lab scale (2L) 2nd stage: MPR candidates

| Column | Exact marked Feature name | Observed / labeled rows |
|---|---|---:|
| D | H2 content (%) | 81 / 81 |
| E | ΔH2 conetnt (%) | 78 / 81 |
| G | CH4 content (%) | 81 / 81 |
| H | ΔCH4 conetnt (%) | 81 / 81 |
| O | pH | 81 / 81 |
| Q | ΔpH1_normalization | 79 / 81 |
| S | ΔpH2_normalization | 81 / 81 |
| T | ORP (mV) | 81 / 81 |
| U | ΔORP | 81 / 81 |
| Z | Residual total sugar (%) | 35 / 81 |
| AA | Total sugar removal (%) | 35 / 81 |
| AD | Residual COD (%) | 35 / 81 |
| AE | Total COD (%) | 35 / 81 |

#### Pilot scale 1st stage: HPR candidates

| Column | Exact marked Feature name | Observed / labeled rows |
|---|---|---:|
| D | CH4 conetnt (%) | 34 / 34 |
| E | ΔCH4 conetnt (%) | 33 / 34 |
| H | pH | 33 / 34 |
| J | ΔpH1_normalization | 32 / 34 |
| L | ΔpH2_normalization | 32 / 34 |
| M | ORP (mV) | 33 / 34 |
| N | ΔORP | 32 / 34 |
| S | Residual total sugar (%) | 15 / 34 |
| T | Total sugar removal (%) | 15 / 34 |
| W | Residual COD (%) | 15 / 34 |
| X | Total COD (%) | 15 / 34 |

#### Pilot scale 2nd stage: MPR candidates

| Column | Exact marked Feature name | Observed / labeled rows |
|---|---|---:|
| D | CH4 conetnt (%) | 34 / 34 |
| E | ΔCH4 conetnt (%) | 32 / 34 |
| H | pH | 33 / 34 |
| I | ΔpH1 | 32 / 34 |
| J | ΔpH2 | 33 / 34 |
| K | ORP (mV) | 33 / 34 |
| L | ΔORP | 32 / 34 |
| Q | Residual total sugar (%) | 15 / 34 |
| R | Total sugar removal (%) | 15 / 34 |
| U | Residual COD (%) | 15 / 34 |
| V | Total COD (%) | 15 / 34 |

**Feature columns are not the same as independent measurements or experimental controls.** Inspection of the workbook formulas shows several derived or redundant variables:

| Workbook variable | Formula / interpretation verified in the workbook | Consequence for research |
|---|---|---|
| Gas-content Δ columns | Current row's gas percentage minus previous row's percentage | A history-derived quantity, not an additional gas sensor |
| ΔpH1 | Current pH minus previous-row pH | Recompute within each run; do not bridge a restart |
| ΔpH2 | Reference pH minus current pH: 6.0 in lab stage 1; 7.2 in lab stage 2 and both pilot stages | A deviation from a reference, **not a second temporal difference** |
| `ΔpH1_normalization`, `ΔpH2_normalization` | Corresponding ΔpH value multiplied by 100 in the inspected formulas | Fixed rescaling, not an extra measurement or a full-dataset min–max fit |
| Residual total sugar (%) | 100 × outlet sugar / inlet sugar | Derived from two concentration assays |
| Total sugar removal (%) | 100 × (inlet sugar − outlet sugar) / inlet sugar | Complement of residual sugar when both are valid |
| Residual COD (%) | 100 × outlet COD / inlet COD | Derived from two COD assays |
| `Total COD (%)` | 100 × (inlet COD − outlet COD) / inlet COD in the inspected formulas | It is a COD-removal percentage despite the abbreviated header; complement of residual COD |

These formula checks describe the workbook; the existing loader uses cached values rather than rebuilding every derived field. Before a paper analysis, audit the formulas over the full dataset and rebuild temporal differences from within-run histories. In particular, a previous-Excel-row formula at a restart must not be interpreted as a valid within-run daily change. Confirm whether the pilot first-stage reference pH of 7.2 is intentional; the HPR target correction alone does not resolve it.

For a minimum-measurement claim, group derived features by the raw measurement they require. For example, pH, ΔpH1 and reference-pH deviation may be three model inputs but require the same pH sensor and its history. Residual COD and COD-removal percentages do not constitute two independent assays. Report both **number of model inputs** and **number/cost of raw measurements**. Do not treat correlated gas fractions and derived quantities as independently adjustable operating settings.

The existing prefix search answers: “Which number of GRA-ranked input columns minimizes validation MSE for this model?” It does not exhaustively test every subset or identify the globally smallest physical sensor set. A stronger measurement-reduction study would:

1. Define raw-measurement groups and their costs before selection; distinguish monitored responses from controllable setpoints.
2. Fit preprocessing, ranking and feature selection using training rows only.
3. Compare the full model, reduced groups and persistence on identical forecast dates.
4. Select the smallest group set whose validation error falls within a prespecified acceptable tolerance of the best model. Set the tolerance from experimental precision or operational needs; do not choose it after inspecting the test scores.
5. Evaluate the frozen choice on a later period and, preferably, a new independent experimental run.
6. Check whether selected groups and SHAP contributions remain reasonably stable across training windows and operating periods.

High GRA grades or high SHAP importance alone do not define the minimum set. GRA measures normalized sequence similarity. SHAP describes the fitted model's reliance on features, and correlated or complementary features can share importance. A feature can be predictive without being a useful intervention target. See the [official SHAP discussion of predictive explanations and causal interpretation](https://shap.readthedocs.io/en/latest/example_notebooks/overviews/Be%20careful%20when%20interpreting%20predictive%20models%20in%20search%20of%20causal%20insights.html).

### 5. What counts as evidence of improvement or reliability?

Use acquisition-order/within-run chronological validation. The present code reserves the last 20% of the usable table, then uses three expanding-window folds in the development portion. Imputation, scaling and GRA are fitted separately inside each training fold. [TimeSeriesSplit documentation](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html) explains why training on future observations is unsuitable for forecasting.

For the proposed A–D coupled forecasts, first construct a common eligible table using the same target days, history length, assay-availability rules and run boundaries. Then apply identical development/validation/test dates to every candidate. If adding upstream information removes rows, reevaluate the stage-2-only baseline on that same reduced table. Do not compare errors from different date ranges as if they were a paired experiment.

Report MSE, RMSE, MAE, R², sample counts, forecast horizon and persistence skill. One useful definition is:

`skill = 1 - MSE(model) / MSE(persistence)`

Positive skill means lower MSE than persistence on the same dates; negative skill means persistence is better. If persistence MSE is zero, this ratio is undefined and absolute errors should be reported instead. For upstream value, compare the stage-2-only and stage-1-augmented models' errors on the same days. Report uncertainty and repeated-run performance where available; daily observations are serially dependent and must not be presented as independent reactor replicates. Any resampling for uncertainty must respect that dependence, and intervals from the short pilot series are necessarily exploratory.

A reliable claim needs more than R² > 0: specify an acceptable error in L/L/d, demonstrate an improvement over a relevant baseline, check stability across operating periods, and confirm in new experiments. Existing test periods have already been examined during this project; a new independent run would give stronger confirmatory evidence than repeated reuse of the same final days.

### 6. What the current outputs actually show

The following are snapshots of the chronological extension, not the new paper-method random-split benchmark and not results of the proposed future-MPR A–D experiment. Model and prefix count are selected by forward-validation MSE, not by choosing the best test result.

| Current-observation task | Selected model | Input-column count | Held-out observations | Test R² |
|---|---|---:|---:|---:|
| Lab HPR | KNN | 12 | 17 | -1.498 |
| Lab MPR | KNN | 12 | 17 | -3.690 |
| Pilot HPR | KNN | 5 | 7 | -38.946 |
| Pilot MPR | DT | 3 | 7 | -90.571 |

These are tested prefix lengths, **not demonstrated reliable minimum measurement sets**. In particular, all four current-observation selected predictors have negative test R². No reliable sensor-reduction or target-attainment claim follows from these results.

| One-observation-ahead task, own-stage history only | Selected predictor | Development / test pairs | Test R² |
|---|---|---|---:|
| Lab HPR | Persistence | 64 / 16 | 0.484 |
| Lab MPR | Persistence | 64 / 16 | -0.472 |
| Pilot HPR | RF, four historical inputs | 25 / 7 | -8.691 |
| Pilot MPR | Persistence | 25 / 7 | -0.916 |

There are 80 eligible one-day pairs per lab stage and 32 per pilot stage after removing the first observation of each run. The current-observation tables have 81 and 34 rows instead. Each mode uses its own eligible-table split; their errors are not automatically comparable on identical target dates.

| Provisional same-day MPR link | Aligned development / test rows | Stage-2-only test MSE | With predicted HPR test MSE | Interpretation |
|---|---|---:|---:|---|
| Lab | 58 / 15 | 0.1765 | 0.3825 | Adding the upstream estimate worsens this test result |
| Pilot | 20 / 6 | 0.0248 | 0.0238 | Small reduction on six test observations; not enough to establish reliable improvement |

MSE is in (L/L/d)². The paired link tables contain 73 lab rows and 26 pilot rows because the first eight acquisition-order stage-1 observations are used for upstream startup history. The upstream estimator is then updated sequentially using earlier phase-1 observations. Both linked comparisons retain negative test R², and neither is a test of future MPR with upstream histories.

The defensible present conclusion is: **the workbook supports exploratory temporal prediction and feature-priority analysis, but the current results do not yet establish that stage-1 data reliably improve future MPR or that a reliable minimum measurement set has been found.**

### 7. Suggested paper structure and individual figures

A suitable working title is “Time-aware prediction and interpretable feature selection for hydrogen and methane production in a two-stage anaerobic system.” Frame it around upstream predictive value and measurement efficiency rather than claiming process optimization from a feature-importance chart.

Describe the reactor connection and operating conditions; give the target equations/units, sample and run counts, assay timing, missingness and feature derivations; specify prediction-time input availability; then report temporal validation, baseline comparisons, upstream ablations and measurement reduction. Discuss scale differences, startup/restart behavior and the limits of the short pilot record. Prospective experimental confirmation is the final step for claims about operating settings.

Each exported research figure should remain one chart:

- Experimental versus predicted HPR over cultivation time, with development/test boundaries and reactor runs identified.
- Experimental versus predicted MPR over cultivation time.
- MSE versus input count and R² versus input count, exported separately; add raw-measurement group counts for a sensor-reduction claim.
- Separate HPR and MPR GRA rankings, SHAP beeswarms and ranking-stability charts.
- Same-date error comparison of the persistence and A–D upstream-information candidates, once implemented.
- Error versus tested upstream delay, once delay selection is implemented inside validation.
- Experimental verification of proposed settings, once new controlled measurements are collected.

Optional later work is whole-system energy recovery rather than HPR alone. Convert each stage's volumetric rate to its own gas volume using the correct reactor working volume, then use consistent gas-reference conditions and energy factors. Do not simply add HPR and MPR when the reactor volumes or gas energy contents differ. This requires operating metadata beyond the current marked-feature schema.


## Code layout

- `names.py`: direct readable measurement/response names, without changing workbook keys.
- `paper.py`: the audited retrospective paper-method benchmark and explicit missing-setting choices.

- `core.py`: workbook Feature/Label mapping, reactor-run IDs and GRA.
- `models.py`: fixed regression candidates and persistence baseline.
- `evaluation.py`: chronological evaluation, lag construction and causal phase alignment.
- `figures.py`: individual image exports and SHAP explanations.
- `workflow.py`: runs current prediction, forecasting and linked-phase comparisons.
- `predict.py`: apply a saved model to new measurements.
- `target.py`: locate observed feature profiles near a desired Label.

Earlier exploratory figures remain in their original folders for reference. `results/images/paper_benchmark/` is the new paper-method output, while the existing dataset folders under `results/images/` contain chronological extensions; obsolete standalone presentation/export scripts have been removed.
