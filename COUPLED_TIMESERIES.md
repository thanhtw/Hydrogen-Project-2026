# Connecting Hydrogen production to future Methane production

## Research question and current answer

**Can stage-1 information improve future Methane production rate prediction, and which minimum set of measurements provides reliable Hydrogen and Methane predictions?**

This experiment tests the first part with genuine next-day predictions. Stage-1 Hydrogen production rate helps the **UseFeature** comparator on the final 15 days, but upstream process inputs do not improve it. Persistence is selected by earlier forward-validation error. These data therefore do **not** yet establish a reliable minimum measurement set or a generally superior coupled model. The previous feature-number analyses remain retrospective comparisons; they cannot establish a minimum set for future forecasting. This new workflow evaluates Methane production as the final target, rather than claiming that it also validates future Hydrogen prediction.

All production rates and their errors use the original **L/L/d** scale: MSE has squared production-rate units, RMSE and MAE have production-rate units, and R² is dimensionless. Negative R² means worse squared error than predicting the held-out target mean; that mean is an evaluation reference, not a deployable forecast.

## Run and outputs

```bash
pip install -e .
python -m hydrogen_gra.coupled
# Explicit workbook:
python -m hydrogen_gra.coupled --data Data/Data.xlsx
# Reproduce the earlier behavior that used remark-flagged production values:
python -m hydrogen_gra.coupled --keep-flagged-labels
```

The current run reads **Data/Data.xlsx**, sheets **1st stage** and **2nd stage**. Each group has a separate directory:

- [Feature results](results/coupled_timeseries/two_stage/Feature/selected_models.csv)
- [UseFeature results](results/coupled_timeseries/two_stage/UseFeature/selected_models.csv)

Each directory contains 18 separate PNG figures, 13 CSV files and provenance JSON. Models are stored separately under `.analysis/coupled_timeseries/`; no ZIP is created. Re-running overwrites the corresponding outputs. The feature-group results in `results/feature_groups/` are produced by a separate step; `python -m hydrogen_gra.pipeline` regenerates both.

## What data answer the question?

The workbook contains one run with **81 observations per stage**, cultivation days **0–80**. The alignment key is **run ID plus Cultivation time (day)**, never spreadsheet row order. At the end of decision day **t**, the target is the measured **Methane production rate (L/L/d)** on **t+1**.

| Role | Actual measurement |
|---|---|
| Final target | Stage-2 Methane production rate (L/L/d), next day |
| Autoregressive history | Previously measured Methane production rate (L/L/d) |
| Upstream production | Previously measured stage-1 Hydrogen production rate (L/L/d) |
| Stage-1 Feature | H₂ content, CO₂ content, pH, Residual total sugar, Residual COD |
| Stage-2 Feature | H₂ content, CH₄ content, pH, ORP, Residual total sugar, Residual COD |
| Stage-1 UseFeature | ΔH₂ content, ΔCO₂ content, ΔpH1, ΔpH2, ΔORP, Total sugar removal, Total COD |
| Stage-2 UseFeature | ΔH₂ content, ΔCH₄ content, ΔpH1, ΔpH2, ΔORP, Total sugar removal, Total COD |
| Additional upstream liquid measurements | Out COD (g/L), Out total sugar (g/L), stage 1 |

Feature and UseFeature remain separate experiments. The additional raw outlet concentrations explicitly extend each upstream-process experiment because they describe the liquid transferred to stage 2; they are **not** silently reclassified as marked workbook inputs. Measurement ages are added for sugar and COD assays. Full original names, source columns, stages, offsets and preprocessing are exported in `feature_dictionary.csv`.

Figure labels shorten Total COD to **COD** and Total sugar removal to **Sugar**, as requested. These aliases do not change the underlying removal percentages into concentrations. **Residual COD (%)**, **Total COD (%)**, and **Out COD (g/L)** remain different quantities. ΔpH1 is an adjacent-day change; ΔpH2 is deviation from the stage-specific pH reference, not a second temporal difference. Workbook normalization multiplies pH differences by 100. Gas-content changes are percentage-point differences.

## Temporal preparation and availability assumptions

1. Each recorded measurement, including measured production, is assumed available by the end of its recorded cultivation day. Actual laboratory turnaround information is unavailable. If COD or sugar results arrive later, the availability date must be shifted before this can be considered an operational forecast.
2. Measurements carry forward only from earlier days within the same run. There is no backward fill or interpolation using future assays. Assay age records days since the last actual observation. There is currently no maximum carry-forward age; large ages must be reviewed before deployment.
3. Daily gas, ΔpH1 and ΔORP changes are reconstructed from **observed adjacent-day values**, without crossing a run restart or missing day. Daily changes are not forward-filled. Remaining missing inputs use training-fold medians. Missing target labels are never filled.
4. A candidate uses 1, 2 or 3 consecutive days of history. Upstream delay candidates are 0, 1, 2 or 3 days relative to decision day. For example, delay 3 with history 3 uses upstream days t−3, t−4 and t−5 to predict Methane at t+1. It does **not** mean a proven three-day residence time.
5. Production values whose workbook remark declares missing data are treated as missing. Currently this is only stage-1 day 58 (Excel row 61, `排氣管線未接，數據缺失`, "exhaust line not connected, data missing"), whose HPR was typed in by hand rather than metered. As an upstream **input**, the missing HPR is filled with the training-fold median inside the pipeline. If a flagged value were a stage-2 **target** or today's MPR, that forecast date would be dropped, not reported as a future forecast. No stage-2 value is flagged, so all 75 forecast rows remain. `provenance.json` records the flags under `preparation.flagged_labels`.
6. Matching same-day stages remains the provisional physical alignment. Delay search tests predictive alignments; it does not identify transport causality. No within-run date gaps are bridged by history construction.

All candidates use the same 75 completed forecast rows, with targets on days **6–80**. The largest history/delay requires six available prior/current daily keys, hence the first target is day 6. `forecast_design.csv` exports the constructed table, original Excel row references and all available delayed inputs for audit.

## Models, controls and honest evaluation

| Input configuration | Purpose |
|---|---|
| Persistence | Predict tomorrow’s Methane using today’s measured Methane |
| MPR history | Test whether a learned model improves on the simple temporal baseline |
| Stage 2 | Methane history plus the selected stage-2 measurement group |
| + HPR | Stage 2 plus measured stage-1 Hydrogen-production history |
| + Process | Stage 2 plus stage-1 group inputs and outlet COD/sugar |
| + Both | Stage 2 plus upstream Hydrogen production and process inputs |

Development targets are days **6–65**, 60 rows. The final **15 targets, days 66–80**, are held out. Three expanding forward-validation folds use a one-row gap; their training lengths are 14, 29 and 44 rows, each followed by 15 validation rows. All transformations fit on the training portion of each fold. `provenance.json` exports exact fold indices and date boundaries.

Each learned configuration compares Ridge, Random Forest and XGBoost. Ridge uses alpha 10; Random Forest uses 80 trees, maximum depth 3 and minimum leaf size 3; XGBoost uses 60 trees, depth 2, learning rate 0.05 and regularization lambda 5. Imputation and input standardization occur inside each fitted pipeline, and target standardization is inverted before scoring. Random seeds are fixed at 42.

For each model/configuration, history and delay are chosen by pooled forward-validation MSE. Then the model for each configuration, and the overall choice including persistence, are selected by the same validation criterion. There are 126 learned candidates per group. Ties prefer fewer inputs. The test scores do **not** choose the winner. The small early training folds and many candidates create selection uncertainty even with a held-out test.

Forecasts are rolling **one-step** forecasts: an actual measured Methane result from an earlier test day may be used when forecasting a later day. Models remain fitted on development data during test evaluation. This is not a free-running multi-day forecast with no new observations.

## Current held-out results

### Feature

| Inputs | Validation-selected model | CV MSE | Test MSE | Test R² |
|---|---|---:|---:|---:|
| Persistence | Persistence | 0.01333 | 0.01809 | −0.0705 |
| MPR history | Ridge | 0.06814 | 0.01644 | 0.0268 |
| Stage 2 | XGBoost | 0.09307 | 0.07402 | −3.3807 |
| + HPR | XGBoost | 0.08614 | 0.07384 | −3.3701 |
| + Process | Ridge | 0.06144 | 0.12408 | −6.3435 |
| + Both | Ridge | 0.05763 | 0.11705 | −5.9275 |

Adding Hydrogen production does not improve Feature test performance. Extra process inputs worsen it substantially. Large negative R² values expose poor temporal generalization that random splits can conceal.

![Feature held-out MSE](results/coupled_timeseries/two_stage/Feature/test_mse_comparison.png)

### UseFeature

| Inputs | Validation-selected model | CV MSE | Test MSE | Test R² |
|---|---|---:|---:|---:|
| Persistence | Persistence | 0.01333 | 0.01809 | −0.0705 |
| MPR history | Ridge | 0.06814 | 0.01644 | 0.0268 |
| Stage 2 | Ridge | 0.07856 | 0.02241 | −0.3262 |
| + HPR | Ridge | 0.07450 | 0.01413 | 0.1636 |
| + Process | Ridge | 0.07926 | 0.11920 | −6.0550 |
| + Both | Ridge | 0.06612 | 0.10942 | −5.4758 |

Adding HPR lowers held-out MSE by approximately **36.9%** against the selected Stage-2-only comparator and **21.9%** against persistence. However, validation still selects persistence overall. The +HPR configuration uses three days of history and delay 3, with **33 expanded inputs**, including measurement ages. That is not 33 independent laboratory measurements or proof of a minimal sensor set. Hyperparameter/window selection is allowed to differ across ablations, so the result compares independently tuned workflows, not a fixed-model causal treatment effect.

![UseFeature test MSE](results/coupled_timeseries/two_stage/UseFeature/test_mse_comparison.png)

![UseFeature next-day HPR-assisted prediction](results/coupled_timeseries/two_stage/UseFeature/timeline_stage2_hpr.png)

![Validation delay comparison](results/coupled_timeseries/two_stage/UseFeature/delay_validation_mse.png)

The paired moving-block bootstrap compares squared errors on identical test dates, with block length 3 and 1,000 resamples. For UseFeature +HPR the mean MSE benefit against Stage 2 is **0.00828**, with an exploratory percentile interval of approximately **0.00480–0.01372**. Feature +HPR has a negligible benefit (0.00018) with an interval spanning zero (−0.00006 to 0.00035). Fifteen correlated observations and one reactor run are insufficient for a robust generalization claim; this interval does not account for upstream model-selection uncertainty and is not causal evidence.

![Paired improvement uncertainty](results/coupled_timeseries/two_stage/UseFeature/upstream_benefit_uncertainty.png)

## Time-series diagnostics and interpretation

Two development-only heatmaps report upstream associations with next-day Methane: one for levels and one for within-run first differences. A strong level association can reflect shared operating trends. A weaker difference association cautions against interpreting that trend as a rapid mechanistic response. Neither heatmap establishes causality or independently selects the forecast delay; delay selection uses forward-validation error.

![Upstream lagged associations](results/coupled_timeseries/two_stage/UseFeature/lagged_correlation.png)

![Upstream change associations](results/coupled_timeseries/two_stage/UseFeature/lagged_difference_correlation.png)

Separate autocorrelation figures describe development Methane memory and held-out forecast-residual dependence. Their CSVs include the number of same-run, exact-day pairs at each lag. No significance bands or stationarity claim are inferred from this short series.

![Development autocorrelation](results/coupled_timeseries/two_stage/UseFeature/development_mpr_acf.png)

![Held-out residual autocorrelation](results/coupled_timeseries/two_stage/UseFeature/test_residual_acf.png)

## Coupled-model SHAP

SHAP explains the **validation-selected +Both learned model**, not the overall persistence winner. Contributions are converted back to physical Methane-production units. A numerical reconstruction check verifies that the base value plus contributions equals the fitted prediction. Mean absolute importance and individual contributions are exported to CSV; figures show at most the 16 leading entries. With correlated lags, importance can move among related measurements.

For UseFeature +Both, leading terms include **MPR t−1**, **S2 COD t−2**, **MPR t**, **S2 COD t−1**, and **S1 Outlet sugar t−2**. The explained model has poor test accuracy, so these rankings describe its behavior; they are **not** experimentally validated control priorities or reasons to increase those values. Color and contribution direction describe associations conditional on this fitted model.

![Coupled SHAP](results/coupled_timeseries/two_stage/UseFeature/coupled_shap_beeswarm.png)

![Coupled SHAP importance](results/coupled_timeseries/two_stage/UseFeature/coupled_shap_importance.png)

## Next unobserved day

After all evaluation, the validation-selected specification is used for an unobserved day-81 prediction. Learned winners would be refitted on all completed forecast rows in a separate deployment model; this refit would never be used to report historical test scores. Here persistence wins both groups, so the forecast is today’s measured Methane production: approximately **1.22316 L/L/d**. This is an unverified forecast, not a measured result, and has no calibrated uncertainty interval. See `next_day_prediction.csv`.

## CSV and source-code map

| File | Content |
|---|---|
| `model_candidates.csv` | All 126 history/delay/model candidates, development CV errors |
| `model_test_metrics.csv` | Development-selected specification for each model/configuration, plus persistence; physical MSE/RMSE/MAE/R² |
| `selected_models.csv` | One validation-selected model per input configuration and persistence |
| `predictions.csv` | Actual labels, decisions/targets, partitions and all selected-specification predictions; development predictions are in-sample and are not validation estimates |
| `forecast_design.csv` | Full causal design matrix and source row references |
| `feature_dictionary.csv` | Expanded input names, source columns, delays and preparation |
| `upstream_benefit.csv` | Paired held-out MSE differences and block-bootstrap intervals |
| `upstream_lag_associations.csv` | Development level/change correlations and pair counts |
| `development_mpr_acf.csv`, `test_residual_acf.csv` | Exact-day, within-run autocorrelations |
| `coupled_shap_importance.csv`, `coupled_shap_values.csv` | Coupled comparator importance and per-target-day contributions |
| `next_day_prediction.csv` | Unknown day-81 forecast, explicitly unscored |

- `hydrogen_gra/coupled_data.py`: exact stage alignment, causal measurement preparation, delayed feature dictionary.
- `hydrogen_gra/coupled_evaluation.py`: forward-validation selection, held-out scoring and diagnostics.
- `hydrogen_gra/coupled_plots.py`: each comparison/diagnostic as a separate figure.
- `hydrogen_gra/coupled_explain.py`: physical-unit SHAP and additivity validation.
- `hydrogen_gra/coupled.py`: reproducible orchestration, CSV exports, models and provenance.

## Relationship to the example paper and next research steps

The example paper motivates feature comparison, MSE/R² reporting and model explanation. Its random train/test split and full-series interpolation are not suitable evidence of future performance. This extension deliberately changes those steps to chronological evaluation and past-only preparation. It does not claim these temporal methods were used by the paper.

The immediate research result is an honest ablation: upstream HPR is promising in the UseFeature formulation, while adding the available process variables is harmful on this holdout. A minimum measurement claim requires a separate development-only group-selection experiment, keeping all lags and ages of one laboratory measurement together, and a new independent test run. Current input counts should not be repurposed as measurement counts. More independent runs, assay availability timestamps, measured transfer/residence time and operating-condition metadata would make that experiment stronger. Deep recurrent models and causal/Granger claims are not justified merely by having daily rows; this one-run series is very small.
