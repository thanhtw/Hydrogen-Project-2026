# Hydrogen and methane production analysis

The connected next-day Methane-production experiment is now implemented separately: [COUPLED_TIMESERIES.md](COUPLED_TIMESERIES.md). Run `python -m hydrogen_gra.coupled` for chronological validation, upstream ablations, delay diagnostics, SHAP, individual figures and CSV results. Its current overall validation choice is persistence; UseFeature +HPR improves the final test comparator, but reliable minimal-measurement forecasting is not yet established. The retrospective results below retain their original evaluation scope.


Compare **Feature** and **UseFeature** separately for **Hydrogen production rate** in stage 1 and **Methane production rate** in stage 2. The current workflow exports individual GRA/SHAP/variable charts, five-model feature-count comparisons, CSV tables, per-model prediction scatters, an R² model comparison and a 3D production timeline.

- [V2_RESULTS.md](V2_RESULTS.md): figure/CSV index and current scores.
- [RESEARCH_RESULTS.md](RESEARCH_RESULTS.md): what the results do and do not establish.
- [PAPER_METHOD_AUDIT.md](PAPER_METHOD_AUDIT.md): reference-paper methods and explicit project adaptations.

## 1. Run and source workbook

```bash
pip install -e .
python -m hydrogen_gra
```

ML tables, CSVs, curves and prediction figures only, without rerunning SHAP:

```bash
python -m hydrogen_gra.feature_sweep
```

Both commands accept `--data`, `--output` and `--artifacts`. Default outputs are `results/v2/` and internal provenance/models under `.analysis/v2/`. The full workflow additionally accepts `--no-shading` for variable scatter plots. The ML-only command does not import SHAP.

The preferred source is `Data/V2-Data.xlsx`, followed by root-level `V2-Data.xlsx`, then `Data/Data.xlsx`. **The current available workbook is `Data/Data.xlsx`; the V2-named file is absent.** The actual absolute path is printed and its SHA-256 is recorded. No source file is copied or renamed. An explicit missing path is an error.

```bash
python -m hydrogen_gra --data Data/Data.xlsx
# When the V2-named file exists:
python -m hydrogen_gra --data Data/V2-Data.xlsx
```

Row 1 specifies `Feature`, `UseFeature` and `Label`; row 2 contains names/units. Group membership follows those markers exactly. UseFeature is not combined with Feature or assumed to contain only daily differences. Numeric cultivation time identifies observations, original row order is preserved, and a time reset identifies a separate run. The response is Hydrogen production rate for stage 1 and Methane production rate for stage 2.

## 2. Current analyses and output counts

| Stage | Response | Input group | Inputs | Retained observations | PNGs | CSVs |
|---|---|---|---:|---:|---:|---:|
| 1 | Hydrogen production rate | Feature | 5 | 79 | 18 | 6 |
| 1 | Hydrogen production rate | UseFeature | 7 | 79 | 20 | 6 |
| 2 | Methane production rate | Feature | 6 | 79 | 19 | 6 |
| 2 | Methane production rate | UseFeature | 7 | 79 | 20 | 6 |

The current two-sheet workbook produces **77 individual PNG figures and 24 CSV files**. Counts follow the actual workbook if sheets, markers or run counts change. Each image contains one chart/table. There are no ZIP, PDF or slide exports.

## 3. Preprocessing and experimental names

The loader retains numeric measured Labels, including zeros; it does not interpolate the production response. For each stage, predictor columns from both groups are linearly interpolated within each run, with pandas' default forward direction. Rows with unresolved leading/all-missing predictors are excluded. Both groups then use the same common retained observations. The union is used only to establish that common cohort, not as a combined model-input group.

The current data contain 81 labeled daily observations per stage. Days 2–80 remain after excluding unresolved leading assays: **79 common observations**, randomly split into **63 training and 16 test observations** using seed 42. COD/sugar assays have only 35 genuinely observed points in this cohort; interpolating them does not create additional experimental measurements.

Source keys are preserved internally. Figure labels are concise, with no parenthesized units or stage/group suffixes. Group identity is in the folders; production and SHAP units are L/L/d. The aliases `COD` and `Sugar` denote **COD-removal percentage** and **total-sugar-removal percentage**, not concentrations. `Residual COD` and `Residual sugar` remain distinct. `H₂ content`, `CO₂ content` and `CH₄ content` are gas percentages. `ORP`/`ΔORP` use mV. `ΔpH1` is daily pH change, while `ΔpH2` is deviation from the workbook's reference pH, not a second time difference. The normalization columns retain their stored ×100 values even though that annotation is omitted from charts.

## 4. GRA, SHAP and variable scatter plots

GRA uses min–max scaling followed by division of each sequence by its own mean, then Deng coefficients with ξ = 0.5 and global difference extrema within the group. Grades are averaged and ranked. Constant/unrankable inputs are recorded and excluded from the grade calculation. Grades from different input groups are not a calibrated common importance scale.

Each group's SHAP model is a 100-tree Random Forest using all its marked inputs. Feature and target MinMaxScalers are fitted on the shared training rows only. Tree SHAP explains all retained observations, so the beeswarm includes fitted-training and test observations. Contributions are converted to L/L/d and numerically checked to reconstruct predictions. Choosing RF for SHAP is a project decision; the paper does not identify its exact SHAP estimator.

Each variable scatter uses only actually observed feature/production pairs in the common cohort. Black squares are observations; red is a descriptive OLS line when defined. Optional green shading is the feature-value interquartile range among top-quartile measured production observations. It is a descriptive data region, not a verified optimum. `--no-shading` removes it.

## 5. Machine learning versus number of inputs

Test **SVM/SVR, Decision Tree, Random Forest, XGBoost and KNN** at k = 1 through every marked input in each group. A prefix uses the first k names in descending GRA order. Constant/unrankable columns, if any, are appended last so the final experiment still includes every marked input. Within the chosen set, original workbook column order is preserved; this makes the all-input RF identical to the group's SHAP RF.

Every model/prefix uses the same 63/16 split within the current stage. Both input groups share these dates. A fresh feature and target MinMaxScaler is fitted on training rows for each candidate. KNN uses five uniformly weighted neighbors; the other explicit model settings are project choices where the reference does not fully specify them. Parameters are recorded in internal metadata.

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

All files below live in `results/v2/<sheet>/<Feature-or-UseFeature>/`.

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
| `all_feature_model_metrics.csv` | All-input test metrics and scatter fit coefficients |
| `predictions_all_features.csv` | Excel row, cultivation day, run, training/test partition, measured production and all five all-input predictions |

CSV files use UTF-8 with BOM for Excel compatibility and retain unrounded numeric scores. Internal `analysis.json`, `machine_learning.json` and the explanatory RF model remain under `.analysis/v2/<sheet>/<group>/`. They record source path/hash, names, row membership, exclusions, model settings, SHAP checks, prefix scores and prediction-figure policy.

## 8. Interpretation and reference-paper relationship

This is a **retrospective paper-style comparison**. Within-run interpolation and full-cohort GRA precede the random split and can use information from observations later assigned to the test set. Reusing that test set to inspect many prefixes or choose the 3D model does not independently validate the selected minimum. The full-series timeline must not be called an unseen future forecast.

The reference supplies the five-model framework, GRA sequence processing, random 80/20 split, five-neighbor KNN and MSE/R² metrics. Our input groups, two production responses, common-cohort comparison, train-only model scalers, explicit RF explanation and all-input scatter policy are stated adaptations. See the [method audit](PAPER_METHOD_AUDIT.md).

A reliable minimum measurement set or causal operating recommendation still requires training-only/temporal selection and preferably a new experimental run. Derived inputs may share one sensor or assay. Stage-1 information improving future stage-2 MPR remains a different, not-yet-implemented forecasting experiment; the current pipeline does not establish that claim.

## 9. Active code and checks

| Module | Responsibility |
|---|---|
| `data.py` | Source selection, stage/target definitions and exact group markers |
| `preprocessing.py` | Common stage cohort, run-aware interpolation and shared split |
| `core.py` | Grey relational analysis |
| `names.py` | Full names, units and concise plotting aliases |
| `group_workflow.py`, `group_plots.py` | Group RF/SHAP, observed scatters and complete CLI |
| `models.py` | Shared fixed model configurations |
| `feature_sweep.py` | Every ranked prefix, all-input predictions and ML-only CLI |
| `sweep_plots.py`, `sweep_exports.py` | Metric tables/curves and matching CSV exports |
| `prediction_outputs.py` | Test scatters, R² bar, 3D timelines and prediction CSVs |

```bash
python -m unittest discover -s tests -v
ruff check hydrogen_gra tests
```

The tests cover group isolation, same-row splits, known GRA calculations, metric definitions, exact CSV values, SHAP reconstruction, all-input RF consistency and separate timelines across reactor restarts. Earlier chronological/target-search modules remain advanced historical code; their results are not represented as outputs of the current grouped default workflow.

## Troubleshooting: missing SHAP

```bash
python -m pip install -e .
python -c "import sys, shap; print(sys.executable); print(shap.__version__)"
```

Use the same Python interpreter/environment as the analysis. For ML-only outputs, `python -m hydrogen_gra.feature_sweep` avoids importing SHAP; its other declared model dependencies are still required.
