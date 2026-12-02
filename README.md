# Experimental Label prediction and feature priorities

Predict the column marked **Label** from columns marked **Feature** in `Data/Data.xlsx`. Compare five regressors (SVM/SVR, DT, RF, XGBoost, KNN), identify a useful number of features, and examine which measurements deserve experimental attention.

The workflow exports **one chart per PNG** to `results/images/`. It does not create presentations, PDFs, ZIP archives, galleries, or CSV exports. Saved estimators and machine-readable evaluation metadata live separately in `.analysis/` so they can be reused for prediction.

## Run

```bash
pip install -e .
python -m hydrogen_gra
python -m unittest discover -s tests -v
```

Options:

```bash
python -m hydrogen_gra --data Data/Data.xlsx --output results/images --artifacts .analysis --test-fraction 0.2
```

`--skip-explanations` omits SHAP/GRA importance images for a faster model-only run. CPU execution, seed 42. Hyperparameters are fixed in `hydrogen_gra/models.py`; the current search selects the model and the GRA prefix length, not hyperparameters.

## What the analyses mean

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

Predict the next recorded Label from the preceding row's marked features and Label. Features never cross a reactor restart or a missing Excel-row gap. Sampling can be irregular, so the horizon is **one recorded observation**, not necessarily one day.

Training and selection follow the same chronological procedure. A persistence baseline repeats the last measured Label and competes with the learned models. During test evaluation, the previous actual observation is available at each step; this is rolling one-step prediction, not an unattended multi-step forecast. Production timelines keep pilot reactor runs separate and use acquisition-order tick labels with run and cultivation day.

### Phase 1 → phase 2

Lab and pilot scales are analyzed separately. As provisionally requested, align phases by `(run ID, cultivation day)`; duplicate keys are rejected. Matching days do not prove the physical transfer or residence-time relationship.

A fixed all-feature RF predicts phase-1 production at each time using only earlier phase-1 Labels for training and the current phase-1 features for prediction. The first eight observations provide startup history. Predictions are generated causally in acquisition order, never by fitting phase 1 on the whole dataset first.

Compare phase 2 alone against phase 2 plus that upstream predicted Label on **identical aligned observations and splits**. Both downstream candidates undergo their own validation-based model/prefix selection. The phase-link process assumes online updating: previously observed phase-1 Labels become available as time advances, including previous test observations. Current phase-1 and phase-2 features must be available. It is a provisional linked-input analysis, not an established physical reactor-transfer model or a frozen multi-day cascade.

## Individual image outputs

Each dataset has `current_observation/` and `one_observation_ahead/` folders:

- MSE versus feature count and R² versus feature count, as separate charts, computed from pooled forward-validation predictions.
- Held-out MSE and held-out R² model comparisons, each in a separate image.
- Experimental production shown as a blue line/filled area with red predictions, separately for the full series and held-out observations. The full chart marks the fitted-development/test boundary.
- One predicted-versus-experimental scatter for the validation-selected predictor.
- Current-observation GRA ranking, GRA stability, all-feature RF SHAP beeswarm, SHAP importance bars, and selected-predictor held-out SHAP beeswarm.

Second-stage folders also contain `phase_link/`: separate evaluation charts for each input configuration plus a single comparison chart. R² can be negative and is not truncated to resemble the reference images. MSE uses `(L/L/d)²`; production and SHAP values use `L/L/d`. All charts are generated from the current workbook; no reference scores are reused.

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

## Workbook labels and limitations

| Dataset | Labeled rows | Features | Label as written |
|---|---:|---:|---|
| Lab scale (2L), first stage | 81 | 12 | Hydrogen production rate (L/L/d) |
| Lab scale (2L), second stage | 81 | 13 | Methane production rate (L/L/d) |
| Pilot scale, first stage | 34 | 11 | Methane production rate (L/L/d) |
| Pilot scale, second stage | 34 | 11 | Methane production rate (L/L/d) |

Pilot first-stage methane/CH4 headers conflict with hydrogen wording in workbook notes. The code preserves the actual Label header. Only lab first-stage is unambiguously labeled hydrogen in this workbook. The phase-2 target remains methane.

No artificial observations or linear interpolation are introduced. Recorded zeros are retained. Missing predictor values are median-filled using training rows; roughly 56% missingness in some assays limits their interpretation. Acquisition order is retained, including the pilot restart. Small test sets, changing operating regimes and repeated measurements limit generalization. Current-observation selected predictors have negative held-out R² in the supplied data; feature prioritization and target matching must not be mistaken for established predictive reliability.

The current phase link worsens the lab second-stage test MSE and only slightly improves pilot second-stage test MSE. These are exploratory comparisons, not evidence that the physical cascade relationship is established. Additional independent runs, explicit reactor-transfer metadata, and controllable-input definitions are needed before testing a causal optimization strategy. Multi-step forecasting, lag selection and lagged cross-correlation can follow once actual transfer delays and sampling intervals are established.

## Code layout

- `core.py`: workbook Feature/Label mapping, reactor-run IDs and GRA.
- `models.py`: fixed regression candidates and persistence baseline.
- `evaluation.py`: chronological evaluation, lag construction and causal phase alignment.
- `figures.py`: individual image exports and SHAP explanations.
- `workflow.py`: runs current prediction, forecasting and linked-phase comparisons.
- `predict.py`: apply a saved model to new measurements.
- `target.py`: locate observed feature profiles near a desired Label.

Earlier exploratory figures remain in their original folders for reference. `results/images/` is the output of the revised workflow; obsolete standalone presentation/export scripts have been removed.
