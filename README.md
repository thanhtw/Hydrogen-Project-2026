# Hydrogen and methane production analysis

Analysis of two-stage (H₂ → CH₄) anaerobic digestion runs in `Data/Data-v2.xlsx`, at lab scale (2 L + 2 L, 81 days) and pilot scale (60 L + 550 L, 29 days).

**Results and interpretation: [ANALYSIS_REPORT.md](ANALYSIS_REPORT.md)** (Vietnamese: [ANALYSIS_REPORT_VI.md](ANALYSIS_REPORT_VI.md)). It is organised as:

1. **Feature analysis:** which inputs explain hydrogen (HPR) and methane (MPR) production, and why one Combined input set replaces the separate `Feature` / `UseFeature` groups;
2. **Sensor design:** which signals and operating values go with high production, and which sensor to integrate first;
3. a short **next-day methane forecast**.

Patent notes (Vietnamese): [PATENT_GRA_SHAP_VI.md](PATENT_GRA_SHAP_VI.md).

**Presentation:** [presentation/Hydrogen_Project_EN.pptx](presentation/Hydrogen_Project_EN.pptx) and [Hydrogen_Project_VI.pptx](presentation/Hydrogen_Project_VI.pptx) (17 slides: motivation, method, results, findings). Rebuild with `presentation/build_deck.js`, which needs Node with `pptxgenjs`, `react-icons`, `react`, `react-dom` and `sharp`.

## Run everything

```bash
cd Hydrogen-Project-2026
pip install -e .                       # first time only
python -m hydrogen_gra.pipeline        # about 2½ minutes; or: hydrogen-pipeline
python -m pytest -q                    # checks
```

The pipeline reads the workbook once and runs three steps. It overwrites their result folders and writes `results/run_manifest.json`, which records the source SHA-256, package versions, run times and file counts.

| Step | Output | Report section |
|---|---|---|
| 1. Feature analysis | `results/feature_groups/<scale>/<stage>/`: `feature_set_comparison.csv/.png`, `delta_contribution.csv/.png` (level vs Δ inputs) and `Combined/` (GRA, SHAP, scatters, five-model prefix sweep, prediction charts) | Part 1 |
| 2. Coupled time series | `results/coupled_timeseries/lab_scale/Combined/` (the pilot is too short: `pilot_scale/Combined/not_run.json`) | Part 3 |
| 3. Sensor design | `results/sensor_design/<scale>/` and `scale_comparison/` | Part 2 |

Current output: feature analysis 95 PNG + 44 CSV, coupled 25 PNG + 18 CSV, sensor design 39 PNG + 33 CSV + 2 XLSX. Internal models and provenance go to `.analysis/`, which git ignores.

Options:

```bash
python -m hydrogen_gra.pipeline --data Data/Data-v2.xlsx              # choose the workbook
python -m hydrogen_gra.pipeline --only feature_groups                 # or: coupled, sensor_design
python -m hydrogen_gra.pipeline --no-shading                          # no green bands in variable scatters
python -m hydrogen_gra.pipeline --results out --artifacts out_internal
```

Each step can also run alone: `python -m hydrogen_gra` (feature analysis), `python -m hydrogen_gra.feature_sweep` (model sweep only, without SHAP), `python -m hydrogen_gra.coupled`, `python -m hydrogen_gra.sensor_design`.

## Workbook conventions

- **Sheets:** `Lab scale…` / `Pilot scale…` sheets are grouped by scale. A workbook with unprefixed `1st stage` / `2nd stage` sheets is treated as lab scale.
- **Header rows:** row 1 marks `Feature`, `UseFeature` and `Label`; row 2 holds names and units.
- **Response:** hydrogen production rate in stage 1, methane production rate in stage 2 (L/L/d).
- **Runs:** a reset of the cultivation day starts a new run, and runs are never joined.
- **Pilot headers:** the pilot stage-1 gas headers `CH4 conetnt` / `Methane production rate` are read as H₂ (`header_corrections` in `analysis.json`).
- **Combined input set:** the union of `Feature` and `UseFeature` without exact re-encodings (|r| > 0.999). It keeps pH over ΔpH2_normalization and removal % over residual %, and records the dropped columns.

**Missing data** are handled in one place, [preprocessing.py](hydrogen_gra/preprocessing.py), as in the example paper (Wang et al., IJHE 2024, §2.1):

- every empty cell is filled by pandas linear `interpolate()` within its run;
- a production value is filled only between two measured days;
- rows still incomplete after filling (leading days before the first assay) are dropped.

Recorded values are never changed. Operator remarks are not used to flag or drop data.

## Code map

| Module | Responsibility |
|---|---|
| `pipeline.py` | One-command run of all steps and the manifest |
| `data.py` | Workbook selection, scale/stage/target, header correction, marked groups and the Combined set |
| `preprocessing.py` | Missing-value step (within-run linear interpolation), common cohort and seeded 80/20 split |
| `feature_sets.py` | Feature vs UseFeature vs Combined: repeated and time-ordered 5-fold CV |
| `delta_contribution.py` | Level vs daily-change (Δ) inputs, for production and its daily change |
| `core.py`, `group_workflow.py`, `group_plots.py` | GRA (training rows), RF SHAP, variable scatters, feature-analysis CLI |
| `models.py`, `feature_sweep.py`, `sweep_plots.py`, `sweep_exports.py`, `prediction_outputs.py` | Five-model prefix sweep, tables, curves and prediction charts |
| `coupled*.py` | Next-day MPR forecast: causal alignment, forward validation, diagnostics, SHAP |
| `sensor_design.py`, `sensor_importance.py`, `sensor_catalog.py`, `sensor_scales.py`, `scale_comparison.py` | Sensor design per scale and the lab-vs-pilot comparison |

`workflow.py`, `paper.py`, `target.py`, `figures.py`, `predict.py` and `evaluate()` in `evaluation.py` are historical code that the pipeline does not run.

**Troubleshooting a missing SHAP install:** run `python -m pip install -e .` with the same interpreter, then check with `python -c "import sys, shap; print(sys.executable, shap.__version__)"`.
