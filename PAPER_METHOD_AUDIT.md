# Reference-paper audit for the current grouped workflow

The connected next-day Methane-production experiment is now implemented separately: [COUPLED_TIMESERIES.md](COUPLED_TIMESERIES.md). Run `python -m hydrogen_gra.coupled` for chronological validation, upstream ablations, delay diagnostics, SHAP, individual figures and CSV results. Its current overall validation choice is persistence; UseFeature +HPR improves the final test comparator, but reliable minimal-measurement forecasting is not yet established. The retrospective results below retain their original evaluation scope.


## 1. Reference and scope

Wang et al. (2024), **Integration of the grey relational analysis with machine learning for sucrose anaerobic hydrogen production prediction**, *International Journal of Hydrogen Energy*, 68, 388–397. DOI `10.1016/j.ijhydene.2024.04.242`.

The supplied [ten-page PDF](Example-paper/1-s2.0-S0360319924015404-main.pdf) is the methods reference. The paper's original supplementary data and executable author code are not supplied. This project therefore implements the reported framework with documented interpretations/adaptations; it is not a numerical reproduction of the original 432-observation sucrose experiment.

The active project now uses two production stages and separate Feature/UseFeature groups. [README.md](README.md) describes the current commands. [V2_RESULTS.md](V2_RESULTS.md) links current PNGs and CSVs; [RESEARCH_RESULTS.md](RESEARCH_RESULTS.md) explains their limits. Earlier all-feature/four-dataset snapshots are not current results.

## 2. Method correspondence

| Reference evidence | Current implementation | Qualification |
|---|---|---|
| Section 2.1, pp. 389–390: experimental daily data and linear interpolation | Our cultivation-time records; within-run predictor interpolation | Common cohort is shared between marker groups; unresolved leading/all-missing predictors are excluded; Labels are not interpolated |
| Equation 1, p. 390: min–max processing | Min–max sequence processing for GRA and MinMaxScalers for models | Model scalers fit training rows only; target normalization policy is explicit |
| Section 2.2.2: divide each sequence by its mean | Min–max followed by per-sequence mean division | This order follows the section order; missing author code prevents proving their exact implementation |
| Equation 2 and sections 2.2.4–2.2.5: grey coefficient, mean grade and ranking | Global difference extrema within a group, ξ = 0.5, average coefficients | Constant/unrankable inputs are excluded from GRA and appended last in the all-input sweep |
| Section 2.3, p. 391: random 80/20 split and five regression families | Shared seed-42 split; SVM/SVR, DT, RF, XGBoost and KNN | The seed and most hyperparameters are project choices; no temporal-forecast claim |
| Section 2.3.5: KNN k = 5, averaging | Five uniformly weighted neighbors | Do not import the classification tie/voting explanation into regression |
| Section 2.3.6 / Fig. 3: Shapley interpretation, shap 0.40.0 | Tree SHAP of an explicit 100-tree RF for each stage/group | Paper's exact SHAP estimator/background is not specified; installed version is recorded |
| Equations 3/4: MSE and prediction R² | Direct errors on inverse-scaled predictions; negative R² retained | No replacement by squared correlation or a test-fitted calibration line |
| Table 1 / Figs. 6a–b: progressively add ranked inputs | 1 through all marked inputs, with separate MSE/R² tables and curves | Same test observations are reused; best observed prefixes are descriptive, not independent selections |
| Fig. 5: five measured/predicted model plots and model R² comparison | Five separate scatters plus a separate R² bar for every group | Our comparison explicitly uses all inputs for every model; its scores equal each table's final row |
| Fig. 6c: production over experimental time | Separate blue experimental/red predicted 3D ribbons over cultivation day | Full retained series includes fitted-training and random-test observations; not a subsequent future experiment |
| User-requested numeric exports | Matching table CSVs, complete prefix metrics/order, all-input diagnostics and predictions | CSVs retain full precision; no scores are copied from published figures |

The current output has 77 individual PNGs and 24 CSVs for the two-sheet workbook. Each chart/table is exported separately; there is no combined image panel, ZIP, slide or PDF export.

## 3. GRA preprocessing and variables

For a varying feature or response x, form `z = (x - min(x)) / (max(x) - min(x))`, then `s = z / mean(z)`. Compare each feature sequence to the stage's production sequence by absolute differences. Use global minimum/maximum differences within that input group in the Deng coefficient with ξ = 0.5, and average coefficients over observations to obtain the grade.

This includes the paper's mean-processing step, which differs from min–max-only GRA. Starting from min–max also avoids dividing a signed daily-change series by a possibly zero raw mean. It is a disclosed implementation interpretation, not recovered author code. Grades depend on the comparison group and are not a common cross-group causal importance scale.

The reference lists pH, ORP, alkalinity, ethanol, acetate, propionate, butyrate, recycle ratio, sucrose degradation, VSS and OLR. We do not invent absent variables or copy that ranking. The input lists come solely from this workbook's Feature/UseFeature markers. Total-sugar removal is not relabeled as sucrose-specific degradation; COD percentage is not OLR. In our concise figures, `COD` means the verified COD-removal percentage and `Sugar` means total-sugar-removal percentage. Their full source keys/units remain recorded.

Stage 1 predicts Hydrogen production rate and stage 2 predicts Methane production rate, in L/L/d. Methane prediction and the marker-group comparisons are project extensions. Normalized ΔpH columns retain their ×100 values; ΔpH2 is reference-pH deviation, not a second temporal difference. Source formulas and sensor identities should be verified before mechanistic or experimental-control claims.

## 4. Metric and prediction-figure conventions

Our displayed MSE is physical-unit MSE, not automatically the same scale as a normalized reference-paper MSE. The long metrics CSV separately records `normalized_MSE`, derived from the training-fitted response MinMaxScaler. R² uses Equation 4, `1 - SSE/SST`, and is undefined for a constant test response. It is not clipped to 0–1.

Scatter plots show raw test predictions using all marked inputs. Their red line fits predicted versus measured production as a descriptive visual diagnostic. It is not used to recalibrate the model or recompute a more flattering score. All-input metrics/fit coefficients are exported in `all_feature_model_metrics.csv`; train/test predictions and cultivation times are in `predictions_all_features.csv`.

The comparison subset policy is explicitly all-input, rather than assuming which prefix generated every published model panel. Best-prefix information remains in the separate input-count tables/curves. The 3D timeline model is the lowest observed all-input test-MSE model, clearly a descriptive selection from the reused test set.

## 5. Why these are retrospective results

Interpolation is done over the within-run series and GRA sees the full retained feature/response sequences before the random split. Both can use information later assigned to the test set. Train-only model scalers do not remove that earlier information use. Repeatedly inspecting the same test set across models/prefixes adds a further selection limitation.

The reference's 432-day production figure corresponds to its experimental data period; the supplied main text does not establish an independent subsequent 432-day forecasting experiment. Our full-series 3D ribbons similarly include training observations and must not be used as evidence of unseen future accuracy. A declining input-count error curve or a close-looking fitted series is not proof of absence of overfitting.

For future stage-2 production claims or a reliable minimum measurement set, use a separate time-aware design with training-only preprocessing/ranking/selection and independent confirmation. See [the current research explanation](RESEARCH_RESULTS.md).

## 6. Reproduce the current result

```bash
python -m hydrogen_gra
# ML tables, CSVs and prediction diagnostics only:
python -m hydrogen_gra.feature_sweep
python -m unittest discover -s tests -v
```

Both entry points read the V2-first/actual-available source and keep stages/groups separate. Internal `analysis.json` and `machine_learning.json` under `.analysis/v2/` preserve row IDs, source hash, names, missingness, model settings, exact prefix membership, metrics, SHAP verification and 3D model-selection context. These artifacts support the CSV/figure interpretation without asserting an exact author-code reproduction.
