# Hydrogen and methane production in a two-stage anaerobic process: feature ranking, machine learning, time-series forecasting and sensor design

*Vietnamese translation: [ANALYSIS_REPORT_VI.md](ANALYSIS_REPORT_VI.md). How to run the code: [README.md](README.md). Every number below is produced by `python -m hydrogen_gra.pipeline` and can be traced to the CSV file named next to it.*

## Abstract

Two-stage anaerobic digestion of molasses wastewater was operated at lab scale (2 L + 2 L, 81 days) and pilot scale (60 L + 550 L, 29 days). Stage 1 produces hydrogen (hydrogen production rate, HPR) and stage 2 produces methane (methane production rate, MPR). One input set, called **Combined**, describes each stage: gas composition, pH, oxidation–reduction potential (ORP), sugar and COD removal, and their daily changes. It has 8–10 inputs per stage.

The inputs were ranked with grey relational analysis (GRA) and SHAP. Five regressors (SVM, DT, RF, XGBoost, KNN) were evaluated on a random test split, under repeated shuffled cross-validation and under time-ordered cross-validation. A causal next-day forecast of MPR from stage-1 and stage-2 data was tested on 15 held-out days.

At lab scale, the Combined inputs explain same-day production well: cross-validated R² reaches 0.69 for HPR (RF) and 0.79 for MPR (KNN). The time-ordered R² is lower, 0.41 (XGBoost) and 0.53 (RF). H₂ content (61 % of SHAP importance) and sugar removal (21 %) dominate HPR; ORP (60 %) and COD removal (23 %) dominate MPR. Daily-change inputs add no independent information.

The pilot run is too short for reliable models: HPR cross-validated R² ≤ 0.00, and MPR reaches 0.51 (SVM). For the next-day MPR forecast, repeating today's value (persistence) is chosen by validation. Adding upstream HPR to the stage-2 inputs lowers the test error by 40 %, and to 18 % below persistence. Adding stage-1 process signals makes the forecast much worse because the test period is a new operating regime.

Combined with the sensor-design analysis, the results point to the organic load passed between the stages as the key unmeasured quantity. An online COD/sugar analyser between the reactors is the first sensor to integrate.

## Summary of findings

| Question | Answer on the current data | Section |
|---|---|---|
| Which inputs describe each stage? | The Combined set: 9 inputs (lab S1), 10 (lab S2), 8 (pilot S1), 8 (pilot S2). They cover gas composition, pH, ORP, sugar and COD removal, and daily changes. | [§2.2](#22-the-combined-input-set) |
| Which inputs matter most (feature ranking)? | **Lab S1 → HPR:** H₂ content, sugar removal, CO₂ content, COD removal. **Lab S2 → MPR:** ORP, COD removal. **Pilot S1:** COD removal, pH. **Pilot S2:** pH. | [§4.1](#41-feature-ranking) |
| Are GRA and SHAP consistent? | Only partly (Spearman ρ of ranks: 0.40, −0.13, −0.02, 0.17). GRA ignores the sign of a relation and ranks the strongly negative ORP and CO₂ last. Decisions use SHAP and sign-aware statistics. | [§4.1.5](#415-agreement-between-ranking-methods) |
| Which machine-learning model is best? | Lab S1: RF (CV R² 0.69), XGBoost best time-ordered (0.41). Lab S2: KNN (0.79), RF best time-ordered (0.53). Tree ensembles are the most robust across validations. | [§4.2](#42-machine-learning-models) |
| How many inputs are needed? | The first 4 GRA-ranked inputs give test R² 0.77–0.85 in lab S1; 7 inputs give 0.84 in lab S2. These are descriptive, because the test rows were reused for every prefix. | [§4.2.3](#423-number-of-inputs-gra-prefix-sweep) |
| Do daily changes (Δ) help? | No. Level inputs give R² 0.74 / 0.80; Δ inputs alone give ≈ 0; together 0.70 / 0.79. | [§4.3](#43-level-inputs-versus-daily-change-inputs) |
| Can MPR be forecast one day ahead? | Persistence is the validated choice (test MSE 0.0181). Stage 2 + upstream HPR gives test MSE 0.0148 (R² 0.12). Stage-1 process signals fail (MSE 0.15) under the regime change. | [§4.4](#44-time-series-next-day-methane-forecast) |
| Which sensor first? | An online COD/sugar analyser between the stages, priority 1 at both scales. Existing pH and ORP probes should be logged continuously. | [§4.5](#45-sensor-design) |

**Scope.** Each scale is one run, and every operating change was made once and is confounded with time. The rankings and models describe these runs. They are **hypotheses for the next experiment, not causal effects or validated setpoints** ([§7](#7-limitations)).

---

# 1. Introduction

In a two-stage process, stage 1 (acidogenic, pH ≈ 5.5–6) converts sugars to H₂, CO₂ and volatile fatty acids, and stage 2 (methanogenic, pH ≈ 7.3) converts the stage-1 effluent to CH₄. Operators can read gas composition, pH and ORP online. The organic load (COD and sugar), however, comes from lab assays made every two days or less often. This study asks four questions:

- **Q1 (feature ranking).** Which recorded inputs explain HPR and MPR, and how consistent are the ranking methods?
- **Q2 (machine learning).** How well do five standard regressors estimate same-day production from those inputs, and how many inputs are needed?
- **Q3 (time series).** Does stage-1 information improve the next-day forecast of stage-2 MPR?
- **Q4 (process).** What do Q1–Q3 imply for monitoring and operating the process, and which sensor should be added first?

The workflow follows Wang et al., *Int. J. Hydrogen Energy* 68 (2024) 388–397 (GRA → SHAP → five models over GRA prefixes). It adds cross-validation, a level-vs-change analysis, a causal forecast and a sensor-design step.

# 2. Data

## 2.1 Experimental runs

The workbook `Data/Data-v2.xlsx` has one sheet per scale and stage.

| Scale | Reactors | Run analysed | Days per stage after preprocessing | Lab-assay days (COD/sugar) | Random split (seed 42) |
|---|---|---|---:|---:|---|
| Lab | 2 L + 2 L | days 0–80 | 79 | 35 | 63 train / 16 test |
| Pilot | 60 L + 550 L | official run, days 0–28; a failed 5-day start is excluded | 29 | 15 | 23 train / 6 test |

The targets are HPR (stage 1) and MPR (stage 2), in L of gas per L of reactor per day (L/L/d). The pilot stage-1 sheet labels its gas columns `CH4 conetnt` / `Methane production rate`, but they hold the H₂ share and HPR. The loader renames the headers and leaves the values untouched.

**Lab operating periods** (from the workbook remarks):

| Days | Condition |
|---|---|
| 0–12 | start-up |
| 13–19 | stage-2 HRT 144 h |
| 20–36 | 20 % molasses |
| 37–50 | 40 % molasses |
| 51–65 | 60 % molasses, S1 pH ≈ 6 |
| 66–68 | feed-line fault |
| 69–80 | 60 % molasses, S1 pH 5.5 |

## 2.2 The Combined input set

**Definition.** Row 1 of each sheet marks the columns that are model inputs and the one production column (the Label). Combined takes **every marked input column**. It then removes any column that is an exact re-encoding of another (|r| > 0.999 on days where both are recorded) and keeps the direct measurement. On every sheet this drops the same three columns:

- residual sugar %, which equals 100 − sugar removal %;
- residual COD %, which equals 100 − COD removal %;
- ΔpH2_normalization, which is pH minus a fixed reference, times 100.

The dropped columns are recorded in `.analysis/feature_groups/<scale>/<stage>/Combined/analysis.json`.

**Input kinds.**

- **Level** inputs are the value on the day.
- **Daily-change (Δ)** inputs are today minus yesterday. They are computed by the operators in the workbook; ΔpH1 is scaled × 100 on three of the four sheets.

**Sources.** Gas shares come from the gas analyser, pH and ORP from the reactor probes (all online, read once a day). Removal % comes from lab assays of the inlet and outlet: removal = 100 × (inlet − outlet) / inlet.

Below, every input of each sheet is listed. "Measured / interpolated days" counts the retained days on which the value was recorded or filled by interpolation (§2.3). Mean ± SD and range are over the retained days. Full table: `combined_features.csv` in each `Combined/` folder, e.g. [lab stage 1](results/feature_groups/lab_scale/1st_stage/Combined/combined_features.csv).

**Table 1a. Lab stage 1 (H₂ reactor) → HPR: 9 inputs**

| Col. | Input | Kind | Unit | Source | Measured / interpolated days | Mean ± SD | Range |
|---|---|---|---|---|---:|---:|---:|
| D | H₂ content | Level | % | Gas analyser (online) | 79 / 0 | 36.6 ± 9.9 | 16.9 to 55.8 |
| E | ΔH₂ content | Δ | % | Gas analyser (online) | 79 / 0 | −0.41 ± 3.75 | −14.63 to 11.71 |
| H | CO₂ content | Level | % | Gas analyser (online) | 79 / 0 | 50.9 ± 8.9 | 32.3 to 69.8 |
| I | ΔCO₂ content | Δ | % | Gas analyser (online) | 79 / 0 | 0.2 ± 6.7 | −14.8 to 30.1 |
| K | pH | Level | – | pH probe (online) | 79 / 0 | 5.89 ± 0.21 | 5.41 to 6.36 |
| M | ΔpH1 | Δ | pH units × 100 | pH probe (online) | 79 / 0 | −0.7 ± 16.5 | −62.0 to 73.0 |
| Q | ΔORP | Δ | mV | ORP probe (online) | 79 / 0 | 0.0 ± 15.2 | −51.0 to 30.0 |
| W | Sugar removal | Level | % | Lab assay, inlet and outlet sugar | 35 / 44 | 91.9 ± 6.1 | 75.1 to 98.2 |
| AA | COD removal | Level | % | Lab assay, inlet and outlet COD | 35 / 44 | 11.5 ± 4.9 | 2.3 to 21.4 |

Target HPR on the 79 retained days: 6.24 ± 3.22 L/L/d (0.52–14.55). The level ORP of stage 1 is not marked as an input on this sheet, only its daily change.

**Table 1b. Lab stage 2 (CH₄ reactor) → MPR: 10 inputs**

| Col. | Input | Kind | Unit | Source | Measured / interpolated days | Mean ± SD | Range |
|---|---|---|---|---|---:|---:|---:|
| D | H₂ content | Level | % | Gas analyser (online) | 79 / 0 | 0.92 ± 0.19 | 0.89 to 2.63 |
| E | ΔH₂ content | Δ | % | Gas analyser (online) | 76 / 3 | 0.00 ± 0.27 | −1.71 to 1.67 |
| G | CH₄ content | Level | % | Gas analyser (online) | 79 / 0 | 64.1 ± 4.4 | 44.8 to 72.8 |
| H | ΔCH₄ content | Δ | % | Gas analyser (online) | 79 / 0 | 0.0 ± 5.0 | −21.0 to 24.7 |
| O | pH | Level | – | pH probe (online) | 79 / 0 | 7.33 ± 0.22 | 6.35 to 7.62 |
| Q | ΔpH1 | Δ | pH units × 100 | pH probe (online) | 79 / 0 | 0.3 ± 13.0 | −59.0 to 54.0 |
| T | ORP | Level | mV | ORP probe (online) | 79 / 0 | −517.6 ± 20.2 | −540.0 to −439.0 |
| U | ΔORP | Δ | mV | ORP probe (online) | 79 / 0 | −0.4 ± 7.7 | −35.0 to 40.0 |
| AA | Sugar removal | Level | % | Lab assay, inlet and outlet sugar | 35 / 44 | 80.0 ± 8.3 | 52.4 to 94.1 |
| AE | COD removal | Level | % | Lab assay, inlet and outlet COD | 35 / 44 | 58.8 ± 19.2 | 14.8 to 89.4 |

Target MPR: 0.81 ± 0.32 L/L/d (0.07–1.44).

**Table 1c. Pilot stage 1 → HPR: 8 inputs**

| Col. | Input | Kind | Unit | Source | Measured / interpolated days | Mean ± SD | Range |
|---|---|---|---|---|---:|---:|---:|
| D | H₂ content | Level | % | Gas analyser (online) | 29 / 0 | 38.3 ± 5.3 | 31.6 to 52.4 |
| E | ΔH₂ content | Δ | % | Gas analyser (online) | 29 / 0 | −0.60 ± 2.91 | −9.30 to 4.90 |
| H | pH | Level | – | pH probe (online) | 29 / 0 | 6.19 ± 0.19 | 5.76 to 6.55 |
| J | ΔpH1 | Δ | pH units × 100 | pH probe (online) | 29 / 0 | −17.3 ± 91.2 | −481.0 to 43.0 |
| M | ORP | Level | mV | ORP probe (online) | 29 / 0 | −466.4 ± 79.6 | −544.0 to −98.0 |
| N | ΔORP | Δ | mV | ORP probe (online) | 29 / 0 | 5.3 ± 109.0 | −402.0 to 400.0 |
| T | Sugar removal | Level | % | Lab assay, inlet and outlet sugar | 15 / 14 | 88.4 ± 3.9 | 71.5 to 91.4 |
| X | COD removal | Level | % | Lab assay, inlet and outlet COD | 15 / 14 | 17.8 ± 3.0 | 12.8 to 23.0 |

Target HPR: 3.64 ± 1.40 L/L/d (0.72–6.34).

**Table 1d. Pilot stage 2 → MPR: 8 inputs**

| Col. | Input | Kind | Unit | Source | Measured / interpolated days | Mean ± SD | Range |
|---|---|---|---|---|---:|---:|---:|
| D | CH₄ content | Level | % | Gas analyser (online) | 29 / 0 | 50.3 ± 6.2 | 30.0 to 59.7 |
| E | ΔCH₄ content | Δ | % | Gas analyser (online) | 29 / 0 | 0.04 ± 4.97 | −20.97 to 9.40 |
| H | pH | Level | – | pH probe (online) | 29 / 0 | 7.08 ± 0.28 | 6.30 to 7.34 |
| I | ΔpH1 | Δ | pH units | pH probe (online) | 29 / 0 | 0.03 ± 0.11 | −0.38 to 0.24 |
| K | ORP | Level | mV | ORP probe (online) | 29 / 0 | −494.0 ± 14.3 | −522.0 to −458.0 |
| L | ΔORP | Δ | mV | ORP probe (online) | 29 / 0 | −3.7 ± 21.3 | −94.0 to 26.0 |
| R | Sugar removal | Level | % | Lab assay, inlet and outlet sugar | 15 / 14 | 44.4 ± 13.7 | 22.7 to 77.4 |
| V | COD removal | Level | % | Lab assay, inlet and outlet COD | 15 / 14 | 24.1 ± 10.6 | 5.1 to 41.5 |

Target MPR: 0.57 ± 0.24 L/L/d (0.11–0.87).

**Observations on the inputs.**

- Stage 1 is acidogenic at both scales: pH 5.9–6.2, H₂ share 37–38 %, sugar removal ≈ 90 %. Its COD removal is low (12–18 %) because sugar is converted to soluble fatty acids rather than removed.
- Stage 2 removes most of the remaining COD at lab scale (59 %) but little at pilot scale (24 %). The pilot culture was 29 days old.
- At lab scale, 44 of 79 assay values per stage are interpolated, and 14 of 29 at pilot scale (§2.3). The gas, pH and ORP inputs are measured every day.

## 2.3 Preprocessing and missing data

Every recorded value is used as recorded. Operator remarks, such as `排氣管線未接，數據缺失` on lab day 58, do not change or drop any value. Empty cells are filled as in the example paper (Wang et al., 2024, §2.1):

- **Method:** pandas linear `interpolate()` along cultivation time, inside each run. Runs are never joined.
- **Inputs:** filled in pandas' default forward direction. This mainly affects the lab assays.
- **Production:** filled only between two measured days, never extrapolated. No production value is missing.
- **Dropped:** rows still incomplete after filling, i.e. lab days 0–1, before the first assay.

Code: [hydrogen_gra/preprocessing.py](hydrogen_gra/preprocessing.py).

# 3. Methods

## 3.1 Feature ranking

1. **Grey relational analysis (Deng GRA).** Each input and the target are min–max scaled and then divided by their mean. The grey relational coefficient uses ξ = 0.5, and the grade is the mean coefficient. GRA is computed **on the training rows only**, because its order decides which input prefixes the test rows will score. As a sensitivity check, GRA with min–max scaling only is also computed (`gra_sensitivity.csv`).
2. **SHAP.** A Random Forest (100 trees, seed 42) is fitted on the 80 % training rows with all Combined inputs. TreeSHAP values are converted back to L/L/d, and their reconstruction of the predictions is verified (error < 10⁻⁶). Importance is the mean |SHAP| over all retained days, also given as a share of the total.
3. **Correlation.** Pearson r and Spearman ρ of each input with production carry the direction of the relation, which GRA does not.
4. **Sensor-signal ranking (§4.5).** This ranking uses physical signals, including unmarked ones such as inlet/outlet COD and level ORP of stage 1. It averages a **sign-aligned GRA**, in which negatively related signals are mirrored first, with SHAP into an "importance rate %".

## 3.2 Machine-learning models

Five regressors were used, as in the example paper. Inputs and target are MinMax-scaled, with the scalers fitted on training rows only.

| Model | Setting |
|---|---|
| SVM | scikit-learn `SVR`, RBF kernel, default C = 1, ε = 0.1 |
| DT | `DecisionTreeRegressor`, unpruned, seed 42 |
| RF | `RandomForestRegressor`, 100 trees, seed 42 |
| XGBoost | `XGBRegressor`, 100 trees, depth 6, learning rate 0.3 |
| KNN | `KNeighborsRegressor`, k = 5, uniform weights |

**Validation schemes.**

- **Paper-style split:** random 80/20 split (seed 42). Models are fitted on the first *k* GRA-ranked inputs, for *k* = 1 … all, and scored by R², MSE, RMSE and MAE on the same test rows.
- **Repeated shuffled CV:** 10 × 5-fold, with all Combined inputs and scalers fitted inside each fold. The mean R² is the main model-comparison score.
- **Time-ordered CV:** 5 contiguous blocks of days. A block is predicted from the other blocks, so an interpolated assay day cannot be predicted from its own neighbours. This is the stricter estimate for a new period of the run.

## 3.3 Level versus daily-change inputs

Combined is split into Level and Δ inputs. Each set (Level, Δ, Level + Δ) is scored with the five models under 5 × 5-fold and time-ordered CV, for two targets:

- production on the same day;
- the daily change in production.

A variant without the produced gas's own content (H₂ for stage 1, CH₄ for stage 2) removes the part of the relation that comes from the production formula (production = gas flow × gas share).

## 3.4 Time-series forecasting (lab scale)

**Task.** At the end of day *t*, forecast stage-2 MPR on day *t* + 1. Only data available by day *t* are used: assays are carried forward from their last measurement, not interpolated, and each assay input has an "age" (days since measured). The pilot run (29 days) is too short.

**Samples.** The 75 decision days are split chronologically:

- **development:** 60 days (target days 6–65);
- **test:** 15 untouched days (66–80).

**Input configurations.**

| Configuration | Inputs |
|---|---|
| Persistence | MPR(*t* + 1) = MPR(*t*) |
| MPR history | MPR at *t*, *t* − 1, … |
| Stage 2 | MPR history + stage-2 Combined inputs |
| + HPR | Stage 2 + upstream HPR, delayed 0–3 days |
| + Process | Stage 2 + stage-1 Combined inputs and stage-1 outlet COD/sugar, delayed 0–3 days |
| + Both | Stage 2 + HPR + stage-1 process inputs |
| Selected S1 + S2 | top-*k* (*k* = 1–8) signals of a lag-aware importance rate computed inside the training folds |

**Models.**

- Ridge (α = 10);
- RF (80 trees, depth 3);
- XGBoost (60 trees, depth 2, λ = 5).

**Search and selection.** History of 1–3 days and upstream delay of 0–3 days, 414 candidates in total. Validation is forward (expanding window, 3 folds, 1-day gap, 45 validation days). The candidate with the lowest validation MSE is selected and then scored once on the test days.

**Uncertainty.** The benefit over the stage-2 configuration is given with a 3-day moving-block bootstrap (1000 repeats). Residual autocorrelation is checked.

## 3.5 Sensor design

Physical signals are mapped to sensors. Four analyses follow:

- **A.** Soft sensors that try to replace each COD/sugar assay from online signals, tested by leave-one-period-out and chronologically against carrying the last assay forward.
- **B.** Whole-run and within-period Spearman associations, with a 3-day block-bootstrap interval.
- **C.** Production per operating period.
- **D.** GRA + SHAP importance rate and sensor priority.

---

# 4. Results

## 4.1 Feature ranking

### 4.1.1 Lab stage 1 → HPR

**Table 2a.** Ranking of the Combined inputs, sorted by SHAP. GRA grade on training rows. Pearson r and Spearman ρ on the 79 retained days.

| Input | GRA grade (rank) | Min–max GRA rank | Mean \|SHAP\| L/L/d (share) | SHAP rank | Pearson r | Spearman ρ |
|---|---:|---:|---:|---:|---:|---:|
| H₂ content | 0.885 (1) | 1 | 1.82 (61 %) | 1 | 0.79 | 0.78 |
| Sugar removal | 0.828 (3) | 9 | 0.621 (21 %) | 2 | 0.46 | 0.25 |
| CO₂ content | 0.678 (9) | 8 | 0.236 (8 %) | 3 | −0.55 | −0.57 |
| COD removal | 0.818 (4) | 3 | 0.150 (5 %) | 4 | 0.65 | 0.56 |
| ΔORP | 0.759 (7) | 7 | 0.063 (2 %) | 5 | −0.05 | −0.05 |
| ΔH₂ content | 0.780 (5) | 4 | 0.032 (1 %) | 6 | 0.10 | 0.15 |
| pH | 0.836 (2) | 2 | 0.026 (1 %) | 7 | 0.55 | 0.40 |
| ΔpH1 | 0.775 (6) | 6 | 0.024 (1 %) | 8 | 0.09 | 0.01 |
| ΔCO₂ content | 0.742 (8) | 5 | 0.015 (1 %) | 9 | −0.08 | −0.02 |

![GRA vs SHAP, lab stage 1](results/feature_groups/lab_scale/1st_stage/Combined/gra_vs_shap.png)

![SHAP beeswarm, lab stage 1](results/feature_groups/lab_scale/1st_stage/Combined/shap_beeswarm.png)

**Interpretation.**

- **H₂ content** carries 61 % of the model's importance, and a higher H₂ share raises predicted HPR (r = 0.79). This is partly expected: HPR = biogas flow × H₂ share ÷ volume. It confirms that the H₂ share is the most direct online indicator of hydrogen output, but it is not an independent cause.
- **Sugar removal** is second (21 %). Days with more complete sugar conversion give more H₂, the substrate-utilisation link of dark fermentation.
- **CO₂ content** is third and negative (r = −0.55). At a fixed gas composition, more CO₂ means less H₂, and a high CO₂ share indicates H₂-consuming or non-hydrogenic pathways.
- **COD removal** is fourth (r = 0.65).
- **pH** correlates with HPR (r = 0.55) but adds little once the gas and assay inputs are known (1 %). Its information overlaps with them.
- All Δ inputs together carry about 5 % of the importance.

### 4.1.2 Lab stage 2 → MPR

**Table 2b.**

| Input | GRA grade (rank) | Min–max GRA rank | Mean \|SHAP\| L/L/d (share) | SHAP rank | Pearson r | Spearman ρ |
|---|---:|---:|---:|---:|---:|---:|
| ORP | 0.955 (10) | 9 | 0.224 (60 %) | 1 | −0.75 | −0.80 |
| COD removal | 0.992 (1) | 1 | 0.085 (23 %) | 2 | 0.85 | 0.83 |
| ΔORP | 0.984 (6) | 7 | 0.020 (5 %) | 3 | 0.11 | 0.00 |
| H₂ content | 0.957 (9) | 10 | 0.009 (2 %) | 4 | 0.00 | −0.26 |
| pH | 0.989 (2) | 8 | 0.007 (2 %) | 5 | 0.65 | 0.71 |
| CH₄ content | 0.981 (7) | 3 | 0.006 (2 %) | 6 | −0.23 | −0.24 |
| ΔCH₄ content | 0.984 (4) | 6 | 0.006 (2 %) | 7 | −0.02 | 0.05 |
| ΔH₂ content | 0.984 (3) | 4 | 0.006 (2 %) | 8 | 0.09 | 0.05 |
| Sugar removal | 0.980 (8) | 5 | 0.004 (1 %) | 9 | −0.15 | −0.08 |
| ΔpH1 | 0.984 (5) | 2 | 0.004 (1 %) | 10 | −0.12 | 0.05 |

![GRA vs SHAP, lab stage 2](results/feature_groups/lab_scale/2nd_stage/Combined/gra_vs_shap.png)

![SHAP beeswarm, lab stage 2](results/feature_groups/lab_scale/2nd_stage/Combined/shap_beeswarm.png)

**Interpretation.**

- **ORP** (60 %) and **COD removal** (23 %) carry 83 % of the importance.
- More negative ORP goes with more CH₄ (r = −0.75). Methanogens need a strongly reduced environment (ORP < −500 mV here).
- Higher COD removal goes with more CH₄ (r = 0.85): the COD that stage 2 removes is the COD converted to methane.
- **pH** is correlated (r = 0.65) but adds little given ORP and COD removal.
- The CH₄ share itself barely matters (2 %): MPR varied mainly through the biogas flow, not its composition.

### 4.1.3 Pilot stage 1 → HPR

**Table 2c.**

| Input | GRA grade (rank) | Min–max GRA rank | Mean \|SHAP\| L/L/d (share) | SHAP rank | Pearson r | Spearman ρ |
|---|---:|---:|---:|---:|---:|---:|
| COD removal | 0.748 (6) | 3 | 0.373 (33 %) | 1 | 0.48 | 0.48 |
| pH | 0.790 (3) | 1 | 0.300 (26 %) | 2 | 0.37 | 0.55 |
| Sugar removal | 0.802 (2) | 4 | 0.152 (13 %) | 3 | 0.35 | 0.22 |
| ΔH₂ content | 0.759 (5) | 2 | 0.112 (10 %) | 4 | 0.03 | −0.02 |
| H₂ content | 0.728 (7) | 6 | 0.095 (8 %) | 5 | 0.12 | 0.41 |
| ΔORP | 0.775 (4) | 5 | 0.054 (5 %) | 6 | −0.07 | 0.08 |
| ORP | 0.684 (8) | 8 | 0.035 (3 %) | 7 | −0.12 | −0.19 |
| ΔpH1 | 0.812 (1) | 7 | 0.025 (2 %) | 8 | 0.41 | 0.22 |

At pilot scale the organic-load signals (COD and sugar removal, 46 % together) and pH (26 %) lead. The H₂ share matters much less than at lab scale. The pilot's measured HPR was also affected by lid leaks (days 1–11), which change the gas flow without changing the composition. This ranking rests on a model that does not generalise (§4.2), so it is only indicative.

### 4.1.4 Pilot stage 2 → MPR

**Table 2d.**

| Input | GRA grade (rank) | Min–max GRA rank | Mean \|SHAP\| L/L/d (share) | SHAP rank | Pearson r | Spearman ρ |
|---|---:|---:|---:|---:|---:|---:|
| pH | 0.822 (1) | 1 | 0.193 (71 %) | 1 | 0.76 | 0.76 |
| ΔCH₄ content | 0.715 (6) | 5 | 0.018 (7 %) | 2 | 0.12 | −0.07 |
| ΔORP | 0.736 (5) | 4 | 0.016 (6 %) | 3 | 0.31 | 0.19 |
| ORP | 0.657 (8) | 8 | 0.014 (5 %) | 4 | −0.29 | −0.10 |
| Sugar removal | 0.759 (4) | 6 | 0.010 (4 %) | 5 | 0.32 | 0.39 |
| COD removal | 0.787 (2) | 3 | 0.009 (3 %) | 6 | 0.60 | 0.58 |
| CH₄ content | 0.782 (3) | 2 | 0.006 (2 %) | 7 | 0.57 | 0.42 |
| ΔpH1 | 0.694 (7) | 7 | 0.005 (2 %) | 8 | −0.09 | −0.18 |

In the young pilot methanogenic reactor, **pH** dominates (71 %, r = 0.76): MPR rose as the reactor's buffering and pH recovered during start-up. GRA and SHAP agree on the first rank.

### 4.1.5 Agreement between ranking methods

| Sheet | Spearman ρ, GRA rank vs SHAP rank | Spearman ρ, GRA (min–max + mean) vs GRA (min–max) | Inputs ranked last by GRA despite \|r\| > 0.5 |
|---|---:|---:|---|
| Lab S1 | 0.40 | 0.60 | CO₂ content (r = −0.55) |
| Lab S2 | −0.13 | 0.53 | ORP (r = −0.75) |
| Pilot S1 | −0.02 | 0.24 | — |
| Pilot S2 | 0.17 | 0.90 | — |

Two properties of Deng GRA explain the disagreement:

1. **GRA is sign-blind.** A strongly negative relation is scored as dissimilar. The two most clearly negative signals, CO₂ in stage 1 and ORP in stage 2, are ranked last by GRA, although SHAP and correlation rank them in the top 3.
2. **Mean scaling compresses the grades.** In lab stage 2 all ten grades lie between 0.955 and 0.992, so the GRA order there is nearly arbitrary. The min–max-only variant reorders it (rank agreement 0.53).

**Consequence.** GRA alone should not decide which inputs to keep. The sensor-design ranking (§4.5.4) therefore uses a sign-aligned GRA averaged with SHAP, and the conclusions rest on inputs that SHAP and correlation agree on.

## 4.2 Machine-learning models

### 4.2.1 Paper-style random test split (all Combined inputs)

**Table 3.** Test-set metrics with all Combined inputs (16 lab / 6 pilot test days; `all_feature_model_metrics.csv`). Units: L/L/d; MSE in (L/L/d)².

| Sheet | Model | R² | MSE | RMSE | MAE |
|---|---|---:|---:|---:|---:|
| Lab S1 (HPR) | SVM | 0.59 | 5.78 | 2.40 | 1.85 |
| | DT | **0.81** | **2.76** | 1.66 | 1.24 |
| | RF | 0.77 | 3.33 | 1.83 | **1.13** |
| | XGBoost | 0.80 | 2.84 | 1.69 | 1.16 |
| | KNN | 0.70 | 4.25 | 2.06 | 1.43 |
| Lab S2 (MPR) | SVM | 0.71 | 0.0203 | 0.143 | 0.124 |
| | DT | 0.60 | 0.0281 | 0.168 | 0.129 |
| | RF | 0.66 | 0.0236 | 0.154 | 0.120 |
| | XGBoost | 0.50 | 0.0351 | 0.187 | 0.139 |
| | KNN | **0.82** | **0.0125** | **0.112** | **0.089** |
| Pilot S1 (HPR) | SVM / DT / RF / XGBoost / KNN | 0.32 / −0.10 / 0.59 / 0.35 / 0.59 | 0.89 / 1.43 / 0.54 / 0.84 / 0.53 | | |
| Pilot S2 (MPR) | SVM / DT / RF / XGBoost / KNN | 0.25 / −1.58 / −3.05 / −5.37 / 0.02 | 0.014 / 0.047 / 0.074 / 0.116 / 0.018 | | |

![Predicted vs measured, lab S2, KNN](results/feature_groups/lab_scale/2nd_stage/Combined/KNN_predicted_vs_measured.png)

![Predicted vs measured, lab S1, XGBoost](results/feature_groups/lab_scale/1st_stage/Combined/XGBoost_predicted_vs_measured.png)

![R² of the five models, lab S1](results/feature_groups/lab_scale/1st_stage/Combined/r2_model_comparison.png)

A single random split of 16 days ranks the models differently from cross-validation (DT is best here, worst under CV). With 6 test days at pilot scale, R² swings from −5.4 to 0.59 between models, so **a single pilot split cannot be interpreted**.

### 4.2.2 Cross-validation (all Combined inputs)

**Table 4.** `cross_validation.csv` in each stage folder. Shuffled CV is the mean ± SD of 10 × 5-fold; time-ordered CV is one 5-fold pass over contiguous blocks.

| Sheet | Model | Shuffled CV R² | Shuffled CV MSE | Time-ordered CV R² | Time-ordered CV MSE |
|---|---|---:|---:|---:|---:|
| Lab S1 (HPR) | SVM | 0.63 ± 0.03 | 3.79 | 0.05 | 9.76 |
| | DT | 0.58 ± 0.13 | 4.28 | 0.25 | 7.72 |
| | RF | **0.69 ± 0.04** | **3.13** | 0.30 | 7.13 |
| | XGBoost | 0.69 ± 0.06 | 3.23 | **0.41** | **6.01** |
| | KNN | 0.63 ± 0.04 | 3.84 | 0.00 | 10.24 |
| Lab S2 (MPR) | SVM | 0.75 ± 0.01 | 0.0254 | 0.33 | 0.0690 |
| | DT | 0.66 ± 0.05 | 0.0348 | 0.09 | 0.0936 |
| | RF | 0.79 ± 0.02 | 0.0221 | **0.53** | **0.0484** |
| | XGBoost | 0.77 ± 0.02 | 0.0241 | 0.32 | 0.0700 |
| | KNN | **0.79 ± 0.02** | **0.0212** | 0.47 | 0.0544 |
| Pilot S1 (HPR) | SVM | −0.10 ± 0.15 | 2.09 | −0.49 | 2.82 |
| | DT | −0.84 ± 0.31 | 3.49 | −0.82 | 3.46 |
| | RF | −0.07 ± 0.12 | 2.03 | −0.19 | 2.26 |
| | XGBoost | −0.57 ± 0.24 | 2.97 | −0.73 | 3.28 |
| | KNN | 0.00 ± 0.11 | 1.89 | −0.25 | 2.38 |
| Pilot S2 (MPR) | SVM | **0.51 ± 0.06** | 0.0265 | −0.03 | 0.0558 |
| | DT | −0.01 ± 0.24 | 0.0548 | −0.72 | 0.0931 |
| | RF | 0.32 ± 0.10 | 0.0368 | **0.22** | **0.0420** |
| | XGBoost | 0.04 ± 0.13 | 0.0516 | −0.12 | 0.0606 |
| | KNN | 0.18 ± 0.12 | 0.0442 | −0.24 | 0.0671 |

![Cross-validated R², lab stage 1](results/feature_groups/lab_scale/1st_stage/cross_validation.png)

![Cross-validated R², lab stage 2](results/feature_groups/lab_scale/2nd_stage/cross_validation.png)

**Findings.**

1. **Lab scale: the Combined inputs explain production well.** The cross-validated R² is 0.58–0.69 for HPR and 0.66–0.79 for MPR.
2. **Tree ensembles are the most robust.** RF and XGBoost are best or near-best under both schemes. They handle the non-linear, threshold-like relations (e.g. the HPR collapse at day 66) without tuning. KNN works well for MPR, whose days cluster by operating period, but fails time-ordered for HPR (0.00). SVM with default settings fails time-ordered for HPR (0.05).
3. **Time-ordered CV is much lower than shuffled CV** (lab S1 0.69 → 0.41; S2 0.79 → 0.53). Part of the shuffled score comes from the run's slow trend and from interpolated assay days whose neighbours are in the training folds. The time-ordered score is the realistic one for a new period, and it is still clearly positive at lab scale.
4. **Pilot scale: HPR cannot be predicted** from 29 days (CV R² ≤ 0.00). Pilot MPR is moderately predictable (SVM 0.51 shuffled, RF 0.22 time-ordered), mainly through pH.

### 4.2.3 Number of inputs (GRA prefix sweep)

Models were fitted on the first *k* GRA-ranked inputs (`r2_table.csv`, `mse_table.csv`).

**Table 5.** Best prefix per model on the random test split.

| Sheet | SVM | DT | RF | XGBoost | KNN |
|---|---|---|---|---|---|
| Lab S1, best *k* (R²) | 4 (0.85) | 8 (0.88) | 4 (0.79) | 9 (0.80) | 4 (0.77) |
| Lab S1, all 9 (R²) | 0.59 | 0.81 | 0.77 | 0.80 | 0.70 |
| Lab S2, best *k* (R²) | 7 (0.84) | 10 (0.60) | 8 (0.74) | 9 (0.66) | 7 (0.84) |
| Lab S2, all 10 (R²) | 0.71 | 0.60 | 0.66 | 0.50 | 0.82 |

![R² vs number of inputs, lab S1](results/feature_groups/lab_scale/1st_stage/Combined/r2_vs_feature_count.png)

![R² vs number of inputs, lab S2](results/feature_groups/lab_scale/2nd_stage/Combined/r2_vs_feature_count.png)

![MSE vs number of inputs, lab S1](results/feature_groups/lab_scale/1st_stage/Combined/mse_vs_feature_count.png)

**Reading.**

- In lab stage 1, the first four GRA inputs (H₂ content, pH, sugar removal, COD removal) reach R² 0.77–0.85 with SVM, DT, RF and KNN. Adding the Δ inputs and CO₂ (prefixes 5–9) brings no consistent gain and lowers SVM to 0.50–0.59.
- In lab stage 2, the curve rises when ΔORP and CH₄ content enter (*k* = 6–7: R² 0.84 for SVM and KNN at *k* = 7). Level ORP, the top SHAP input, enters last because GRA ranks it last.
- Because the same 16 test days choose *k*, these "best prefixes" are descriptive, not a validated minimum set.
- A compact model of **gas composition + pH + one organic-load assay per stage** performs as well as the full set.

The production timeline with the predictions on the test days:

![3D production timeline, lab S1](results/feature_groups/lab_scale/1st_stage/Combined/production_timeline_3d.png)

## 4.3 Level inputs versus daily-change inputs

**Table 6.** Best CV R² of the five models (`delta_contribution.csv`).

| Sheet, target | Level | Δ | Level + Δ | Best time-ordered R² (Level) | Δ share of SHAP |
|---|---:|---:|---:|---:|---:|
| Lab S1, production | **0.74** | −0.05 | 0.70 | 0.41 | 7 % |
| Lab S1, daily change in production | −0.06 | **0.33** | 0.28 | −0.05 | 74 % |
| Lab S1, daily change, without H₂ / ΔH₂ | −0.20 | −0.21 | −0.24 | — | — |
| Lab S2, production | **0.80** | 0.03 | 0.79 | 0.59 | 10 % |
| Lab S2, production, without CH₄ / ΔCH₄ | 0.76 | 0.05 | 0.78 | **0.69** (RF) | 8 % |
| Lab S2, daily change in production | −0.12 | 0.09 | −0.16 | −0.11 | 56 % |
| Pilot S2, production | 0.51 | 0.03 | 0.48 | 0.26 | 9 % |

![Level vs Δ inputs, lab stage 1](results/feature_groups/lab_scale/1st_stage/delta_contribution.png)

**Findings.**

1. **Production is explained by Level inputs.** Δ inputs alone score R² ≈ 0, and adding them never raises the score.
2. **The only Δ signal is part of the production formula.** In lab S1, Δ inputs predict the daily change in HPR (R² 0.33) entirely through ΔH₂ content (r = +0.75 with the HPR change). Without it nothing predicts the change.
3. **ΔCO₂, ΔpH1 and ΔORP have |r| ≤ 0.17** with production and with its change, at both stages.
4. **Without the CH₄ share, lab-S2 Level inputs give the best time-ordered score in the study (0.69, RF).** This confirms that ORP, COD removal and pH, the process-state variables, carry the transferable information.

**Why.** A daily difference keeps two days of measurement noise and removes the slowly changing reactor state that production follows. A process change such as a pH step affects production over several days, not as a same-day jump.

## 4.4 Time series: next-day methane forecast

Files: [results/coupled_timeseries/lab_scale/Combined/](results/coupled_timeseries/lab_scale/Combined/).

### 4.4.1 Persistence of MPR

The development-period MPR series is strongly autocorrelated: lag 1 = 0.86, lag 3 = 0.79, lag 7 = 0.53 (`development_mpr_acf.csv`). Methane production changes slowly, so "tomorrow ≈ today" is a strong baseline that any model must beat.

![MPR autocorrelation](results/coupled_timeseries/lab_scale/Combined/development_mpr_acf.png)

### 4.4.2 Model comparison

**Table 7.** Best model per configuration, chosen on forward validation (45 validation days). Test = days 66–80 (15 days). Skill = 1 − MSE / MSE(persistence). `selected_models.csv` holds the best model per configuration; `model_test_metrics.csv` holds all three models.

| Configuration | Model | History (days) | Upstream delay (days) | Inputs | Validation MSE | Test MSE | Test MAE | Test R² | Skill vs persistence |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Persistence** (selected) | — | 1 | — | 1 | **0.0133** | 0.0181 | 0.114 | −0.07 | 0 |
| MPR history | Ridge | 3 | — | 3 | 0.0681 | 0.0164 | 0.103 | 0.03 | +9 % |
| Stage 2 | Ridge | 3 | — | 39 | 0.0871 | 0.0246 | 0.121 | −0.46 | −36 % |
| **Stage 2 + HPR** | Ridge | 3 | 3 | 42 | 0.0804 | **0.0148** | **0.102** | **0.12** | **+18 %** |
| Stage 2 + Process | Ridge | 3 | 2 | 84 | 0.0686 | 0.1520 | 0.346 | −7.99 | −740 % |
| Stage 2 + Both | Ridge | 3 | 2 | 87 | 0.0609 | 0.1596 | 0.354 | −8.45 | −782 % |
| Selected S1 + S2 (S2 ORP, S2 H₂ content) | Ridge | 2 | 2 | 6 | 0.0674 | 0.0167 | 0.105 | 0.01 | +8 % |

RF and XGBoost are worse than Ridge in every configuration (test MSE 0.050–0.105, skill −1.7 to −4.8). With 14–45 training days per fold, the regularised linear model generalises best.

![Test MSE by configuration](results/coupled_timeseries/lab_scale/Combined/test_mse_comparison.png)

![Validation MSE by configuration](results/coupled_timeseries/lab_scale/Combined/validation_mse_comparison.png)

![Forecast timeline: stage 2 with upstream inputs](results/coupled_timeseries/lab_scale/Combined/timeline_stage2_both.png)

![Validation-selected forecast (persistence)](results/coupled_timeseries/lab_scale/Combined/selected_forecast_timeline.png)

### 4.4.3 Value of upstream information

**Table 8.** Test MSE benefit vs the stage-2 configuration (positive = better), with a 95 % block-bootstrap interval (`upstream_benefit.csv`).

| Configuration | Benefit (L/L/d)² | 95 % interval |
|---|---:|---|
| Persistence | +0.0066 | +0.0016 to +0.0131 |
| MPR history | +0.0082 | +0.0065 to +0.0132 |
| **+ HPR** | **+0.0098** | **+0.0069 to +0.0152** |
| + Process | −0.1273 | −0.2077 to −0.0525 |
| + Both | −0.1349 | −0.2239 to −0.0585 |
| Selected S1 + S2 | +0.0080 | +0.0065 to +0.0122 |

![Upstream benefit with uncertainty](results/coupled_timeseries/lab_scale/Combined/upstream_benefit_uncertainty.png)

![Delay selection](results/coupled_timeseries/lab_scale/Combined/delay_validation_mse.png)

**Findings.**

1. **Upstream HPR improves the stage-2 forecast**: the error falls by 40 % against stage 2 alone, and the interval excludes 0. The best delay is 3 days, which is consistent with the effluent residence time between the reactors.
2. **Stage-1 process signals make the forecast ~8× worse.** In the test period (feed-line fault, then pH 5.5), stage-1 sugar removal and HPR collapsed while MPR reached its highest values (§4.5.3). Models trained on days 6–65 extrapolate and forecast about 0.34 L/L/d too low.
3. **Persistence is still selected by validation.** Learned models have only 14 training days in the first fold, which inflates their validation error.
4. The test residuals of the selected forecast show no significant autocorrelation (lag-1 r = −0.34 on only 14 pairs; `test_residual_acf.csv`).
5. The forecast for the next unobserved day (81) is 1.223 L/L/d, the persistence value.

### 4.4.4 What drives the time-series models

**Table 9.** Lag-aware importance rate of each signal for next-day MPR, development days only (`feature_importance_rate.csv`). It combines level Spearman correlation, change correlation and forest importance, each at its best lag.

| Rank | Signal | Stage | Best lag (days) | Level ρ | Importance rate |
|---:|---|---|---:|---:|---:|
| 1 | S2 ORP | 2 | 2 | −0.68 | 10.4 % |
| 2 | S2 H₂ content | 2 | 1 | −0.44 | 6.5 % |
| 3 | S1 Outlet sugar | 1 | 5 | −0.53 | 6.4 % |
| 4 | S2 COD removal | 2 | 2 | +0.69 | 6.3 % |
| 5 | S2 pH | 2 | 0 | +0.50 | 5.8 % |
| 6 | S1 Sugar removal | 1 | 5 | +0.49 | 5.8 % |
| 7 | S1 Outlet COD | 1 | 0 | −0.33 | 5.4 % |
| 8 | S1 CO₂ content | 1 | 0 | −0.58 | 5.0 % |

![Importance rate, next-day MPR](results/coupled_timeseries/lab_scale/Combined/feature_importance_rate.png)

**SHAP of the forecasting models.**

- In the selected S1 + S2 Ridge model, MPR at *t* and *t* − 1 dominate (mean |SHAP| 0.171 and 0.135), followed by S2 ORP at *t* and *t* − 1 (0.048, 0.035) (`selected_shap_importance.csv`).
- In the "+ Both" model, after the MPR history, the strongest inputs are S1 sugar removal and S1 outlet sugar 2–3 days earlier (`coupled_shap_importance.csv`). This is the upstream organic load reaching stage 2 with a delay. It is also exactly the relation that broke in the test period.

![SHAP of the selected forecast model](results/coupled_timeseries/lab_scale/Combined/selected_shap_beeswarm.png)

![Lagged correlation of upstream signals with MPR](results/coupled_timeseries/lab_scale/Combined/lagged_correlation.png)

## 4.5 Sensor design

Full outputs: [results/sensor_design/](results/sensor_design/). Each scale has a monitoring dataset (`sensor_dataset.csv`/`.xlsx`) with every signal per day, its sensor, and whether each value was measured or interpolated.

**Sensor map** ([sensor_catalog.py](hydrogen_gra/sensor_catalog.py)):

| Sensor | Location | Now | Signals |
|---|---|---|---|
| S1 / S2 pH probe, ORP probe | reactor | online | pH, ORP |
| S1 / S2 gas analyser + flow meter | gas line | online | gas shares, biogas rate, **HPR / MPR (outputs)** |
| Feed COD/sugar analyser | stage-1 inlet | lab assay | Inlet sugar, Inlet COD |
| Between-stage COD/sugar analyser | stage-1 outlet = stage-2 inlet | lab assay | S1 Outlet sugar/COD, and with the other analysers the S1 and S2 removal % |
| S2 outlet COD/sugar analyser | stage-2 outlet | lab assay | S2 Outlet sugar/COD |
| Temperature probes, VSS (biomass) | reactors | pilot only | Temperature (online), VSS (lab assay) |

![Production through the lab operating periods](results/sensor_design/lab_scale/operating_periods_timeline.png)

### 4.5.1 A. Can online sensors replace the lab assays?

Ridge and RF soft sensors estimate each COD/sugar assay from same-day online signals. They are tested on an unseen operating period and chronologically, against carrying the last assay forward.

- **Lab: no.** Every soft sensor is worse than the previous lab value (MAE ratio 1.23–6.56).
- **Pilot: not for COD** (ratio ≥ 0.98). A forest beats the previous value for S1 outlet sugar (0.57–0.64), but on only 4–9 test days.

![Soft-sensor performance](results/sensor_design/lab_scale/soft_sensor_performance.png)

### 4.5.2 B. Which values go with high production?

| Target | Signal | Within-period ρ (95 % interval) | Whole-run ρ | Grade |
|---|---|---:|---:|---|
| HPR | **S1 ORP** | −0.41 (−0.60 to −0.12) | −0.38 | Candidate: more negative ORP ↔ more H₂ |
| HPR | **S1 Inlet sugar** / Inlet COD | +0.39 / +0.28 | +0.14 / +0.17 | Candidate: stronger feed ↔ more H₂ |
| HPR | S1 COD removal | +0.32 (+0.05 to +0.50) | +0.53 | Candidate |
| HPR | S1 Outlet sugar / Sugar removal | +0.41 / −0.27 | −0.17 / +0.26 | Holds, opposite to the trend |
| HPR | S1 pH | +0.10 (−0.06 to +0.34) | +0.40 | Weak |
| MPR | **S2 ORP** | −0.24 (−0.53 to −0.06) | −0.80 | Candidate (weak) |
| MPR | HPR (same day) | +0.26 (+0.02 to +0.46) | −0.31 | Holds, opposite to the trend |
| MPR | S2 COD removal, S2 Outlet COD, S2 pH | interval includes 0 | ±0.72–0.86 | **Trend only**: not a setpoint |

Pilot candidates: S1 pH (+0.29) and S1 VSS (+0.64) for HPR; S2 pH (+0.51) and S1 Outlet COD (+0.56) for MPR.

![HPR associations](results/sensor_design/lab_scale/good_range_association_HPR.png)

![Good ranges for HPR](results/sensor_design/lab_scale/good_range_values_HPR.png)

### 4.5.3 C. What did the operating changes do?

| Lab period | HPR (95 % interval) | MPR |
|---|---|---|
| 40 % molasses | 6.66 (6.28–7.01) | 0.93 |
| **60 % molasses, S1 pH ≈ 6** | **8.64** (8.33–9.12) | 0.92 |
| Feed-line fault (3 days) | 2.06 | 1.07 |
| 60 % molasses, S1 pH 5.5 | **1.52** (1.19–1.91) | **1.21** |

- **Best H₂:** 60 % molasses at pH ≈ 6; raising molasses from 40 % to 60 % raised HPR by 15 %.
- **Feed-line fault:** HPR −84 %. The pH change to 5.5 came 3 days later, so the pH effect cannot be separated from the fault.
- **Stage trade-off:** MPR was highest when stage-1 H₂ production collapsed. Unconverted sugar moved on to stage 2.
- **Pilot:** sealing the leaking lids raised measured HPR by 67 %, which is partly measurement recovery. HPR then fell from day 14 under 0.25 ml/L antifoam.

![Operating-change effects](results/sensor_design/lab_scale/operating_change_effects.png)

### 4.5.4 D. Signal importance and sensor priority

H₂/CH₄ content and stage-1 CO₂ content are excluded here because they define production.

| Rank | HPR signal (sensor) | Rate | Rank on measured days | MPR signal (sensor) | Rate |
|---:|---|---:|---:|---|---:|
| 1 | S1 Sugar removal (feed + between-stage analysers) | 19.6 % | 3 | **S2 ORP** (S2 ORP probe) | 18.2 % |
| 2 | S1 Outlet sugar (between-stage analyser) | 14.0 % | 5 | S2 Outlet COD (S2 outlet analyser) | 12.8 % |
| 3 | **S1 ORP** (S1 ORP probe) | 12.2 % | **1** | S2 COD removal | 10.9 % |
| 4 | S1 Inlet sugar (feed analyser) | 12.1 % | 6 | HPR (same day) | 9.6 % |
| 5 | S1 pH | 11.3 % | 2 | S1 pH | 8.9 % |

![HPR sensor-signal importance](results/sensor_design/lab_scale/feature_importance_HPR.png)

**Sensor priority.** A sensor is priority 1 if one of its signals is in the top 3, holds within operating periods, and is not yet online.

| Priority | Lab scale | Pilot scale |
|---|---|---|
| **1. Integrate first** | **Between-stage COD/sugar analyser** (54 % of the HPR and 35 % of the MPR importance rate; cannot be soft-sensed). **Feed analyser** (S1 Inlet sugar holds within periods). | **Between-stage COD/sugar analyser** (44 % HPR / 34 % MPR). **Stage-1 VSS sensor** (ρ = +0.64). |
| 2. Log continuously | S2 ORP probe (MPR #1), S1 ORP probe (HPR #1 on measured days) | S1 and S2 pH probes |
| 3. Verify first | S2 outlet analyser (trend-driven) | Feed analyser, S2 VSS |
| 4. Lower | pH probes, gas analysers + flow meters | ORP and temperature probes, gas analysers |

![Sensor priority](results/sensor_design/lab_scale/sensor_priority.png)

**Lab vs pilot** ([scale_comparison/](results/sensor_design/scale_comparison/)):

- Stage 1 is similar at both scales: H₂ share 38 %, sugar removal ≈ 90 %. The pilot makes half the H₂ per litre (3.40 vs 6.71 L/L/d).
- Stage 2 differs most: COD removal 25 % vs 64 %, CH₄ share 53 % vs 64 %.
- The between-stage analyser as priority 1 carries over between scales; the importance order of shared signals does not (ρ = −0.68 HPR, −0.07 MPR).

![Lab vs pilot signal comparison](results/sensor_design/scale_comparison/scale_signal_comparison.png)

---

# 5. Discussion: what each analysis contributes to the production process

## 5.1 Feature ranking → which variables govern production and must be watched

- **Stage 1 (H₂).** Production follows the **gas composition** (H₂ up, CO₂ down) and the **degree of substrate conversion** (sugar and COD removal).
  - For operation, the H₂/CO₂ ratio from the online gas analyser is the fastest indicator of hydrogenic performance. A falling H₂ share or rising CO₂ share signals a shift away from the H₂-producing pathway before the daily HPR is computed.
  - Sugar removal is the substrate side of the same balance: when it falls, H₂ falls (lab day 66 onward).
- **Stage 2 (CH₄).** Production follows the **redox state (ORP)** and the **COD actually removed**.
  - On the days in the top quarter of MPR, ORP was about −535 mV (median), against −519 mV on the other days. A rising ORP is an early warning of an oxidised, less methanogenic reactor (oxygen ingress, overload or inhibition).
  - COD removal links methane output to the load the reactor receives, i.e. to stage 1.
- **Pilot.** In the young pilot reactors, pH (stage 2) and the organic-load signals (stage 1) lead. During start-up, **pH and buffering** should be the main control variable for stage 2.
- **Method lesson.** Sign-blind Deng GRA ranks the strongest negative indicators (CO₂, ORP) last. A ranking used to choose sensors or control variables must preserve the sign, as SHAP and the sign-aligned GRA do.

## 5.2 Machine learning → a soft sensor for daily production and a compact measurement set

- At lab scale, same-day HPR and MPR can be estimated from the Combined inputs with R² 0.69–0.79 (shuffled CV), and still 0.41–0.53 for a new period of the run (time-ordered CV). A trained RF or XGBoost can therefore act as a **soft sensor for production**: a cross-check of the gas flow meters and a way to fill days when a meter fails.
- The prefix sweep shows that **4 inputs per stage** (gas share, pH, one assay-based removal %) reach the full-set accuracy. A minimal monitoring panel is therefore enough for estimating production.
- The models need the **assay-based removal %**, which is measured only every ~2 days. This is the bottleneck for running such a model online, and it points to the same between-stage analyser as the sensor design.
- At pilot scale no model is reliable yet. Production models must be retrained for each new reactor, and the pilot needs a longer run (≥ 60 days) before ML can support its operation.

## 5.3 Time series → how stage 1 affects stage 2, and with which delay

- **MPR is highly persistent** (lag-1 autocorrelation 0.86). Day-to-day operation can rely on today's value as the forecast, and a model must beat that to be useful.
- **Stage 1 affects stage 2 with a delay of about 2–3 days.** Upstream HPR (delay 3 days) and stage-1 sugar signals (2–5 days) are the useful upstream inputs. This is the hydraulic and biological lag of the effluent moving from the H₂ reactor to the CH₄ reactor. It defines the time window an operator has to react: a disturbance in stage 1 today shows in stage 2 in 2–3 days.
- **A regime change breaks learned cross-stage relations.** When stage 1 failed (feed fault, pH 5.5), unconverted sugar passed to stage 2 and MPR rose to its maximum. The development data had never shown this, so models using stage-1 process signals failed. Cross-stage models must be retrained after each operating change, or trained on runs that include such events.
- **Process trade-off.** Total energy recovery depends on where the substrate is converted. A stage-1 failure is partly compensated by stage 2, so a combined (H₂ + CH₄) energy target, not HPR alone, should guide operation (hypothesis H5).

## 5.4 Combined implication for the experiments

Three independent lines of evidence meet at one measurement point, the **organic load leaving stage 1 and entering stage 2**:

- it is the top-ranked signal for HPR and a top input for MPR (feature ranking, §4.1 and §4.5.4);
- the production models depend on it (machine learning, §4.2);
- it carries the upstream effect into stage 2 with a 2–5-day delay (time series, §4.4.4).

Online sensors cannot replace it (§4.5.1). An **online COD/sugar analyser between the reactors** is therefore the single most useful addition. The existing pH, ORP and gas probes should be logged continuously, because they are the fastest indicators of each stage's state.

# 6. Hypotheses for the next run

Write these down, with their analysis method, before the next run, so the confirmation stays test-blind.

| # | Hypothesis | Test | Evidence here |
|---|---|---|---|
| H1 | An online organic-load analyser between the stages carries information the current sensors lack | Install it alongside daily lab assays; check agreement and whether it improves next-day MPR over persistence | §4.1, §4.4.4, §4.5; priority 1 at both scales |
| H2 | S1 pH 6.0 gives more H₂ than pH 5.5 at 60 % molasses | Alternate ≥ 7-day pH blocks, each repeated | 8.64 vs 1.52 L/L/d, confounded with the feed-line fault |
| H3 | More negative S1 ORP indicates more H₂ | Log ORP continuously; test whether it leads HPR | Within-period ρ −0.41; HPR #1 on measured days |
| H4 | A stronger feed raises H₂ within an operating condition | Feed-concentration steps at constant molasses share and pH | Inlet sugar ρ +0.39 |
| H5 | Low stage-1 conversion raises stage-2 CH₄ (substrate carry-over) | Vary stage-1 conversion; measure the energy balance of both stages | Highest MPR in the low-HPR period; process signals fail in the forecast |
| H6 | More negative S2 ORP indicates more CH₄ | As H3, for stage 2 | SHAP 60 % (§4.1.2); within-period ρ −0.24 |
| H7 | Stage-1 biomass (VSS) tracks H₂ production | Daily VSS plus a candidate online biomass sensor at the pilot | Pilot ρ +0.64 |
| H8 | Silicone antifoam at 0.25 ml/L suppresses H₂ | Alternate antifoam doses with sealed lids | Pilot HPR decline from day 14 |
| H9 | Pilot stage-2 performance is limited by start-up time | Run the pilot ≥ 60 days at constant feed | Pilot S2 COD removal 25 % after 29 days |

For a patent, see [PATENT_GRA_SHAP_VI.md](PATENT_GRA_SHAP_VI.md).

# 7. Limitations

- **One run per scale.** Every operating change happened once, in a fixed order. Lab-vs-pilot differences are not effects of scale alone.
- **Sparse assays.** There are 35 lab and 15 pilot assay days; the others are interpolated straight lines, which favours the assay inputs in shuffled CV and SHAP. Compare the time-ordered CV and `rank_measured_only`.
- **Gas composition is partly the target.** HPR = gas flow × H₂ share. Its SHAP importance is real but not independent; §4.3 and the sensor-design ranking exclude it.
- **Short test sets.** 16 / 6 random test days and 15 forecast test days give wide uncertainty; bootstrap intervals treat 3-day blocks as independent.
- **Short pilot run** (29 days). Its ML scores are not interpretable, and no forecast was possible.
- **Assumed pilot headers.** The stage-1 `CH4` columns are read as H₂; this needs confirmation from the experiment owner.

# 8. Conclusions

1. The **Combined** input set (8–10 inputs per stage: gas shares, pH, ORP, sugar and COD removal, and their daily changes) describes both stages. Level values carry the information; daily changes add none beyond the H₂ formula.
2. **Feature ranking:**
   - lab HPR follows H₂ share (+), sugar removal (+) and CO₂ share (−);
   - lab MPR follows ORP (−) and COD removal (+);
   - pilot MPR follows pH (+).
   Deng GRA misranks negative indicators and should be combined with SHAP.
3. **Machine learning:** RF and XGBoost give the most robust same-day estimates at lab scale (CV R² 0.69 / 0.79; time-ordered 0.41 / 0.53). Four inputs per stage suffice. Pilot data are too short.
4. **Time series:**
   - MPR is highly persistent;
   - upstream HPR with a 3-day delay improves the stage-2 forecast by 40 %;
   - stage-1 process signals fail when the operating regime changes.
   Stage 1 acts on stage 2 with a 2–3-day delay.
5. **For the process:** install an online COD/sugar analyser between the stages, log pH/ORP/gas continuously, and test H1–H9 in a pre-registered next run.

# Appendix. File map

| Folder | Content |
|---|---|
| [results/feature_groups/](results/feature_groups/)`<scale>/<stage>/` | `cross_validation.csv/.png` (five models, shuffled and time-ordered CV), `delta_contribution.csv/.png` (level vs Δ inputs) |
| `…/<stage>/Combined/` | `combined_features.csv` (every input: description, statistics, GRA/SHAP/r ranking), `gra_vs_shap.png`, `gra_ranking.png`, `gra_sensitivity.csv`, `shap_beeswarm.png`, one scatter per input (`variable_*.png`), `r2_table`/`mse_table` and curves per prefix, per-model test scatters, `r2_model_comparison.png`, `production_timeline_3d.png`, prediction CSVs |
| [results/coupled_timeseries/lab_scale/Combined/](results/coupled_timeseries/lab_scale/Combined/) | Next-day MPR forecast: candidates, selected models, test metrics, timelines, delay and autocorrelation diagnostics, bootstrap benefit, importance rate, SHAP, cross-stage correlation |
| [results/sensor_design/](results/sensor_design/)`<scale>/` | Monitoring dataset, soft sensors (A), good ranges (B), operating periods and changes (C), GRA + SHAP importance and sensor priority (D) |
| [results/sensor_design/scale_comparison/](results/sensor_design/scale_comparison/) | Lab vs pilot comparison |
| `results/run_manifest.json` | Source hash, versions, run times and file counts |
