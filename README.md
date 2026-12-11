# Hydrogen and methane production analysis

**Run all results at once:** `python -m hydrogen_gra.pipeline` (see [Section 0](#0-run-all-results-with-one-command)).

The connected next-day Methane-production experiment is implemented separately: [COUPLED_TIMESERIES.md](COUPLED_TIMESERIES.md). Run `python -m hydrogen_gra.coupled` alone for chronological validation, upstream ablations, delay diagnostics, SHAP, individual figures and CSV results. Its current overall validation choice is persistence; UseFeature +HPR improves the final test comparator, but reliable minimal-measurement forecasting is not yet established. The retrospective results below retain their original evaluation scope.


**Data.** The workbook `Data/Data-v2.xlsx` holds two two-stage runs:

| Scale | Sheets | Reactors (working volume) | Run used | Lab-assay days |
|---|---|---|---|---:|
| Lab scale | `Lab scale (2L)_1st stage`, `Lab scale (2L)_2nd stage` | 2 L + 2 L | days 0–80 (81 days) | 35 |
| Pilot scale | `Pilot scale_1st stage`, `Pilot scale_2nd stage` | 60 L + 550 L | days 0–28 of the official run (29 days); a failed 5-day start before it is excluded | 15 |

The lab sheets are identical to the earlier `Data/Data.xlsx`, so every lab-scale number is unchanged. Working volumes are back-calculated (production in L/d ÷ production in L/L/d, constant on every day). The pilot stage-1 sheet reuses the stage-2 template: its gas columns read `CH4 conetnt` and `Methane production rate`, but they hold the H₂ share and the hydrogen production of the acidogenic reactor. The loader renames those headers (values untouched) and records the change as `header_corrections`. **How the two scales differ, and which conclusions carry over, is explained in [SENSOR_DESIGN.md § Lab scale vs pilot scale](SENSOR_DESIGN.md#lab-scale-vs-pilot-scale).**

Compare **Feature** and **UseFeature** separately for **Hydrogen production rate** in stage 1 and **Methane production rate** in stage 2, at each scale. The current workflow exports individual GRA/SHAP/variable charts, five-model feature-count comparisons, CSV tables, per-model prediction scatters, an R² model comparison and a 3D production timeline.

- [FEATURE_GROUP_RESULTS.md](FEATURE_GROUP_RESULTS.md): every feature-group figure/CSV, current scores, and what the results do and do not establish.
- [COUPLED_TIMESERIES.md](COUPLED_TIMESERIES.md): the next-day Methane forecasting experiment.
- [SENSOR_DESIGN.md](SENSOR_DESIGN.md): which measurements a new sensor should cover, which variable values go with high production, what each operating change did, and which features (GRA + SHAP) and sensors matter most. Hypotheses for the next run.
- [SENSOR_DESIGN_VI.md](SENSOR_DESIGN_VI.md) (Tiếng Việt): Vietnamese translation of SENSOR_DESIGN.md.
- [FEATURE_GROUP_RESULTS_VI.md](FEATURE_GROUP_RESULTS_VI.md) (Tiếng Việt): Vietnamese translation of FEATURE_GROUP_RESULTS.md.
- [COUPLED_TIMESERIES_VI.md](COUPLED_TIMESERIES_VI.md) (Tiếng Việt): Vietnamese translation of COUPLED_TIMESERIES.md.
- [PATENT_GRA_SHAP_VI.md](PATENT_GRA_SHAP_VI.md) (Tiếng Việt): whether GRA rankings and SHAP are needed for a patent application, and what evidence is needed instead.

## 0. Run all results with one command

The project has three result sets, and one pipeline produces all of them:

| Step | Result folder | What it contains | Documentation |
|---|---|---|---|
| 1. Feature-group analysis | `results/feature_groups/<scale>/<stage>/` | Scale × stage × Feature/UseFeature GRA, SHAP, variable scatters, five-model feature-count tables, prediction scatters, 3D timelines | [FEATURE_GROUP_RESULTS.md](FEATURE_GROUP_RESULTS.md) |
| 2. Coupled time series | `results/coupled_timeseries/lab_scale/` | Lab scale only (the 29-day pilot run is too short; `pilot_scale/*/not_run.json` records why). Next-day Methane forecasts with upstream stage-1 inputs, forward validation, ablations, delay/ACF diagnostics, SHAP, cross-stage importance and selected-feature forecasts | [COUPLED_TIMESERIES.md](COUPLED_TIMESERIES.md) |
| 3. Sensor design | `results/sensor_design/<scale>/` and `scale_comparison/` | Per scale: monitoring dataset of every sensor signal (`sensor_dataset.csv`/`.xlsx`), soft-sensor test for lab assays, good-value ranges with within-period checks, operating-change effects, GRA + SHAP sensor-signal importance (lab assays interpolated as in the example paper) and sensor priority. Plus the lab-vs-pilot comparison | [SENSOR_DESIGN.md](SENSOR_DESIGN.md) |

**First time only:** install the project from the project folder, using the same Python you will run it with:

```bash
cd Hydrogen-Project-2026
pip install -e .
```

**Run everything:**

```bash
python -m hydrogen_gra.pipeline
# or, after pip install -e ., the equivalent console command:
hydrogen-pipeline
```

The run takes about 2½ minutes. It reads the workbook once, runs steps 1, 2 and 3 in order, and prints where every file went. It overwrites the existing files in `results/feature_groups/`, `results/coupled_timeseries/` and `results/sensor_design/` and then writes `results/run_manifest.json`. The manifest records the source path and SHA-256, the flagged-label setting, package versions, run times, PNG/CSV/XLSX counts per step, and the validation-selected coupled model. Internal models and provenance go to `.analysis/feature_groups/` and `.analysis/coupled_timeseries/`, which git ignores.

Common options:

```bash
python -m hydrogen_gra.pipeline --data Data/Data-v2.xlsx  # choose the workbook explicitly
python -m hydrogen_gra.pipeline --only feature_groups     # rerun only results/feature_groups
python -m hydrogen_gra.pipeline --only coupled            # rerun only results/coupled_timeseries
python -m hydrogen_gra.pipeline --only sensor_design      # rerun only results/sensor_design
python -m hydrogen_gra.pipeline --keep-flagged-labels     # keep the remark-flagged day-58 value (Section 3)
python -m hydrogen_gra.pipeline --no-shading              # no green bands in feature-group variable scatters
python -m hydrogen_gra.pipeline --results out --artifacts out_internal   # write somewhere else
```

Current expected output from `Data/Data-v2.xlsx`:
- `results/feature_groups/`: **151 PNG + 56 CSV**, i.e. lab 77 + 28 and pilot 74 + 28.
- `results/coupled_timeseries/`: **50 PNG + 36 CSV**, lab scale only (25 PNG + 18 CSV per input group).
- `results/sensor_design/`: **39 PNG + 33 CSV + 2 XLSX**, i.e. lab 18 + 13 + 1, pilot 18 + 13 + 1, and `scale_comparison/` 3 + 7. Each scale includes its monitoring dataset `sensor_dataset.csv`/`.xlsx`. Check the code afterwards with:

```bash
python -m pytest -q        # or: python -m unittest discover -s tests -v
```

The individual commands below still work for running a single step, but the pipeline is the recommended way to regenerate results.

## 1. Run the feature-group step alone and source workbook

```bash
pip install -e .
python -m hydrogen_gra
```

ML tables, CSVs, curves and prediction figures only, without rerunning SHAP:

```bash
python -m hydrogen_gra.feature_sweep
```

Both commands accept `--data`, `--output`, `--artifacts` and `--keep-flagged-labels`. Default outputs are `results/feature_groups/` and internal provenance/models under `.analysis/feature_groups/`. The full workflow additionally accepts `--no-shading` for variable scatter plots. The ML-only command does not import SHAP. `--keep-flagged-labels` reproduces the earlier behavior that used remark-flagged production values (see Section 3); it is off by default.

The source workbook is `Data/Data-v2.xlsx` (or, if it is absent, `Data/Data.xlsx`) unless `--data PATH` names another file. Sheets named `Lab scale…` / `Pilot scale…` are grouped by scale; a workbook with unprefixed `1st stage` / `2nd stage` sheets is treated as the lab scale and written without the scale folder. The actual absolute path is printed and its SHA-256 is recorded. No source file is copied or renamed. A missing workbook is an error.

```bash
python -m hydrogen_gra --data Data/Data-v2.xlsx
```

Row 1 specifies `Feature`, `UseFeature` and `Label`; row 2 contains names/units. Group membership follows those markers exactly. UseFeature is not combined with Feature or assumed to contain only daily differences. Numeric cultivation time identifies observations, original row order is preserved, and a time reset identifies a separate run. The response is Hydrogen production rate for stage 1 and Methane production rate for stage 2.

## 2. Current analyses and output counts

| Scale | Stage | Response | Input group | Inputs | Retained observations | PNGs | CSVs |
|---|---|---|---|---:|---:|---:|---:|
| Lab | 1 | Hydrogen production rate | Feature | 5 | 78 | 18 | 7 |
| Lab | 1 | Hydrogen production rate | UseFeature | 7 | 78 | 20 | 7 |
| Lab | 2 | Methane production rate | Feature | 6 | 79 | 19 | 7 |
| Lab | 2 | Methane production rate | UseFeature | 7 | 79 | 20 | 7 |
| Pilot | 1 | Hydrogen production rate | Feature | 5 | 29 | 18 | 7 |
| Pilot | 1 | Hydrogen production rate | UseFeature | 6 | 29 | 19 | 7 |
| Pilot | 2 | Methane production rate | Feature | 9 | 29 | 22 | 7 |
| Pilot | 2 | Methane production rate | UseFeature | 2 | 29 | 15 | 7 |

The four-sheet workbook produces **151 individual PNG figures and 56 CSV files**. The pilot stage-2 sheet marks its daily differences (ΔCH₄, ΔpH1, ΔpH2, ΔORP) as `Feature`, so its UseFeature group holds only the two removal percentages. The markers are followed exactly. Counts follow the actual workbook if sheets, markers or run counts change. Each image contains one chart/table. There are no ZIP, PDF or slide exports.

## 3. Preprocessing and experimental names

The loader retains numeric measured Labels, including zeros; it does not interpolate the production response. For each stage, predictor columns from both groups are linearly interpolated within each run, with pandas' default forward direction. Rows with unresolved leading/all-missing predictors are excluded. Both groups then use the same common retained observations. The union is used only to establish that common cohort, not as a combined model-input group.

**Remark-flagged production values.** The loader reads the operator remark column (`備註`) and flags a row when its remark declares missing data (`數據缺失`, `缺失`, "missing data"). In the current workbook exactly one row is flagged: stage 1, Excel row 61, day 58, remark `排氣管線未接，數據缺失` ("exhaust line not connected, data missing"). Its biogas rate was entered by hand (43.55 L/d, whereas the meter difference is 6.82 L/d), so its Hydrogen production rate is not a measurement. By default the flagged Label is treated as missing. The row's measured inputs still take part in within-run interpolation, but the day is not a training or test observation. Process remarks such as `pH改5.5` or `酸劑管線洩漏` (acid line leak) do not flag a row. Flagged rows and their remarks are recorded in `analysis.json` under `preprocessing.flagged_label_rows`.

**Lab scale.** The current data contain 81 labeled daily observations per stage. Days 2–80 remain after excluding unresolved leading assays. **Stage 1 keeps 78 observations** (day 58 removed as flagged), randomly split into **62 training and 16 test observations**. **Stage 2 keeps 79 observations**, split **63/16**. Both use seed 42, and both input groups of a stage share the same rows and split. Because stage 1 lost one row, its seed-42 split differs from the earlier 79-row split, so stage-1 scores are not directly comparable with older outputs. COD/sugar assays have only 35 genuinely observed points in each cohort; interpolating them does not create additional experimental measurements.

**Pilot scale.** Each pilot sheet has 34 rows: a failed 5-day start (days 0–4; lids unsealed, recycle motor broken, batch culture) and the official run (days 0–28, remark `正式啟動`). The cultivation day restarts, so these are two runs. The failed start has no assays, so within-run interpolation leaves its rows unresolved and they are excluded. **29 rows per stage** remain (seed-42 split **23 training / 6 test**), with 15 observed assay days. No pilot remark declares missing data, so no pilot label is flagged. The leak and repair remarks of days 1–11 are treated as an operating period in the sensor-design step, not as missing data.

Source keys are preserved internally. Figure labels are concise, with no parenthesized units or stage/group suffixes. Group identity is in the folders; production and SHAP units are L/L/d. The aliases `COD` and `Sugar` denote **COD-removal percentage** and **total-sugar-removal percentage**, not concentrations. `Residual COD` and `Residual sugar` remain distinct. `H₂ content`, `CO₂ content` and `CH₄ content` are gas percentages. `ORP`/`ΔORP` use mV. `ΔpH1` is daily pH change, while `ΔpH2` is deviation from the workbook's reference pH, not a second time difference. The normalization columns retain their stored ×100 values even though that annotation is omitted from charts.

## 4. GRA, SHAP and variable scatter plots

GRA uses min–max scaling followed by division of each sequence by its own mean, then Deng coefficients with ξ = 0.5 and global difference extrema within the group. Grades are averaged and ranked. Constant/unrankable inputs are recorded and excluded from the grade calculation. Grades from different input groups are not a calibrated common importance scale.

**GRA sensitivity check (`gra_sensitivity.csv`).** The prefix order still uses min–max + mean division, but each group also exports a min–max-only ranking, each input's Pearson r with production, and the rank change between the two. `analysis.json` (`GRA_sensitivity`) records Δmax, median Δ, their ratio, the grade range and Spearman rank agreement. Two known weaknesses make this necessary:

- **Mean division amplifies spikes.** A nearly constant sequence with one spike has a min–max mean near 0, and dividing by it inflates the spike. Stage-2 H₂ content is about 0.9 % except 2.63 % on day 3; after mean division Δmax = 49.7 while the median Δ is 0.51. ξΔmax then dominates every coefficient, and all six stage-2 Feature grades fall between 0.961 and 0.990. The order is decided by differences of a few thousandths. Min–max-only grades spread from 0.52 to 0.74. A Δmax/median ratio far above about 10 signals this problem.
- **Deng GRA ignores sign.** A strong negative association looks dissimilar. Residual COD has the strongest stage-2 association (r = −0.85) but ranks 4th of 6, and complementary columns get different grades (stage 1: Residual COD 0.727 versus COD = 100 − Residual COD 0.811).

| Stage / group | Spearman agreement (min–max+mean vs min–max) | Δmax / median Δ, min–max+mean | Main disagreement |
|---|---:|---:|---|
| 1 / Feature | 1.00 | 6.9 | none |
| 1 / UseFeature | 0.14 | 7.0 | Sugar 1st versus 7th |
| 2 / Feature | 0.94 | 96.6 | grades nearly flat (range 0.029) |
| 2 / UseFeature | 0.86 | 14.9 | Sugar 6th versus 4th |

Feature-count conclusions for stage-1 UseFeature and stage-2 Feature therefore depend on the GRA preprocessing choice.

Each group's SHAP model is a 100-tree Random Forest using all its marked inputs. Feature and target MinMaxScalers are fitted on the shared training rows only. Tree SHAP explains all retained observations, so the beeswarm includes fitted-training and test observations. Contributions are converted to L/L/d and numerically checked to reconstruct predictions. Choosing RF for SHAP is a project decision; the paper does not identify its exact SHAP estimator.

Each variable scatter uses only actually observed feature/production pairs in the common cohort. Black squares are observations; red is a descriptive OLS line when defined. Optional green shading is the feature-value interquartile range among top-quartile measured production observations. It is a descriptive data region, not a verified optimum. `--no-shading` removes it.

## 5. Machine learning versus number of inputs

Test **SVM/SVR, Decision Tree, Random Forest, XGBoost and KNN** at k = 1 through every marked input in each group. A prefix uses the first k names in descending GRA order. Constant/unrankable columns, if any, are appended last so the final experiment still includes every marked input. Within the chosen set, original workbook column order is preserved; this makes the all-input RF identical to the group's SHAP RF.

Every model/prefix uses the same split within the current stage (lab: 62/16 in stage 1, 63/16 in stage 2; pilot: 23/6 in both stages). Both input groups share these dates. A fresh feature and target MinMaxScaler is fitted on training rows for each candidate. KNN uses five uniformly weighted neighbors; the other explicit model settings are project choices where the reference does not fully specify them. Parameters are recorded in internal metadata.

```text
MSE = mean((measured - predicted)^2)
R²  = 1 - sum((measured - predicted)^2)
           / sum((measured - mean(measured))^2)
```

Scores use physical, inverse-scaled predictions. MSE is in squared L/L/d units; R² is dimensionless and may be negative. A normalized MSE using the training target scale is additionally stored in `feature_count_metrics.csv` and internal metadata. The main MSE table/curve never mixes normalized and physical errors.

The R² and MSE PNG tables have input counts as rows and the five algorithms as columns. Each column's best observed value is bold before rounding. Their matching CSVs preserve full precision and the same row/column order. Feature-count curves are separate charts. More inputs need not improve results.

## 6. Prediction scatter plots, R² bar and 3D timeline

The new prediction figures use **all marked inputs in the group** for every model. They do not silently substitute a different best observed prefix for each algorithm. Their R² values therefore match the **last row** of `r2_table.csv`, not necessarily its bold maximum.

Each model has a separate random-test scatter, grey measured/predicted pairs, red OLS fit line, and annotations for the original prediction R², MSE, slope and intercept. The line describes test scatter only; it does not recalibrate predictions before scoring. A perfect fitted line can coexist with poor prediction R² when predictions are biased. This is why the code reports Equation-4 prediction R² rather than squared correlation.

`r2_model_comparison.png` compares the five all-input models on identical test observations. Negative scores are retained and the bar baseline includes zero.

`production_timeline_3d.png` places blue experimental and red predicted production ribbons over actual cultivation time. It uses the model with the smallest observed test MSE among the five **all-input** models, explicitly as a descriptive choice. The timeline contains both fitted-training and random-test observations; it is not a future-time forecast. If a workbook has multiple reactor runs, each run gets a separate `_run_<n>` figure so restarted days do not overlap.

## 7. Files written per stage/group

All files below live in `results/feature_groups/<scale>/<stage>/<Feature-or-UseFeature>/` (for example `pilot_scale/1st_stage/Feature/`).

| File | Contents |
|---|---|
| `gra_ranking.png`, `shap_beeswarm.png` | Separate association and fitted-model explanation charts |
| `variable_<column>_<name>.png` | One measured production-versus-variable chart per input |
| `r2_table.png`, `r2_table.csv` | Matching feature-count × model R² tables |
| `mse_table.png`, `mse_table.csv` | Matching physical-unit MSE tables |
| `r2_vs_feature_count.png`, `mse_vs_feature_count.png` | Separate five-model input-count curves |
| `<model>_predicted_vs_measured.png` | Five separate all-input random-test scatters |
| `r2_model_comparison.png` | All-input model R² bar chart |
| `production_timeline_3d.png` | One full-series experimental/predicted 3D chart per run |
| `feature_count_metrics.csv` | Every model/prefix score and exact chosen feature list |
| `feature_order.csv` | GRA addition order, short names and source-column keys |
| `gra_sensitivity.csv` | Min–max+mean and min–max-only GRA rank/grade, Pearson r and rank change per input |
| `all_feature_model_metrics.csv` | All-input test metrics and scatter fit coefficients |
| `predictions_all_features.csv` | Excel row, cultivation day, run, training/test partition, measured production and all five all-input predictions |

CSV files use UTF-8 with BOM for Excel compatibility and retain unrounded numeric scores. Internal `analysis.json`, `machine_learning.json` and the explanatory RF model remain under `.analysis/feature_groups/<scale>/<stage>/<group>/`. They record source path/hash, names, row membership, exclusions, model settings, SHAP checks, prefix scores and prediction-figure policy.

## 8. Interpretation and reference-paper relationship

This is a **retrospective paper-style comparison**. Within-run interpolation and full-cohort GRA precede the random split and can use information from observations later assigned to the test set. Reusing that test set to inspect many prefixes or choose the 3D model does not independently validate the selected minimum. The full-series timeline must not be called an unseen future forecast.

The reference supplies the five-model framework, GRA sequence processing, random 80/20 split, five-neighbor KNN and MSE/R² metrics. Our input groups, two production responses, common-cohort comparison, train-only model scalers, explicit RF explanation and all-input scatter policy are stated adaptations.

A reliable minimum measurement set or causal operating recommendation still requires training-only/temporal selection and preferably a new experimental run. Derived inputs may share one sensor or assay. Stage-1 information improving future stage-2 MPR remains a different, not-yet-implemented forecasting experiment; the current pipeline does not establish that claim.

## 9. Active code and checks

| Module | Responsibility |
|---|---|
| `pipeline.py` | **One-command run of all three result sets** (`results/feature_groups`, `results/coupled_timeseries`, `results/sensor_design`) and `results/run_manifest.json` |
| `data.py` | Source selection, scale/stage/target definitions, pilot header correction and exact group markers |
| `preprocessing.py` | Common stage cohort, run-aware interpolation and shared split |
| `core.py` | Grey relational analysis |
| `names.py` | Full names, units and concise plotting aliases |
| `group_workflow.py`, `group_plots.py` | Group RF/SHAP, observed scatters and complete CLI |
| `models.py` | Shared fixed model configurations |
| `feature_sweep.py` | Every ranked prefix, all-input predictions and ML-only CLI |
| `sweep_plots.py`, `sweep_exports.py` | Metric tables/curves and matching CSV exports |
| `prediction_outputs.py` | Test scatters, R² bar, 3D timelines and prediction CSVs |
| `coupled.py`, `coupled_data.py`, `coupled_evaluation.py`, `coupled_plots.py`, `coupled_explain.py` | Coupled next-day Methane forecasting: causal alignment, forward validation, diagnostics, figures, SHAP |
| `sensor_design.py`, `sensor_importance.py`, `sensor_catalog.py`, `sensor_scales.py` | Sensor design per scale: monitoring dataset, soft sensors, good ranges, operating changes, GRA + SHAP sensor-signal importance, sensor priority; variable → sensor map; lab and pilot settings (columns, runs, periods) |
| `scale_comparison.py` | Lab vs pilot: design facts, signal distributions, cross-stage links, replication of importance, associations and sensor priority |

```bash
python -m unittest discover -s tests -v
ruff check hydrogen_gra tests
```

The tests cover group isolation, same-row splits, known GRA calculations, GRA spike/sign sensitivity diagnostics, remark-flagged Label exclusion, metric definitions, exact CSV values, SHAP reconstruction, all-input RF consistency and separate timelines across reactor restarts. Only `results/feature_groups/`, `results/coupled_timeseries/` and `results/sensor_design/` are current results. Older modules (`workflow.py`, `paper.py`, `target.py`, `figures.py`, `predict.py`, and `evaluate()` in `evaluation.py`) are historical code that the pipeline does not run; none of their outputs are current results.

## Troubleshooting: missing SHAP

```bash
python -m pip install -e .
python -c "import sys, shap; print(sys.executable); print(shap.__version__)"
```

Use the same Python interpreter/environment as the analysis. For ML-only outputs, `python -m hydrogen_gra.feature_sweep` avoids importing SHAP; its other declared model dependencies are still required.
