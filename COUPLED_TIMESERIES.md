# Connecting Hydrogen production to future Methane production

*Vietnamese translation: [COUPLED_TIMESERIES_VI.md](COUPLED_TIMESERIES_VI.md).*

## Research question and short answer

**Can stage-1 information improve future Methane production rate (MPR) prediction, and which minimum set of measurements gives reliable Hydrogen and Methane predictions?**

This experiment answers the first part with genuine **next-day** forecasts: at the end of day *t*, predict stage-2 MPR on day *t*+1 using only information available by day *t*. The final 15 days are held out and never used for any choice.

Key findings on the current data:

1. **No learned model beats simply repeating today's MPR ("persistence") by the validation rule.** Persistence has by far the lowest forward-validation error (0.0133, against 0.057–0.093 for learned models), so it is the overall choice for both input groups. This is driven almost entirely by the first validation fold, which trains on only 14 start-up days (see [Why validation selects persistence](#why-validation-selects-persistence)).
2. **Upstream Hydrogen production (HPR) helps in the UseFeature formulation.** On the 15 held-out days, +HPR has test MSE 0.01413 and R² 0.164. That is 36.9 % lower error than the Stage-2-only model and 21.9 % lower than persistence, and its bootstrap interval stays above zero. In the Feature formulation, HPR adds essentially nothing.
3. **Adding stage-1 process inputs makes forecasts much worse** (test R² −5.5 to −6.3). The held-out period is a different operating regime: MPR is higher than ever before, and stage-1 sugar removal and HPR have collapsed. Models that learned development-period relationships from these inputs extrapolate and predict about 0.28–0.30 L/L/d too low on every test day (see [Why the process-input models fail](#why-the-process-input-models-fail-the-test-period-is-a-new-regime)).
4. **Ranking stage-1 and stage-2 measurements by importance and keeping only the top ones does not help either** (new "Selected S1+S2" input set, [section below](#cross-stage-correlation-importance-rate-and-selected-feature-forecasts)). The ranking puts stage-1 outlet sugar and sugar removal first, which are the relationships that break in the test period. The selected model has the lowest validation error of any learned model in UseFeature (0.054) but a test MSE of 0.156.
5. **These results do not establish a reliable minimum measurement set** or a generally superior coupled model. One reactor run and 15 correlated test days are too few.

**Scale.** This experiment uses the **lab-scale run** (2 L + 2 L, 81 days); its numbers are unchanged by the move to `Data/Data-v2.xlsx`. The **pilot-scale run is not analysed here**. Its official run has 29 days. After the 6 days of history and upstream delay that every configuration needs, at most 23 next-day forecasts remain, and the design needs at least 30 for forward-validation folds plus a 15-day untouched test. `results/coupled_timeseries/pilot_scale/<group>/not_run.json` records this. A pilot-scale coupled forecast needs a longer pilot run (about 60 days or more). How the pilot differs from the lab scale is described in [SENSOR_DESIGN.md](SENSOR_DESIGN.md#lab-scale-vs-pilot-scale).

All production rates and errors use the original **L/L/d** scale. MSE has squared L/L/d units, RMSE and MAE have L/L/d units, and R² is dimensionless.

## Run and outputs

```bash
pip install -e .
python -m hydrogen_gra.pipeline --only coupled    # recommended; or the module directly:
python -m hydrogen_gra.coupled
python -m hydrogen_gra.coupled --data Data/Data-v2.xlsx  # explicit workbook
python -m hydrogen_gra.coupled --keep-flagged-labels     # keep the remark-flagged day-58 HPR value
```

The run reads **Data/Data-v2.xlsx** and pairs the stage-1 and stage-2 sheets of each scale. The lab pair is **Lab scale (2L)_1st stage** and **Lab scale (2L)_2nd stage**. (An older workbook with sheets **1st stage** / **2nd stage** is written to `two_stage/`.) Each input group has its own folder:

- [Feature results](results/coupled_timeseries/lab_scale/Feature/) — summary: [selected_models.csv](results/coupled_timeseries/lab_scale/Feature/selected_models.csv)
- [UseFeature results](results/coupled_timeseries/lab_scale/UseFeature/) — summary: [selected_models.csv](results/coupled_timeseries/lab_scale/UseFeature/selected_models.csv)

Each folder contains 25 PNG figures, 18 CSV files and `provenance.json`. Fitted models are stored under `.analysis/coupled_timeseries/`. Re-running overwrites the outputs. The feature-group results in `results/feature_groups/` come from a separate step; `python -m hydrogen_gra.pipeline` regenerates both.

## Key terms

| Term | Meaning in this experiment |
|---|---|
| Decision day *t* | The day on which the forecast is made, using measurements recorded up to the end of day *t* |
| Target day *t*+1 | The day whose MPR is predicted |
| Persistence | Forecast "tomorrow = today": predicted MPR(*t*+1) = measured MPR(*t*). It needs no model and is the baseline every learned model must beat |
| History (1–3 days) | How many consecutive days of each input are given to the model (*t*, *t*−1, *t*−2) |
| Upstream delay (0–3 days) | How far back the stage-1 inputs start. Delay 2 with history 3 uses stage-1 days *t*−2, *t*−3, *t*−4 |
| Input configuration | Which input blocks a model receives: MPR history, Stage 2, + HPR, + Process, + Both (table below) |
| Development / test | Development targets are days 6–65 (60 rows) and are used for all choices. Test targets are days 66–80 (15 rows) and are only scored |
| CV MSE | Forward-validation MSE: average squared error when the model, trained on earlier development days, predicts later development days. **This alone selects models** |
| Test MSE / R² | Error on the 15 held-out days. R² = 1 − SSE/SST, where SST is the spread of the test MPR around its own mean. **R² < 0 means the forecast is worse than a flat line at the test-period average**; that average is not knowable in advance, so it is a strict reference |
| Skill vs persistence | 1 − test MSE / persistence test MSE. Positive means better than persistence |
| MSE benefit vs Stage 2 | Stage-2-only squared error minus the configuration's squared error, averaged over test days. Positive means the added inputs helped |
| Bias | Mean of (predicted − measured) on test days. Negative means systematic under-prediction |

## What data answer the question?

The workbook contains one run with **81 observations per stage**, cultivation days **0–80**. Stages are aligned by **run ID plus cultivation day**, never by spreadsheet row.

| Role | Actual measurement |
|---|---|
| Final target | Stage-2 Methane production rate (L/L/d), next day |
| Autoregressive history | Previously measured MPR |
| Upstream production | Previously measured stage-1 Hydrogen production rate (L/L/d) |
| Stage-1 Feature | H₂ content, CO₂ content, pH, Residual total sugar, Residual COD |
| Stage-2 Feature | H₂ content, CH₄ content, pH, ORP, Residual total sugar, Residual COD |
| Stage-1 UseFeature | ΔH₂ content, ΔCO₂ content, ΔpH1, ΔpH2, ΔORP, Total sugar removal, Total COD |
| Stage-2 UseFeature | ΔH₂ content, ΔCH₄ content, ΔpH1, ΔpH2, ΔORP, Total sugar removal, Total COD |
| Additional upstream liquid measurements | Out COD (g/L), Out total sugar (g/L), stage 1 |

Feature and UseFeature remain separate experiments. The raw stage-1 outlet concentrations are added to each upstream-process experiment because they describe the liquid sent to stage 2; they are not reclassified as marked workbook inputs. Assay ages (days since the last real COD/sugar measurement) are added. `feature_dictionary.csv` lists every expanded input with its source column, stage, offset and preprocessing.

Input names follow the pattern `S1`/`S2` (stage) + variable + time offset, for example `S1 Outlet sugar t-2` = stage-1 outlet sugar two days before the decision day. `COD` and `Sugar` mean **removal percentages**, not concentrations. **Residual COD (%)**, **Total COD (%)** and **Out COD (g/L)** are different quantities. ΔpH1 is an adjacent-day change; ΔpH2 is the deviation from the stage's reference pH (×100), not a second difference.

## Temporal preparation and availability assumptions

1. Each recorded measurement, including measured production, is assumed available by the end of its cultivation day. Laboratory turnaround is unknown. If COD or sugar results arrive later, their availability must be shifted before this is an operational forecast.
2. Measurements carry forward only from earlier days in the same run. There is no backward fill and no interpolation using future assays. There is currently no maximum carry-forward age; long ages should be reviewed before deployment.
3. Daily gas, ΔpH1 and ΔORP changes are recomputed from **observed adjacent-day values**, never across a restart or a missing day, and are not forward-filled. Remaining missing inputs use training-fold medians. Missing targets are never filled.
4. History is 1, 2 or 3 days; upstream delay is 0, 1, 2 or 3 days. Delay is a predictive alignment, **not** a proven residence time.
5. Production values whose remark declares missing data are treated as missing. Currently this is only stage-1 day 58 (Excel row 61, `排氣管線未接，數據缺失`, "exhaust line not connected, data missing"), whose HPR was typed in by hand. As an input it is filled with the training-fold median. A flagged stage-2 target would drop that forecast date. No stage-2 value is flagged, so all 75 forecast rows remain. `provenance.json` records this under `preparation.flagged_labels`.
6. Same-day stage matching is a provisional physical alignment. Delay search tests predictive alignments; it does not identify transport causality.

All candidates use the same **75 forecast rows, targets on days 6–80**. The largest history plus delay needs six prior/current days, so the first target is day 6. `forecast_design.csv` exports the full input table with source Excel rows.

## Models and evaluation design

| Input configuration | Inputs given to the model | Question it answers |
|---|---|---|
| Persistence | Today's MPR only, no model | How good is "tomorrow = today"? |
| MPR history | MPR at *t*, *t*−1, *t*−2 | Can a learned model improve on persistence using MPR alone? |
| Stage 2 | MPR history + stage-2 group inputs | Do downstream process measurements help? |
| + HPR | Stage 2 + stage-1 HPR history | Does upstream hydrogen production add information? |
| + Process | Stage 2 + stage-1 group inputs + outlet COD/sugar | Do upstream process/liquid measurements add information? |
| + Both | Stage 2 + HPR + upstream process inputs | Everything combined |
| Selected S1+S2 | MPR history + top-*k* measurements from both stages by importance rank | Does keeping only the most important stage-1/stage-2 measurements help? ([details](#cross-stage-correlation-importance-rate-and-selected-feature-forecasts)) |

```text
target day:  6 ─────────────────────────────── 65 | 66 ──────── 80 | 81
             development (60 rows, all choices)   | test (15 rows) | unobserved
fold 1: train 6–19  (14 rows) → validate 21–35
fold 2: train 6–34  (29 rows) → validate 36–50
fold 3: train 6–49  (44 rows) → validate 51–65      (one-row gap before each validation block)
```

Each learned configuration tries Ridge (alpha 10), Random Forest (80 trees, depth 3, leaf 3) and XGBoost (60 trees, depth 2, learning rate 0.05, lambda 5). Imputation, input standardization and target standardization are fitted inside each training fold, and predictions are converted back to L/L/d before scoring. Seeds are fixed at 42.

Selection is a fixed, test-blind rule:
1. For each model × configuration, choose history and delay with the lowest pooled CV MSE (126 learned candidates per group for the fixed input sets, plus 288 for Selected S1+S2: 3 histories × 4 delays × k = 1–8 × 3 models).
2. For each configuration, keep the model with the lowest CV MSE.
3. The overall choice, including persistence, is the lowest CV MSE.

Ties prefer fewer inputs. Each selected specification is then refitted on all 60 development rows and scored once on the 15 test days.

Forecasts are rolling **one-step** forecasts: a real measured MPR from an earlier test day may be used to forecast a later test day, but the models are not refitted during the test. This is not a free-running multi-day forecast.

## Current results

### Feature

| Input set | Selected model | History / delay | Inputs | CV MSE | Test MSE | Test R² | Skill vs persistence |
|---|---|---|---:|---:|---:|---:|---:|
| Persistence | — | 1 / – | 1 | **0.01333** | 0.01809 | −0.070 | 0 |
| MPR history | Ridge | 3 / – | 3 | 0.06814 | 0.01644 | 0.027 | +9.1 % |
| Stage 2 | XGBoost | 1 / – | 9 | 0.09307 | 0.07402 | −3.381 | −309 % |
| + HPR | XGBoost | 1 / 3 | 10 | 0.08614 | 0.07384 | −3.370 | −308 % |
| + Process | Ridge | 1 / 3 | 20 | 0.06144 | 0.12408 | −6.344 | −586 % |
| + Both | Ridge | 1 / 3 | 21 | 0.05763 | 0.11705 | −5.928 | −547 % |

**Meaning.** In the Feature formulation, only MPR history comes close to persistence. Stage 2 and + HPR were selected as XGBoost, which predicts an almost constant ≈ 0.95 L/L/d (see `timeline_stage2.png`). Tree models cannot predict beyond the target range they saw in training (development maximum 1.24), while most test days lie above it. Adding HPR does not change this (benefit 0.00018, interval spanning zero). Adding process inputs moves the models to Ridge, which extrapolates in the wrong direction (next sections).

![Feature held-out MSE](results/coupled_timeseries/lab_scale/Feature/test_mse_comparison.png)

### UseFeature

| Input set | Selected model | History / delay | Inputs | CV MSE | Test MSE | Test R² | Skill vs persistence |
|---|---|---|---:|---:|---:|---:|---:|
| Persistence | — | 1 / – | 1 | **0.01333** | 0.01809 | −0.070 | 0 |
| MPR history | Ridge | 3 / – | 3 | 0.06814 | 0.01644 | 0.027 | +9.1 % |
| Stage 2 | Ridge | 3 / – | 30 | 0.07856 | 0.02241 | −0.326 | −23.9 % |
| + HPR | Ridge | 3 / 3 | 33 | 0.07450 | **0.01413** | **0.164** | **+21.9 %** |
| + Process | Ridge | 3 / 2 | 69 | 0.07926 | 0.11920 | −6.055 | −559 % |
| + Both | Ridge | 3 / 2 | 72 | 0.06612 | 0.10942 | −5.476 | −505 % |

**Meaning.** + HPR is the only configuration that clearly beats both persistence and Stage 2 on the held-out days. It uses three days of history and HPR from days *t*−3 to *t*−5. Its 33 inputs include lags and assay ages, so they are not 33 independent measurements. History, delay and model were tuned separately for each configuration, so this compares independently tuned workflows, not the causal effect of adding one variable. Validation still selects persistence overall.

![UseFeature held-out MSE](results/coupled_timeseries/lab_scale/UseFeature/test_mse_comparison.png)

### Why test R² is negative even for good forecasts

The test MPR varies little (variance 0.0169 over the 15 days), so R² is very sensitive. Persistence is off by only 0.11 L/L/d on average (MAE 0.114) yet has R² −0.07. Its errors are as large as the day-to-day swings, which are as large as the spread around the test mean. Compare MSE and MAE between configurations rather than reading R² alone. A large negative R² (−3 to −6) does mean a serious systematic failure.

### Why validation selects persistence

Persistence wins on CV MSE (0.0133 against ≥ 0.057), but almost entirely because of fold 1:

| Fold | Training targets (rows) | Validation targets | Mean MPR train → validation | Persistence | MPR history | + HPR | + Both |
|---|---|---|---|---:|---:|---:|---:|
| 1 | days 6–19 (14) | 21–35 | 0.28 → 0.80 | **0.0053** | 0.1771 | 0.1858 | 0.1581 |
| 2 | days 6–34 (29) | 36–50 | 0.53 → 0.93 | 0.0174 | **0.0120** | 0.0122 | 0.0177 |
| 3 | days 6–49 (44) | 51–65 | 0.67 → 0.92 | 0.0173 | **0.0153** | 0.0255 | 0.0225 |

(UseFeature, selected history/delay per configuration; MSE in (L/L/d)².)

Fold 1 trains on 14 start-up days, when MPR averaged 0.28, and then must predict a period averaging 0.80. Every learned model predicts far too low there, while persistence simply follows the latest value. In folds 2 and 3, learned models are as good as or better than persistence. Pooling all three folds makes fold 1 dominate. The persistence choice therefore says "learned models trained on start-up data generalize badly", not "MPR cannot be forecast". A rule that ignores the start-up fold, or a longer run, could select differently. Changing the rule after seeing these results, however, would no longer be test-blind.

### Why the process-input models fail: the test period is a new regime

The held-out days 66–80 differ strongly from development days 6–65:

| Quantity | Development range (mean) | Test range (mean) |
|---|---|---|
| Target MPR (L/L/d) | 0.07–1.24 (0.73) | 0.96–1.44 (1.18); 4 of 15 test values exceed every development value |
| S2 COD removal (%) | 14.8–71.7 (53.1) | 71.1–89.4 (82.5): entirely above the development range |
| S1 Sugar removal (%) | 87.6–98.2 (94.7) | 75.1–95.3 (82.8) |
| S1 Outlet sugar (g/L) | 0.50–3.58 (1.24) | 0.84–5.48 (3.32) |
| S1 COD removal (%) | 6.0–21.4 (13.5) | 2.3–12.1 (5.0) |
| HPR (L/L/d) | 2.44–14.55 (7.41) | 0.52–8.08 (2.05) |

The workbook remarks mark operating changes on these dates: 60 % molasses feed from day 50/51 and pH changed to 5.5 on day 68/69.

During development, MPR rose while stage-1 sugar removal stayed high and outlet sugar stayed low, so those upstream variables became strongly correlated with MPR (|r| up to 0.85, see the heatmap below). In the test period that relationship breaks: MPR keeps rising while stage-1 sugar removal falls and outlet sugar rises. The Ridge models with upstream process inputs read the high outlet sugar as "MPR should drop", so they under-predict every day:

| UseFeature configuration | Test bias (L/L/d) | Share of MSE due to bias | Correlation with measured |
|---|---:|---:|---:|
| Persistence | +0.001 | 0 % | +0.47 |
| MPR history (Ridge) | −0.051 | 16 % | +0.47 |
| Stage 2 (Ridge) | −0.053 | 12 % | +0.21 |
| + HPR (Ridge) | −0.013 | 1 % | +0.50 |
| + Process (Ridge) | −0.292 | 72 % | −0.25 |
| + Both (Ridge) | −0.279 | 71 % | −0.20 |

In the Feature group the pattern is the same: + Process and + Both have biases of −0.30, and the XGBoost models have −0.24. For the failing models, about three quarters of the error is a constant offset, not noise. Their predictions even move *against* the measured values (negative correlation). This is a data limitation, a regime that never appeared in training, rather than a coding error. It is also why a high validation score for + Both (CV MSE 0.066 at delay 2) did not transfer to the test.

### Is the + HPR improvement real?

`upstream_benefit_uncertainty.png` compares each configuration with Stage 2 on the same test days, using a paired moving-block bootstrap (block length 3, 1,000 resamples, blocks never cross runs). For UseFeature + HPR the mean MSE benefit is **0.00828**, with an exploratory 95 % interval of **0.00480–0.01372**: above zero. For Feature + HPR it is 0.00018 (−0.00006 to 0.00035), which is indistinguishable from zero. With 15 correlated days and one reactor run, the interval does not include model-selection uncertainty and is not causal evidence. Treat it as "promising, needs a new run to confirm".

## How to read each chart

The same 18 charts exist for both groups. Images below are from UseFeature unless stated otherwise.

### Model comparison charts

**`validation_mse_comparison.png`, `test_mse_comparison.png`, `test_r2_comparison.png`**: one bar per input configuration, using the validation-selected model for each. Bar colours are fixed per configuration (grey persistence, purple MPR history, blue Stage 2, green + HPR, orange + Process, red + Both, dark blue Selected S1+S2).
- *Validation MSE* is what the selection used; lower is better. Persistence's bar is lowest for the reason explained above.
- *Test MSE* is the honest held-out score; lower is better. Compare every bar with the grey persistence bar: only bars below it beat the trivial forecast. In UseFeature, only MPR history and + HPR do.
- *Test R²*: higher is better; zero is the line "as good as the test-period average". Bars far below zero signal systematic bias.
- Comparing the validation and test charts shows how far validation rankings transfer. + Both has the lowest validation MSE of all learned configurations but the second-worst test MSE.

**`selected_models_table.png`**: the same numbers as `selected_models.csv`, including the chosen model, history and delay for each configuration, and the number of expanded inputs.

![UseFeature test R²](results/coupled_timeseries/lab_scale/UseFeature/test_r2_comparison.png)

### Held-out timelines

**`timeline_stage2.png`, `timeline_stage2_hpr.png`, `timeline_stage2_process.png`, `timeline_stage2_both.png`**: measured MPR (black), the configuration's forecast (coloured) and persistence (grey dashed) over target days 66–80.
- **Persistence is the black line shifted one day to the right.** Wherever MPR jumps (days 73, 78), persistence is late by one day and then wrong in the opposite direction. A useful model should anticipate some of these moves.
- **+ HPR** (green) follows the level of the measured series and smooths the zig-zag. It misses single-day spikes but avoids persistence's one-day-late errors, which is why its MSE is lower.
- **+ Both / + Process** run parallel to but about 0.3 below the measured series: the regime-shift bias.
- **Feature Stage 2 / + HPR (XGBoost)** are almost flat at ≈ 0.95: the tree-model ceiling.

![UseFeature + HPR timeline](results/coupled_timeseries/lab_scale/UseFeature/timeline_stage2_hpr.png)

![UseFeature + Both timeline](results/coupled_timeseries/lab_scale/UseFeature/timeline_stage2_both.png)

![Feature Stage 2 XGBoost timeline](results/coupled_timeseries/lab_scale/Feature/timeline_stage2.png)

**`selected_forecast_timeline.png`**: the overall validation-selected forecast (red). It is persistence for both groups, so the red line coincides with the grey dashed line.

**`selected_predicted_vs_measured.png`**: test predictions of the overall selection against measured values. Points on the red y = x line are perfect. For persistence the scatter is wide (correlation 0.47) because every point is "yesterday versus today".

### Delay selection

**`delay_validation_mse.png`**: for each upstream configuration, the best CV MSE achievable at each upstream delay (0–3 days), with the Stage-2-only CV MSE as a dashed reference line. Points below the dashed line mean the upstream inputs helped in validation at that delay.

| CV MSE by delay (UseFeature) | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| + HPR | 0.0858 | 0.0851 | 0.0806 | **0.0745** |
| + Process | 0.0991 | 0.0933 | **0.0793** | 0.0951 |
| + Both | 0.1017 | 0.0872 | **0.0661** | 0.0797 |
| Stage 2 only (reference) | 0.0786 | | | |

Upstream information helps more at longer delays (2–3 days) than same-day. That is consistent with stage-1 effluent needing time to affect stage 2, but it is a predictive pattern, not a measured residence time. In the Feature group, + Process and + Both are best at delay 3 (0.0614, 0.0576); + HPR stays above the reference at every delay.

![Validation delay comparison](results/coupled_timeseries/lab_scale/UseFeature/delay_validation_mse.png)

### Upstream association heatmaps (development only)

**`lagged_correlation.png`**: correlation between each upstream variable at a given delay and next-day MPR, on development rows only. Red is positive, blue negative; the number is Pearson r.

**`lagged_difference_correlation.png`**: the same, but using day-to-day **changes** of both series. This removes shared slow trends.

How to read them together:
- A strong *level* correlation with a weak *change* correlation means the two series drift together over weeks but do not respond to each other day to day. That pattern points to a shared operating trend, not a fast mechanism.
- Here, S1 Outlet sugar (r = −0.64 to −0.85) and S1 Sugar removal (+0.56 to +0.80) have strong level correlations that grow with delay. Their change correlations are weak (|r| ≤ 0.28, mostly < 0.2), and no change correlation exceeds |r| = 0.40. HPR itself correlates weakly and negatively (−0.10 to −0.24).
- The strong level correlations are exactly the relationships that break in the test regime. They explain why process-input models looked good in development and failed on test. Neither heatmap selects the delay or establishes causality.

![Upstream lagged associations](results/coupled_timeseries/lab_scale/UseFeature/lagged_correlation.png)

![Upstream change associations](results/coupled_timeseries/lab_scale/UseFeature/lagged_difference_correlation.png)

### Autocorrelation charts

**`development_mpr_acf.png`**: correlation of development MPR with itself 1–7 days earlier (same run, exact day pairs). Values: 0.86, 0.83, 0.79, 0.69, 0.65, 0.59, 0.53. MPR has strong memory, which is why persistence and MPR history are hard to beat. The slow decay partly reflects the rising trend through development rather than pure day-to-day memory.

**`test_residual_acf.png`**: autocorrelation of the overall selection's test errors. Because that selection is persistence, the error equals the day-to-day change in MPR. Lag 1 is **−0.34**: an increase tends to be followed by a decrease, the zig-zag visible in the timelines. Day-to-day MPR therefore contains alternating noise that no model can forecast from yesterday's level. One possible cause worth checking is variation in the time of day the biogas meter is read, which would shift gas from one day's reading to the next. With 8–14 pairs per lag, no significance is claimed.

![Development autocorrelation](results/coupled_timeseries/lab_scale/UseFeature/development_mpr_acf.png)

![Held-out residual autocorrelation](results/coupled_timeseries/lab_scale/UseFeature/test_residual_acf.png)

### Paired improvement chart

**`upstream_benefit_uncertainty.png`**: for each configuration, the average test-day reduction in squared error relative to Stage 2 (dot), with the bootstrap interval (bars). Above the dashed zero line is better than Stage 2. A bar that lies entirely above zero (UseFeature + HPR, MPR history) indicates a consistent improvement on these 15 days. A bar crossing zero means no clear difference. + Process and + Both lie far below zero with wide bars, a large and variable loss.

![Paired improvement uncertainty](results/coupled_timeseries/lab_scale/UseFeature/upstream_benefit_uncertainty.png)

### Coupled-model SHAP

SHAP explains the validation-selected **+ Both** model, not the overall persistence winner, so that the role of upstream inputs can be inspected. Values are in L/L/d and verified to add up: base value + sum of contributions = prediction. The base value is the average development prediction, **0.734 L/L/d**.

**`coupled_shap_beeswarm.png`**: one row per input (top 15 plus "sum of the other 57"), one dot per test day. Horizontal position is how much that input moved the prediction up (right) or down (left). Colour is the input's value (red high, blue low).

**`coupled_shap_importance.png`**: mean absolute SHAP per input, in other words its average pull on the prediction.

Reading the current charts (UseFeature + Both, Ridge):
- For a Ridge model, SHAP = coefficient × (test value − development average). **The beeswarm therefore shows how far each test-day input lies from what the model saw in training.**
- **MPR t, t−1, t−2 and S2 COD t…t−2 are positive on every test day** (+0.02 to +0.11): test MPR and stage-2 COD removal are all above their development averages, so they push the forecast up.
- **S1 Outlet sugar t−2…t−4 (red, high) and S1 Sugar t−2/t−3 (blue, low) push it down** by up to −0.07 each. These are the stage-1 sugar measurements that shifted in the test regime.
- The net result stays well below the measured 0.96–1.44, which is the −0.28 bias seen in the timeline.

The leading mean |SHAP| terms are MPR t−1 (0.065), S2 COD t−2 (0.061), MPR t (0.058), S2 COD t−1 (0.052), S1 Outlet sugar t−2 (0.047) and S1 Sugar t−2 (0.047). In the Feature + Both model they are MPR t (0.116), S1 Residual sugar t−3 (0.082), S2 Residual COD t (0.068), S1 Outlet sugar t−3 (0.063) and HPR t−3 (0.050).

These rankings describe a model with poor test accuracy. They are **not** validated control priorities, and they are not reasons to raise or lower any variable. Correlated lags can trade importance with each other.

![Coupled SHAP](results/coupled_timeseries/lab_scale/UseFeature/coupled_shap_beeswarm.png)

![Coupled SHAP importance](results/coupled_timeseries/lab_scale/UseFeature/coupled_shap_importance.png)

## Cross-stage correlation, importance rate and selected-feature forecasts

This part asks two questions: (1) how stage-1 and stage-2 measurements relate to each other and to next-day MPR, and (2) whether a forecast that uses only the most important measurements from both stages works better than using all of them.

### Step 1: correlation and importance rate (development days only)

**`cross_stage_correlation.png` / `cross_stage_difference_correlation.png`**: Pearson r between every stage-1 measurement (rows, including HPR and outlet COD/sugar) and every stage-2 measurement (columns, including MPR), on the same day. The CSV also contains stage-1 lags of 1–3 days. The first chart uses levels; the second uses day-to-day changes, which removes shared slow trends.

Strongest UseFeature associations:

| Stage-1 | Stage-2 | Stage-1 lag | Level r | Change r |
|---|---|---:|---:|---:|
| S1 Outlet sugar | MPR | 3 | −0.82 | −0.19 |
| S1 Sugar removal | MPR | 3 | +0.76 | +0.15 |
| S1 Outlet COD | S2 ΔpH2 | 0 | +0.78 | +0.29 |
| S1 Outlet sugar | S2 Sugar removal | 0 | +0.73 | +0.46 |
| S1 Outlet COD | S2 COD removal | 0 | −0.12 | **+0.83** |
| S1 Outlet sugar | S2 COD removal | 0 | −0.58 | −0.69 |

Stage-1 outlet sugar and sugar removal track MPR strongly at the level scale but hardly day to day: a shared trend, not a fast response. Stage-1 outlet COD and stage-2 COD removal show the opposite pattern: weak level correlation but strong same-day change correlation (+0.83). **This is largely arithmetic, not a process response.** In the workbook, stage-2 inlet COD *is* the stage-1 outlet COD, and stage-2 COD removal = 100 × (1 − S2 outlet COD / S1 outlet COD). When stage-1 outlet COD rises and stage-2 outlet COD changes less, stage-2 removal rises by construction. (The same holds for sugar.) The link still shows that stage-2 removal cannot be known without the between-stage measurement, but it is not independent evidence that the stages respond to each other. HPR is only weakly correlated with every stage-2 measurement (|r| ≤ 0.19).

**`feature_importance_rate.png`** ranks each stage-1 and stage-2 measurement for next-day MPR. MPR history is always in the model and is not ranked; assay ages are not ranked. All lags of a measurement count as one measurement. The score averages three components, each scaled to 0–1 by its maximum:

- **level**: largest |Spearman ρ| with next-day MPR over the lags the model may use;
- **change**: largest |Pearson r| between day-to-day changes;
- **forest**: Random Forest (300 trees, depth 4) impurity importance summed over the measurement's lags.

**Importance rate (%)** is that score divided by the total, so the rates sum to 100. Components and best lags are in `feature_importance_rate.csv`.

| Rank | Feature | Rate | UseFeature | Rate |
|---:|---|---:|---|---:|
| 1 | S2 ORP | 14.0 % | S1 Outlet sugar | 12.2 % |
| 2 | S2 H₂ content | 8.8 % | S1 Sugar removal | 11.0 % |
| 3 | S1 Outlet sugar | 8.6 % | S2 COD removal | 8.8 % |
| 4 | S2 Residual COD | 8.5 % | S2 ΔpH2 | 8.7 % |
| 5 | S2 pH | 8.0 % | S1 Outlet COD | 7.1 % |
| … | HPR (last, 14th) | 3.1 % | HPR (15th of 17) | 3.5 % |

The ranking is **not stable over time**. Recomputed on each fold's training rows (`fold_feature_rankings.csv`), the top three are completely different in fold 1 (start-up days 6–19) and fold 2. Treat the ranking as a description of the development period, not as a fixed measurement priority.

![Importance rate](results/coupled_timeseries/lab_scale/UseFeature/feature_importance_rate.png)

![Cross-stage correlation](results/coupled_timeseries/lab_scale/UseFeature/cross_stage_correlation.png)

### Step 2: forecasting with the selected measurements

The **Selected S1+S2** input set is MPR history plus the top-*k* ranked measurements, from either stage, with all their lags. Stage-2 lags start at *t*; stage-1 lags start at *t* − delay, as in the other upstream input sets. *k* (1–8), history (1–3), delay (0–3) and model are chosen by the same forward-validation rule as every other input set. Selection does not peek at validation or test days:

- **inside each validation fold, the ranking is recomputed from that fold's training rows only**, and the top *k* of that fold's ranking are used;
- the final model uses the ranking from all 60 development rows and is scored once on the 15 test days.

| Group | Model | k | History / delay | Selected measurements | Inputs | CV MSE | Test MSE | Test R² | Test bias |
|---|---|---:|---|---|---:|---:|---:|---:|---:|
| Feature | Ridge | 4 | 2 / 3 | S2 ORP, S2 H₂ content, S1 Outlet sugar, S2 Residual COD | 10 | 0.0661 | 0.0876 | −4.19 | −0.24 |
| UseFeature | Ridge | 1 | 3 / 3 | S1 Outlet sugar | 6 | **0.0542** | 0.1556 | −8.21 | −0.33 |

**`selected_k_validation_mse.png`** shows the best validation MSE for each *k*. In UseFeature, Ridge with k = 1–3 beats every all-input configuration in validation, and validation still prefers persistence overall. **`timeline_stage1_stage2_selected.png`** shows the held-out result: after day 69 the forecast drops to ≈ 0.75–0.85 while measured MPR rises to 1.1–1.4.

**Why it fails.** The importance ranking rewards whatever tracked MPR best during development, and that was stage-1 sugar. In the test regime, stage-1 sugar removal collapses and outlet sugar rises while MPR keeps rising (see [the regime section](#why-the-process-input-models-fail-the-test-period-is-a-new-regime)). With fewer inputs, the model leans even more heavily on that one relationship, so its bias is larger than for + Both. The paired bootstrap confirms the loss against Stage 2: −0.133 (−0.221 to −0.044) in UseFeature and −0.014 (−0.033 to −0.004) in Feature. `selected_shap_beeswarm.png` shows this directly: S1 Outlet sugar (lags t−3 to t−5) adds +0.06 on test days 66–69. From day 70 it pulls the forecast down, by −0.20 to −0.28 L/L/d from day 73 onwards.

**What this means.** On this run, importance-based selection of upstream measurements finds the variables that drift with MPR, not the ones that drive it. Of the upstream information, only HPR in UseFeature (+ HPR) improved held-out forecasts, and HPR ranks near the bottom by importance. A better use of the ranking would need training data that include the new operating regime (more runs), or a ranking based only on day-to-day changes. That variant should be fixed **before** looking at a new run's test period; choosing it now, after seeing these test results, would not be test-blind.

![Validation versus k](results/coupled_timeseries/lab_scale/UseFeature/selected_k_validation_mse.png)

![Selected S1+S2 timeline](results/coupled_timeseries/lab_scale/UseFeature/timeline_stage1_stage2_selected.png)

## Next unobserved day

After evaluation, the overall selection forecasts day 81. Learned winners would be refitted on all 75 rows in a separate deployment model that is never used for historical scores. Persistence wins both groups, so the forecast is today's measured MPR: **1.22316 L/L/d**. This is an unverified forecast with no calibrated uncertainty interval. See `next_day_prediction.csv`.

## CSV and source-code map

| File | Content |
|---|---|
| `model_candidates.csv` | All 414 history/delay/k/model candidates with development CV errors (source of the delay chart) |
| `model_test_metrics.csv` | Development-selected specification for each model × configuration, plus persistence: MSE/RMSE/MAE/R² and skill vs persistence |
| `selected_models.csv` | One validation-selected model per configuration plus persistence (source of the comparison charts and tables above) |
| `predictions.csv` | Measured target, decision/target days, partition and every selected forecast. Development rows are in-sample fits, not validation estimates |
| `forecast_design.csv` | Full causal input table with source Excel rows |
| `feature_dictionary.csv` | Expanded input names, source columns, delays and preprocessing |
| `upstream_benefit.csv` | Paired test MSE differences against Stage 2 and bootstrap intervals |
| `upstream_lag_associations.csv` | Development level/change correlations with pair counts (source of the heatmaps) |
| `development_mpr_acf.csv`, `test_residual_acf.csv` | Autocorrelations with pair counts |
| `coupled_shap_importance.csv`, `coupled_shap_values.csv` | + Both mean importance and per-test-day contributions with base value |
| `selected_shap_importance.csv`, `selected_shap_values.csv` | The same for the Selected S1+S2 model |
| `cross_stage_correlation.csv` | Stage-1 × stage-2 level and change correlations at stage-1 lags 0–3, development only |
| `feature_importance_rate.csv` | Development-only importance ranking and importance rate (%) of every stage-1/stage-2 measurement |
| `fold_feature_rankings.csv` | The same ranking recomputed on each validation fold's training rows (the ranking actually used during selection) |
| `next_day_prediction.csv` | Day-81 forecast, explicitly unscored |

- `hydrogen_gra/coupled_data.py`: stage alignment, causal measurement preparation, flagged-label handling, delayed feature dictionary.
- `hydrogen_gra/coupled_evaluation.py`: forward-validation selection, held-out scoring, bootstrap, ACF and associations.
- `hydrogen_gra/coupled_plots.py`: each comparison and diagnostic as a separate figure.
- `hydrogen_gra/coupled_explain.py`: physical-unit SHAP with additivity check.
- `hydrogen_gra/coupled_importance.py`: cross-stage correlation, importance ranking and top-k column selection.
- `hydrogen_gra/coupled.py`: orchestration, CSV exports, models and provenance.

## Related: sensor and operating-range design

[SENSOR_DESIGN.md](SENSOR_DESIGN.md) uses the same workbook for a different question: which measurements a new sensor should cover and which operating values to test in the next run. Its soft-sensor test shows that the stage-1 outlet organic load, the strongest daily cross-stage link found here, cannot be estimated from the current online sensors.

## Relationship to the example paper and next research steps

The example paper motivates feature comparison, MSE/R² reporting and model explanation. Its random train/test split and full-series interpolation are not evidence of future performance. This experiment deliberately uses chronological evaluation and past-only preparation instead, and does not claim the paper used these methods.

What the results suggest doing next:

1. **Confirm the + HPR result on a new run.** It is the only upstream signal that improved held-out forecasts, and its interval is above zero, but it rests on 15 days.
2. **Cover more operating regimes in training.** The process-input failure comes from a regime (high MPR, collapsing stage-1 sugar removal, pH 5.5) absent from development. More runs, or operating-condition inputs such as feed molasses fraction and pH setpoint, would let models learn these shifts instead of extrapolating.
3. **Decide in advance how to treat start-up data in validation.** Fold 1 (14 start-up days) drives the persistence choice. Pre-registering a rule, such as excluding start-up or weighting folds, before the next run keeps selection honest.
4. **Investigate the alternating day-to-day noise** (residual lag-1 autocorrelation −0.34), for example the timing of meter readings. Reducing it would raise the ceiling for any forecast.
5. **For a minimum measurement set**, run a development-only selection that keeps all lags and ages of one laboratory measurement together, and confirm on an independent run. Current input counts are expanded features, not measurement counts. Deep recurrent models and causal or Granger claims are not justified by one short run.
