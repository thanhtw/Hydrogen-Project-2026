# Current results: separate figures and downloadable tables

The connected next-day Methane-production experiment is now implemented separately: [COUPLED_TIMESERIES.md](COUPLED_TIMESERIES.md). Run `python -m hydrogen_gra.coupled` for chronological validation, upstream ablations, delay diagnostics, SHAP, individual figures and CSV results. Its current overall validation choice is persistence; UseFeature +HPR improves the final test comparator, but reliable minimal-measurement forecasting is not yet established. The retrospective results below retain their original evaluation scope.


The current run reads `Data/Data.xlsx`, because `Data/V2-Data.xlsx` is absent. The code still prefers the V2-named workbook when present. Both stages contain Feature and UseFeature markers, analyzed separately. All charts use concise names with no parenthesized units or stage/group title suffixes; folders identify the analysis.

**Current output: 77 separate PNGs and 24 CSV files.** Production and SHAP quantities use L/L/d. `COD`/`Sugar` denote removal percentages; their residual counterparts are separate variables. See [README.md](README.md) for calculation details and [RESEARCH_RESULTS.md](RESEARCH_RESULTS.md) for interpretation.

## 1. Download the tables or open each analysis

| Stage | Target | Group | R² CSV | MSE CSV | Prediction CSV |
|---|---|---|---|---|---|
| 1 | Hydrogen production rate | Feature | [Download](results/v2/1st_stage/Feature/r2_table.csv) | [Download](results/v2/1st_stage/Feature/mse_table.csv) | [Download](results/v2/1st_stage/Feature/predictions_all_features.csv) |
| 1 | Hydrogen production rate | UseFeature | [Download](results/v2/1st_stage/UseFeature/r2_table.csv) | [Download](results/v2/1st_stage/UseFeature/mse_table.csv) | [Download](results/v2/1st_stage/UseFeature/predictions_all_features.csv) |
| 2 | Methane production rate | Feature | [Download](results/v2/2nd_stage/Feature/r2_table.csv) | [Download](results/v2/2nd_stage/Feature/mse_table.csv) | [Download](results/v2/2nd_stage/Feature/predictions_all_features.csv) |
| 2 | Methane production rate | UseFeature | [Download](results/v2/2nd_stage/UseFeature/r2_table.csv) | [Download](results/v2/2nd_stage/UseFeature/mse_table.csv) | [Download](results/v2/2nd_stage/UseFeature/predictions_all_features.csv) |

Every table CSV has the same numeric rows/columns as its PNG, at full precision. R²/MSE versus feature count tests prefixes from 1 to all inputs. The five model scatters and R² bar instead use the all-input endpoint, so their scores match the last table row. The 3D timeline uses the lowest-test-MSE all-input model; this is a descriptive test-sweep choice and includes fitted training observations.

## 2. 1st stage — Feature

**Response:** Hydrogen production rate. **Inputs:** 5. **Common rows:** 79; training/test: 63/16.

**Order of added inputs:** H₂ content → pH → Residual COD → CO₂ content → Residual sugar.

### GRA and SHAP

![Hydrogen production rate GRA](results/v2/1st_stage/Feature/gra_ranking.png)

![Hydrogen production rate SHAP](results/v2/1st_stage/Feature/shap_beeswarm.png)

GRA shows group-local normalized sequence similarity; SHAP explains the all-input RF. These are different notions of feature relevance and do not establish causal effects.

### Feature-count metric tables

![Hydrogen production rate R2 table](results/v2/1st_stage/Feature/r2_table.png)

[R² CSV](results/v2/1st_stage/Feature/r2_table.csv). Bold values are each model's best observed prefix on the reused test set.

![Hydrogen production rate MSE table](results/v2/1st_stage/Feature/mse_table.png)

[MSE CSV](results/v2/1st_stage/Feature/mse_table.csv). Lower MSE is better; units are squared L/L/d.

Separate curves: [MSE versus input count](results/v2/1st_stage/Feature/mse_vs_feature_count.png) · [R² versus input count](results/v2/1st_stage/Feature/r2_vs_feature_count.png). Full numeric records and prefix membership: [CSV](results/v2/1st_stage/Feature/feature_count_metrics.csv).

### Five separate all-input prediction scatters

| Model | Scatter figure | Test R² | Test MSE |
|---|---|---:|---:|
| SVM | [Open](results/v2/1st_stage/Feature/SVM_predicted_vs_measured.png) | 0.8226 | 2.5253 |
| DT | [Open](results/v2/1st_stage/Feature/DT_predicted_vs_measured.png) | 0.8011 | 2.8322 |
| RF | [Open](results/v2/1st_stage/Feature/RF_predicted_vs_measured.png) | 0.7516 | 3.5367 |
| XGBoost | [Open](results/v2/1st_stage/Feature/XGBoost_predicted_vs_measured.png) | 0.6306 | 5.2589 |
| KNN | [Open](results/v2/1st_stage/Feature/KNN_predicted_vs_measured.png) | 0.8368 | 2.3236 |

Illustrative KNN test scatter:

![KNN measured versus predicted Hydrogen production rate](results/v2/1st_stage/Feature/KNN_predicted_vs_measured.png)

Grey points are test observations, red is a descriptive linear fit. Annotated R²/MSE score the original model predictions; fitting this red line does not recalibrate or improve those scores. All-input metrics and line coefficients: [CSV](results/v2/1st_stage/Feature/all_feature_model_metrics.csv).

### All-input model R² comparison

![Hydrogen production rate all-input model R2 comparison](results/v2/1st_stage/Feature/r2_model_comparison.png)

These values match the final input-count row, not necessarily the bold maxima from different prefixes.

### Experimental versus predicted production over cultivation time

![Hydrogen production rate experimental and predicted 3D timeline](results/v2/1st_stage/Feature/production_timeline_3d.png)

Blue is measured production, red is KNN using all inputs. The full retained series includes training and random-test predictions; this is not an independently forecast future sequence. The model was chosen descriptively by the lowest all-input test MSE. [Full prediction CSV](results/v2/1st_stage/Feature/predictions_all_features.csv) records cultivation day, original Excel row and partition.

### One measured production-versus-variable chart per input

| Variable | Observed pairs | Figure |
|---|---:|---|
| H₂ content | 79 | [Open](results/v2/1st_stage/Feature/variable_D_hydrogen_content.png) |
| CO₂ content | 79 | [Open](results/v2/1st_stage/Feature/variable_H_carbon_dioxide_content.png) |
| pH | 79 | [Open](results/v2/1st_stage/Feature/variable_K_ph.png) |
| Residual sugar | 35 | [Open](results/v2/1st_stage/Feature/variable_V_residual_total_sugar.png) |
| Residual COD | 35 | [Open](results/v2/1st_stage/Feature/variable_Z_residual_cod.png) |

Variable charts use observed pairs only. Their red lines and optional green high-production bands are descriptive; they are not proof of an optimum.

## 3. 1st stage — UseFeature

**Response:** Hydrogen production rate. **Inputs:** 7. **Common rows:** 79; training/test: 63/16.

**Order of added inputs:** Sugar → COD → ΔpH1 → ΔH₂ content → ΔORP → ΔCO₂ content → ΔpH2.

### GRA and SHAP

![Hydrogen production rate GRA](results/v2/1st_stage/UseFeature/gra_ranking.png)

![Hydrogen production rate SHAP](results/v2/1st_stage/UseFeature/shap_beeswarm.png)

GRA shows group-local normalized sequence similarity; SHAP explains the all-input RF. These are different notions of feature relevance and do not establish causal effects.

### Feature-count metric tables

![Hydrogen production rate R2 table](results/v2/1st_stage/UseFeature/r2_table.png)

[R² CSV](results/v2/1st_stage/UseFeature/r2_table.csv). Bold values are each model's best observed prefix on the reused test set.

![Hydrogen production rate MSE table](results/v2/1st_stage/UseFeature/mse_table.png)

[MSE CSV](results/v2/1st_stage/UseFeature/mse_table.csv). Lower MSE is better; units are squared L/L/d.

Separate curves: [MSE versus input count](results/v2/1st_stage/UseFeature/mse_vs_feature_count.png) · [R² versus input count](results/v2/1st_stage/UseFeature/r2_vs_feature_count.png). Full numeric records and prefix membership: [CSV](results/v2/1st_stage/UseFeature/feature_count_metrics.csv).

### Five separate all-input prediction scatters

| Model | Scatter figure | Test R² | Test MSE |
|---|---|---:|---:|
| SVM | [Open](results/v2/1st_stage/UseFeature/SVM_predicted_vs_measured.png) | 0.4233 | 8.2097 |
| DT | [Open](results/v2/1st_stage/UseFeature/DT_predicted_vs_measured.png) | 0.5550 | 6.3350 |
| RF | [Open](results/v2/1st_stage/UseFeature/RF_predicted_vs_measured.png) | 0.7311 | 3.8286 |
| XGBoost | [Open](results/v2/1st_stage/UseFeature/XGBoost_predicted_vs_measured.png) | 0.6085 | 5.5735 |
| KNN | [Open](results/v2/1st_stage/UseFeature/KNN_predicted_vs_measured.png) | 0.5759 | 6.0378 |

Illustrative RF test scatter:

![RF measured versus predicted Hydrogen production rate](results/v2/1st_stage/UseFeature/RF_predicted_vs_measured.png)

Grey points are test observations, red is a descriptive linear fit. Annotated R²/MSE score the original model predictions; fitting this red line does not recalibrate or improve those scores. All-input metrics and line coefficients: [CSV](results/v2/1st_stage/UseFeature/all_feature_model_metrics.csv).

### All-input model R² comparison

![Hydrogen production rate all-input model R2 comparison](results/v2/1st_stage/UseFeature/r2_model_comparison.png)

These values match the final input-count row, not necessarily the bold maxima from different prefixes.

### Experimental versus predicted production over cultivation time

![Hydrogen production rate experimental and predicted 3D timeline](results/v2/1st_stage/UseFeature/production_timeline_3d.png)

Blue is measured production, red is RF using all inputs. The full retained series includes training and random-test predictions; this is not an independently forecast future sequence. The model was chosen descriptively by the lowest all-input test MSE. [Full prediction CSV](results/v2/1st_stage/UseFeature/predictions_all_features.csv) records cultivation day, original Excel row and partition.

### One measured production-versus-variable chart per input

| Variable | Observed pairs | Figure |
|---|---:|---|
| ΔH₂ content | 79 | [Open](results/v2/1st_stage/UseFeature/variable_E_daily_hydrogen_content_change.png) |
| ΔCO₂ content | 79 | [Open](results/v2/1st_stage/UseFeature/variable_I_daily_carbon_dioxide_content_change.png) |
| ΔpH1 | 79 | [Open](results/v2/1st_stage/UseFeature/variable_M_daily_ph_change_100.png) |
| ΔpH2 | 79 | [Open](results/v2/1st_stage/UseFeature/variable_O_reference_ph_deviation_100.png) |
| ΔORP | 79 | [Open](results/v2/1st_stage/UseFeature/variable_Q_daily_oxidation_reduction_potential_change_mv.png) |
| Sugar | 35 | [Open](results/v2/1st_stage/UseFeature/variable_W_total_sugar_removal.png) |
| COD | 35 | [Open](results/v2/1st_stage/UseFeature/variable_AA_cod_removal.png) |

Variable charts use observed pairs only. Their red lines and optional green high-production bands are descriptive; they are not proof of an optimum.

## 4. 2nd stage — Feature

**Response:** Methane production rate. **Inputs:** 6. **Common rows:** 79; training/test: 63/16.

**Order of added inputs:** pH → CH₄ content → Residual sugar → Residual COD → ORP → H₂ content.

### GRA and SHAP

![Methane production rate GRA](results/v2/2nd_stage/Feature/gra_ranking.png)

![Methane production rate SHAP](results/v2/2nd_stage/Feature/shap_beeswarm.png)

GRA shows group-local normalized sequence similarity; SHAP explains the all-input RF. These are different notions of feature relevance and do not establish causal effects.

### Feature-count metric tables

![Methane production rate R2 table](results/v2/2nd_stage/Feature/r2_table.png)

[R² CSV](results/v2/2nd_stage/Feature/r2_table.csv). Bold values are each model's best observed prefix on the reused test set.

![Methane production rate MSE table](results/v2/2nd_stage/Feature/mse_table.png)

[MSE CSV](results/v2/2nd_stage/Feature/mse_table.csv). Lower MSE is better; units are squared L/L/d.

Separate curves: [MSE versus input count](results/v2/2nd_stage/Feature/mse_vs_feature_count.png) · [R² versus input count](results/v2/2nd_stage/Feature/r2_vs_feature_count.png). Full numeric records and prefix membership: [CSV](results/v2/2nd_stage/Feature/feature_count_metrics.csv).

### Five separate all-input prediction scatters

| Model | Scatter figure | Test R² | Test MSE |
|---|---|---:|---:|
| SVM | [Open](results/v2/2nd_stage/Feature/SVM_predicted_vs_measured.png) | 0.6365 | 0.0254 |
| DT | [Open](results/v2/2nd_stage/Feature/DT_predicted_vs_measured.png) | 0.5392 | 0.0322 |
| RF | [Open](results/v2/2nd_stage/Feature/RF_predicted_vs_measured.png) | 0.6888 | 0.0218 |
| XGBoost | [Open](results/v2/2nd_stage/Feature/XGBoost_predicted_vs_measured.png) | 0.5494 | 0.0315 |
| KNN | [Open](results/v2/2nd_stage/Feature/KNN_predicted_vs_measured.png) | 0.7346 | 0.0186 |

Illustrative KNN test scatter:

![KNN measured versus predicted Methane production rate](results/v2/2nd_stage/Feature/KNN_predicted_vs_measured.png)

Grey points are test observations, red is a descriptive linear fit. Annotated R²/MSE score the original model predictions; fitting this red line does not recalibrate or improve those scores. All-input metrics and line coefficients: [CSV](results/v2/2nd_stage/Feature/all_feature_model_metrics.csv).

### All-input model R² comparison

![Methane production rate all-input model R2 comparison](results/v2/2nd_stage/Feature/r2_model_comparison.png)

These values match the final input-count row, not necessarily the bold maxima from different prefixes.

### Experimental versus predicted production over cultivation time

![Methane production rate experimental and predicted 3D timeline](results/v2/2nd_stage/Feature/production_timeline_3d.png)

Blue is measured production, red is KNN using all inputs. The full retained series includes training and random-test predictions; this is not an independently forecast future sequence. The model was chosen descriptively by the lowest all-input test MSE. [Full prediction CSV](results/v2/2nd_stage/Feature/predictions_all_features.csv) records cultivation day, original Excel row and partition.

### One measured production-versus-variable chart per input

| Variable | Observed pairs | Figure |
|---|---:|---|
| H₂ content | 79 | [Open](results/v2/2nd_stage/Feature/variable_D_hydrogen_content.png) |
| CH₄ content | 79 | [Open](results/v2/2nd_stage/Feature/variable_G_methane_content.png) |
| pH | 79 | [Open](results/v2/2nd_stage/Feature/variable_O_ph.png) |
| ORP | 79 | [Open](results/v2/2nd_stage/Feature/variable_T_oxidation_reduction_potential_mv.png) |
| Residual sugar | 35 | [Open](results/v2/2nd_stage/Feature/variable_Z_residual_total_sugar.png) |
| Residual COD | 35 | [Open](results/v2/2nd_stage/Feature/variable_AD_residual_cod.png) |

Variable charts use observed pairs only. Their red lines and optional green high-production bands are descriptive; they are not proof of an optimum.

## 5. 2nd stage — UseFeature

**Response:** Methane production rate. **Inputs:** 7. **Common rows:** 79; training/test: 63/16.

**Order of added inputs:** COD → ΔH₂ content → ΔpH1 → ΔORP → ΔCH₄ content → Sugar → ΔpH2.

### GRA and SHAP

![Methane production rate GRA](results/v2/2nd_stage/UseFeature/gra_ranking.png)

![Methane production rate SHAP](results/v2/2nd_stage/UseFeature/shap_beeswarm.png)

GRA shows group-local normalized sequence similarity; SHAP explains the all-input RF. These are different notions of feature relevance and do not establish causal effects.

### Feature-count metric tables

![Methane production rate R2 table](results/v2/2nd_stage/UseFeature/r2_table.png)

[R² CSV](results/v2/2nd_stage/UseFeature/r2_table.csv). Bold values are each model's best observed prefix on the reused test set.

![Methane production rate MSE table](results/v2/2nd_stage/UseFeature/mse_table.png)

[MSE CSV](results/v2/2nd_stage/UseFeature/mse_table.csv). Lower MSE is better; units are squared L/L/d.

Separate curves: [MSE versus input count](results/v2/2nd_stage/UseFeature/mse_vs_feature_count.png) · [R² versus input count](results/v2/2nd_stage/UseFeature/r2_vs_feature_count.png). Full numeric records and prefix membership: [CSV](results/v2/2nd_stage/UseFeature/feature_count_metrics.csv).

### Five separate all-input prediction scatters

| Model | Scatter figure | Test R² | Test MSE |
|---|---|---:|---:|
| SVM | [Open](results/v2/2nd_stage/UseFeature/SVM_predicted_vs_measured.png) | 0.6740 | 0.0228 |
| DT | [Open](results/v2/2nd_stage/UseFeature/DT_predicted_vs_measured.png) | 0.3148 | 0.0479 |
| RF | [Open](results/v2/2nd_stage/UseFeature/RF_predicted_vs_measured.png) | 0.7055 | 0.0206 |
| XGBoost | [Open](results/v2/2nd_stage/UseFeature/XGBoost_predicted_vs_measured.png) | 0.5007 | 0.0349 |
| KNN | [Open](results/v2/2nd_stage/UseFeature/KNN_predicted_vs_measured.png) | 0.7273 | 0.0191 |

Illustrative KNN test scatter:

![KNN measured versus predicted Methane production rate](results/v2/2nd_stage/UseFeature/KNN_predicted_vs_measured.png)

Grey points are test observations, red is a descriptive linear fit. Annotated R²/MSE score the original model predictions; fitting this red line does not recalibrate or improve those scores. All-input metrics and line coefficients: [CSV](results/v2/2nd_stage/UseFeature/all_feature_model_metrics.csv).

### All-input model R² comparison

![Methane production rate all-input model R2 comparison](results/v2/2nd_stage/UseFeature/r2_model_comparison.png)

These values match the final input-count row, not necessarily the bold maxima from different prefixes.

### Experimental versus predicted production over cultivation time

![Methane production rate experimental and predicted 3D timeline](results/v2/2nd_stage/UseFeature/production_timeline_3d.png)

Blue is measured production, red is KNN using all inputs. The full retained series includes training and random-test predictions; this is not an independently forecast future sequence. The model was chosen descriptively by the lowest all-input test MSE. [Full prediction CSV](results/v2/2nd_stage/UseFeature/predictions_all_features.csv) records cultivation day, original Excel row and partition.

### One measured production-versus-variable chart per input

| Variable | Observed pairs | Figure |
|---|---:|---|
| ΔH₂ content | 76 | [Open](results/v2/2nd_stage/UseFeature/variable_E_daily_hydrogen_content_change.png) |
| ΔCH₄ content | 79 | [Open](results/v2/2nd_stage/UseFeature/variable_H_daily_methane_content_change.png) |
| ΔpH1 | 79 | [Open](results/v2/2nd_stage/UseFeature/variable_Q_daily_ph_change_100.png) |
| ΔpH2 | 79 | [Open](results/v2/2nd_stage/UseFeature/variable_S_reference_ph_deviation_100.png) |
| ΔORP | 79 | [Open](results/v2/2nd_stage/UseFeature/variable_U_daily_oxidation_reduction_potential_change_mv.png) |
| Sugar | 35 | [Open](results/v2/2nd_stage/UseFeature/variable_AA_total_sugar_removal.png) |
| COD | 35 | [Open](results/v2/2nd_stage/UseFeature/variable_AE_cod_removal.png) |

Variable charts use observed pairs only. Their red lines and optional green high-production bands are descriptive; they are not proof of an optimum.

## Reproduce and interpret

Run all outputs with `python -m hydrogen_gra`, or only the machine-learning tables/CSVs/diagnostics with `python -m hydrogen_gra.feature_sweep`. No ZIP file is created. The shared random split, full-series interpolation, group-local GRA and reused-test comparisons limit claims about future prediction and optimum input count. Use [the research explanation](RESEARCH_RESULTS.md) before writing paper conclusions.
