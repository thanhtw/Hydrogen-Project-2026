# Hydrogen and methane production analysis

Analysis of two-stage (H₂ → CH₄) anaerobic digestion runs in `Data/Data-v2.xlsx`, at lab scale (2 L + 2 L, 81 days) and pilot scale (60 L + 550 L, 29 days).

**Results and interpretation: [ANALYSIS_REPORT.md](ANALYSIS_REPORT.md)** (Vietnamese: [ANALYSIS_REPORT_VI.md](ANALYSIS_REPORT_VI.md)), written as a research paper around three main questions:

1. **Q1, ranking:** which features (the workbook's input columns) are most important for stage-1 output (HPR) and stage-2 output (MPR)?
2. **Q2, effect:** how does each feature change the output of stage 1 and stage 2 (direction, size, shape)?
3. **Q3, stage 1 → stage 2:** can stage-1 features and stage-1 output predict stage-2 output, on the same day (five ML models) and the next day (time-series models)? Is the link real, or a shared operating schedule (placebo, held-out period, within-period and Granger-type tests)? How should the relationship of stage-2 output be reported, and how can it be predicted 1–3 days ahead?

It also covers how well the features predict each stage's own output, how well the top-ranked features forecast HPR and MPR 1–2 days ahead and which earlier day carries the signal (§6.4), sensor design, and what the results mean for the production process.

**Presentation:** [presentation/Hydrogen_Project_EN.pptx](presentation/Hydrogen_Project_EN.pptx) and [Hydrogen_Project_VI.pptx](presentation/Hydrogen_Project_VI.pptx) (the three main questions, data and features, methods including the time-series models, results, contribution to the process; every slide has detailed speaker notes). Rebuild with `presentation/build_deck.js`, which needs Node with `pptxgenjs`, `react-icons`, `react`, `react-dom` and `sharp`.

## Run everything

```bash
cd Hydrogen-Project-2026
pip install -e .                       # first time only
python -m hydrogen_gra.pipeline        # about 7 minutes; or: hydrogen-pipeline
python -m pytest -q                    # checks
```

The pipeline reads the workbook once and runs six steps. It overwrites their result folders and writes `results/run_manifest.json`, which records the source SHA-256, package versions, run times and file counts.

| Step | Output | Report section |
|---|---|---|
| 1. Feature analysis | `results/feature_analysis/<scale>/<stage>/`: `feature_table.csv` (every feature: description, statistics, GRA/SHAP/r ranking, effect size), `gra_vs_shap.png`, `shap_dependence.png`, SHAP beeswarm, scatters, `cross_validation.csv/.png`, `delta_contribution.csv/.png`, five-model prefix sweep, prediction charts | §2.2, §4–§6 |
| 2. Stage 1 → stage 2 | `results/cross_stage/<scale>/`: five models predicting MPR from stage-1 features and HPR at lags 0–3 days, correlations, SHAP; link tests (period decomposition, placebo shift, leave-one-period-out, within-period, Granger-type with negative control, energy per period) | §7.1–7.2, §7.4–7.5 |
| 3. Next-day time series | `results/coupled_timeseries/lab_scale/` (the pilot is too short: `pilot_scale/not_run.json`) | §7.3 |
| 4. Stage-2 prediction | `results/stage2_prediction/<scale>/`: relationship of every signal with MPR (whole run vs within periods), rolling-origin forecasts 1–3 days ahead, skill vs persistence with bootstrap intervals, 80 % prediction intervals, next-day equation | §7.6 |
| 5. Top-feature forecasts | `results/ranked_forecast/<scale>/<stage>/`: HPR and MPR 1–2 days ahead from the top-5 SHAP features on days t…t−3 plus the output's own past; lagged r by gap, skill of each day and window, day-removal test, Ridge weights per day; top level: strongest-day summary and the GRA-vs-SHAP check | §6.4 |
| 6. Sensor design | `results/sensor_design/<scale>/` and `scale_comparison/` | §5.3, §8 |

Current output: feature analysis 103 PNG + 48 CSV, stage 1 → stage 2 20 PNG + 22 CSV, time series 25 PNG + 18 CSV, stage-2 prediction 8 PNG + 12 CSV, top-feature forecasts 17 PNG + 30 CSV, sensor design 39 PNG + 33 CSV + 2 XLSX. Internal models and provenance go to `.analysis/`, which git ignores.

Options:

```bash
python -m hydrogen_gra.pipeline --data Data/Data-v2.xlsx              # choose the workbook
python -m hydrogen_gra.pipeline --only feature_analysis               # or: cross_stage, coupled, stage2_prediction, ranked_forecast, sensor_design
python -m hydrogen_gra.pipeline --no-shading                          # no green bands in variable scatters
python -m hydrogen_gra.pipeline --results out --artifacts out_internal
```

Each step can also run alone: `python -m hydrogen_gra` (feature analysis), `python -m hydrogen_gra.feature_sweep` (model sweep only, without SHAP), `python -m hydrogen_gra.coupled`, `python -m hydrogen_gra.sensor_design`.

## Workbook conventions

- **Sheets:** `Lab scale…` / `Pilot scale…` sheets are grouped by scale. A workbook with unprefixed `1st stage` / `2nd stage` sheets is treated as lab scale.
- **Header rows:** row 1 marks the input columns and the `Label` column; row 2 holds names and units.
- **Response:** hydrogen production rate in stage 1, methane production rate in stage 2 (L/L/d).
- **Runs:** a reset of the cultivation day starts a new run, and runs are never joined.
- **Pilot headers:** the pilot stage-1 gas headers `CH4 conetnt` / `Methane production rate` are read as H₂ (`header_corrections` in `analysis.json`).
- **Features:** every marked input column. A column that exactly re-encodes another (|r| > 0.999: residual % = 100 − removal %, ΔpH2 = pH − reference) is used once, in its direct form; the dropped columns are recorded.

**Missing data** are handled in one place, [preprocessing.py](hydrogen_gra/preprocessing.py), as in the example paper (Wang et al., IJHE 2024, §2.1):

- every empty cell is filled by pandas linear `interpolate()` within its run;
- a production value is filled only between two measured days;
- rows still incomplete after filling (leading days before the first assay) are dropped.

Recorded values are never changed. Operator remarks are not used to flag or drop data.

## Code map

| Module | Responsibility |
|---|---|
| `pipeline.py` | One-command run of all steps and the manifest |
| `data.py` | Workbook selection, scale/stage/target, header correction and the features of each stage |
| `preprocessing.py` | Missing-value step (within-run linear interpolation), common cohort and seeded 80/20 split |
| `feature_table.py` | Description, statistics, GRA/SHAP/r ranking and effect size of every feature; GRA-vs-SHAP and SHAP dependence charts |
| `cross_validation.py` | Five models on all features: repeated and time-ordered 5-fold CV |
| `cross_stage.py` | Stage-1 features and HPR → stage-2 MPR at lags 0–3 days: five models, correlations, SHAP |
| `cross_stage_tests.py` | Is the stage-1 → stage-2 link real? Period decomposition, placebo shift, period hold-out, within-period prediction, Granger-type tests, energy per period |
| `stage2_prediction.py` | What MPR relates to, and rolling-origin 1–3-day MPR forecasts with intervals and the next-day equation |
| `ranked_forecast.py` | HPR and MPR 1–2 days ahead from the top-ranked features: which day (t…t−3) carries the signal |
| `delta_contribution.py` | Level vs daily-change (Δ) inputs, for production and its daily change |
| `core.py`, `group_workflow.py`, `group_plots.py` | GRA (training rows), RF SHAP, variable scatters, feature-analysis CLI |
| `models.py`, `feature_sweep.py`, `sweep_plots.py`, `sweep_exports.py`, `prediction_outputs.py` | Five-model prefix sweep, tables, curves and prediction charts |
| `coupled*.py` | Next-day MPR forecast: causal lagged inputs, persistence / Ridge / RF / XGBoost, stage-1-only and stage-2 configurations, forward validation, diagnostics, SHAP |
| `sensor_design.py`, `sensor_importance.py`, `sensor_catalog.py`, `sensor_scales.py`, `scale_comparison.py` | Sensor design per scale and the lab-vs-pilot comparison |

`workflow.py`, `paper.py`, `target.py`, `figures.py`, `predict.py` and `evaluate()` in `evaluation.py` are historical code that the pipeline does not run.

**Troubleshooting a missing SHAP install:** run `python -m pip install -e .` with the same interpreter, then check with `python -c "import sys, shap; print(sys.executable, shap.__version__)"`.
