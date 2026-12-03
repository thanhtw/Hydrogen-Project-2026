# Paper-method audit and project implementation

## 1. Reference examined

Wang, X., et al. (2024). **Integration of the grey relational analysis with machine learning for sucrose anaerobic hydrogen production prediction.** *International Journal of Hydrogen Energy*, 68, 388–397. DOI: `10.1016/j.ijhydene.2024.04.242`.

Source: [the supplied ten-page paper](Example-paper/1-s2.0-S0360319924015404-main.pdf). The main text, equations, Table 1, and figure captions were inspected. The author implementation and supplementary Tables S1/S2 were not provided. Consequently, the code can implement the reported methodological steps but cannot establish an exact numerical reproduction of the authors' pipeline, unspecified settings or original 432-observation dataset.

The reference presentation is not the methodological authority. The actual paper reports butyrate as its highest GRA feature, with grade 0.839, and XGBoost as its best all-input model, with R² about 0.9099 and MSE 0.0052. These are **the paper's results**, not results of this project. The earlier example presentation's sucrose-degradation grade and Random Forest result must not be substituted for the paper's findings.

## 2. Method-by-method comparison

| Step | Reported in the supplied paper | New `paper` benchmark | Existing `chronological` extension |
|---|---|---|---|
| Experimental data | Section 2.1, printed p. 389: 432 daily records of sucrose hydrogen production | Our four lab/pilot stage datasets, not the paper's observations | Same project workbook; acquisition order retained |
| Response | Hydrogen production rate | Hydrogen production rate for stage 1; Methane production rate for stage 2 by owner-defined project extension | Same two explicitly named responses |
| Missing measurements | Section 2.1, p. 390: pandas linear interpolation | pandas linear interpolation within each reactor run | Training-only median imputation |
| Numerical scaling | Equation 1, p. 390: min–max scaling to 0–1 | Min–max scaling; both normalized and physical-unit errors recorded | StandardScaler for model inputs/target; independent min–max GRA |
| GRA preprocessing | Section 2.2.2, p. 390: divide each sequence by its own mean | Min–max then divide each feature/response sequence by its mean, following the section order; ordering is explicitly an implementation interpretation | Original min–max-only GRA retained as an explicitly different extension |
| Grey coefficient | Equation 2, p. 390: global minimum/maximum absolute sequence differences; discrimination coefficient generally 0.5 | Same coefficient, ξ = 0.5; average coefficients to get a grade | Same coefficient/averaging, different sequence preprocessing |
| Input order | Sections 2.2.5 and 3.1: add inputs in decreasing GRA order | All ranked prefixes, one through the available input count | Recompute order inside each chronological training fold |
| Split | Section 2.3, p. 391: random 80% training, 20% test | Random 80/20; seed 42 is a documented project choice | Final 20% in acquisition order; three expanding validation folds in earlier data |
| Model families | Sections 2.3.1–2.3.5: SVM, DT, RF, XGBoost, KNN regression | Same five families; SVM implemented as support vector regression | Same five families plus mean and, for forecasts, persistence baselines |
| KNN | Section 2.3.5, p. 392: five neighbors; prediction described as their average | Five neighbors, uniform averaging | Three neighbors with distance weighting; deliberately retained as an extension, not claimed to reproduce the paper |
| Other model settings | Full hyperparameter configurations are not supplied in the main text | Documented sklearn defaults/explicit project choices, seeded where applicable; exact parameters saved | Existing constrained project configurations |
| Main metrics | Equations 3/4, p. 392: MSE and R² | MSE and R², with physical-unit MSE also retained | MSE, R², RMSE and MAE |
| Shapley analysis | Section 2.3.6 and Fig. 3: shap 0.40.0; exact model/background not specified | Installed shap version recorded; explain the all-input RF as an explicitly stated project choice | Development all-input RF plus held-out explanations of the selected predictor |
| Univariate analysis | Section 3.2 and Fig. 4 | One separate production-versus-feature scatter per retained feature | Not required to interpret the temporal validation itself |
| Input-count curves | Table 1; Figs. 6(a)/(b), pp. 394–395 | Random-test MSE and R² for every GRA prefix, exported separately | Forward-validation curves; prefix chosen before final evaluation |
| Production timeline | Fig. 6(c), p. 395: predicted versus experimental hydrogen production over the 432-day data period | Full retained series with experimental blue area/line and predicted red line; explicitly includes training and random-test observations | Full and held-out temporal plots with the development/test distinction |
| Two-stage link / future forecasts | Not specified as a two-stage prediction method in this paper | Not claimed as part of the paper method | Separate project analysis, including a provisional same-day stage link |

## 3. Exact GRA calculation adopted for the paper benchmark

The implementation follows section 2.1's min–max processing and then section 2.2.2's sequence-mean processing:

```text
For each feature and the production-rate response:
    z(t) = [x(t) - min(x)] / [max(x) - min(x)]
    s(t) = z(t) / mean(z)

For each comparison feature j:
    delta_j(t) = abs(s_response(t) - s_j(t))

Across all comparison features and retained observations:
    delta_min = minimum delta
    delta_max = maximum delta

    coefficient_j(t) = (delta_min + 0.5 * delta_max)
                       / (delta_j(t) + 0.5 * delta_max)
    grade_j = mean_t(coefficient_j(t))
```

This differs from the earlier min–max-only implementation. The mean division changes the geometry of the comparison and therefore can change the ranking. The paper states the two processing steps in successive sections but does not supply executable code resolving every ordering detail. **Min–max followed by mean division is our disclosed reading of that order, not a claim that author code was recovered.**

Starting with min–max also makes mean processing defined for varying signed daily-change measurements whose raw mean might be zero. Constant or wholly missing features cannot provide a varying normalized sequence and are excluded from GRA. A constant response is rejected. These edge-handling rules are project implementation details, not additional experimentally validated paper claims.

The coefficient's difference extrema are global across comparison features and observations. The result is a similarity grade, not a signed correlation, causal coefficient or model-specific importance. A unit test checks a hand-calculated example in which the mean-preprocessed grade is 5/9 while the earlier min–max-only grade is 7/9.

## 4. Missing-data and split decisions that must remain visible

### 4.1 Interpolation is retrospective

The paper reports linear interpolation. The benchmark uses pandas' default forward interpolation direction within each run. Interior gaps use neighboring observations; trailing gaps can be carried forward by pandas, while unresolved leading gaps remain missing. A reactor restart is never joined to the preceding run. We exclude unresolved rows instead of silently adding a backward fill or switching to median imputation. The response is not interpolated.

For our data this retains 79 of 81 observations in each lab stage and 29 of 34 in each pilot stage. The omitted lab observations precede the first usable assays; the pilot's five startup observations have unresolved run-level assay gaps. This is an exclusion for unresolved predictors, **not a rule that zero production is invalid**. Raw records remain unchanged. Exact excluded Excel rows are recorded in internal benchmark metadata.

### 4.2 Data-wide processing is not leakage-free forecasting

The benchmark interprets the paper's stated order as interpolation/scaling/GRA followed by a random split. The main text does not specify exactly which statistics were restricted to training rows. Our explicit paper-order benchmark fits these processing steps and the GRA ranking on the full retained series before the split.

Therefore it can use information from observations later assigned to the random test set, including test responses in the GRA ranking. It is a **retrospective method-comparison benchmark**, not an untouched selected-model holdout estimate. The test curves and their apparent best model/prefix are descriptive; choosing their minimum and calling the same score independently validated would overstate the evidence.

This choice is exposed in figure footnotes and metadata. The chronological protocol remains separate for assessing prediction beyond the training period. Its median imputation and fold-local ranking are project adaptations; they should not be described as literal reproductions of the paper's interpolation and random split.

### 4.3 Target normalization and metrics

The paper explicitly describes feature min–max scaling, and its plotted production values are normalized, but its main-text description does not completely specify the target-scaler fitting scope. The benchmark explicitly min–max scales the production response and reports:

- MSE in normalized response space for the paper-style input-count curves.
- MSE in `(L/L/day)²` after inverse transformation.
- Ordinary prediction R², which is unchanged by a common nonconstant affine response transformation.

This normalization convention is a disclosed interpretation. Do not compare a project physical-unit MSE directly with the paper's reported MSE 0.0052. Even normalized MSE depends on the response range in the particular dataset. R² can be negative under Equation 4; the code does not clip it to the paper's simplified 0–1 verbal description.

### 4.4 The 432-day timeline is not a demonstrated 432-day future forecast

The paper describes 432 valid experimental records and plots production over that period after a random split. The supplied main text does not establish an independent subsequent 432-day forecasting experiment. Our analogous full-series plots identify that fitted training observations are included. Only the chronological extension makes a time-based held-out comparison, and only its own-stage one-step task predicts the next recorded production measurement.

## 5. Which actual measurements replace the paper's variables?

The reference paper's section 2.2.1 names pH, oxidation–reduction potential, alkalinity, ethanol, acetate, propionate, butyrate, recycle ratio, sucrose degradation, volatile suspended solids and organic loading rate. These names are not placeholders to copy into our dataset.

| Paper measurement | Availability in our project | Implementation rule |
|---|---|---|
| pH | Marked in all four project datasets | Use measured pH, with existing derived changes distinguished |
| Oxidation–reduction potential | Absolute value marked in lab stage 2 and both pilot stages; lab stage 1 marks only the daily change | Do not call daily potential change an absolute potential measurement |
| Volatile suspended solids | Pilot columns exist but are not marked Feature; no corresponding lab column found | Not silently added to the existing marked-feature schema |
| Sucrose degradation | Project contains residual total sugar and total sugar removal | Do not rename total sugar removal as sucrose-specific degradation without feed-composition confirmation |
| Organic loading rate | Not a marked input; some raw inlet COD and lab HRT values exist | Do not invent an OLR observation or confuse it with COD percentage |
| Alkalinity, ethanol, acetate, propionate, butyrate, recycle ratio | Not present as project input columns | Do not create values, copy rankings, or claim these effects were measured |
| Project gas composition, COD percentages and daily-change quantities | Real project inputs beyond the paper's list | Use their direct experimental names and document derivations |

Stage 1's label is **Hydrogen production rate (L/L/day)**. Stage 2's label is **Methane production rate (L/L/day)**. Methane prediction, pilot/lab comparisons, reactor restarts, sparse-assay handling and future-stage coupling are project-specific extensions. They are not experiments conducted in the reference paper.

The pilot stage-1 Label description was corrected to Hydrogen production rate by the experiment owner. Its Feature headers still say methane content. The display therefore continues to say **Methane content (%)** rather than silently calling it hydrogen. Sensor identity must be confirmed before biochemical interpretation.

Readable figure names expand gas abbreviations, fix the source typo `conetnt`, describe normalized daily pH change as `Daily pH change (×100)`, and display the verified `Total COD (%)` formula as `COD removal (%)`. The internal workbook column keys remain unchanged for reproducible prediction schemas. The exact display mapping is in `hydrogen_gra/names.py`.

## 6. Interpretation limits and reporting language

Use:

> “We adapted the GRA-ranked five-regressor framework of Wang et al. to our measured hydrogen- and methane-production datasets. A disclosed retrospective benchmark followed the main-text interpolation, scaling, mean-preprocessed GRA and random-split steps. Temporal prediction was assessed separately with a chronological protocol.”

Do not use “exact replication,” “the paper used these project features,” “SHAP proves a causal control variable,” or “the random-split timeline proves future prediction.” The paper's unspecified model settings, exact SHAP estimator and preprocessing scope prevent that level of reproducibility. A decreasing error-versus-input-count curve alone is also insufficient to prove absence of overfitting.

For future-Methane-production claims, the separate proposed comparison remains necessary: own-stage Methane production history versus that history plus measured/predicted Hydrogen production and transferred-liquid histories, with identical future target dates and training-only selection. The supplied paper does not implement that experiment for us.

## 7. Reproduce the two protocols

```bash
# Both protocols, the new default:
python -m hydrogen_gra

# Paper-method retrospective benchmark only:
python -m hydrogen_gra --protocol paper

# Original chronological project extension only:
python -m hydrogen_gra --protocol chronological

# Tests:
python -m unittest discover -s tests -v
```

Paper-method PNGs: `results/images/paper_benchmark/<dataset>/`.

Chronological PNGs: `results/images/<dataset>/current_observation/`, `one_observation_ahead/`, and the existing stage-2 `phase_link/` folders.

Internal paper-benchmark model configurations, original and readable names, random split membership, normalized/physical metrics, exclusions, source/data hashes and package versions: `.analysis/paper_benchmark/<dataset>/evaluation.json`. These are provenance artifacts, not extra figure exports. No ZIP archives or slide decks are created.

Workbook-derived daily changes are consumed as stored values. The existing formula audit notes that a change referencing a prior Excel row at a reactor restart is not necessarily a valid within-run daily change; formula reconstruction and gas-sensor identity confirmation remain necessary before publication-grade mechanistic interpretation. Differences of gas percentages should be interpreted as percentage-point changes.

## 8. Exact project predictor order in the paper benchmark

These are direct experimental names in descending mean-preprocessed grey grade for the retained project data. Each prefix in the input-count charts takes the first k names from the corresponding table. The source column keys remain available in internal metadata. The pilot stage-1 methane-content wording is retained pending sensor-identity confirmation.

### Lab scale (2L) — stage 1

**Predicted response:** Hydrogen production rate (L/L/day).

| Rank | Predictor name | Grey grade |
|---:|---|---:|
| 1 | Hydrogen content (%) | 0.8969 |
| 2 | pH | 0.8488 |
| 3 | Total sugar removal (%) | 0.8451 |
| 4 | COD removal (%) | 0.8360 |
| 5 | Daily pH change (×100) | 0.8038 |
| 6 | Daily hydrogen content change (%) | 0.8029 |
| 7 | Daily oxidation–reduction potential change (mV) | 0.7889 |
| 8 | Daily carbon dioxide content change (%) | 0.7694 |
| 9 | Reference-pH deviation (×100) | 0.7394 |
| 10 | Residual COD (%) | 0.7289 |
| 11 | Carbon dioxide content (%) | 0.7049 |
| 12 | Residual total sugar (%) | 0.6507 |

### Lab scale (2L) — stage 2

**Predicted response:** Methane production rate (L/L/day).

| Rank | Predictor name | Grey grade |
|---:|---|---:|
| 1 | COD removal (%) | 0.9927 |
| 2 | pH | 0.9902 |
| 3 | Daily hydrogen content change (%) | 0.9862 |
| 4 | Daily oxidation–reduction potential change (mV) | 0.9859 |
| 5 | Daily pH change (×100) | 0.9856 |
| 6 | Daily methane content change (%) | 0.9855 |
| 7 | Methane content (%) | 0.9833 |
| 8 | Total sugar removal (%) | 0.9827 |
| 9 | Residual total sugar (%) | 0.9783 |
| 10 | Reference-pH deviation (×100) | 0.9694 |
| 11 | Residual COD (%) | 0.9671 |
| 12 | Oxidation–reduction potential (mV) | 0.9625 |
| 13 | Hydrogen content (%) | 0.9611 |

### Pilot scale — stage 1

**Predicted response:** Hydrogen production rate (L/L/day).

| Rank | Predictor name | Grey grade |
|---:|---|---:|
| 1 | Daily pH change (×100) | 0.9086 |
| 2 | Total sugar removal (%) | 0.9055 |
| 3 | pH | 0.9030 |
| 4 | COD removal (%) | 0.8923 |
| 5 | Daily methane content change (%) | 0.8866 |
| 6 | Daily oxidation–reduction potential change (mV) | 0.8862 |
| 7 | Methane content (%) | 0.8638 |
| 8 | Oxidation–reduction potential (mV) | 0.8424 |
| 9 | Reference-pH deviation (×100) | 0.8321 |
| 10 | Residual COD (%) | 0.8177 |
| 11 | Residual total sugar (%) | 0.8127 |

### Pilot scale — stage 2

**Predicted response:** Methane production rate (L/L/day).

| Rank | Predictor name | Grey grade |
|---:|---|---:|
| 1 | pH | 0.8903 |
| 2 | Methane content (%) | 0.8589 |
| 3 | COD removal (%) | 0.8509 |
| 4 | Daily oxidation–reduction potential change (mV) | 0.8351 |
| 5 | Daily methane content change (%) | 0.8239 |
| 6 | Total sugar removal (%) | 0.8208 |
| 7 | Daily pH change | 0.8078 |
| 8 | Oxidation–reduction potential (mV) | 0.7782 |
| 9 | Residual total sugar (%) | 0.7656 |
| 10 | Residual COD (%) | 0.7019 |
| 11 | Reference-pH deviation | 0.6388 |

