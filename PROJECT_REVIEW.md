# Project correctness and logic review

Reviewed 15 December 2026. This review examines the Python analysis, workbook formulas and cached values, tests, generated tables, English report, and presentation build source. It does not certify experimental measurements or patentability. The Vietnamese report and slide layouts were not independently proofread/rendered in full.

**Verdict: the project has a coherent descriptive analysis and working tests, but it is not yet correct enough to treat all forecast and significance claims as validated. Two source-workbook errors and several evaluation/interpretation issues need attention.**

No analysis code or source workbook was changed during this review. Reproduction outputs were directed to `/tmp/hydrogen-project-review/`, preserving the committed results.

## Findings, in priority order

### 1. High — pilot stage-2 production uses the previous day's methane percentage

Source: `Data/Data-v2.xlsx`, sheet `Pilot scale_2nd stage`, cells **F34 and G34**, official run day **26**. The loader reads the cached target without checking its formula (`hydrogen_gra/data.py:123`).

- F34 is `=C34*D33%`; G34 is `=(C34*D33%)/550`.
- The surrounding production formulas use the gas percentage from the **same row**.
- C34 = 836.39 L/day and D34 = 49.8%; the same-day calculation gives F34 = **416.52222 L/day** and G34 = **0.7573131273 L/L/day**.
- The stored G34 is **0.7816444727**, about 3.21% higher than that calculation.

This changes the pilot response variable used throughout the project, including forecast scoring. Confirm whether the one-row exception was intentional; if it was not, correct both formulas, recalculate/save the workbook, and regenerate the dependent results and reports. Add a workbook integrity check comparing production with flow × same-day gas fraction / volume. Merely changing formula text through openpyxl does not calculate new cached values.

### 2. High — the top-feature rolling forecasts use future assay measurements

Locations: `hydrogen_gra/ranked_forecast.py:92`, `hydrogen_gra/preprocessing.py:23`, report §6.4.

`stage_table()` interpolates the entire run before constructing rolling forecasts. A gap on day t can therefore depend on an assay on day t+1. Restricting the model's training labels to known targets does not remove that input leakage.

Direct reproduction: adding 100 percentage points temporarily to a future measured removal value changed an earlier interpolated input by 50 points, in each of the four scale/stage datasets. For lab stage 2, changing day-4 COD removal changed day-3 COD removal. These mutations were in memory and were restored; the workbook was untouched.

The report acknowledges this in §11 but still presents §6.4 as operational forecasting and calls a selected gain significant. Its magnitude cannot be assumed to be only slightly optimistic without rerunning a causal version. Use past-only assay carry-forward with measurement age, or exclude assays; score only observed targets. The coupled workflow already provides a useful implementation pattern.

### 3. High — top-feature selection also looks ahead of forecast origins

Locations: `hydrogen_gra/ranked_forecast.py:74`, `hydrogen_gra/group_workflow.py:45`, `hydrogen_gra/feature_table.py:115`.

The rolling workflow imports SHAP/GRA rankings from the same run's feature-analysis outputs. Those rankings use a random training subset spanning the run; SHAP importance is averaged over the full retained cohort. Later targets therefore influence which five features are available to earlier forecast origins. The GRA comparison has the same problem because its random training rows include later days.

Select features inside each origin's available training history, or freeze them using a separate development period before the scored forecast window. Until then, §6.4 is an exploratory retrospective feature/lag comparison, even if interpolation is fixed.

### 4. High — blocked K-fold scores are described as past-to-future validation

Locations: `hydrogen_gra/cross_validation.py:54`, `hydrogen_gra/cross_stage.py:100`, `hydrogen_gra/delta_contribution.py:84`; `ANALYSIS_REPORT.md:228`, `ANALYSIS_REPORT.md:719`; presentation source notes around line 506.

`KFold(5)` without shuffling holds out contiguous blocks but trains on **all other blocks**, including future days. For the 79-row lab cohort, the first held-out block has 63 later training rows; only the final block has no later training rows. Full-run interpolation also happens before splitting, so the claim that blocked folds remove interpolated-neighbour contamination is too strong.

These scores are legitimate retrospective blocked reconstruction scores. They are not scores from predicting later days using earlier days and do not establish the reported performance for a new operating period. Rename and explain them consistently, or add expanding-window validation with causal preparation and appropriate temporal separation. Actual leave-one-period-out results should retain their separate label.

### 5. Medium — a missing workbook pH formula becomes a false recorded zero

Source: `Data/Data-v2.xlsx`, sheet `Lab scale (2L)_2nd stage`, day **32**, cells **P38 and Q38**.

O37 = 7.28 and O38 = 7.31, so the daily pH difference is +0.03 and its ×100 form is +3. P38 is empty; Q38 is `=P38*100`, cached as **0**. The feature analysis treats that zero as observed and does not interpolate or flag it. The coupled workflow recomputes adjacent-day differences, producing a different input for this date.

Restore the missing difference formula after source review, recalculate the workbook, and check all stored delta columns against their base measurements. The same missing formula is present in the legacy `Data/Data.xlsx` workbook. Other checked observed delta entries matched adjacent-day changes within numerical tolerance.

### 6. Medium — selected-model gains and intervals do not include selection uncertainty

Locations: `hydrogen_gra/stage2_prediction.py:317`, `hydrogen_gra/ranked_forecast.py:228`, `ANALYSIS_REPORT.md:54`.

The stage-2 workflow recommends the Ridge input set with the best mean skill on the same rolling evaluation window. The ranked workflow searches days, windows, ablations, horizons and two ranking methods, then reports winners and individual bootstrap intervals. Those intervals concern a fixed candidate's errors; they do not independently validate the winner of that search or account for feature selection and input leakage.

Keep candidate scores as exploratory comparisons, qualify the “one significant gain” language, and validate a prespecified model/lag on a later untouched run or use nested chronological selection. The coupled workflow's development-only selection followed by a held-out test is substantially stronger in this respect.

### 7. Medium — placebo p-values compare different statistics

Locations: `hydrogen_gra/cross_stage_tests.py:190`, `hydrogen_gra/cross_stage_tests.py:303`.

The circular-shift test compares an observed score averaged over three shuffled-CV seeds with null scores using one seed. The within-period test compares an observed five-seed mean with one-seed null scores. Their variability therefore includes different amounts of CV randomness. Use the identical folds and aggregation for the observed data and every null transformation.

Separately, within-period means are computed from the full dataset, including held-out target values, before CV. The resulting R² should be described as reconstruction of retrospectively demeaned deviations, not independent predictive validation. The report partly recognizes this distinction in §7.6.2; make it consistent throughout. A shift placebo does not by itself establish causality.

### 8. Medium — presentation rebuilding depends on an absent external helper

Location: `presentation/build_deck.js:13`; README presentation instructions.

The build requires `PPTX_SKILL/scripts/apply_theme.js`, outside the repository, in addition to its Node packages. README lists the packages but does not explain obtaining this helper. In this environment all five required Node package groups were unavailable and `PPTX_SKILL` was unset. JavaScript syntax checking passed, but a complete deck rebuild could not be verified.

Vendor the helper or replace it with local code; provide a package manifest/lockfile and complete build instructions. Existing EN and VI PPTX archives each contain 58 slides and 58 notes files, with no broken internal relationship targets detected. Archive integrity does not verify visual layout.

### 9. Low — standalone ranked forecasting has an undeclared prerequisite

Locations: `hydrogen_gra/pipeline.py:135`, `hydrogen_gra/ranked_forecast.py:81`.

`--only ranked_forecast` reads existing feature-analysis CSVs. On a fresh output directory it fails; with previously generated rankings it can silently use files from another workbook. No source hash is checked for that dependency. Document/enforce the prerequisite, or build it automatically and validate source provenance before consuming it.

### 10. Low — strongest-correlation-day summary can include an untested lag

Location: `hydrogen_gra/ranked_forecast.py:237`.

Correlation gaps run through 5 days. At horizon 1, `gap - horizon` maps gap 5 to **t−4**, although forecast input days are restricted to t through t−3. `largest_mean_abs_within_r_day` can consequently nominate a day outside the forecast experiment. Filter to `gap - horizon in LAGS` before forming that summary.

## Checks that support the implementation

- `python -m pytest -q`: **53 passed**, with 14 third-party matplotlib/pyparsing deprecation warnings. The plain `pytest` executable failed import collection in this environment; the documented `python -m pytest` command worked.
- All six pipeline steps completed successfully in a fresh temporary output directory, taking approximately **363 seconds**. They generated **212 PNG, 163 CSV and 2 XLSX** files, matching the original manifest's file counts. The pilot coupled forecast was correctly recorded as not run because it lacks enough observations.
- All **163 CSVs** were compared with the committed outputs. **161 agree** within `rtol=1e-6, atol=1e-7` for numeric columns, with matching nonnumeric values. The other two are coupled `predictions.csv` and `model_test_metrics.csv`: two RF candidates differ by up to **0.00167 L/L/day** in prediction and about **0.000154** in test MSE. The validation-selected configuration remains persistence. Feature-analysis XGBoost differences below this tolerance reached only about **3.91e-8** in R². The run used NumPy 2.2.6, pandas 2.3.3 and scikit-learn 1.7.2, versus 2.2.3, 2.2.3 and 1.5.2 in the committed manifest; exact numerical reproduction across these environments is not established. A locked environment would improve reproducibility.
- The complete run also emitted missing-font-glyph warnings for the check-mark character in focus plots. Chart generation succeeds, but these marks may not render correctly in this environment.
- The source SHA-256 matches the committed run manifest: `c3de5cd8c95b1a40317bdc00e4eb3ea84ce8f371ae12c865f993a9bac3e45f41`.
- Retained cohorts match the project: 79 days for each lab stage and 29 for each pilot stage; the five-day pilot failed start contributes no retained feature-analysis rows. No production targets were interpolated in these current cohorts.
- Sugar and COD removal formulas agree with inlet/outlet measurements on all available assay rows: 35 per lab stage and 15 per pilot stage, within 0.01 percentage point.
- Gas-flow/production relationships imply the configured reactor volumes: 2 L, 2 L, 60 L and 550 L, except the pilot day-26 formula anomaly above.
- The supplied Wang et al. PDF supports the documented pandas interpolation and min-max/sequence-mean GRA steps. Matching those retrospective methods does not establish forecast causality.
- Model/target scalers are fitted inside estimator training; reported scatter scores use actual predictions rather than the fitted scatter trend line. SHAP reconstruction assertions check conversion back to physical units.
- The coupled workflow aligns exact run/day keys, carries assays forward within runs, computes adjacent-day changes, ranks variables inside development folds, and selects configurations using validation rather than test error. These are sound design choices under its end-of-day measurement-availability assumption.
- Stage-2 rolling fits correctly restrict training targets to those known by the origin, and interval calibration restricts errors to targets already observed. Its remaining limitation here is selection/reporting rather than the basic target cutoff.

## Recommended correction order

1. Resolve the two workbook anomalies and add formula/value integrity checks before regenerating results.
2. Make §6.4 preparation and feature selection causal, then rerun the forecast experiments.
3. Correct blocked-CV terminology and revise the English/Vietnamese reports and slide notes wherever they imply past-only training.
4. Align observed/null placebo statistics and qualify post-selection significance claims.
5. Package the presentation build and enforce ranking-file provenance.

The existing descriptive associations remain useful hypotheses. Operational forecast improvements, “which day matters” conclusions, and causal interpretations need the corrections above before being treated as established findings.
