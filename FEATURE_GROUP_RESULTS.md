# Feature-group results: figures, tables and interpretation

*Vietnamese translation: [FEATURE_GROUP_RESULTS_VI.md](FEATURE_GROUP_RESULTS_VI.md).*

This page is the single guide to the **feature-group analysis** in `results/feature_groups/`. Stage 1 predicts **Hydrogen production rate**, stage 2 predicts **Methane production rate**, and each stage is analyzed separately with its **Feature** and **UseFeature** input groups. The workbook `Data/Data-v2.xlsx` holds two scales. **Sections 2–4 describe the lab scale** (2 L + 2 L, `results/feature_groups/lab_scale/`); these numbers are unchanged from the earlier `Data.xlsx` run. **Section 4b describes the pilot scale** (60 L + 550 L, `results/feature_groups/pilot_scale/`). Every figure and CSV is linked below, together with what the results do and do not establish.

The project's other result set, next-day Methane forecasting with upstream stage-1 inputs, is in `results/coupled_timeseries/` and described in [COUPLED_TIMESERIES.md](COUPLED_TIMESERIES.md). It runs on the lab scale only, because the 29-day pilot run is too short for that design. Its validation selects persistence overall. UseFeature +HPR improves the final test comparator, but reliable minimal-measurement forecasting is not yet established.

- Regenerate everything: `python -m hydrogen_gra.pipeline` (see [README §0](README.md#0-run-all-results-with-one-command)).
- Calculation details and the reference-paper relationship: [README.md](README.md).

**Current output: 151 separate PNGs and 56 CSV files** (lab 77 + 28, pilot 74 + 28). Production and SHAP quantities use L/L/d. In the figures, `COD` and `Sugar` mean COD-removal and total-sugar-removal percentages, not concentrations; their residual counterparts are separate variables. Charts use concise names without units; folders identify the stage and group.

## 1. What the analysis answers

| Question | Current evidence | Appropriate conclusion |
|---|---|---|
| Which variables resemble production patterns? | GRA rankings per stage/group (min–max + mean), plus a min–max-only sensitivity check | Descriptive group-local associations; stage-1 UseFeature and stage-2 Feature orders depend on the preprocessing |
| Which variables does the fitted model use? | All-input RF SHAP per stage/group, reconstruction-checked | Model reliance, not causal control |
| How does input count affect scores? | Five algorithms, every GRA prefix, identical random test rows | Observed feature-count tradeoff on this split |
| How do the five all-input models compare? | Test scatters, R² bar and full-precision CSVs | Comparable all-input retrospective test results |
| How do predictions follow cultivation time? | Experimental/predicted 3D ribbons | Full-series visualization that includes fitted training observations |
| Does stage 1 improve future stage-2 MPR? | Separate chronological coupled workflow | See [COUPLED_TIMESERIES.md](COUPLED_TIMESERIES.md) |
| What is the reliable minimum measurement set? | Best observed prefixes on a reused test set | Candidates exist; reliability and minimum sensor count are not established |

## 2. Data and cohorts

The lab-scale source is the `Lab scale (2L)_*` sheets of `Data/Data-v2.xlsx` (identical to the earlier `Data/Data.xlsx`), with 81 daily labeled observations per stage. Within-run interpolation and exclusion of unresolved leading assays keep days 2–80.

**Data-quality exclusion.** Stage 1 day 58 (Excel row 61) has the remark `排氣管線未接，數據缺失` ("exhaust line not connected, data missing"). Its biogas rate, and therefore its production value, was typed in by hand rather than metered. It is excluded as a Label by default; its measured inputs still take part in interpolation. That leaves **78 stage-1 rows (62 training / 16 test)** and **79 stage-2 rows (63 / 16)**, shared by both input groups of a stage. Removing the row changed the seed-42 split, so stage-1 scores are not comparable with results produced before this exclusion. `--keep-flagged-labels` restores the earlier cohort.

Feature and UseFeature are exact, disjoint marker groups: five stage-1 and six stage-2 Feature inputs, and seven UseFeature inputs in each stage. These include derived daily changes and residual/removal percentages, so column count does not equal independent measurement or sensor count. Sparse COD/sugar assays contribute 35 genuinely observed pairs per variable. The variable scatters show only observed pairs; interpolated values are not drawn as extra assays.

## 3. Downloads and summary (lab scale)

| Stage | Response | Group | R² | MSE | Predictions | GRA sensitivity |
|---|---|---|---|---|---|---|
| 1 | Hydrogen production rate | Feature | [CSV](results/feature_groups/lab_scale/1st_stage/Feature/r2_table.csv) | [CSV](results/feature_groups/lab_scale/1st_stage/Feature/mse_table.csv) | [CSV](results/feature_groups/lab_scale/1st_stage/Feature/predictions_all_features.csv) | [CSV](results/feature_groups/lab_scale/1st_stage/Feature/gra_sensitivity.csv) |
| 1 | Hydrogen production rate | UseFeature | [CSV](results/feature_groups/lab_scale/1st_stage/UseFeature/r2_table.csv) | [CSV](results/feature_groups/lab_scale/1st_stage/UseFeature/mse_table.csv) | [CSV](results/feature_groups/lab_scale/1st_stage/UseFeature/predictions_all_features.csv) | [CSV](results/feature_groups/lab_scale/1st_stage/UseFeature/gra_sensitivity.csv) |
| 2 | Methane production rate | Feature | [CSV](results/feature_groups/lab_scale/2nd_stage/Feature/r2_table.csv) | [CSV](results/feature_groups/lab_scale/2nd_stage/Feature/mse_table.csv) | [CSV](results/feature_groups/lab_scale/2nd_stage/Feature/predictions_all_features.csv) | [CSV](results/feature_groups/lab_scale/2nd_stage/Feature/gra_sensitivity.csv) |
| 2 | Methane production rate | UseFeature | [CSV](results/feature_groups/lab_scale/2nd_stage/UseFeature/r2_table.csv) | [CSV](results/feature_groups/lab_scale/2nd_stage/UseFeature/mse_table.csv) | [CSV](results/feature_groups/lab_scale/2nd_stage/UseFeature/predictions_all_features.csv) | [CSV](results/feature_groups/lab_scale/2nd_stage/UseFeature/gra_sensitivity.csv) |

Every table CSV has the same rows and columns as its PNG, at full precision.

### All-input comparison

| Stage / group | Lowest-MSE all-input model | Inputs | Test R² | Test MSE |
|---|---|---:|---:|---:|
| Stage 1 / Feature | KNN | 5 | 0.8200 | 2.5901 |
| Stage 1 / UseFeature | RF | 7 | 0.7480 | 3.6253 |
| Stage 2 / Feature | KNN | 6 | 0.7346 | 0.0186 |
| Stage 2 / UseFeature | KNN | 7 | 0.7273 | 0.0191 |

These describe one fixed random split, not independently validated recommendations.

## 4. Lab scale: results by stage and input group

**How to read these sections** (applies to all four):

- **GRA vs SHAP.** GRA measures group-local normalized sequence similarity; SHAP explains the all-input Random Forest. They are different notions of relevance, and neither establishes a causal effect.
- **Feature-count tables.** Row k uses the first k inputs in GRA order. Bold values are each model's best observed prefix on the reused test set. MSE is in squared L/L/d after inverse scaling, and lower is better. More inputs need not improve scores.
- **All-input scatters, R² bar and 3D timeline.** These use **all** marked inputs for every model, so their scores equal the **last row** of the R² table, not necessarily its bold maximum. In the scatters, grey points are test observations and the red line is a descriptive linear fit; R²/MSE score the original predictions, and the line does not recalibrate them. The 3D timeline (blue measured, red predicted) uses the lowest-test-MSE all-input model, a descriptive choice. It covers training and test rows, so it is not an independent future forecast.
- **Variable charts.** Observed feature/production pairs only. The red OLS line and optional green band (feature IQR among top-quartile production) are descriptive, not a verified optimum.

### 4.1 Stage 1 — Feature

**Response:** Hydrogen production rate. **Inputs:** 5. **Common rows:** 78; training/test: 62/16.

**Order of added inputs (GRA):** H₂ content → pH → Residual COD → CO₂ content → Residual sugar.

![Hydrogen production rate GRA](results/feature_groups/lab_scale/1st_stage/Feature/gra_ranking.png)

![Hydrogen production rate SHAP](results/feature_groups/lab_scale/1st_stage/Feature/shap_beeswarm.png)

GRA sensitivity: [CSV](results/feature_groups/lab_scale/1st_stage/Feature/gra_sensitivity.csv). Both GRA preprocessings give the same order.

![Hydrogen production rate R² table](results/feature_groups/lab_scale/1st_stage/Feature/r2_table.png)

![Hydrogen production rate MSE table](results/feature_groups/lab_scale/1st_stage/Feature/mse_table.png)

Tables: [R² CSV](results/feature_groups/lab_scale/1st_stage/Feature/r2_table.csv) · [MSE CSV](results/feature_groups/lab_scale/1st_stage/Feature/mse_table.csv) · [all prefix records](results/feature_groups/lab_scale/1st_stage/Feature/feature_count_metrics.csv). Curves: [R² vs input count](results/feature_groups/lab_scale/1st_stage/Feature/r2_vs_feature_count.png) · [MSE vs input count](results/feature_groups/lab_scale/1st_stage/Feature/mse_vs_feature_count.png).

| Model | All-input test R² | All-input test MSE | Best observed prefix (R²) | Scatter |
|---|---:|---:|---|---|
| SVM | 0.8149 | 2.6631 | k = 5 (0.8149) | [Open](results/feature_groups/lab_scale/1st_stage/Feature/SVM_predicted_vs_measured.png) |
| DT | 0.6113 | 5.5917 | k = 4 (0.9477) | [Open](results/feature_groups/lab_scale/1st_stage/Feature/DT_predicted_vs_measured.png) |
| RF | 0.7913 | 3.0021 | k = 5 (0.7913) | [Open](results/feature_groups/lab_scale/1st_stage/Feature/RF_predicted_vs_measured.png) |
| XGBoost | 0.7674 | 3.3461 | k = 4 (0.8761) | [Open](results/feature_groups/lab_scale/1st_stage/Feature/XGBoost_predicted_vs_measured.png) |
| KNN | 0.8200 | 2.5901 | k = 5 (0.8200) | [Open](results/feature_groups/lab_scale/1st_stage/Feature/KNN_predicted_vs_measured.png) |

![KNN measured versus predicted Hydrogen production rate](results/feature_groups/lab_scale/1st_stage/Feature/KNN_predicted_vs_measured.png)

![Hydrogen production rate all-input R² comparison](results/feature_groups/lab_scale/1st_stage/Feature/r2_model_comparison.png)

![Hydrogen production rate experimental and predicted 3D timeline](results/feature_groups/lab_scale/1st_stage/Feature/production_timeline_3d.png)

The 3D timeline uses **KNN**, the lowest all-input test MSE. [Prediction CSV](results/feature_groups/lab_scale/1st_stage/Feature/predictions_all_features.csv) · [all-input metrics and fit lines](results/feature_groups/lab_scale/1st_stage/Feature/all_feature_model_metrics.csv).

| Variable | Observed pairs | Figure |
|---|---:|---|
| H₂ content | 78 | [Open](results/feature_groups/lab_scale/1st_stage/Feature/variable_D_hydrogen_content.png) |
| CO₂ content | 78 | [Open](results/feature_groups/lab_scale/1st_stage/Feature/variable_H_carbon_dioxide_content.png) |
| pH | 78 | [Open](results/feature_groups/lab_scale/1st_stage/Feature/variable_K_ph.png) |
| Residual sugar | 35 | [Open](results/feature_groups/lab_scale/1st_stage/Feature/variable_V_residual_total_sugar.png) |
| Residual COD | 35 | [Open](results/feature_groups/lab_scale/1st_stage/Feature/variable_Z_residual_cod.png) |

### 4.2 Stage 1 — UseFeature

**Response:** Hydrogen production rate. **Inputs:** 7. **Common rows:** 78; training/test: 62/16.

**Order of added inputs (GRA):** Sugar → COD → ΔpH1 → ΔH₂ content → ΔORP → ΔCO₂ content → ΔpH2.

![Hydrogen production rate GRA](results/feature_groups/lab_scale/1st_stage/UseFeature/gra_ranking.png)

![Hydrogen production rate SHAP](results/feature_groups/lab_scale/1st_stage/UseFeature/shap_beeswarm.png)

GRA sensitivity: [CSV](results/feature_groups/lab_scale/1st_stage/UseFeature/gra_sensitivity.csv). **Sensitive:** with min–max only, Sugar drops from 1st to 7th and COD becomes 1st (Spearman 0.14).

![Hydrogen production rate R² table](results/feature_groups/lab_scale/1st_stage/UseFeature/r2_table.png)

![Hydrogen production rate MSE table](results/feature_groups/lab_scale/1st_stage/UseFeature/mse_table.png)

Tables: [R² CSV](results/feature_groups/lab_scale/1st_stage/UseFeature/r2_table.csv) · [MSE CSV](results/feature_groups/lab_scale/1st_stage/UseFeature/mse_table.csv) · [all prefix records](results/feature_groups/lab_scale/1st_stage/UseFeature/feature_count_metrics.csv). Curves: [R² vs input count](results/feature_groups/lab_scale/1st_stage/UseFeature/r2_vs_feature_count.png) · [MSE vs input count](results/feature_groups/lab_scale/1st_stage/UseFeature/mse_vs_feature_count.png).

| Model | All-input test R² | All-input test MSE | Best observed prefix (R²) | Scatter |
|---|---:|---:|---|---|
| SVM | 0.4616 | 7.7456 | k = 2 (0.7672) | [Open](results/feature_groups/lab_scale/1st_stage/UseFeature/SVM_predicted_vs_measured.png) |
| DT | 0.7053 | 4.2391 | k = 5 (0.8427) | [Open](results/feature_groups/lab_scale/1st_stage/UseFeature/DT_predicted_vs_measured.png) |
| RF | 0.7480 | 3.6253 | k = 2 (0.7713) | [Open](results/feature_groups/lab_scale/1st_stage/UseFeature/RF_predicted_vs_measured.png) |
| XGBoost | 0.6145 | 5.5462 | k = 5 (0.6995) | [Open](results/feature_groups/lab_scale/1st_stage/UseFeature/XGBoost_predicted_vs_measured.png) |
| KNN | 0.7031 | 4.2720 | k = 6 (0.7269) | [Open](results/feature_groups/lab_scale/1st_stage/UseFeature/KNN_predicted_vs_measured.png) |

![RF measured versus predicted Hydrogen production rate](results/feature_groups/lab_scale/1st_stage/UseFeature/RF_predicted_vs_measured.png)

![Hydrogen production rate all-input R² comparison](results/feature_groups/lab_scale/1st_stage/UseFeature/r2_model_comparison.png)

![Hydrogen production rate experimental and predicted 3D timeline](results/feature_groups/lab_scale/1st_stage/UseFeature/production_timeline_3d.png)

The 3D timeline uses **RF**, the lowest all-input test MSE. [Prediction CSV](results/feature_groups/lab_scale/1st_stage/UseFeature/predictions_all_features.csv) · [all-input metrics and fit lines](results/feature_groups/lab_scale/1st_stage/UseFeature/all_feature_model_metrics.csv).

| Variable | Observed pairs | Figure |
|---|---:|---|
| ΔH₂ content | 78 | [Open](results/feature_groups/lab_scale/1st_stage/UseFeature/variable_E_daily_hydrogen_content_change.png) |
| ΔCO₂ content | 78 | [Open](results/feature_groups/lab_scale/1st_stage/UseFeature/variable_I_daily_carbon_dioxide_content_change.png) |
| ΔpH1 | 78 | [Open](results/feature_groups/lab_scale/1st_stage/UseFeature/variable_M_daily_ph_change_100.png) |
| ΔpH2 | 78 | [Open](results/feature_groups/lab_scale/1st_stage/UseFeature/variable_O_reference_ph_deviation_100.png) |
| ΔORP | 78 | [Open](results/feature_groups/lab_scale/1st_stage/UseFeature/variable_Q_daily_oxidation_reduction_potential_change_mv.png) |
| Sugar | 35 | [Open](results/feature_groups/lab_scale/1st_stage/UseFeature/variable_W_total_sugar_removal.png) |
| COD | 35 | [Open](results/feature_groups/lab_scale/1st_stage/UseFeature/variable_AA_cod_removal.png) |

### 4.3 Stage 2 — Feature

**Response:** Methane production rate. **Inputs:** 6. **Common rows:** 79; training/test: 63/16.

**Order of added inputs (GRA):** pH → CH₄ content → Residual sugar → Residual COD → ORP → H₂ content.

![Methane production rate GRA](results/feature_groups/lab_scale/2nd_stage/Feature/gra_ranking.png)

![Methane production rate SHAP](results/feature_groups/lab_scale/2nd_stage/Feature/shap_beeswarm.png)

GRA sensitivity: [CSV](results/feature_groups/lab_scale/2nd_stage/Feature/gra_sensitivity.csv). **Sensitive:** one H₂-content spike (day 3) flattens all grades to 0.961–0.990; min–max only swaps pH and CH₄ content. Residual COD (r = −0.85) ranks low because GRA ignores sign.

![Methane production rate R² table](results/feature_groups/lab_scale/2nd_stage/Feature/r2_table.png)

![Methane production rate MSE table](results/feature_groups/lab_scale/2nd_stage/Feature/mse_table.png)

Tables: [R² CSV](results/feature_groups/lab_scale/2nd_stage/Feature/r2_table.csv) · [MSE CSV](results/feature_groups/lab_scale/2nd_stage/Feature/mse_table.csv) · [all prefix records](results/feature_groups/lab_scale/2nd_stage/Feature/feature_count_metrics.csv). Curves: [R² vs input count](results/feature_groups/lab_scale/2nd_stage/Feature/r2_vs_feature_count.png) · [MSE vs input count](results/feature_groups/lab_scale/2nd_stage/Feature/mse_vs_feature_count.png).

| Model | All-input test R² | All-input test MSE | Best observed prefix (R²) | Scatter |
|---|---:|---:|---|---|
| SVM | 0.6365 | 0.0254 | k = 3 (0.8045) | [Open](results/feature_groups/lab_scale/2nd_stage/Feature/SVM_predicted_vs_measured.png) |
| DT | 0.5392 | 0.0322 | k = 5 (0.6089) | [Open](results/feature_groups/lab_scale/2nd_stage/Feature/DT_predicted_vs_measured.png) |
| RF | 0.6888 | 0.0218 | k = 3 (0.8552) | [Open](results/feature_groups/lab_scale/2nd_stage/Feature/RF_predicted_vs_measured.png) |
| XGBoost | 0.5494 | 0.0315 | k = 2 (0.7578) | [Open](results/feature_groups/lab_scale/2nd_stage/Feature/XGBoost_predicted_vs_measured.png) |
| KNN | 0.7346 | 0.0186 | k = 4 (0.8473) | [Open](results/feature_groups/lab_scale/2nd_stage/Feature/KNN_predicted_vs_measured.png) |

![KNN measured versus predicted Methane production rate](results/feature_groups/lab_scale/2nd_stage/Feature/KNN_predicted_vs_measured.png)

![Methane production rate all-input R² comparison](results/feature_groups/lab_scale/2nd_stage/Feature/r2_model_comparison.png)

![Methane production rate experimental and predicted 3D timeline](results/feature_groups/lab_scale/2nd_stage/Feature/production_timeline_3d.png)

The 3D timeline uses **KNN**, the lowest all-input test MSE. [Prediction CSV](results/feature_groups/lab_scale/2nd_stage/Feature/predictions_all_features.csv) · [all-input metrics and fit lines](results/feature_groups/lab_scale/2nd_stage/Feature/all_feature_model_metrics.csv).

| Variable | Observed pairs | Figure |
|---|---:|---|
| H₂ content | 79 | [Open](results/feature_groups/lab_scale/2nd_stage/Feature/variable_D_hydrogen_content.png) |
| CH₄ content | 79 | [Open](results/feature_groups/lab_scale/2nd_stage/Feature/variable_G_methane_content.png) |
| pH | 79 | [Open](results/feature_groups/lab_scale/2nd_stage/Feature/variable_O_ph.png) |
| ORP | 79 | [Open](results/feature_groups/lab_scale/2nd_stage/Feature/variable_T_oxidation_reduction_potential_mv.png) |
| Residual sugar | 35 | [Open](results/feature_groups/lab_scale/2nd_stage/Feature/variable_Z_residual_total_sugar.png) |
| Residual COD | 35 | [Open](results/feature_groups/lab_scale/2nd_stage/Feature/variable_AD_residual_cod.png) |

### 4.4 Stage 2 — UseFeature

**Response:** Methane production rate. **Inputs:** 7. **Common rows:** 79; training/test: 63/16.

**Order of added inputs (GRA):** COD → ΔH₂ content → ΔpH1 → ΔORP → ΔCH₄ content → Sugar → ΔpH2.

![Methane production rate GRA](results/feature_groups/lab_scale/2nd_stage/UseFeature/gra_ranking.png)

![Methane production rate SHAP](results/feature_groups/lab_scale/2nd_stage/UseFeature/shap_beeswarm.png)

GRA sensitivity: [CSV](results/feature_groups/lab_scale/2nd_stage/UseFeature/gra_sensitivity.csv). Min–max only moves Sugar from 6th to 4th (Spearman 0.86).

![Methane production rate R² table](results/feature_groups/lab_scale/2nd_stage/UseFeature/r2_table.png)

![Methane production rate MSE table](results/feature_groups/lab_scale/2nd_stage/UseFeature/mse_table.png)

Tables: [R² CSV](results/feature_groups/lab_scale/2nd_stage/UseFeature/r2_table.csv) · [MSE CSV](results/feature_groups/lab_scale/2nd_stage/UseFeature/mse_table.csv) · [all prefix records](results/feature_groups/lab_scale/2nd_stage/UseFeature/feature_count_metrics.csv). Curves: [R² vs input count](results/feature_groups/lab_scale/2nd_stage/UseFeature/r2_vs_feature_count.png) · [MSE vs input count](results/feature_groups/lab_scale/2nd_stage/UseFeature/mse_vs_feature_count.png).

| Model | All-input test R² | All-input test MSE | Best observed prefix (R²) | Scatter |
|---|---:|---:|---|---|
| SVM | 0.6740 | 0.0228 | k = 6 (0.7834) | [Open](results/feature_groups/lab_scale/2nd_stage/UseFeature/SVM_predicted_vs_measured.png) |
| DT | 0.3148 | 0.0479 | k = 3 (0.5200) | [Open](results/feature_groups/lab_scale/2nd_stage/UseFeature/DT_predicted_vs_measured.png) |
| RF | 0.7055 | 0.0206 | k = 6 (0.7080) | [Open](results/feature_groups/lab_scale/2nd_stage/UseFeature/RF_predicted_vs_measured.png) |
| XGBoost | 0.5007 | 0.0349 | k = 6 (0.6736) | [Open](results/feature_groups/lab_scale/2nd_stage/UseFeature/XGBoost_predicted_vs_measured.png) |
| KNN | 0.7273 | 0.0191 | k = 7 (0.7273) | [Open](results/feature_groups/lab_scale/2nd_stage/UseFeature/KNN_predicted_vs_measured.png) |

![KNN measured versus predicted Methane production rate](results/feature_groups/lab_scale/2nd_stage/UseFeature/KNN_predicted_vs_measured.png)

![Methane production rate all-input R² comparison](results/feature_groups/lab_scale/2nd_stage/UseFeature/r2_model_comparison.png)

![Methane production rate experimental and predicted 3D timeline](results/feature_groups/lab_scale/2nd_stage/UseFeature/production_timeline_3d.png)

The 3D timeline uses **KNN**, the lowest all-input test MSE. [Prediction CSV](results/feature_groups/lab_scale/2nd_stage/UseFeature/predictions_all_features.csv) · [all-input metrics and fit lines](results/feature_groups/lab_scale/2nd_stage/UseFeature/all_feature_model_metrics.csv).

| Variable | Observed pairs | Figure |
|---|---:|---|
| ΔH₂ content | 76 | [Open](results/feature_groups/lab_scale/2nd_stage/UseFeature/variable_E_daily_hydrogen_content_change.png) |
| ΔCH₄ content | 79 | [Open](results/feature_groups/lab_scale/2nd_stage/UseFeature/variable_H_daily_methane_content_change.png) |
| ΔpH1 | 79 | [Open](results/feature_groups/lab_scale/2nd_stage/UseFeature/variable_Q_daily_ph_change_100.png) |
| ΔpH2 | 79 | [Open](results/feature_groups/lab_scale/2nd_stage/UseFeature/variable_S_reference_ph_deviation_100.png) |
| ΔORP | 79 | [Open](results/feature_groups/lab_scale/2nd_stage/UseFeature/variable_U_daily_oxidation_reduction_potential_change_mv.png) |
| Sugar | 35 | [Open](results/feature_groups/lab_scale/2nd_stage/UseFeature/variable_AA_total_sugar_removal.png) |
| COD | 35 | [Open](results/feature_groups/lab_scale/2nd_stage/UseFeature/variable_AE_cod_removal.png) |

## 4b. Pilot scale (60 L + 550 L)

The pilot sheets are analysed with exactly the same code and settings as the lab sheets. Results are in `results/feature_groups/pilot_scale/<stage>/<group>/`, with the same file names as in section 4. **Read every pilot score with its size in mind:** 29 days, 15 of them with assays, and a random test set of only **6 days** (days 8, 9, 12, 16, 22 and 27). One unusual test day can swing R² by more than 1.

| Stage / group | Inputs | GRA order (min–max + mean) | Largest mean \|SHAP\| (L/L/d) | GRA min–max-only agreement | Lowest-MSE all-input model (test R², MSE) |
|---|---:|---|---|---:|---|
| Stage 1 / Feature | 5 | pH 0.908 > H₂ content 0.869 > ORP 0.847 > Residual COD 0.822 > Residual sugar 0.817 | Residual COD 0.47, pH 0.30, Residual sugar 0.19 | 1.00 | RF (0.78, 0.28) |
| Stage 1 / UseFeature | 6 | ΔpH1 0.745 > Sugar 0.737 > COD 0.715 > ΔH₂ 0.700 > ΔORP 0.698 > ΔpH2 0.590 | COD 0.40, ΔpH2 0.37, Sugar 0.16 | −0.26 | RF (0.58, 0.55) |
| Stage 2 / Feature | 9 | pH 0.890 > CH₄ content 0.859 > ΔORP 0.835 > ΔCH₄ 0.824 > ΔpH1 0.808 > ORP 0.778 > Residual sugar 0.766 > Residual COD 0.702 > ΔpH2 0.639 | pH 0.13, ΔpH2 0.06 | 0.98 | KNN (0.41, 0.011) |
| Stage 2 / UseFeature | 2 | COD 0.796 > Sugar 0.758 | COD 0.14, Sugar 0.04 | — (2 inputs) | SVM (0.65, 0.0064) |

Files per group: [Stage 1 Feature](results/feature_groups/pilot_scale/1st_stage/Feature/) · [Stage 1 UseFeature](results/feature_groups/pilot_scale/1st_stage/UseFeature/) · [Stage 2 Feature](results/feature_groups/pilot_scale/2nd_stage/Feature/) · [Stage 2 UseFeature](results/feature_groups/pilot_scale/2nd_stage/UseFeature/). Each folder has `gra_ranking.png`, `shap_beeswarm.png`, `r2_table.csv`, `mse_table.csv`, the five prediction scatters, `production_timeline_3d.png` and one `variable_*.png` per input.

**What the pilot results show**

- **Stage 1 (hydrogen).** At the pilot scale, **pH ranks first by GRA, and residual COD and pH carry the most SHAP**. At the lab scale, H₂ content and residual sugar dominated. The pilot H₂ content stays in a narrower band (31–52 %, against 17–56 % in the lab), so it explains less of the day-to-day change in HPR. The RF with all five Feature inputs reaches test R² 0.78, but on 6 test days.
- **Stage 2 (methane), Feature group.** Every model with 1 to 9 inputs has a negative test R² except SVM and KNN with 8–9 inputs (best 0.41). The 6 test days include day 9 (MPR 0.87, the highest value of the run, the day before the methane-tank gas leak was found) and day 16 (a dip to 0.47). Both are outside what 23 training days can teach a model. **The pilot stage-2 Feature models do not predict MPR reliably.**
- **Stage 2, UseFeature group.** It has only the two removal percentages, because the pilot sheet marks its daily differences as `Feature`. SVM reaches R² 0.65 on the 6 test days with these two inputs. Its mean |SHAP| for COD removal is three times that for sugar removal.
- **GRA preprocessing matters again.** In stage-1 UseFeature, the min–max-only order disagrees with the reported one (Spearman −0.26), as in the lab stage-1 UseFeature group (0.14). There, too, prefix curves are not a stable "most important first" order.
- **The two scales do not agree on the order of inputs.** Shared inputs rank differently by GRA and SHAP at the two scales; see the lab-vs-pilot comparison in [SENSOR_DESIGN.md](SENSOR_DESIGN.md#lab-scale-vs-pilot-scale). Any input ranking from one 29-day run is therefore a hypothesis, not a transferable result.

## 5. Limitations of these results

**Retrospective, not forecasting.** Full-series interpolation can use a later assay to fill an earlier gap, and GRA is computed on all retained sequences before the split. Each model's scalers fit only training rows, but the pipeline is still not an untouched temporal evaluation. Reusing the same random test set to inspect many prefixes and to choose the displayed model further limits any selection claim.

**The GRA order is fragile on these data** (`gra_sensitivity.csv`). Dividing min–max sequences by their mean lets one stage-2 H₂-content spike set Δmax ≈ 97 × the median difference. That compresses all stage-2 Feature grades into 0.961–0.990. In stage-1 UseFeature, the min–max-only order barely agrees with the reported one (Spearman 0.14; Sugar moves from 1st to 7th). Deng GRA also ignores direction. Residual COD, the strongest stage-2 association (r = −0.85), ranks 4th of 6, and its complement COD = 100 − Residual COD gets a different grade. Prefix curves for these groups should not be read as a stable "most important first" order.

**Linked inputs.** A minimum-measurement claim needs derived quantities grouped together. pH, ΔpH1 and reference-pH deviation share pH measurements; gas fractions and their changes share gas measurements; residual and removal percentages are complements. SHAP cannot show that independently adjusting algebraically linked inputs will cause the desired change. Gas composition also enters the formula that defines the production response.

**Small pilot cohort.** The pilot run has 29 days and a 6-day random test set. Its scores have very wide uncertainty, and its prefix curves are noisier still.

**Future stage-2 production** is a different question, answered with chronological validation in [COUPLED_TIMESERIES.md](COUPLED_TIMESERIES.md). The same-observation scores on this page cannot answer it.

## 6. Reporting

Use the figures and CSVs on this page, not numbers from the reference paper or from earlier result folders. Report the source path/hash, measured versus imputed counts, the excluded flagged Label, target units, the random split, GRA preprocessing and its sensitivity, model parameters, prefix membership and the reused-test limitation. A truthful description is "retrospective GRA-ranked model comparison for measured Hydrogen and Methane production rates." Reserve "future forecast," "validated optimum" and "minimum sensor set" for separately designed and confirmed experiments.

Internal provenance (`analysis.json`, `machine_learning.json`, the explanatory RF model) is under `.analysis/feature_groups/<scale>/<stage>/<group>/`. For the pilot stage-1 sheet it also lists the `header_corrections` (CH4 → H2 headers). It records source hash, row membership, exclusions, model settings, SHAP checks, prefix scores and GRA sensitivity diagnostics.
