# Research results: Hydrogen production rate, Methane production rate and stage-1 information

> **Research question:** Can stage-1 information improve future MPR prediction, and which minimum set of measurements provides reliable HPR and MPR predictions?

This illustrated guide explains the existing results. It separates measured evidence from analyses still needed for a paper. Every embedded figure is one chart. The [results index](results/README.md) provides a shorter directory map; the [technical README](README.md#research-question-which-data-answer-it) provides exact column dictionaries, formulas and methods.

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

### Paper-method figure A: Hydrogen production rate — mean-preprocessed GRA

![Hydrogen production rate GRA using paper-method preprocessing](results/images/paper_benchmark/lab_scale_2l_1st_stage/gra_ranking.png)

Hydrogen content is the largest paper-method grade in the lab stage-1 data (about 0.897). This is a full-retained-series, min–max-then-mean grade. It must not be substituted for the chronological development-only, min–max-only grade of about 0.792 later in this guide: the preprocessing and observations differ.

### Paper-method figure B: Hydrogen production rate — Random Forest SHAP

![Hydrogen production rate Random Forest Shapley analysis](results/images/paper_benchmark/lab_scale_2l_1st_stage/shap_random_forest.png)

Each dot explains the random-split fitted RF, including its training and random-test observations, using named project measurements. Contribution units have been converted back to L/L/day. Choosing RF for this comparison is a project decision because the paper does not identify the estimator used in its SHAP figure. The RF is not automatically the descriptive best model in the comparison table.

### Paper-method figure C: Methane production rate — MSE versus named-input count

![Methane production rate paper-method normalized MSE by input count](results/images/paper_benchmark/lab_scale_2l_2nd_stage/mse_vs_feature_count.png)

This adapts the paper's incremental-input comparison to Methane production rate. Lower normalized MSE is better. Inputs enter in the named GRA order documented in the audit appendix. The curve evaluates many prefixes on the same random test set; its minimum is an exploratory candidate, not an independently validated minimum measurement set.

### Paper-method figure D: Methane production rate — R² versus input count

![Methane production rate paper-method R2 by input count](results/images/paper_benchmark/lab_scale_2l_2nd_stage/r2_vs_feature_count.png)

This is the separate R² counterpart. The response is explicitly Methane production rate; it is a project extension of a paper about Hydrogen production rate. The chart is not a next-day forecast.

### Direct predictor and response names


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

## Chronological research evidence: sections 1–8 below

The numbered sections below retain the chronological project results. Their forecast conclusions do not refer to the paper-method random-split scores above. This distinction is necessary because a retrospective random split cannot answer the future-Methane-production question by itself.

## 1. Main findings and reading order

| Question | What the current evidence supports | Read next |
|---|---|---|
| Can each stage predict its next-day production? | Own-stage one-day models have been evaluated. Persistence is selected in three of four tasks; only lab HPR has positive selected-predictor test R². | [Section 3](#3-future-production-what-the-own-stage-models-show) |
| Does stage 1 improve future MPR? | **Not established.** The existing stage-link comparison predicts same-day MPR, not next-day MPR. | [Section 4](#4-stage-1-information-what-the-provisional-link-shows) |
| How many inputs are useful? | The validation search identifies preferred GRA-prefix lengths for each tested model. These are not demonstrated minimum physical measurement sets. | [Section 5](#5-feature-count-what-is-selected-and-what-it-means) |
| Which measurements deserve attention? | GRA and SHAP give exploratory priorities. Their differences, redundancy and stability need to be considered alongside prediction errors. | [Section 6](#6-feature-priorities-how-to-read-gra-and-shap) |
| Can feature settings be chosen to reach a desired production? | Existing observed profiles can suggest experimental candidates. Reliable target attainment has not been demonstrated. | [Section 7](#7-next-analysis-required-to-answer-the-paper-question) |

**Overall interpretation:** the present dataset supports exploratory analysis, but it does not yet demonstrate reliable coupled forecasting or a validated minimum measurement set. A small improvement in one short test period is not sufficient to establish a general reactor effect.

## 2. Data and the three different prediction tasks

### 2.1 Experimental records

The process is **feed/wastewater → stage 1, target HPR → transferred liquid → stage 2, target MPR**. HPR and MPR are both in L/L/d. Lab and pilot results are evaluated separately.

| Data | Workbook sheet | Cultivation time | Target | Labeled observations |
|---|---|---|---|---:|
| Lab stage 1 | `Lab scale (2L)_1st stage` | Column A; days 0–80 | G: Hydrogen production rate (L/L/day) | 81 |
| Lab stage 2 | `Lab scale (2L)_2nd stage` | Column A; days 0–80 | J: Methane production rate (L/L/day) | 81 |
| Pilot stage 1 | `Pilot scale_1st stage` | Column A; startup 0–4, restart 0–28 | G: Hydrogen production rate (L/L/day), owner-corrected description | 34 |
| Pilot stage 2 | `Pilot scale_2nd stage` | Column A; startup 0–4, restart 0–28 | G: Methane production rate (L/L/day) | 34 |

The pilot stage-1 target is interpreted as HPR following the experiment owner's correction. Its original gas-content Feature headers still say CH4; the code retains those headers. Confirm sensor identity before reporting those features as hydrogen measurements in a paper.

Join stages by **scale + run + cultivation day**, not Excel row. In the lab workbook, day 10 is row 13 in stage 1 and row 16 in stage 2. A same-row join would pair different experimental days. All usable adjacent observations within the supplied runs are daily. Pilot restart boundaries must remain separate.

### 2.2 Do not mix the tasks

| Task / output folder | Inputs | Target | What it answers |
|---|---|---|---|
| `current_observation/` | That stage's measured features at day t | HPR(t) or MPR(t) | Same-day estimation once those inputs are known |
| `one_observation_ahead/` | That stage's features and Label through day t | HPR(t+1) or MPR(t+1) | Forecasting from the previous observation; one day in this workbook |
| `phase_link/` | Current stage-2 features and a phase-1 estimate generated without future phase-1 Labels | MPR(t) | Provisional **same-day** upstream-input comparison |
| Proposed coupled forecast — **not implemented** | Stage-2 history plus upstream HPR/liquid histories available through t | MPR(t+1) | The central future-MPR paper question |

Forecast errors from these tasks cannot be ranked directly when their target dates or eligible samples differ. In particular, a full timeline includes fitted training predictions; the held-out section is the evidence for generalization.

## 3. Future production: what the own-stage models show

The workflow reserves the last 20% of eligible records for testing. Earlier development records contain three expanding-window validation folds. Models and GRA-prefix lengths are selected by validation MSE. A persistence baseline predicts that tomorrow's production equals today's measured production.

| Forecast task | Validation-selected predictor | Selected input count | Development / held-out pairs | Held-out MSE | Held-out R² |
|---|---|---:|---|---:|---:|
| Lab HPR | Persistence | 1 | 64 / 16 | 1.6547 | 0.484 |
| Lab MPR | Persistence | 1 | 64 / 16 | 0.0236 | -0.472 |
| Pilot HPR | RF | 4 | 25 / 7 | 0.3594 | -8.691 |
| Pilot MPR | Persistence | 1 | 25 / 7 | 0.0020 | -0.916 |

MSE has units (L/L/d)². R² is dimensionless. Persistence's one input is the previous measured Label; it does not demonstrate that production can be forecast without measuring production. The earlier test observation is available when making each subsequent one-step prediction; this is not an unattended multi-day forecast.

### Figure 1. Lab HPR: next-day held-out production

![Lab HPR held-out one-day production timeline](results/images/lab_scale_2l_1st_stage/one_observation_ahead/production_timeline_held_out.png)

**What it shows:** blue line/area is measured HPR; red is the validation-selected next-day prediction. Tick labels identify cultivation day and run, while position follows acquisition order.

**Result:** persistence has test R² = 0.484 and MSE = 1.6547 over 16 held-out pairs. Some short-term predictability is present in this period, but the selected predictor is the previous Label, not evidence that additional feature measurements improve forecasting. The result requires confirmation in another experimental run.

### Figure 2. Lab MPR: next-day held-out production

![Lab MPR held-out one-day production timeline](results/images/lab_scale_2l_2nd_stage/one_observation_ahead/production_timeline_held_out.png)

**What it shows:** the same forecasting protocol for the methane-producing stage.

**Result:** persistence is also selected, but test R² is -0.472. The current own-stage model comparison therefore does not demonstrate reliable MPR forecasting. This is the baseline problem the proposed upstream-information analysis must improve upon.

Pilot equivalents: [HPR timeline](results/images/pilot_scale_1st_stage/one_observation_ahead/production_timeline_held_out.png) · [MPR timeline](results/images/pilot_scale_2nd_stage/one_observation_ahead/production_timeline_held_out.png). Their negative selected-predictor test R² values are reported in the table above.

## 4. Stage-1 information: what the provisional link shows

This comparison adds a phase-1 predicted Label to the current stage-2 inputs. The phase-1 RF is fitted on strictly earlier phase-1 observations and updated sequentially; the first eight acquisition-order observations supply startup history. It uses current phase-1 features, so it is an upstream estimate at the current day, not a future-HPR forecast. Past phase-1 Labels become available online, including earlier observations in the test period.

Both downstream alternatives use the same aligned observations and split. That makes the following within-scale comparisons meaningful. Their test dates differ from the full stage-2 current-observation and own-stage forecasting tasks above.

| Scale | Aligned development / test rows | Selected model without / with upstream estimate | Test MSE without upstream estimate | Test MSE with upstream estimate | Current interpretation |
|---|---|---|---:|---:|---|
| Lab | 58 / 15 | SVM / SVM | 0.1765 | 0.3825 | Worse with upstream estimate |
| Pilot | 20 / 6 | XGBoost / XGBoost | 0.0248 | 0.0238 | Small decrease; still poor generalization |

### Figure 3. Lab: same-day stage-link comparison

![Lab same-day MPR stage-link MSE comparison](results/images/lab_scale_2l_2nd_stage/phase_link/phase_link_comparison.png)

**What it shows:** held-out MSE for the validation-selected stage-2-only and stage-2-plus-upstream-estimate predictors.

**Result:** adding the upstream estimate increases MSE from 0.1765 to 0.3825 on 15 test observations. This experiment provides no evidence of improvement for the lab same-day task.

### Figure 4. Pilot: same-day stage-link comparison

![Pilot same-day MPR stage-link MSE comparison](results/images/pilot_scale_2nd_stage/phase_link/phase_link_comparison.png)

**Result:** MSE decreases from 0.0248 to 0.0238 on only six test observations. Both selected predictors still have negative test R². This is a small exploratory difference, not proof of reliable upstream benefit.

**Answer to the first research question:** the effect of stage-1 information on **future** MPR remains untested. Neither chart above should be captioned as an improvement in next-day MPR. They also do not measure transfer delay or establish a causal effect.

## 5. Feature count: what is selected and what it means

### 5.1 Read validation curves before test results

Each curve adds features in a fold-local GRA-ranked order. Lower validation MSE is better; higher validation R² is better. Stars and legend labels identify the count selected by MSE, including on the R² chart. The count is a model-input-column count, not a sensor count. Different training folds can rank different feature identities at the same prefix length.

### Figure 5. Lab HPR: MSE versus input count

![Lab HPR current-observation validation MSE versus feature count](results/images/lab_scale_2l_1st_stage/current_observation/mse_vs_feature_count.png)

**Interpretation:** the validation search selects KNN with 12 inputs for this same-day estimation task. That is the preferred tested prefix for KNN under this split; it is not proof that 12 measurements are necessary or sufficient in new experiments.

### Figure 6. Lab HPR: R² versus input count

![Lab HPR current-observation validation R2 versus feature count](results/images/lab_scale_2l_1st_stage/current_observation/r2_vs_feature_count.png)

**Interpretation:** this is validation performance, not final-test performance. Its role is model development. The selected KNN's held-out R² is -1.498, so an appealing development curve does not establish reliable HPR prediction.

### Figure 7. Lab MPR: MSE versus input count

![Lab MPR current-observation validation MSE versus feature count](results/images/lab_scale_2l_2nd_stage/current_observation/mse_vs_feature_count.png)

**Interpretation:** compare how much each additional ranked input reduces validation error. The selected current-observation model is KNN with 12 inputs, but its test performance remains poor.

### Figure 8. Lab MPR: R² versus input count

![Lab MPR current-observation validation R2 versus feature count](results/images/lab_scale_2l_2nd_stage/current_observation/r2_vs_feature_count.png)

**Interpretation:** validate the selected count on unseen dates. Lab MPR's selected predictor has test R² = -3.690; therefore this analysis has not established a reliable minimum measurement set.

### 5.2 Current-observation model-selection results across scales

| Target | Validation-selected model | Selected input count | Held-out observations | Held-out MSE | Held-out R² |
|---|---|---:|---:|---:|---:|
| Lab HPR | KNN | 12 | 17 | 14.7339 | -1.498 |
| Lab MPR | KNN | 12 | 17 | 0.0902 | -3.690 |
| Pilot HPR | KNN | 5 | 7 | 1.4814 | -38.946 |
| Pilot MPR | DT | 3 | 7 | 0.0954 | -90.571 |

All four selected current-observation predictors have negative test R². These counts should be reported as **validation-selected input counts**, not validated minimum measurement requirements. The search tests ranked prefixes rather than all possible subsets.

| Additional curve set | MSE | R² |
|---|---|---|
| Pilot HPR, same day | [Chart](results/images/pilot_scale_1st_stage/current_observation/mse_vs_feature_count.png) | [Chart](results/images/pilot_scale_1st_stage/current_observation/r2_vs_feature_count.png) |
| Pilot MPR, same day | [Chart](results/images/pilot_scale_2nd_stage/current_observation/mse_vs_feature_count.png) | [Chart](results/images/pilot_scale_2nd_stage/current_observation/r2_vs_feature_count.png) |
| Lab HPR, next day | [Chart](results/images/lab_scale_2l_1st_stage/one_observation_ahead/mse_vs_feature_count.png) | [Chart](results/images/lab_scale_2l_1st_stage/one_observation_ahead/r2_vs_feature_count.png) |
| Lab MPR, next day | [Chart](results/images/lab_scale_2l_2nd_stage/one_observation_ahead/mse_vs_feature_count.png) | [Chart](results/images/lab_scale_2l_2nd_stage/one_observation_ahead/r2_vs_feature_count.png) |
| Pilot HPR, next day | [Chart](results/images/pilot_scale_1st_stage/one_observation_ahead/mse_vs_feature_count.png) | [Chart](results/images/pilot_scale_1st_stage/one_observation_ahead/r2_vs_feature_count.png) |
| Pilot MPR, next day | [Chart](results/images/pilot_scale_2nd_stage/one_observation_ahead/mse_vs_feature_count.png) | [Chart](results/images/pilot_scale_2nd_stage/one_observation_ahead/r2_vs_feature_count.png) |

### 5.3 Convert columns to actual measurements

Several input columns are transformations of the same raw observations:

| Input columns | Actual measurement requirement | Why input count can mislead |
|---|---|---|
| pH, ΔpH1, reference-pH deviation | pH measurement and its past values | Multiple model columns can come from one sensor |
| Gas content and Δgas content | Gas composition measurement and its history | The difference is not another independent sensor |
| Residual COD and COD-removal percentages | Inlet and outlet COD assays | The two percentages are complementary |
| Residual sugar and sugar-removal percentages | Inlet and outlet sugar assays | Again, two percentages do not represent two new assays |
| Previous HPR/MPR | Earlier production-rate measurement | Persistence still requires past production measurement |

In the inspected formulas, ΔpH2 means reference pH minus measured pH, not a second temporal difference; the normalization columns multiply ΔpH by 100. These inputs must not be optimized as independent control settings. Full formulas and column mappings are in the [technical data explanation](README.md#4-data-for-question-b-what-is-the-minimum-measurement-set).

For a minimum-measurement claim, define measurement groups/costs first, then test reduced groups on identical dates. Choose the smallest group set within a prespecified acceptable validation-error tolerance, followed by independent experimental confirmation.

## 6. Feature priorities: how to read GRA and SHAP

GRA describes normalized pattern similarity with production. SHAP describes how a fitted predictor uses a feature to move its prediction. Neither establishes that changing that feature causes a production change. The all-feature RF is an explanatory comparator; it is not necessarily the selected predictive model.

### Figure 9. Lab HPR: GRA ranking

![Lab HPR GRA development ranking](results/images/lab_scale_2l_1st_stage/current_observation/gra_ranking.png)

**Result:** H2 content has the highest development GRA grade, approximately 0.792. Its normalized pattern most closely follows HPR among the tested columns. This does not establish an intervention effect, and gas composition may be connected to the production-rate calculation.

### Figure 10. Lab HPR: RF SHAP distribution

![Lab HPR all-feature RF development SHAP beeswarm](results/images/lab_scale_2l_1st_stage/current_observation/shap_all_feature_rf.png)

**How to read it:** each dot is a development observation. Horizontal position is the contribution to the RF prediction in L/L/d; red is a higher feature value and blue a lower value. SHAP importance orders rows by mean absolute contribution, so positive and negative contributions both matter.

**Result:** the RF's leading inputs are H2 content, CO2 content and ΔH2 content. Their importance supports examining gas composition, but does not show that these are independently controllable causes or sufficient inputs for accurate future HPR.

### Figure 11. Lab MPR: GRA ranking

![Lab MPR GRA development ranking](results/images/lab_scale_2l_2nd_stage/current_observation/gra_ranking.png)

**Result:** COD removal (%), whose source header is `Total COD (%)`, has the highest GRA grade, approximately 0.769.

### Figure 12. Lab MPR: RF SHAP distribution

![Lab MPR all-feature RF development SHAP beeswarm](results/images/lab_scale_2l_2nd_stage/current_observation/shap_all_feature_rf.png)

**Result:** ORP is the largest RF contributor, followed by ΔORP and H2 content. The difference from the GRA ranking is informative: normalized similarity and reliance by a nonlinear fitted model answer different questions. It is not evidence that either ranking is a proven causal ordering.

### Figure 13. Lab MPR: GRA rank stability

![Lab MPR GRA ranking across chronological training folds](results/images/lab_scale_2l_2nd_stage/current_observation/gra_rank_stability.png)

**How to read it:** each marker shows a feature's rank in one chronological training window. Rank 1 is highest. A missing marker means the feature was unavailable for ranking in that fold, not that its importance was zero.

**Interpretation:** consistent rank positions are more useful for prioritizing follow-up than a high rank that occurs only in one window. This figure assesses GRA stability only; repeated-window SHAP stability is a further analysis, not an existing result.

The all-feature RF's three largest development mean absolute SHAP contributions are:

| Dataset | Leading RF inputs, largest first | Interpretation boundary |
|---|---|---|
| Lab HPR | H2 content; CO2 content; ΔH2 content | Development RF explanation, not proof of future accuracy |
| Lab MPR | ORP; ΔORP; H2 content | Different from GRA's top COD-removal feature |
| Pilot HPR | D gas content (header CH4); pH; Δgas content | Confirm gas-feature identity before assigning hydrogen interpretation |
| Pilot MPR | pH; ΔpH2; CH4 content | pH and reference-pH deviation derive from the same measurement |

Pilot figures: [HPR GRA](results/images/pilot_scale_1st_stage/current_observation/gra_ranking.png) · [HPR SHAP](results/images/pilot_scale_1st_stage/current_observation/shap_all_feature_rf.png) · [MPR GRA](results/images/pilot_scale_2nd_stage/current_observation/gra_ranking.png) · [MPR SHAP](results/images/pilot_scale_2nd_stage/current_observation/shap_all_feature_rf.png).

Selected-predictor held-out explanations are a different output: [lab HPR](results/images/lab_scale_2l_1st_stage/current_observation/shap_selected_model_test.png) and [lab MPR](results/images/lab_scale_2l_2nd_stage/current_observation/shap_selected_model_test.png). Those explain the chosen KNN predictors on test observations; do not describe the RF development beeswarms above as explanations of the selected KNN.

## 7. Next analysis required to answer the paper question

The remaining work should build one matched next-day MPR table per scale. Every row represents a decision at day t and a measured target at day t+1 within the same run.

| Candidate | Information available by t | Response |
|---|---|---|
| Persistence | MPR(t) | MPR(t+1) |
| A: downstream history | Stage-2 features and MPR history | MPR(t+1) |
| B: A + upstream production | A plus measured HPR history | MPR(t+1) |
| C: A + upstream liquid | A plus stage-1 outlet COD/sugar and other confirmed transferred-liquid properties | MPR(t+1) |
| D: combined upstream | A plus upstream production and liquid histories | MPR(t+1) |

Use the **same target dates and split** for all five candidates. Choose model, measurement groups and plausible delays inside training/validation only. If assay availability removes rows, reevaluate the baseline on those same rows. A predicted-HPR substitute is an additional deployment scenario requiring upstream predictions generated without future information.

The workbook already contains raw transferred-liquid candidates beyond the marked-feature schema:

| Upstream variable | Lab stage-1 column | Pilot stage-1 column | Current use |
|---|---|---|---|
| Outlet COD, g/L | Y | V | Not a direct input to current marked-feature models |
| Outlet total sugar, g/L | U | R | Not a direct input to current marked-feature models |
| Inlet COD, g/L | X | U | Can characterize feed conditions; not currently directly included |
| Inlet total sugar, g/L | T | Q | Can characterize feed conditions; not currently directly included |

Raw COD/sugar assays have 35 observed values among 81 lab rows and 15 among 34 pilot rows. Future interpolation must not be used to manufacture information at earlier forecast times. Record assay/result availability, use only information known at t, and assess missingness sensitivity. Investigate transfer flow, HRT, storage, dilution and feeding changes before interpreting a selected lag as a physical delay.

### Decision rules for the paper

- Claim upstream predictive value only if upstream candidates improve on downstream-only and persistence baselines on identical unseen dates, with uncertainty/repeated-run evidence appropriate to the small time series.
- Claim a minimum measurement set only after grouped-input reduction preserves a prespecified acceptable error and generalizes to independent data. Model-column count alone is insufficient.
- Use GRA/SHAP to form experimental hypotheses, then verify proposed operating settings experimentally. Do not infer target attainability from a high-importance feature or an attractive fitted training curve.
- Keep lab and pilot findings separate until compatible variables, units and experimental conditions support an explicit cross-scale analysis.

## 8. Finding and reproducing a result

Run both documented protocols with `python -m hydrogen_gra`, or select `--protocol paper` / `--protocol chronological` explicitly. It writes individual PNG figures to `results/images/`; it creates no ZIP archives. Saved models and detailed evaluation metadata are internal artifacts under `.analysis/`.

The figures in this guide reference the canonical revised workflow directly; no images have been duplicated or combined. The proposed A–D future-MPR comparison in section 7 is a plan and is **not executed by the current command**. Earlier exploratory folders remain available but should not be mixed with this guide's current results.
