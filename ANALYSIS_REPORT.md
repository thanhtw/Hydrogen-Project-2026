# Hydrogen and methane production in a two-stage anaerobic process: which features matter, how they act, and whether stage 1 predicts stage 2

*Vietnamese translation: [ANALYSIS_REPORT_VI.md](ANALYSIS_REPORT_VI.md). How to run the code: [README.md](README.md). Every number below is produced by `python -m hydrogen_gra.pipeline` and can be traced to the CSV file named next to it.*

## Abstract

Two-stage anaerobic digestion of molasses wastewater was operated at lab scale (2 L + 2 L, 81 days) and pilot scale (60 L + 550 L, 29 days). Stage 1 (S1) produces hydrogen; its output is the hydrogen production rate, HPR. Stage 2 (S2) produces methane; its output is the methane production rate, MPR. Each stage is described by the input features recorded in the workbook: gas composition, pH, oxidation–reduction potential (ORP), sugar and COD removal, and their daily changes (8–10 features per stage).

The study answers three main questions.

**Q1. Which features are most important?** Features were ranked by grey relational analysis (GRA) and by SHAP values of a Random Forest.
- Lab S1 → HPR: H₂ content (61 % of SHAP importance) and sugar removal (21 %).
- Lab S2 → MPR: ORP (60 %) and COD removal (23 %).
- Pilot: COD removal and pH (S1); pH (S2, 71 %).
- GRA ignores the sign of a relation and disagrees with SHAP.

**Q2. How do the features affect each stage's output?**
- Lab S1: HPR rises steeply when the H₂ share climbs from ~30 % to ~40 % (+4.9 L/L/d from the low to the high quartile), and when sugar removal exceeds ~88 % (+1.35 L/L/d).
- Lab S2: MPR is ~0.6 L/L/d higher when ORP is below about −515 mV than above it, and rises when COD removal exceeds ~72 %.
- Level values carry the effect; daily changes add nothing.

**Q3. Can S1 features and S1 output predict S2 output?** Not across operating conditions. Within a stable condition there is a small, real signal.
- Same-day S1 features explain lab MPR in shuffled cross-validation (R² 0.74). A placebo test shows this is shared timing:
  - the operating-period label alone gives 0.74;
  - stage-1 data shifted by a week still give 0.60 on average (p = 0.12).
  - Predicting later days fails (time-ordered R² −0.37 to −0.84). A held-out operating period gets R² +0.27, against +0.62 from stage 2's own features.
- The whole-run relation is negative (r −0.40 for HPR), but this is a **Simpson's paradox**:
  - the periods alone explain 78 % of MPR variance, and the negative sign holds only between periods;
  - **within** periods it is positive (HPR +0.16 to +0.42; positive in 6 of 7 periods).
- Within periods, stage-1 features explain ~30 % of day-to-day MPR (placebo p = 0.005), and stage-1 data from 1–2 days earlier add to stage 2's own features (R² 0.25 → 0.57).
- A period-adjusted Granger-type test finds that HPR leads MPR by 1 day, positively but weakly (ΔR² 1 %, Holm p = 0.026). The reverse direction, the negative control, is not significant.
- Next-day forecasting models (Ridge, Random Forest, XGBoost; 522 configurations, forward validation):
  - stage-1 data alone gives test R² −6.9 to −45;
  - persistence is chosen by validation;
  - upstream HPR helps a stage-2 forecast (−40 % error) only through the one regime shift in the test window.
- When stage-1 pH was lowered, stage 1 passed on five times more sugar and MPR rose 31 %, but stage 2 recovered only 13 % of the lost H₂ energy; total energy halved.
- **How to predict stage 2 instead.** The best predictor 1–3 days ahead is MPR's own recent values plus stage 2's own daily readings (pH, ORP, gas shares; Ridge refitted daily). Over 48–50 rolling forecasts it beats persistence by 16 %, 21 % and 10 %, with an honest 80 % interval; the gain is not yet significant. Adding stage-1 signals makes it worse.

**Forecasting HPR and MPR 1–2 days ahead from the top-ranked features (§6.4).** Rolling forecasts (48 per horizon, lab, preprocessed data) used the top 5 features of days t, t−1, t−2 and t−3 together with the output's own recent values.
- **MPR:** the strong day is **yesterday (t−1)**. Tomorrow's MPR improves by +8 % vs persistence with the SHAP top 5, and by **+14.5 %** with the GRA top 5 (95 % interval +5.5…+21.6 %). For two days ahead, readings from day t−3 help most (+10 %).
  - ORP and pH act within 1 day; COD removal acts after 2–3 days.
- **HPR:** no earlier day adds reliably (best: yesterday, +4 %, within noise). "Tomorrow = today" is as good.
- The output's own past is the most needed input.

These results point to the organic load passed between the reactors as the measurement that deserves the most attention: it is analysed only every ~2 days, yet it is the top-ranked feature of stage 1 and what stage 1 hands to stage 2.

## Main questions and answers

| # | Question | Answer on the current data | Section |
|---|---|---|---|
| Q1 | **Ranking:** which features are most important for S1 output (HPR) and S2 output (MPR)? | **Lab S1:** H₂ content > sugar removal > CO₂ content > COD removal. **Lab S2:** ORP > COD removal. **Pilot S1:** COD removal > pH > sugar removal. **Pilot S2:** pH. Daily-change features rank low everywhere. | [§4](#4-q1-ranking-the-importance-of-the-features) |
| Q2 | **Effect:** how does each feature change the output of S1 and S2 (direction, size, shape)? | S1: more H₂ share, more complete sugar and COD removal → more H₂, with thresholds near 35–40 % H₂ and 88 % sugar removal. S2: more reduced ORP (< −515 mV) and higher COD removal (> 72 %) → more CH₄. Best operating period: 60 % molasses at S1 pH ≈ 6. | [§5](#5-q2-how-the-features-affect-the-output-of-stage-1-and-stage-2) |
| — | How well do the features predict each stage's own output? | Lab: cross-validated R² 0.69 (HPR, RF) and 0.79 (MPR, KNN); 0.41 / 0.53 on later days. Pilot HPR is not predictable (29 days). | [§6](#6-how-well-the-features-predict-each-stages-own-output) |
| — | Can the top-ranked features forecast HPR and MPR 1–2 days ahead, and which earlier day matters? | Only together with the output's own past. **MPR:** yesterday's features (day t−1) are the strongest day (+8 % with the SHAP top 5, +14.5 % with the GRA top 5, significant). ORP/pH act within 1 day; COD removal acts after 2–3 days. **HPR:** no day adds reliably; "tomorrow = today" is as good. Pilot: nothing beats persistence. | [§6.4](#64-forecasting-hpr-and-mpr-12-days-ahead-from-the-top-ranked-features-which-day-matters) |
| Q3 | **S1 → S2:** can S1 features and S1 output predict S2 output? | **Not across operating conditions:** the shuffled R² of 0.74 equals that of the period label alone (placebo p = 0.12); held-out period R² +0.27 vs +0.62 for S2's own features; next-day S1-only forecasts fail (test R² ≤ −6.9). The negative whole-run relation is a between-period effect (Simpson's paradox). **Within a condition**, S1 explains ~30 % of day-to-day MPR, leads it by ~1 day with a positive sign, and adds to S2 data at lags 1–2 (R² 0.25 → 0.57). Lowering S1 pH sent 5× more sugar to S2, but S2 recovered only 13 % of the lost H₂ energy. **To predict MPR**, use its own last days + S2 pH, ORP and gas shares (+16 % next day vs persistence, 80 % interval); stage-1 signals do not help. | [§7](#7-q3-can-stage-1-features-and-stage-1-output-predict-stage-2-output) |
| Q4 | What does this mean for the process; which features deserve the most attention? | Follow the H₂/CO₂ share in S1 and ORP in S2 day by day; the between-stage organic load (S1 outlet sugar, sugar removal) carries the most importance at both scales and is analysed only every ~2 days. | [§8](#8-which-features-deserve-the-most-attention), [§9](#9-discussion-contribution-to-the-production-process) |

**Scope.** Each scale is one run, and every operating change was made once and is confounded with time. The results describe these runs. They are **hypotheses for the next experiment, not causal effects or validated setpoints** ([§11](#11-limitations)).

---

# 1. Introduction

In a two-stage process, stage 1 (acidogenic, pH ≈ 5.5–6) converts sugars to H₂, CO₂ and volatile fatty acids, and stage 2 (methanogenic, pH ≈ 7.3) converts the stage-1 effluent to CH₄. The two stages are linked: whatever stage 1 does not convert flows on to stage 2. Operators read gas composition, pH and ORP online, but the organic load (COD and sugar) comes from lab assays made every two days or less often.

The study therefore asks:

- **Q1.** Which recorded features are most important for each stage's output?
- **Q2.** In which direction and by how much does each feature change the output of stage 1 and stage 2?
- **Q3.** Can the features and the output of stage 1 predict the output of stage 2, on the same day or the next day?
- **Q4.** What do the answers mean for operating the reactors, and which features deserve the most attention?

The workflow follows Wang et al., *Int. J. Hydrogen Energy* 68 (2024) 388–397 (GRA → SHAP → five models over GRA prefixes). It adds cross-validation, effect sizes, a stage-1 → stage-2 analysis, causal time-series forecasting and a feature-focus step.

# 2. Data

## 2.1 Experimental runs

The workbook `Data/Data-v2.xlsx` has one sheet per scale and stage.

| Scale | Reactors | Run analysed | Days per stage after preprocessing | Lab-assay days (COD/sugar) | Random split (seed 42) |
|---|---|---|---:|---:|---|
| Lab | 2 L + 2 L | days 0–80 | 79 | 35 | 63 train / 16 test |
| Pilot | 60 L + 550 L | official run, days 0–28; a failed 5-day start is excluded | 29 | 15 | 23 train / 6 test |

The outputs are HPR (stage 1) and MPR (stage 2), in L of gas per L of reactor per day (L/L/d). The pilot stage-1 sheet labels its gas columns `CH4 conetnt` / `Methane production rate`, but they hold the H₂ share and HPR. The loader renames the headers and leaves the values untouched.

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

## 2.2 Features of each stage

The features are the workbook's own input columns, marked in row 1 of each sheet. Each sheet also holds residual sugar %, residual COD % and ΔpH2_normalization. These are exact transforms of sugar removal % (100 − removal), COD removal % and pH (pH − reference) (|r| = 1.000). So each signal is used once, in its direct form (`reencodings_dropped` in `.analysis/feature_analysis/<scale>/<stage>/analysis.json`).

**Kinds of features.**

- **Level** features are the value on the day.
- **Daily-change (Δ)** features are today minus yesterday, as computed by the operators. ΔpH1 is scaled × 100 on three sheets.

**Sources.**

- Gas shares come from the gas analyzer, pH and ORP from the pH and ORP analyzers. All are read once a day.
- Removal % comes from lab assays of the inlet and outlet: removal = 100 × (inlet − outlet) / inlet.

Full table per stage: `feature_table.csv`, e.g. [lab stage 1](results/feature_analysis/lab_scale/1st_stage/feature_table.csv). "Measured / interpolated days" counts the retained days with a recorded value and with a value filled by interpolation (§2.3).

**Table 1a. Lab stage 1 (H₂ reactor) → HPR: 9 features**

| Col. | Feature | Kind | Unit | Source | Measured / interpolated days | Mean ± SD | Range |
|---|---|---|---|---|---:|---:|---:|
| D | H₂ content | Level | % | Gas analyzer | 79 / 0 | 36.6 ± 9.9 | 16.9 to 55.8 |
| E | ΔH₂ content | Δ | % | Gas analyzer | 79 / 0 | −0.41 ± 3.75 | −14.63 to 11.71 |
| H | CO₂ content | Level | % | Gas analyzer | 79 / 0 | 50.9 ± 8.9 | 32.3 to 69.8 |
| I | ΔCO₂ content | Δ | % | Gas analyzer | 79 / 0 | 0.2 ± 6.7 | −14.8 to 30.1 |
| K | pH | Level | – | pH analyzer | 79 / 0 | 5.89 ± 0.21 | 5.41 to 6.36 |
| M | ΔpH1 | Δ | pH units × 100 | pH analyzer | 79 / 0 | −0.7 ± 16.5 | −62.0 to 73.0 |
| Q | ΔORP | Δ | mV | ORP analyzer | 79 / 0 | 0.0 ± 15.2 | −51.0 to 30.0 |
| W | Sugar removal | Level | % | Laboratory analysis (every ~2 days) | 35 / 44 | 91.9 ± 6.1 | 75.1 to 98.2 |
| AA | COD removal | Level | % | Laboratory analysis (every ~2 days) | 35 / 44 | 11.5 ± 4.9 | 2.3 to 21.4 |

Output HPR on the 79 retained days: 6.24 ± 3.22 L/L/d (0.52–14.55). The level ORP of stage 1 is not marked as a feature on this sheet, only its daily change.

**Table 1b. Lab stage 2 (CH₄ reactor) → MPR: 10 features**

| Col. | Feature | Kind | Unit | Source | Measured / interpolated days | Mean ± SD | Range |
|---|---|---|---|---|---:|---:|---:|
| D | H₂ content | Level | % | Gas analyzer | 79 / 0 | 0.92 ± 0.19 | 0.89 to 2.63 |
| E | ΔH₂ content | Δ | % | Gas analyzer | 76 / 3 | 0.00 ± 0.27 | −1.71 to 1.67 |
| G | CH₄ content | Level | % | Gas analyzer | 79 / 0 | 64.1 ± 4.4 | 44.8 to 72.8 |
| H | ΔCH₄ content | Δ | % | Gas analyzer | 79 / 0 | 0.0 ± 5.0 | −21.0 to 24.7 |
| O | pH | Level | – | pH analyzer | 79 / 0 | 7.33 ± 0.22 | 6.35 to 7.62 |
| Q | ΔpH1 | Δ | pH units × 100 | pH analyzer | 79 / 0 | 0.3 ± 13.0 | −59.0 to 54.0 |
| T | ORP | Level | mV | ORP analyzer | 79 / 0 | −517.6 ± 20.2 | −540.0 to −439.0 |
| U | ΔORP | Δ | mV | ORP analyzer | 79 / 0 | −0.4 ± 7.7 | −35.0 to 40.0 |
| AA | Sugar removal | Level | % | Laboratory analysis (every ~2 days) | 35 / 44 | 80.0 ± 8.3 | 52.4 to 94.1 |
| AE | COD removal | Level | % | Laboratory analysis (every ~2 days) | 35 / 44 | 58.8 ± 19.2 | 14.8 to 89.4 |

Output MPR: 0.81 ± 0.32 L/L/d (0.07–1.44).

**Table 1c. Pilot stage 1 → HPR: 8 features**

| Col. | Feature | Kind | Unit | Source | Measured / interpolated days | Mean ± SD | Range |
|---|---|---|---|---|---:|---:|---:|
| D | H₂ content | Level | % | Gas analyzer | 29 / 0 | 38.3 ± 5.3 | 31.6 to 52.4 |
| E | ΔH₂ content | Δ | % | Gas analyzer | 29 / 0 | −0.60 ± 2.91 | −9.30 to 4.90 |
| H | pH | Level | – | pH analyzer | 29 / 0 | 6.19 ± 0.19 | 5.76 to 6.55 |
| J | ΔpH1 | Δ | pH units × 100 | pH analyzer | 29 / 0 | −17.3 ± 91.2 | −481.0 to 43.0 |
| M | ORP | Level | mV | ORP analyzer | 29 / 0 | −466.4 ± 79.6 | −544.0 to −98.0 |
| N | ΔORP | Δ | mV | ORP analyzer | 29 / 0 | 5.3 ± 109.0 | −402.0 to 400.0 |
| T | Sugar removal | Level | % | Laboratory analysis (every ~2 days) | 15 / 14 | 88.4 ± 3.9 | 71.5 to 91.4 |
| X | COD removal | Level | % | Laboratory analysis (every ~2 days) | 15 / 14 | 17.8 ± 3.0 | 12.8 to 23.0 |

Output HPR: 3.64 ± 1.40 L/L/d (0.72–6.34).

**Table 1d. Pilot stage 2 → MPR: 8 features**

| Col. | Feature | Kind | Unit | Source | Measured / interpolated days | Mean ± SD | Range |
|---|---|---|---|---|---:|---:|---:|
| D | CH₄ content | Level | % | Gas analyzer | 29 / 0 | 50.3 ± 6.2 | 30.0 to 59.7 |
| E | ΔCH₄ content | Δ | % | Gas analyzer | 29 / 0 | 0.04 ± 4.97 | −20.97 to 9.40 |
| H | pH | Level | – | pH analyzer | 29 / 0 | 7.08 ± 0.28 | 6.30 to 7.34 |
| I | ΔpH1 | Δ | pH units | pH analyzer | 29 / 0 | 0.03 ± 0.11 | −0.38 to 0.24 |
| K | ORP | Level | mV | ORP analyzer | 29 / 0 | −494.0 ± 14.3 | −522.0 to −458.0 |
| L | ΔORP | Δ | mV | ORP analyzer | 29 / 0 | −3.7 ± 21.3 | −94.0 to 26.0 |
| R | Sugar removal | Level | % | Laboratory analysis (every ~2 days) | 15 / 14 | 44.4 ± 13.7 | 22.7 to 77.4 |
| V | COD removal | Level | % | Laboratory analysis (every ~2 days) | 15 / 14 | 24.1 ± 10.6 | 5.1 to 41.5 |

Output MPR: 0.57 ± 0.24 L/L/d (0.11–0.87).

**Observations.**

- Stage 1 is acidogenic at both scales: pH 5.9–6.2, H₂ share 37–38 %, sugar removal ≈ 90 %. Its COD removal is low (12–18 %) because sugar becomes soluble fatty acids rather than leaving the liquid.
- Stage 2 removes most of the remaining COD at lab scale (59 %) but little at pilot scale (24 %).
- At lab scale, 44 of 79 assay values per stage are interpolated, and 14 of 29 at pilot scale. Gas, pH and ORP are measured every day.

## 2.3 Preprocessing and missing data

Every recorded value is used as recorded. Operator remarks such as `排氣管線未接，數據缺失` (lab day 58) do not change or drop any value. Empty cells are filled as in the example paper (Wang et al., 2024, §2.1):

- **Method:** pandas linear `interpolate()` along cultivation time, inside each run. Runs are never joined.
- **Features:** filled in pandas' default forward direction. This mainly affects the lab assays.
- **Output:** filled only between two measured days, never extrapolated. No production value is missing.
- **Dropped:** rows still incomplete after filling, i.e. lab days 0–1, before the first assay.

Code: [hydrogen_gra/preprocessing.py](hydrogen_gra/preprocessing.py).

# 3. Methods

## 3.1 Ranking (Q1)

1. **Grey relational analysis (Deng GRA).** Each feature and the output are min–max scaled and divided by their mean. The grey relational coefficient uses ξ = 0.5, and the grade is the mean coefficient. GRA is computed **on the training rows only**, because its order decides which feature prefixes the test rows will score. A min–max-only variant is the sensitivity check (`gra_sensitivity.csv`).
2. **SHAP.** A Random Forest (100 trees, seed 42) is fitted on the 80 % training rows with all features of the stage. TreeSHAP values are converted back to L/L/d, and their reconstruction of the predictions is verified (error < 10⁻⁶). Importance is the mean |SHAP| over all retained days, also given as a share of the total.
3. **Correlation.** Pearson r and Spearman ρ with the output give the direction, which GRA does not.

## 3.2 Effect of each feature (Q2)

1. **Effect size.** The mean SHAP value on days when the feature is in its top quartile, minus the mean SHAP value on days in its bottom quartile, in L/L/d. It answers: "moving this feature from a low to a high value, how much does the model's predicted output change, other features held at their observed values?" A positive value means the feature raises the output.
2. **Shape.** SHAP dependence plots (`shap_dependence.png`) show the SHAP value against the feature value for the top four features, with a running mean.
3. **Raw relation.** Scatter plots of each measured feature against the output, with a linear fit (`variable_*.png`).
4. **Level vs Δ.** Each set (level, Δ, both) is scored with the five models for the output and for its daily change.
5. **Operating values.** Production per operating period, and within-period associations (§3.6).

## 3.3 Machine-learning models for each stage's own output

Five regressors are used, as in the example paper. Features and output are MinMax-scaled, with the scalers fitted on training rows only.

| Model | Setting |
|---|---|
| SVM | scikit-learn `SVR`, RBF kernel, C = 1, ε = 0.1 (defaults) |
| DT | `DecisionTreeRegressor`, unpruned, seed 42 |
| RF | `RandomForestRegressor`, 100 trees, seed 42 |
| XGBoost | `XGBRegressor`, 100 trees, depth 6, learning rate 0.3 |
| KNN | `KNeighborsRegressor`, k = 5, uniform weights |

**Validation schemes.**

- **Paper-style split:** random 80/20 split; models on the first *k* GRA-ranked features, *k* = 1 … all.
- **Repeated shuffled CV:** 10 × 5-fold with all features; scalers fitted inside each fold.
- **Time-ordered CV:** 5 contiguous blocks of days. Each block is predicted from the others, so an interpolated assay day cannot be predicted from its own neighbours. It is the stricter estimate for a new period of the run.

## 3.4 Stage 1 → stage 2 on the same day and with a lag (Q3)

For each scale, the stage-1 row of day *t* − *lag* (lag = 0, 1, 2, 3 days, same run) is placed next to the stage-2 MPR of day *t* ([cross_stage.py](hydrogen_gra/cross_stage.py)).

**Input sets.**

| Input set | Features |
|---|---|
| **S1 HPR** | stage-1 output only |
| **S1 features** | stage-1 features only |
| **S1 features + HPR** | both: the direct test of Q3 |
| **S2 features** | stage-2 features of day *t*: the reference, i.e. what S2's own state explains |
| **S2 + S1** | stage-2 features plus all stage-1 information |

**Scoring.**

- The same five models are scored by 5 × 5-fold shuffled CV and by time-ordered 5-fold CV.
- All sets of a lag use the same aligned days (79 / 78 / 77 / 76 lab days; 29–26 pilot days).
- A Random Forest with S1 features + HPR at lag 0 is explained by SHAP.
- Pearson r of every stage-1 signal with MPR is listed for each lag.

**Is the link real, or a shared operating schedule?** Both reactors passed through the same operating periods (§2.1), so six further tests separate a stage-1 → stage-2 signal from period effects ([cross_stage_tests.py](hydrogen_gra/cross_stage_tests.py)). Each period is assigned by the stage-2 day.

1. **Decomposition.** Every stage-1 signal is correlated with MPR in three ways: over the whole run; within periods (each period's mean removed from both series); and between the period means. η² is the share of MPR variance explained by the periods alone.
2. **Placebo shift.** The shuffled-CV R² of the RF (S1 features + HPR, lag 0) is compared with:
   - the same model fed stage-1 rows **circularly shifted** by ≥ 7 days, which keeps trends and autocorrelation but breaks the day pairing;
   - the period label alone;
   - the day number alone.
3. **Leave-one-period-out.** Train on all other periods, predict the held-out period (Ridge α = 10 and RF); pooled R² and MAE per period. The baseline is the mean MPR of the other periods.
4. **Within-period prediction.** CV R² (Ridge, 5 × 5-fold) of period-demeaned MPR from period-demeaned inputs. The placebo rolls the stage-1 rows inside each period (200 draws).
5. **Granger-type tests.** Nested OLS F-test: MPR(*t* + 1) on MPR(*t*), MPR(*t* − 1) ± a stage-1 signal *L* = 1–5 days before the target day, with and without period dummies.
   - Holm correction over the five leads.
   - **Negative control:** the reverse direction MPR → next-day HPR, which is physically impossible in a feed-forward process.
6. **Substrate and energy per period.** Stage-1 outlet sugar and COD (measured days) and energy from both stages (LHV 10.8 kJ/L H₂, 35.8 kJ/L CH₄).

## 3.5 Time-series forecasting of next-day MPR (Q3)

This is the strict, causal version of Q3. At the end of day *t*, forecast MPR on day *t* + 1, using only information available by day *t* (lab scale; the 29-day pilot run is too short) ([coupled_data.py](hydrogen_gra/coupled_data.py), [coupled_evaluation.py](hydrogen_gra/coupled_evaluation.py)).

### 3.5.1 How the inputs are built

- **Samples.** One sample per decision day *t* with a measured MPR on day *t* + 1: 75 samples (target days 6–80).
- **History *h*.** The number of past days of each signal used: *h* = 1 uses day *t* only; *h* = 3 uses *t*, *t* − 1, *t* − 2.
- **Upstream delay *d*.** Stage-1 signals are taken from days *t* − *d* … *t* − *d* − *h* + 1, *d* = 0–3. Stage-1 effluent needs time to reach and act on stage 2, so the delay is selected, not assumed.
- **No look-ahead.** Laboratory analyses are carried forward from their last measurement, not interpolated, because interpolation would use a future analysis. Each analysis gets an "age" feature (days since it was measured). Daily-change features are never carried forward.
- **Input blocks.**
  - MPR history: MPR(*t*), MPR(*t* − 1), …;
  - stage-2 features at *t* … *t* − *h* + 1;
  - upstream HPR;
  - upstream stage-1 features plus stage-1 outlet COD and sugar.

### 3.5.2 Configurations (which blocks a model may use)

| Configuration | Blocks | Question it answers |
|---|---|---|
| **S1: HPR only** | upstream HPR | Can stage-1 output alone forecast tomorrow's MPR? |
| **S1: features only** | upstream stage-1 features | Can stage-1 features alone? |
| **S1: features + HPR** | both stage-1 blocks | Can everything from stage 1? |
| Persistence | MPR(*t*) | Baseline: tomorrow = today |
| MPR history | MPR(*t*), …, MPR(*t* − *h* + 1) | Does MPR's own past help? |
| Stage 2 | MPR history + stage-2 features | What stage 2 knows about itself |
| Stage 2 + HPR | + upstream HPR | Does stage-1 output **add** to stage 2? |
| Stage 2 + Process | + upstream stage-1 features | Do stage-1 features add? |
| Stage 2 + Both | + both stage-1 blocks | Does all of stage 1 add? |
| Selected S1 + S2 | top *k* (1–8) signals of a lag-aware importance rate, computed inside each training fold | Does a small chosen set work better? |

### 3.5.3 Forecasting models

All learned models standardise inputs (and the target) with statistics of the training days. Missing values are replaced by the training median.

1. **Persistence:** MPR̂(*t* + 1) = MPR(*t*). No parameters. Because MPR changes slowly (lag-1 autocorrelation 0.86), it is the benchmark that every model must beat. Skill = 1 − MSE(model) / MSE(persistence).
2. **Ridge regression** (α = 10): a linear model, MPR̂ = β₀ + Σ βⱼ zⱼ, where zⱼ are the standardised inputs. The coefficients minimise Σ(y − ŷ)² + α Σ βⱼ².
   - The penalty shrinks the coefficients towards 0. This is necessary here: up to 87 strongly correlated lagged inputs face only 14–60 training days.
   - Each βⱼ reads as "L/L/d change in tomorrow's MPR per 1 SD of input *j*".
   - Ridge can extrapolate linearly beyond the training range.
3. **Random Forest** (80 trees, depth ≤ 3, ≥ 3 days per leaf): averages shallow regression trees, so it captures thresholds and interactions. Its prediction is an average of training-day values, so it **cannot forecast outside the range seen in training**.
4. **XGBoost** (60 boosted trees, depth 2, learning rate 0.05, L2 penalty λ = 5): adds small trees that each correct the previous residuals. The settings are deliberately conservative for a short series, and it has the same range limit as RF.

### 3.5.4 Selection and testing

- **Split.** The first 60 samples (target days 6–65) are the development period; the last 15 (days 66–80) are the untouched test period.
- **Forward validation.** Inside the development period an expanding window is used (`TimeSeriesSplit`, 3 folds, 1-day gap): train on days up to a point, validate on the following block, then extend. This gives 45 validation forecasts in total.
- **Grid.** History *h* ∈ {1, 2, 3} × delay *d* ∈ {0–3} × top-*k* ∈ {1–8} × three models = **522 candidates**.
- **Selection.** For each configuration, the candidate with the lowest pooled validation MSE is chosen. It is refitted on all 60 development days and scored **once** on the 15 test days. The overall choice is the configuration with the lowest validation MSE.
- **Uncertainty.** The test-error difference to the stage-2 configuration gets a 95 % interval from a 3-day moving-block bootstrap (1000 repeats).

### 3.5.5 Rolling-origin forecasts of stage-2 output (§7.6)

The 15-day test above covers a single regime. To judge how MPR can be predicted in practice, a **rolling-origin** evaluation was run over most of the run ([stage2_prediction.py](hydrogen_gra/stage2_prediction.py)).
- At the end of each day *t* from day 30 on (pilot: day 12), every model is refitted on the days whose target is already known. It forecasts MPR at *t* + 1, *t* + 2 and *t* + 3.
- Only **online** signals known on day *t* are used. Input sets combine MPR's last three days (AR) with stage-2 daily readings, stage-1 signals, or stage-1 deviations from their trailing 7-day mean.
- Ridge (α = 10) is used for every set, and a Random Forest for AR + S2. Skill is measured against persistence, with a 3-day moving-block bootstrap interval.
- An 80 % prediction interval comes from each model's own earlier errors.
- The relationship of every signal with MPR is reported whole-run and within operating periods, on measured days only.

## 3.6 Feature focus

Every recorded variable, including unmarked ones such as inlet/outlet COD and stage-1 ORP, is listed with where its value comes from and how often it is available. Four analyses follow:

- **A.** Can the daily readings stand in for each COD/sugar analysis?
- **B.** Whole-run vs within-period Spearman associations, with a 3-day block-bootstrap interval.
- **C.** Production per operating period.
- **D.** Sign-aligned GRA + SHAP importance rate, rolled up into a focus list.

---

# 4. Q1: Ranking the importance of the features

**Table 2.** Ranking per stage, sorted by SHAP. GRA grade on training rows; Pearson r on all retained days (`feature_table.csv`).

### 4.1 Lab stage 1 → HPR

| Feature | GRA grade (rank) | Mean \|SHAP\| L/L/d (share) | SHAP rank | Pearson r |
|---|---:|---:|---:|---:|
| H₂ content | 0.885 (1) | 1.82 (61 %) | 1 | 0.79 |
| Sugar removal | 0.828 (3) | 0.621 (21 %) | 2 | 0.46 |
| CO₂ content | 0.678 (9) | 0.236 (8 %) | 3 | −0.55 |
| COD removal | 0.818 (4) | 0.150 (5 %) | 4 | 0.65 |
| ΔORP | 0.759 (7) | 0.063 (2 %) | 5 | −0.05 |
| ΔH₂ content | 0.780 (5) | 0.032 (1 %) | 6 | 0.10 |
| pH | 0.836 (2) | 0.026 (1 %) | 7 | 0.55 |
| ΔpH1 | 0.775 (6) | 0.024 (1 %) | 8 | 0.09 |
| ΔCO₂ content | 0.742 (8) | 0.015 (1 %) | 9 | −0.08 |

![GRA vs SHAP, lab stage 1](results/feature_analysis/lab_scale/1st_stage/gra_vs_shap.png)

### 4.2 Lab stage 2 → MPR

| Feature | GRA grade (rank) | Mean \|SHAP\| L/L/d (share) | SHAP rank | Pearson r |
|---|---:|---:|---:|---:|
| ORP | 0.955 (10) | 0.224 (60 %) | 1 | −0.75 |
| COD removal | 0.992 (1) | 0.085 (23 %) | 2 | 0.85 |
| ΔORP | 0.984 (6) | 0.020 (5 %) | 3 | 0.11 |
| H₂ content | 0.957 (9) | 0.009 (2 %) | 4 | 0.00 |
| pH | 0.989 (2) | 0.007 (2 %) | 5 | 0.65 |
| CH₄ content | 0.981 (7) | 0.006 (2 %) | 6 | −0.23 |
| ΔCH₄ content | 0.984 (4) | 0.006 (2 %) | 7 | −0.02 |
| ΔH₂ content | 0.984 (3) | 0.006 (2 %) | 8 | 0.09 |
| Sugar removal | 0.980 (8) | 0.004 (1 %) | 9 | −0.15 |
| ΔpH1 | 0.984 (5) | 0.004 (1 %) | 10 | −0.12 |

![GRA vs SHAP, lab stage 2](results/feature_analysis/lab_scale/2nd_stage/gra_vs_shap.png)

### 4.3 Pilot stage 1 → HPR and pilot stage 2 → MPR

| Pilot S1 feature | SHAP share | r | | Pilot S2 feature | SHAP share | r |
|---|---:|---:|---|---|---:|---:|
| COD removal | 33 % | 0.48 | | pH | 71 % | 0.76 |
| pH | 26 % | 0.37 | | ΔCH₄ content | 7 % | 0.12 |
| Sugar removal | 13 % | 0.35 | | ΔORP | 6 % | 0.31 |
| ΔH₂ content | 10 % | 0.03 | | ORP | 5 % | −0.29 |
| H₂ content | 8 % | 0.12 | | Sugar removal | 4 % | 0.32 |
| ΔORP | 5 % | −0.07 | | COD removal | 3 % | 0.60 |
| ORP | 3 % | −0.12 | | CH₄ content | 2 % | 0.57 |
| ΔpH1 | 2 % | 0.41 | | ΔpH1 | 2 % | −0.09 |

![GRA vs SHAP, pilot stage 1](results/feature_analysis/pilot_scale/1st_stage/gra_vs_shap.png)

The pilot S1 model does not generalise (§6), so its ranking is only indicative. Pilot S2 MPR is dominated by pH as the young methanogenic reactor recovered its buffering.

### 4.4 Agreement between ranking methods

| Sheet | Spearman ρ, GRA rank vs SHAP rank | Spearman ρ, GRA (min–max + mean) vs GRA (min–max) | Ranked last by GRA despite \|r\| > 0.5 |
|---|---:|---:|---|
| Lab S1 | 0.40 | 0.60 | CO₂ content (r = −0.55) |
| Lab S2 | −0.13 | 0.53 | ORP (r = −0.75) |
| Pilot S1 | −0.02 | 0.24 | — |
| Pilot S2 | 0.17 | 0.90 | — |

Two properties of Deng GRA explain the disagreement:

1. **GRA is sign-blind.** A strongly negative relation is scored as dissimilar. The clearest negative signals, CO₂ (S1) and ORP (S2), are ranked last.
2. **Mean scaling compresses the grades.** All ten lab-S2 grades lie between 0.955 and 0.992, so the GRA order there is nearly arbitrary.

**Answer to Q1.**

- **Lab S1:** HPR is governed by the H₂ share of the biogas and by how completely sugar is converted (together 82 % of the importance), then CO₂ share and COD removal.
- **Lab S2:** MPR is governed by ORP and COD removal (83 %).
- **Pilot:** organic load and pH lead.
- **Daily-change features** rank low at every stage.
- **Method:** rankings for decisions use SHAP plus signed correlation; GRA is used only after aligning its sign (§8).

# 5. Q2: How the features affect the output of stage 1 and stage 2

## 5.1 Effect sizes

**Table 3.** Effect of each important feature: mean SHAP in the feature's top quartile minus its bottom quartile, in L/L/d of the stage's output (`feature_table.csv`, column `effect_low_to_high_quartile_L_per_L_per_day`). The shape is read from `shap_dependence.png`.

| Stage | Feature | Effect low → high (L/L/d) | Direction | Shape of the effect |
|---|---|---:|---|---|
| Lab S1 → HPR | H₂ content | **+4.93** | raises HPR | S-shaped: flat below ~30 %, steep rise between 30 % and 40 %, plateau above ~40 % |
| | Sugar removal | **+1.35** | raises HPR | Step at ~88 %: below it −1.3 L/L/d, above it +0.2 to +0.7 |
| | COD removal | +0.46 | raises HPR | Gradual rise, steeper above ~17 % |
| | CO₂ content | +0.38 | non-monotonic | Small: slightly negative below 50 %, peak at 52–57 %, then flat. The negative raw correlation (r = −0.55) arises because H₂ and CO₂ share the biogas: once H₂ share is known, CO₂ adds little |
| | ΔORP | −0.17 | small | — |
| | pH | −0.01 | none given the others | pH correlates with HPR (r = 0.55) but its information is already in the gas and assay features |
| Lab S2 → MPR | ORP | **−0.59** | more negative ORP raises MPR | Threshold at ~−515 mV: below it +0.15 to +0.2, above it −0.4 L/L/d |
| | COD removal | **+0.18** | raises MPR | Flat up to ~72 %, then a step to +0.2 |
| | ΔORP | +0.03 | small | — |
| | pH | +0.02 | small given ORP and COD | — |
| Pilot S1 → HPR | COD removal | +0.89 | raises HPR | Rise above ~19 % |
| | pH | +0.66 | raises HPR | Step at pH ≈ 6.1: below −0.4, above +0.2 to +0.3 |
| Pilot S2 → MPR | pH | +0.42 | raises MPR | Higher pH (recovery towards 7.3) goes with more CH₄ |

![Effect of the top features, lab stage 1](results/feature_analysis/lab_scale/1st_stage/shap_dependence.png)

![Effect of the top features, lab stage 2](results/feature_analysis/lab_scale/2nd_stage/shap_dependence.png)

![Effect of the top features, pilot stage 1](results/feature_analysis/pilot_scale/1st_stage/shap_dependence.png)

![SHAP beeswarm, lab stage 1](results/feature_analysis/lab_scale/1st_stage/shap_beeswarm.png)

![SHAP beeswarm, lab stage 2](results/feature_analysis/lab_scale/2nd_stage/shap_beeswarm.png)

**Interpretation.**

- **Stage 1.** Hydrogen output switches between a low and a high state.
  - The high state has an H₂ share above ~40 % and sugar removal above ~88 %.
  - H₂ share is partly the output's own formula (HPR = biogas flow × H₂ share ÷ volume). It is therefore the most direct online indicator, not an independent cause.
  - Sugar and COD removal are the substrate side: when conversion drops, H₂ drops.
- **Stage 2.** Methane output switches with the redox state.
  - Below about −515 mV the reactor is reduced enough for methanogens, and MPR is ~0.6 L/L/d higher than above it.
  - COD removal above ~72 % marks days when stage 2 converted most of its load to CH₄.

## 5.2 Level values versus daily changes

**Table 4.** Best CV R² of the five models (`delta_contribution.csv`).

| Sheet, target | Level | Δ | Level + Δ | Δ share of SHAP |
|---|---:|---:|---:|---:|
| Lab S1, production | **0.74** | −0.05 | 0.70 | 7 % |
| Lab S1, daily change in production | −0.06 | **0.33** | 0.28 | 74 % |
| Lab S1, daily change, without H₂ / ΔH₂ | −0.20 | −0.21 | −0.24 | — |
| Lab S2, production | **0.80** | 0.03 | 0.79 | 10 % |
| Lab S2, production, without CH₄ / ΔCH₄ | 0.76 | 0.05 | 0.78 | 8 % |
| Pilot S2, production | 0.51 | 0.03 | 0.48 | 9 % |

![Level vs Δ features, lab stage 1](results/feature_analysis/lab_scale/1st_stage/delta_contribution.png)

**Findings.**

- Production follows the **level** of the features.
- Daily changes alone give R² ≈ 0. Their only signal, ΔH₂ → change in HPR (r = +0.75), is part of the HPR formula.
- A daily difference keeps two days of noise and removes the slowly changing reactor state that production follows.

## 5.3 Operating values that go with high output

**Production per lab operating period** (`operating_change_effects.csv`):

| Lab period | HPR (95 % interval) | MPR |
|---|---|---|
| 40 % molasses | 6.66 (6.28–7.01) | 0.93 |
| **60 % molasses, S1 pH ≈ 6** | **8.64** (8.33–9.12) | 0.92 |
| Feed-line fault (3 days) | 2.06 | 1.07 |
| 60 % molasses, S1 pH 5.5 | **1.52** (1.19–1.91) | **1.21** |

![Production through the lab operating periods](results/feature_focus/lab_scale/operating_periods_timeline.png)

**Within-period associations** (after removing each period's mean; 95 % block-bootstrap interval):

| Output | Signal | Within-period ρ (95 % interval) | Whole-run ρ | Grade |
|---|---|---:|---:|---|
| HPR | **S1 ORP** | −0.41 (−0.60 to −0.12) | −0.38 | more negative ORP ↔ more H₂ |
| HPR | **S1 Inlet sugar** / Inlet COD | +0.39 / +0.28 | +0.14 / +0.17 | stronger feed ↔ more H₂ |
| HPR | S1 COD removal | +0.32 (+0.05 to +0.50) | +0.53 | holds |
| MPR | **S2 ORP** | −0.24 (−0.53 to −0.06) | −0.80 | holds (weak) |
| MPR | HPR (same day) | +0.26 (+0.02 to +0.46) | −0.31 | holds, opposite to the trend |
| MPR | S2 COD removal, S2 Outlet COD, S2 pH | interval includes 0 | ±0.72–0.86 | **trend only** |

![Associations with HPR](results/feature_focus/lab_scale/good_range_association_HPR.png)

**Answer to Q2.**

- **Stage 1:** HPR increases with H₂ share (threshold ~35–40 %), sugar removal (~88 %), COD removal and a more negative S1 ORP.
  - The best period was 60 % molasses at pH ≈ 6 (8.64 L/L/d); raising molasses from 40 % to 60 % added 15 %.
  - After the feed-line fault and the switch to pH 5.5, HPR fell by 84 %. The two causes cannot be separated.
- **Stage 2:** MPR increases with a more reduced ORP (below ~−515 mV) and with COD removal above ~72 %.
- Daily changes have no same-day effect.

# 6. How well the features predict each stage's own output

### 6.1 Random test split (all features)

**Table 5.** Test-set metrics, 16 lab / 6 pilot test days (`all_feature_model_metrics.csv`). MSE in (L/L/d)².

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

![Predicted vs measured, lab S2, KNN](results/feature_analysis/lab_scale/2nd_stage/KNN_predicted_vs_measured.png)

### 6.2 Cross-validation (all features)

**Table 6.** `cross_validation.csv`. Shuffled CV is the mean ± SD of 10 × 5-fold.

| Sheet | SVM | DT | RF | XGBoost | KNN |
|---|---|---|---|---|---|
| Lab S1, shuffled | 0.63 ± 0.03 | 0.58 ± 0.13 | **0.69 ± 0.04** | 0.69 ± 0.06 | 0.63 ± 0.04 |
| Lab S1, time-ordered | 0.05 | 0.25 | 0.30 | **0.41** | 0.00 |
| Lab S2, shuffled | 0.75 ± 0.01 | 0.66 ± 0.05 | 0.79 ± 0.02 | 0.77 ± 0.02 | **0.79 ± 0.02** |
| Lab S2, time-ordered | 0.33 | 0.09 | **0.53** | 0.32 | 0.47 |
| Pilot S1, shuffled | −0.10 | −0.84 | −0.07 | −0.57 | 0.00 |
| Pilot S1, time-ordered | −0.49 | −0.82 | −0.19 | −0.73 | −0.25 |
| Pilot S2, shuffled | **0.51** | −0.01 | 0.32 | 0.04 | 0.18 |
| Pilot S2, time-ordered | −0.03 | −0.72 | **0.22** | −0.12 | −0.24 |

![Cross-validated R², lab stage 1](results/feature_analysis/lab_scale/1st_stage/cross_validation.png)

![Cross-validated R², lab stage 2](results/feature_analysis/lab_scale/2nd_stage/cross_validation.png)

### 6.3 Number of features (GRA prefix sweep)

| Sheet | SVM | DT | RF | XGBoost | KNN |
|---|---|---|---|---|---|
| Lab S1, best *k* (R²) | 4 (0.85) | 8 (0.88) | 4 (0.79) | 9 (0.80) | 4 (0.77) |
| Lab S2, best *k* (R²) | 7 (0.84) | 10 (0.60) | 8 (0.74) | 9 (0.66) | 7 (0.84) |

![R² vs number of features, lab S1](results/feature_analysis/lab_scale/1st_stage/r2_vs_feature_count.png)

**Findings.**

- **Lab scale:** the features explain each stage's own output well (CV R² 0.69 / 0.79). The time-ordered score (0.41 / 0.53) is lower because part of the shuffled score comes from the run's slow trend and from interpolated assay neighbours.
- **Best models:** tree ensembles (RF, XGBoost) are the most robust.
- **Number of features:** four per stage (gas share, pH, one assay-based removal) reach the full-set accuracy.
- **Pilot HPR** is not predictable from 29 days. A single 6-day split cannot be interpreted.

## 6.4 Forecasting HPR and MPR 1–2 days ahead from the top-ranked features: which day matters?

§6.1–6.3 estimate the output of the **same** day. In operation the aim is to forecast the output **tomorrow (t + 1) or the day after (t + 2)** from the most important features, and to know **which earlier day** of those features carries the signal. This section tests that for both stages.

**Method** (`ranked_forecast.py`, results in [results/ranked_forecast/](results/ranked_forecast/)).

1. **Data.** The days come from the project's preprocessing step (§2.3): missing cells are filled by within-run linear interpolation, the same as for every other analysis. Days before the first assay are dropped.
2. **Inputs.** The 5 highest-ranked features of each stage by mean |SHAP| (the Q1 ranking, §4), each on day t, t−1, t−2 and t−3, plus the stage's own output on day t, t−1, t−2 ("own output").
   - Lab S1: H₂ content, sugar removal, CO₂ content, COD removal, ΔORP.
   - Lab S2: ORP, COD removal, ΔORP, H₂ content, pH.
   - The GRA top 5 is run as a check.
3. **Rolling-origin forecasts.**
   - At the end of each day t, a Ridge model (α = 10, standardised inputs) is refitted on the days whose target is already known. It forecasts the output on day t + 1 and t + 2.
   - This gives 48 (1 day) and 47 (2 days) lab forecasts on days 33–80 across five operating periods, and 16 / 15 at pilot scale.
   - Each model predicts the **change** from today and adds it to today's output. The model is therefore pulled towards "output stays the same" (persistence), not towards the run mean.
4. **Skill.** Skill = 1 − MSE / MSE(persistence): > 0 means better than assuming tomorrow equals today. The 95 % interval comes from a 3-day moving-block bootstrap.
5. **Which day matters.** Three views:
   - (a) **one day at a time:** own output + the top features of only day t, only t−1, only t−2 or only t−3;
   - (b) **a growing window:** days t…t−1, t…t−2, t…t−3;
   - (c) **removal:** each day removed from the full model (days t…t−3), and the change in error recorded.
   - The lagged r between each feature on day t − k and the output on day t + H (gap = H + k) is reported over the whole run and within operating periods. Ridge weights show the direction of each feature on each day.

![Which day of the top-ranked features helps most (all scales)](results/ranked_forecast/strongest_day_summary.png)

*Table 6.4a. Lab scale, skill vs persistence (%) of the top-5 SHAP features by day (95 % interval in brackets). Own output = the stage's own output on days t, t−1, t−2.*

| Inputs | HPR, 1 day | HPR, 2 days | MPR, 1 day | MPR, 2 days |
|---|---:|---:|---:|---:|
| Own output only | −6 | −23 | **+4** (+1…+8) | 0 |
| + features of day t | −4 | −12 | +5 | +6 |
| + features of day t−1 | **+4** (−27…+17) | −1 | **+8** (0…+13) | +7 |
| + features of day t−2 | +2 | **+5** (−123…+20) | +8 | +5 |
| + features of day t−3 | −3 | −27 | +4 | **+10** (−1…+18) |
| + days t…t−1 | −1 | −5 | +1 | +4 |
| + days t…t−3 (full) | −22 | −19 | −2 | −2 |
| Features t…t−3, no own output | −67 | −113 | −13 | −19 |
| Persistence, MAE (L/L/d) | 0.56 | 0.80 | 0.097 | 0.116 |

![Lab S1: which day of the top features helps forecast HPR](results/ranked_forecast/lab_scale/1st_stage/day_importance.png)

**HPR (lab stage 1): no earlier day adds reliably; HPR's own value carries the forecast.**

- **Best single day: yesterday (t−1) for 1 day ahead (+4 %), day t−2 for 2 days ahead (+5 %).** Both intervals include 0. Today's features (day t) make the forecast slightly worse (−4 %, −12 %).
- **More days make it worse.** The full model (days t…t−3) loses to persistence (−22 %, −19 %), and removing any one day improves it. With 48 forecasts the extra inputs fit noise.
- **HPR's own past is the input that matters.** Removing it raises the error by 37 % (1 day) and 79 % (2 days). Without it the features alone lose badly (−67 %, −113 %).
- **Lagged r: the link is strongest one day later and fades.**
  - Within periods: H₂ content +0.57 at a 1-day gap → +0.29 at 5 days; COD removal +0.43 → −0.05; sugar removal −0.38 → −0.14.
  - HPR itself: +0.79 at 1 day. The features add little because HPR already contains their information.
- **Weights (1 day ahead).** H₂ content (t) +0.23 and (t−2) +0.41, COD removal (t) +0.21 and sugar removal (t) +0.21 L/L/d per SD push HPR up. HPR's own past has negative weights: a high day tends to be followed by a lower one.
- **Practical reading:** HPR changes in steps between operating periods. "Tomorrow = today" has an error of 0.56 L/L/d (10 % of the mean 5.7 L/L/d), and the top features cannot beat it reliably.

![Lab S2: which day of the top features helps forecast MPR](results/ranked_forecast/lab_scale/2nd_stage/day_importance.png)

**MPR (lab stage 2): yesterday's features are the strongest day.**

- **1 day ahead: days t−1 and t−2 add most** (+8 % each). Day t adds +5 % and day t−3 +4 %.
- **2 days ahead: day t−3 adds most** (+10 %, interval −1…+18 %). That is a reading taken 5 days before the target day.
- **MPR's own past is the most needed input.** On its own it already beats persistence (+4 %, interval +1…+8 %). Removing it raises the error by 11 % (1 day) and 17 % (2 days).
- **Combining days does not add.** The same slow-moving signal repeats on consecutive days, so the full model is no better than persistence (−2 %).
- **GRA ranking as a check (COD removal, pH, ΔH₂, ΔCH₄, ΔpH1).**
  - Yesterday's features (day t−1) give **+14.5 % at 1 day (95 % interval +5.5…+21.6 %), the one clearly significant gain**.
  - At 2 days: days t…t−1 +20 % (−5…+37 %); day t−3 alone +9 % (+1…+15 %).
  - The GRA set keeps pH and COD removal at the top; the SHAP set starts with ORP.
- **Lagged r shows how fast each feature acts:**

| Feature (lab S2) | Within-period r, gap 1 day | 2 days | 3 days | 5 days | Acts |
|---|---:|---:|---:|---:|---|
| ORP | −0.39 | −0.22 | −0.22 | −0.34 | fast, strongest the next day |
| pH | +0.34 | +0.16 | +0.15 | +0.23 | fast, fades after 1 day |
| COD removal | +0.28 | +0.33 | **+0.39** | +0.31 | delayed, peaks at 3 days |
| MPR itself | +0.57 | +0.52 | +0.48 | +0.45 | persistent |

  ORP and pH act the next day (a more reduced, near-neutral reactor makes more CH₄). COD removal acts with a 2–3-day delay, as expected for degradation of the organic load and for an assay made every ~2 days.

![Lab S2: lagged r of the top features with MPR](results/ranked_forecast/lab_scale/2nd_stage/lagged_correlation.png)

![Lab S1: Ridge weight of each top feature on each day](results/ranked_forecast/lab_scale/1st_stage/day_weights.png)

**Pilot scale.** Over 16 / 15 rolling forecasts, persistence is not beaten consistently. The few positive values swing in sign between neighbouring days:
- HPR: day t−2 at 2 days +13 %, but −84 % at 1 day.
- MPR: own output only at 2 days +11 %.
With 29 days the pilot run cannot show which day matters.

**Ranking check.** The GRA and SHAP top 5 agree that, for MPR, days t−1 to t−3 help more than day t (`ranking_comparison.csv`).

**Answer.**
- **Using the high-ranked features for a 1–2-day forecast works only together with the output's own recent values.**
- **MPR:** the strong day is **yesterday (t−1)** for tomorrow's MPR. With the GRA top 5 this gives +14.5 %, a significant gain; with the SHAP top 5 +8 %. For the day after, readings from 3 days earlier (t−3) help most.
  - ORP and pH act within 1 day, COD removal after 2–3 days.
  - Overall, **features measured 2–4 days before the target day** carry the signal.
- **HPR:** no earlier day adds reliably. Yesterday's features help most (+4 %), within noise. The forecast is essentially "tomorrow = today".
- **What carries most of the forecast is the output itself.** Yesterday's HPR or MPR outweighs any single feature.
- **Recommended use:** forecast MPR from its own last 3 days + yesterday's pH, COD removal and ORP. Forecast HPR by persistence.

# 7. Q3: Can stage-1 features and stage-1 output predict stage-2 output?

## 7.1 Direct relation, day by day

**Table 7.** Pearson r of each stage-1 signal on day *t* − lag with MPR on day *t* (`results/cross_stage/<scale>/cross_stage_correlation.csv`).

| Lab stage-1 signal | lag 0 | lag 1 | lag 2 | lag 3 |
|---|---:|---:|---:|---:|
| S1 H₂ content | −0.53 | −0.56 | −0.61 | −0.65 |
| S1 pH | −0.43 | −0.43 | −0.46 | −0.43 |
| S1 HPR (output) | −0.40 | −0.38 | −0.41 | −0.44 |
| S1 COD removal | −0.39 | −0.34 | −0.31 | −0.31 |
| S1 Sugar removal | −0.32 | −0.26 | −0.17 | −0.09 |
| S1 Δ features | \|r\| ≤ 0.14 | | | |

![Stage-1 signals vs MPR by lag, lab](results/cross_stage/lab_scale/cross_stage_correlation.png)

Over the whole run, **every** strong stage-1 signal is **negatively** related to MPR. On days after stage 1 produced much H₂ (high H₂ share, high HPR, high conversion), stage 2 produced less CH₄. These whole-run correlations mix differences *between* operating periods with day-to-day co-variation *within* them. §7.4 separates the two and shows that the negative sign belongs to the between-period part only.

At pilot scale, S1 H₂ content is also negative (r = −0.76 at lag 0). S1 ORP is positive (+0.58 at lag 0), driven by a few days with unusually high ORP (up to −98 mV); at lag 1 it is ≈ 0.

## 7.2 Five models, same day and lagged

**Table 8.** Best R² of the five models for MPR (`cross_stage_scores.csv`).

| Lab: input set | lag 0 shuffled | lag 0 time-ordered | lag 1 time-ordered | lag 2 time-ordered | lag 3 time-ordered |
|---|---:|---:|---:|---:|---:|
| S1 HPR only | 0.35 (SVM) | −1.08 | −1.02 | −0.95 | −0.88 |
| S1 features | 0.72 (RF) | −0.47 | −0.67 | −0.78 | −0.83 |
| **S1 features + HPR** | **0.74 (RF)** | **−0.37** | −0.57 | −0.71 | −0.84 |
| S2 features (reference) | 0.79 (KNN) | **0.53** (RF) | 0.56 | 0.50 | 0.46 |
| S2 + S1 | 0.77 (RF) | 0.27 | 0.40 | 0.31 | 0.30 |

| Pilot: input set | lag 0 shuffled | lag 0 time-ordered | lag 1 shuffled | lag 1 time-ordered |
|---|---:|---:|---:|---:|
| S1 HPR only | −0.31 | −0.48 | 0.06 | −0.34 |
| S1 features + HPR | 0.52 (RF) | 0.12 | 0.50 | 0.15 |
| S2 features (reference) | 0.48 (SVM) | 0.22 | 0.52 | 0.15 |

![R² by lag, lab](results/cross_stage/lab_scale/cross_stage_r2_by_lag.png)

![R² by lag, pilot](results/cross_stage/pilot_scale/cross_stage_r2_by_lag.png)

**SHAP of stage 1 → same-day MPR (lab, RF, `cross_stage_shap_importance.csv`):**

| Stage-1 input | SHAP share | Effect low → high (L/L/d of MPR) |
|---|---:|---:|
| S1 H₂ content | 36 % | −0.33 |
| S1 Sugar removal | 26 % | −0.32 |
| S1 CO₂ content | 16 % | −0.13 |
| S1 HPR | 7 % | −0.02 |
| S1 COD removal | 6 % | −0.02 |

![SHAP, stage-1 inputs → MPR, lab](results/cross_stage/lab_scale/cross_stage_shap.png)

**Reading.**

1. **Shuffled CV looks promising.** Stage-1 features + HPR explain 74 % of the MPR variance when days are shuffled.
2. **Time-ordered CV shows the relation does not transfer.** Predicting a block of later days from earlier days gives R² −0.37 to −0.84, worse than predicting the mean. Both stages followed the same sequence of operating periods. A shuffled model learns "which period is this day in" from stage 1, but the stage-1 → stage-2 mapping changed from period to period, so it fails on a new period.
3. **Stage 1 adds nothing beyond stage 2's own features.** S2 + S1 is worse time-ordered (0.27) than S2 alone (0.53).
4. **HPR alone is weak** (shuffled 0.35, time-ordered ≈ −1).
5. **Pilot:** stage-1 features explain MPR about as well as stage-2 features (shuffled 0.52 vs 0.48; time-ordered 0.12 vs 0.22). Neither is reliable on 29 days.

## 7.3 Next-day forecast with time-series models

**Table 9.** Best model per configuration, chosen on forward validation (45 days); scored once on test days 66–80 (`selected_models.csv`, `model_test_metrics.csv`).

| Configuration | Model | History *h* | Delay *d* | Inputs | Validation MSE | Test MSE | Test MAE | Test R² | Skill vs persistence |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **S1: HPR only** | Ridge | 3 | 2 | 3 | 0.1826 | 0.1336 | 0.351 | −6.91 | −638 % |
| **S1: features only** | Ridge | 2 | 3 | 30 | 0.0791 | 0.5893 | 0.648 | −33.9 | −3158 % |
| **S1: features + HPR** | Ridge | 3 | 2 | 48 | 0.0650 | 0.7856 | 0.762 | −45.5 | −4243 % |
| **Persistence** (selected) | — | 1 | — | 1 | **0.0133** | 0.0181 | 0.114 | −0.07 | 0 |
| MPR history | Ridge | 3 | — | 3 | 0.0681 | 0.0164 | 0.103 | 0.03 | +9 % |
| Stage 2 | Ridge | 3 | — | 39 | 0.0871 | 0.0246 | 0.121 | −0.46 | −36 % |
| **Stage 2 + HPR** | Ridge | 3 | 3 | 42 | 0.0804 | **0.0148** | **0.102** | **0.12** | **+18 %** |
| Stage 2 + Process | Ridge | 3 | 2 | 84 | 0.0686 | 0.1520 | 0.346 | −7.99 | −740 % |
| Stage 2 + Both | Ridge | 3 | 2 | 87 | 0.0609 | 0.1596 | 0.354 | −8.45 | −782 % |
| Selected S1 + S2 (S2 ORP, S2 H₂ content) | Ridge | 2 | 2 | 6 | 0.0674 | 0.0167 | 0.105 | 0.01 | +8 % |

The stage-1-only RF and XGBoost forecasts are also poor (test R² −16.4 to −31.1). In every configuration that contains stage-2 data, RF and XGBoost are worse than Ridge on the test days (test MSE 0.050–0.105 vs 0.015–0.160). Their predictions cannot leave the range of the training days, and the test period's MPR was the highest of the run.

![Test MSE by configuration](results/coupled_timeseries/lab_scale/test_mse_comparison.png)

![Forecast with stage-2 and upstream inputs](results/coupled_timeseries/lab_scale/timeline_stage2_both.png)

**What the fitted models learned.** Ridge coefficients on standardised inputs, in L/L/d of tomorrow's MPR per 1 SD of the input. The intercept is the development mean, 0.734 L/L/d.

| Model | Largest coefficients |
|---|---|
| MPR history (3 inputs) | MPR(*t*) +0.118, MPR(*t* − 1) +0.093, MPR(*t* − 2) +0.050 |
| Stage 2 + HPR (42 inputs) | MPR(*t* − 1) +0.059, MPR(*t*) +0.056, MPR(*t* − 2) +0.034, S2 sugar removal(*t* − 2) −0.028, S2 pH(*t*) +0.026, **HPR(*t* − 4) −0.025, HPR(*t* − 3) −0.025** |
| Selected S1 + S2 (6 inputs) | MPR(*t*) +0.108, MPR(*t* − 1) +0.090, S2 ORP(*t*) −0.044, S2 ORP(*t* − 1) −0.031, S2 H₂ content(*t*) −0.031 |
| S1: HPR only (3 inputs) | HPR(*t* − 4) −0.047, HPR(*t* − 3) −0.021, HPR(*t* − 2) −0.004 |

**Reading the coefficients.**

- Every model relies first on MPR's own recent past: methane output is persistent.
- In the best model (stage 2 + HPR), upstream HPR enters with a **negative** weight at 3–4 days: high H₂ production in stage 1 is followed by slightly lower CH₄ 3–4 days later. This weight matches the between-period direction of §7.1. §7.4.5 shows that within an operating period the lead is positive and acts within 1 day. The negative weight helped on the test days because all 15 lie in one regime, where HPR had collapsed and MPR was high.
- ORP enters negatively: a more reduced reactor today gives more CH₄ tomorrow, as in Q2.

**Value of upstream information** (test-MSE benefit vs stage 2, 95 % block-bootstrap interval, `upstream_benefit.csv`):

| Configuration | Benefit (L/L/d)² | 95 % interval |
|---|---:|---|
| S1: HPR only | −0.109 | −0.130 to −0.071 |
| S1: features only | −0.565 | −0.966 to −0.192 |
| S1: features + HPR | −0.761 | −1.248 to −0.269 |
| **Stage 2 + HPR** | **+0.0098** | **+0.0071 to +0.0155** |
| Stage 2 + Process | −0.127 | −0.207 to −0.052 |

![Upstream benefit with uncertainty](results/coupled_timeseries/lab_scale/upstream_benefit_uncertainty.png)

![Validation error by upstream delay](results/coupled_timeseries/lab_scale/delay_validation_mse.png)

**Why the stage-1 forecasts fail on the test days.** During days 66–80 (feed-line fault, then pH 5.5), stage-1 sugar removal and HPR collapsed, while MPR reached its highest values. The unconverted sugar went to stage 2. The models had learned the development-period relation and extrapolated it into a regime they had never seen.

## 7.4 Is the link real, or a shared operating schedule?

Both reactors went through the same seven operating periods (lab) or three (pilot). Any signal that tells *which period a day belongs to* will "predict" MPR, whether or not stage 1 influences stage 2. Six tests separate the two explanations ([cross_stage_tests.py](hydrogen_gra/cross_stage_tests.py), files in `results/cross_stage/<scale>/`).

### 7.4.1 The operating periods dominate MPR, and the sign reverses inside them

**Operating periods alone explain 78 % of the lab MPR variance** (η², 58 % at pilot scale). The whole-run correlation of a stage-1 signal with MPR is therefore mostly a correlation between *period averages*. Removing each period's mean leaves the day-to-day relation inside a period.

**Table 10.** Pearson r with MPR on day *t*, lab scale: whole run, within periods (period means removed), and between the seven period means (`period_decomposition.csv`).

| Stage-1 signal | Whole run, lag 0 | Within periods, lag 0 | Between periods, lag 0 | Whole run, lag 2 | Within periods, lag 2 | Between periods, lag 2 |
|---|---:|---:|---:|---:|---:|---:|
| S1 H₂ content | −0.53 | **+0.37** | −0.76 | −0.61 | **+0.49** | −0.86 |
| S1 HPR | −0.40 | **+0.16** | −0.75 | −0.41 | **+0.42** | −0.65 |
| S1 COD removal | −0.39 | +0.08 | −0.65 | −0.31 | **+0.36** | −0.63 |
| S1 pH | −0.43 | −0.02 | −0.48 | −0.46 | −0.31 | −0.54 |
| S1 Sugar removal | −0.32 | −0.30 | −0.41 | −0.17 | −0.17 | −0.12 |
| S1 CO₂ content | −0.07 | **−0.50** | +0.12 | 0.00 | −0.33 | −0.08 |

**Per period** (`period_relation.csv`), S1 HPR and same-day MPR are positively correlated in **6 of the 7 lab periods**: 20 % molasses r = +0.75 (17 days), 40 % +0.49, 60 % at pH ≈ 6 +0.31, 60 % at pH 5.5 +0.68, S2 HRT 144 h +0.46, feed-line fault +0.96 (3 days). Only start-up is negative (−0.62). The whole-run line is still negative (r = −0.40).

![Stage-1 HPR and H₂ content vs MPR, by operating period (lab)](results/cross_stage/lab_scale/period_relation.png)

![Whole-run vs within-period correlation of every stage-1 signal (lab)](results/cross_stage/lab_scale/period_decomposition.png)

**Reading.** This is a **Simpson's paradox**. The negative relation reported in §7.1 holds only *between* operating conditions:
- the start-up and S2 HRT-144 h periods had high S1 H₂ share and low MPR, because stage 2 itself was immature or being changed;
- the S1 pH 5.5 period had low S1 output and the highest MPR.

*Within* a condition the stages **move together**: a day with more H₂ in stage 1 comes with more CH₄ in stage 2, also 1–3 days later.

### 7.4.2 Placebo: the shuffled-CV R² of 0.74 is not day-specific

The RF with S1 features + HPR was refitted after the stage-1 rows were **circularly shifted by 7 days or more**. A shift keeps each series' trend and autocorrelation but pairs each MPR day with the wrong stage-1 day (`placebo_shift.csv`).

| Lab, same-day MPR (shuffled 5-fold CV, RF) | R² |
|---|---:|
| S1 features + HPR, correct days | **0.76** |
| Operating-period label as the only input | 0.74 |
| Day number as the only input | 0.87 |
| S1 rows shifted ≥ 7 days: mean of 33 shifts (95th percentile) | 0.60 (0.78) |
| Probability that a shift does as well as the correct pairing | p = 0.12 |

![Placebo test of the shuffled-CV R² (lab)](results/cross_stage/lab_scale/placebo_shift.png)

**Reading.** The period label alone or the calendar day does as well as or better than stage 1, and misaligned stage-1 data do almost as well. The 0.74 of §7.2 therefore measures **"stage 1 tells the model where in the run a day is"**, not a day-specific stage-1 → stage-2 signal. At pilot scale the correct pairing is clearly above the shifted mean (0.54 vs 0.11, 95th percentile 0.31, p = 0.06, 16 shifts), so the pilot same-day link is more than timing, but on 29 days.

### 7.4.3 A period the model has not seen

Each operating period was held out in turn. The model was trained on the other periods and predicted MPR on the held-out one (`period_holdout.csv`). This is the honest test of "does the relation transfer to a new condition?".

**Table 11.** Leave-one-period-out R² (all held-out days pooled) and MAE per held-out period, lab.

| Input set (best model) | Pooled R² | 0 % | HRT 144 h | 20 % | 40 % | 60 % pH 6 | Fault | 60 % pH 5.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Mean of the other periods | −0.24 | 0.43 | 0.65 | 0.14 | 0.16 | 0.15 | 0.27 | 0.47 |
| S1 HPR (Ridge) | −0.20 | 0.39 | 0.55 | 0.20 | 0.18 | 0.28 | 0.14 | 0.40 |
| **S1 features + HPR (Ridge)** | **+0.27** | 0.37 | 0.43 | **0.10** | 0.15 | 0.15 | 0.11 | 0.30 |
| S2 features (RF) | **+0.62** | 0.14 | 0.32 | 0.16 | 0.10 | 0.10 | 0.09 | 0.20 |
| S2 + S1 (RF) | +0.62 | 0.15 | 0.31 | 0.14 | 0.10 | 0.09 | 0.07 | 0.23 |

![Leave-one-period-out MAE (lab)](results/cross_stage/lab_scale/period_holdout.png)

**Reading.**
- Stage-1 features **do transfer partly** to a new condition (R² +0.27 against −0.24 for the period-mean baseline). They are best on the 20 % molasses period.
- They fail where **stage 2 changed on its own**: start-up and the HRT-144 h period, which stage 1 cannot see. They also fail at pH 5.5, the regime never seen in training.
- Stage 2's own features do much better (+0.62), and adding stage 1 to them does not improve the pooled R² (+0.62).
- HPR alone carries no transferable information (−0.20).

### 7.4.4 Inside an operating period, stage 1 does carry information

With each period's mean removed from every variable, the models must explain only the **day-to-day deviation** of MPR from its period mean. A placebo rolls the stage-1 rows inside each period (200 draws) (`within_period.csv`).

**Table 12.** CV R² (Ridge, α = 10, 5 × 5-fold) of MPR deviations from the period mean, lab; placebo 95th percentile in brackets for S1 features + HPR.

| Input set | Lag 0 | Lag 1 | Lag 2 | Lag 3 |
|---|---:|---:|---:|---:|
| S1 HPR | −0.04 | 0.09 | 0.10 | 0.02 |
| **S1 features + HPR** | **0.32** (0.11), p = 0.005 | 0.27 (0.10), p = 0.005 | 0.29 (0.11), p = 0.005 | 0.17 (0.06), p = 0.02 |
| S2 features | 0.29 | 0.25 | 0.07 | 0.14 |
| **S2 + S1** | 0.30 | **0.57** | **0.37** | 0.16 |

![Within-period R² by lag (lab)](results/cross_stage/lab_scale/within_period_r2.png)

**Which stage-1 signals carry it** (Ridge, lag 0, L/L/d per 1 SD, `within_period_coefficients.csv`):
- S1 CO₂ content −0.083 (within-period r −0.50);
- S1 sugar removal −0.038 (r −0.30);
- S1 pH −0.036;
- S1 HPR −0.025 (r +0.16) and S1 H₂ content +0.022 (r +0.37).

H₂ and CO₂ share the stage-1 biogas, so a lower CO₂ share is a higher H₂ share: both read as "**the H₂/CO₂ split of stage-1 gas**".

**Reading.**
- Within a stable condition, stage-1 features explain about **30 % of the day-to-day MPR variation**, as much as stage 2's own features. This is well above the placebo.
- Stage-1 data from **1–2 days earlier add to stage 2's own features**: R² 0.25 → 0.57 at lag 1 and 0.07 → 0.37 at lag 2. On the same day they add nothing (0.29 → 0.30).
- This is the stage-1 → stage-2 information the whole-run analysis hid. It is a **short-range, within-condition** signal.

### 7.4.5 Does stage 1 lead stage 2? Granger-type tests with a negative control

Nested regression, lab, 76–77 days: next-day MPR(*t* + 1) on MPR(*t*), MPR(*t* − 1), plus one stage-1 signal taken *L* = 1–5 days before the target day. The F-test asks whether the stage-1 term adds anything. It was run with and without operating-period dummies.

- p-values are Holm-corrected over the five leads.
- The **reverse direction** (MPR → next-day HPR) is the negative control. Stage 2 cannot act on stage 1 in a feed-forward process, so a "significant" reverse result would mean the test is picking up shared drivers (`granger_tests.csv`).

**Table 13.** Granger-type tests, lab (coefficient in L/L/d of next-day MPR per 1 SD of the driver).

| Driver → target | Period dummies | Strongest lead | Coefficient | ΔR² | p | p (Holm) |
|---|---|---:|---:|---:|---:|---:|
| S1 H₂ content → MPR | no | 4 days | −0.061 | 0.021 | 0.0009 | **0.004** |
| S1 H₂ content → MPR | yes | 2 days | **+0.078** | 0.009 | 0.014 | 0.071 |
| S1 HPR → MPR | no | 3 days | −0.030 | 0.007 | 0.054 | 0.27 |
| **S1 HPR → MPR** | **yes** | **1 day** | **+0.059** | 0.011 | 0.005 | **0.026** |
| MPR → S1 HPR (control) | no | 2 days | −0.31 L/L/d of HPR | 0.008 | 0.057 | 0.29 |
| MPR → S1 HPR (control) | yes | 2 days | −0.41 L/L/d of HPR | 0.005 | 0.094 | 0.47 |

![Granger-type tests (lab)](results/cross_stage/lab_scale/granger_tests.png)

**Reading.**
- **Without** period adjustment, S1 H₂ content "leads" MPR negatively at every lead (Holm p ≤ 0.023). With period dummies this signal turns **positive** and is no longer Holm-significant. So the negative lead is the period effect again.
- **With** period adjustment, **S1 HPR leads MPR by 1 day, positively** (+0.059 L/L/d per SD of HPR, about +0.019 L/L/d of MPR per 1 L/L/d of HPR; Holm p = 0.026). The effect is small: it adds 1.1 % of explained variance to MPR's own past.
- The negative control is not significant (Holm p ≥ 0.29), so the forward result is not just a shared drift.
- **Pilot:** no Granger-type test is significant after Holm correction (lowest Holm p 0.12, 24–27 days).

**Link to the forecast (§7.3).** The selected forecast "Stage 2 + HPR" gives HPR a *negative* weight at 3–4 days. All 15 test days lie in the feed-line-fault and pH 5.5 regime, where low HPR coincided with high MPR. The forecast improved 9 of the 15 days, but only 15 % of the gain falls on the three fault days. The negative weight therefore encodes the **between-period shift** that dominated the test window. It is not the within-period mechanism, which is positive and acts within 1 day.

### 7.4.6 Pilot scale

- Periods explain 58 % of MPR variance. The S1 H₂ content relation stays negative within periods (r −0.55 at lag 0), unlike the lab.
- **Same-day only.** Within periods, stage-1 features explain 44 % of day-to-day MPR (placebo p = 0.005), led by S1 ORP and ΔORP (r +0.67, +0.62) and H₂ content (−0.55). At lags 1–3 they explain nothing (R² < 0).
- Leave-one-period-out: S2 + S1 (Ridge) R² +0.44 vs S2 features +0.16. Stage-1 signals of the *same day* add information at pilot scale, but they do not lead MPR.
- With 29 days and 3 periods, these are indications only.

## 7.5 What passes from stage 1 to stage 2: substrate and energy

**Table 14.** Period means, lab: output, what stage 1 passes on (outlet assays, measured days only), and energy (LHV 10.8 kJ/L H₂ and 35.8 kJ/L CH₄, gas volumes taken as given; 2 L + 2 L) (`energy_by_period.csv`).

| Period | HPR | MPR | S1 outlet sugar (g/L) | S1 outlet COD (g/L) | S2 COD removal (%) | Energy (kJ per L reactor per day) | H₂ share of energy |
|---|---:|---:|---:|---:|---:|---:|---:|
| Start-up, 0 % molasses | 6.74 | 0.49 | 2.93 | 25.2 | 39 | 45 | 81 % |
| S2 HRT 144 h | 8.98 | 0.22 | 2.57 | 19.4 | 24 | 52 | 92 % |
| 20 % molasses | 6.02 | 0.78 | 0.62 | 20.1 | 48 | 47 | 70 % |
| 40 % molasses | 6.66 | 0.93 | 0.99 | 20.1 | 65 | 53 | 68 % |
| **60 % molasses, S1 pH ≈ 6** | **8.64** | 0.92 | 0.82 | 20.1 | 70 | **63** | 74 % |
| Feed-line fault | 2.06 | 1.07 | 2.15 | 19.8 | 76 | 30 | 37 % |
| 60 % molasses, S1 pH 5.5 | 1.52 | **1.21** | **4.00** | 22.1 | **86** | 30 | 28 % |

![Energy from both stages per operating period (lab)](results/cross_stage/lab_scale/energy_by_period.png)

**Reading.**
- **The between-period trade-off is real, but lopsided.** From pH ≈ 6 to pH 5.5 at 60 % molasses:
  - stage 1 passed on **five times more sugar** (0.82 → 4.00 g/L);
  - stage 2 removed more COD (70 → 86 %) and produced 31 % more CH₄ (0.92 → 1.21 L/L/d).
- In energy, stage 1 lost 154 kJ/d of H₂ and stage 2 gained 21 kJ/d of CH₄. **Stage 2 recovered only 13 % of the lost energy**, and the energy yield of the whole process **halved** (63 → 30 kJ/L/d).
- At lab scale H₂ carries 68–92 % of the energy in normal operation. At pilot scale (60 L + 550 L) CH₄ carries 77–90 % (15 → 28 kJ/L/d over the run), so the balance between the stages is scale-dependent.
- Only one between-period trade-off was observed (one pH change, together with a feed-line fault). It is consistent with substrate passing on, but it is a single event.

## 7.6 How to report the relationship and predict stage-2 output

§7.1–7.5 asked whether *stage 1* predicts stage 2. This section asks the practical question: **with everything measured, what is MPR related to, and what is the best way to predict it?** ([stage2_prediction.py](hydrogen_gra/stage2_prediction.py), files in `results/stage2_prediction/<scale>/`.)

### 7.6.1 The relationship: what MPR moves with

Every stage-2 signal and every stage-1 signal (same day and 1 day earlier, including what stage 1 passes on: outlet sugar and outlet COD) is correlated with MPR. Only measured days are used, with no interpolation. Each signal is correlated over the whole run and within operating periods (`mpr_relationship.csv`).

**Table 15.** Signals related to MPR, lab scale (Pearson r; measured days).

| Signal | Days | Whole run | Within periods | Same sign? | How to report it |
|---|---:|---:|---:|:---:|---|
| S2 COD removal | 35 | **+0.89** | **+0.47** | yes | Strongest and consistent, but it is the converted load (an outcome), assayed every ~2 days |
| S2 ORP | 81 | **−0.73** | **−0.31** | yes | Consistent driver/indicator: more reduced → more CH₄ (§5) |
| S2 pH | 81 | **+0.65** | **+0.30** | yes | Consistent: higher pH (buffered methanogenesis) → more CH₄ |
| S2 H₂ content | 81 | −0.01 | +0.29 | no | Within-period only |
| S2 CH₄ content, CO₂ content, sugar removal | 35–81 | −0.27 to −0.18 | −0.18 to +0.04 | — | Weak |
| S1 H₂ content (t − 1) | 80 | −0.55 | **+0.38** | **no** | Sign reverses: between-period effect (§7.4) |
| S1 HPR (t − 1) | 80 | −0.37 | +0.26 | **no** | Sign reverses |
| S1 CO₂ content (t − 1) | 80 | −0.06 | **−0.46** | yes | Within-period signal |
| **S1 outlet sugar (t − 1)** | 34 | +0.06 | **+0.41** | yes | Substrate passed on yesterday → more CH₄ today, within a condition |
| S1 pH, S1 ORP, S1 outlet COD | 34–81 | −0.44 to +0.31 | −0.16 to +0.27 | mixed | Weak |

![What MPR moves with, whole run vs within periods (lab)](results/stage2_prediction/lab_scale/mpr_relationship.png)

**How to report the relationship.**
- Report **two correlations per signal**, whole run and within operating periods, and **say when the sign changes**. Only signals with the same sign at both levels can be read as stable relations.
- At lab scale, the stable relations of MPR are all **stage-2 signals**: COD removal (+), ORP (−), pH (+).
- **Every stage-1 output signal reverses sign.** It must not be reported as "stage 1 lowers stage 2" without the within-period result.
- **The one physically direct stage-1 relation** is yesterday's outlet sugar (within r = +0.41). More unconverted sugar leaving stage 1 goes with more CH₄ the next day.
- **Pilot:** S2 pH (+0.76 / +0.46) and S2 CH₄ content (+0.57 / +0.34) are consistent. S1 H₂ content is negative at both levels (−0.76 / −0.55), and S1 outlet COD is positive at both (+0.59 / +0.53), on 15–29 days.

### 7.6.2 Prediction: rolling-origin forecasts of MPR 1–3 days ahead

**Design.** At the end of each day *t* from day 30 on (pilot: day 12), every model was **refitted on the days whose target was already known** and forecast MPR on day *t* + *H*, for *H* = 1, 2 and 3 days. This gives 48–50 forecasts per horizon over days 31–80, across five operating periods. The §7.3 test, by contrast, covered 15 days in one regime.

Only **online signals known on day *t*** are used: no assays, no interpolation, nothing from the future. The input sets are:

| Input set | Inputs | What it represents |
|---|---|---|
| Persistence | MPR(*t*) | "tomorrow = today" |
| AR | MPR(*t*), MPR(*t* − 1), MPR(*t* − 2) | MPR's own recent past |
| **AR + S2** | + S2 pH, ORP, CH₄, H₂, CO₂ content on day *t* | stage 2's own daily readings |
| AR + S1 | + S1 HPR, H₂, CO₂, pH, ORP on *t* and *t* − 1 | stage 1 as measured |
| AR + S1 dev | + the same as deviations from their trailing 7-day mean | the within-period stage-1 signal of §7.4.4, made causal |
| AR + S2 + S1 dev; AR + S2 + S1 | both | everything online |

All sets use Ridge (α = 10, standardised inputs); AR + S2 is also fitted with a Random Forest. Skill = 1 − MSE / MSE(persistence), with a 95 % moving-block bootstrap interval (3-day blocks, 1000 draws) (`forecast_skill.csv`).

**Table 16.** Skill vs persistence, lab scale (48–50 rolling forecasts per horizon).

| Input set | 1 day ahead | 2 days ahead | 3 days ahead |
|---|---:|---:|---:|
| Persistence (MSE) | 0 (0.0161) | 0 (0.0202) | 0 (0.0222) |
| AR | +3 % | −14 % | −29 % |
| **AR + S2 (Ridge)** | **+16 %** [−15, +35] | **+21 %** [−28, +48] | **+10 %** [−29, +47] |
| AR + S2 (RF) | +6 % | −7 % | −25 % |
| AR + S1 | −1 % | −24 % | −65 % |
| AR + S1 dev | −3 % | −5 % | −32 % |
| AR + S2 + S1 dev | +8 % | +11 % | −8 % |
| AR + S2 + S1 | +11 % | +8 % | −33 % |

Next-day MAE of AR + S2: 0.093 L/L/d (persistence 0.095), R² 0.49 (persistence 0.39).

![Skill vs persistence by horizon (lab)](results/stage2_prediction/lab_scale/forecast_skill.png)

![Next-day forecast refitted daily, with 80 % interval (lab)](results/stage2_prediction/lab_scale/forecast_timeline.png)

**Reading.**
- **The best predictor of MPR is MPR's own recent values plus stage 2's own daily readings.** It is the only set ahead of persistence at all three horizons.
- **Its gain is not proven.** Every 95 % interval includes 0, which is expected with 50 forecasts. Per period, its next-day MAE is clearly lower only in the pH 5.5 period (0.093 vs 0.120). Elsewhere it is about equal to persistence (`forecast_period_errors.csv`).
- **Stage-1 signals do not improve a causal forecast.** This holds for raw signals and for deviations from the trailing mean, and the loss grows with the horizon. The within-period stage-1 information of §7.4.4 depends on knowing the period mean, which a forecaster does not know in advance.
- **A linear model beats the forest.** RF cannot extrapolate the upward MPR trend in the last period.
- **These inputs work better than §7.3's "Stage 2" configuration.** That configuration used 39 lagged inputs including assays and daily changes, and scored −36 % on its 15 test days. Five same-day readings work better than many lagged inputs.
- **Pilot:** no model beats persistence at 1–2 days ahead (best skill −44 % to −76 %, 14–16 forecasts). With 29 days, **persistence is the pilot predictor**.

### 7.6.3 The prediction equation and its uncertainty

Refitted on all 78 usable lab days, the next-day model is (`forecast_equation.csv`; pH in units, ORP in mV, gas shares in %):

> **MPR(*t* + 1) = −1.957 + 0.337·MPR(*t*) + 0.213·MPR(*t* − 1) + 0.139·MPR(*t* − 2) + 0.228·pH₂(*t*) − 0.0022·ORP₂(*t*) − 0.0075·CH₄₂(*t*) − 0.112·H₂,₂(*t*) − 0.0009·CO₂,₂(*t*)**

![Next-day MPR equation, coefficients per 1 SD (lab)](results/stage2_prediction/lab_scale/forecast_equation.png)

**Reading the equation** (per 1 SD of each input, L/L/d of tomorrow's MPR):
- **MPR's own past:** +0.108 (*t*), +0.066 (*t* − 1), +0.042 (*t* − 2). The raw weights sum to 0.69 < 1, so MPR **drifts back towards its level** rather than continuing a jump.
- **S2 pH +0.050** (+0.23 L/L/d per pH unit) and **S2 ORP −0.044** (−0.022 L/L/d per 10 mV more positive). These are the same directions as in Q2 and Table 15: a well-buffered, reduced methanogenic reactor gives more CH₄ tomorrow.
- **Gas shares:** small and negative (CH₄ −0.033, H₂ −0.022, CO₂ −0.004).

**Prediction interval.** An 80 % interval is the forecast ± the 80th percentile of the model's own earlier absolute errors. Its coverage on later days was 80 % (1 day ahead), 79 % (2 days) and 86 % (3 days), with mean widths of ±0.14, ±0.18 and ±0.21 L/L/d (`forecast_intervals.csv`). The interval is therefore **honest**. At 1 day ahead its half-width is about ±14 % of the mean MPR over the forecast days (1.01 L/L/d).

**How to predict stage-2 output in practice.**
1. Each day, log MPR, S2 pH, S2 ORP and the S2 gas shares (all online).
2. Forecast tomorrow's MPR with the equation above. Refit it on all days so far after each new day, as in the rolling evaluation.
3. Report the forecast with its 80 % interval. Treat a measured MPR outside the interval as an alarm.
4. After an operating change, rely on persistence for about a week. Then switch back to the refitted model, because the model needs days from the new condition.
5. Do not add stage-1 signals to the forecaster. Use them only as qualitative cues (§7.4.4). The better route to adding upstream information is to measure the organic load between the stages online (H1).

## 7.7 Answer to Q3

| Sub-question | Answer (lab scale unless stated) | Evidence |
|---|---|---|
| Q3a. Are stage-1 signals related to MPR? | Yes, but **the sign depends on the time scale.** Between operating periods the relation is negative (period means: r −0.65 to −0.86 for HPR and H₂ share). Within a period it is positive (HPR +0.16 to +0.42, H₂ share +0.37 to +0.49). | §7.1, §7.4.1 |
| Q3b. Does the shuffled R² of 0.74 show that stage 1 predicts stage 2? | **No.** The period label alone gives 0.74, the day number 0.87, and misaligned stage-1 data 0.60 on average (p = 0.12). It reflects shared timing. | §7.2, §7.4.2 |
| Q3c. Can stage 1 predict MPR under a new operating condition? | **Partly, and worse than stage 2 itself.** Leave-one-period-out R² +0.27 (baseline −0.24) vs +0.62 for stage-2 features. It fails where stage 2 changed on its own (HRT) and in the unseen pH 5.5 regime. Time-ordered CV: −0.37 to −0.84. | §7.2, §7.4.3 |
| Q3d. Within a stable condition? | **Yes.** Stage-1 features explain ~30 % of day-to-day MPR deviations (placebo p = 0.005). From 1–2 days earlier they add to stage 2's own features (R² 0.25 → 0.57). The carrier is the H₂/CO₂ split of stage-1 gas. | §7.4.4 |
| Q3e. Does stage 1 lead stage 2 in time? | **Weakly, by about 1 day, positively.** Period-adjusted Granger-type test: +0.059 L/L/d per SD of HPR, Holm p = 0.026, ΔR² 1 %; the negative control is not significant. Next-day forecasts from stage 1 alone fail (test R² −6.9 to −45). HPR improves a stage-2 forecast (−40 % error) only through the regime shift in the test window. | §7.3, §7.4.5 |
| Q3f. What links the stages physically? | Between conditions: unconverted substrate. At pH 5.5, five times more sugar reached stage 2 and MPR rose 31 %, but stage 2 recovered only 13 % of the lost H₂ energy. Within a condition: the stages co-vary, probably through a shared driver such as feed strength or culture activity (to be tested). | §7.5 |
| Pilot | Same-day stage-1 signals (ORP, H₂ share) carry information within periods (R² 0.44) and add to stage 2 under a held-out period (0.16 → 0.44). There is no lead (lags 1–3 ≤ 0) and no significant Granger-type test. | §7.4.6 |
| Q3g. How should stage-2 output be related and predicted? | **Relationship:** report whole-run and within-period r together. The stable relations are stage-2 signals: COD removal +, ORP −, pH +. All stage-1 output signals reverse sign. **Prediction:** MPR's own last 3 days + S2 pH, ORP and gas shares (Ridge, refitted daily) is the best predictor 1–3 days ahead (skill +16 / +21 / +10 % vs persistence, 48–50 rolling forecasts, 95 % intervals include 0), with an honest 80 % interval (coverage 79–86 %). Adding stage-1 signals makes it worse. Pilot: persistence. | §7.6 |

**In one sentence:** stage-1 features and output **do not predict stage-2 output across operating conditions**. The apparent prediction comes from the shared operating schedule, and the whole-run negative relation is a between-period effect. **Within a stable condition**, stage 1 carries a real, positive, short-range (0–2 day) signal about stage 2. It is too small to forecast MPR: in a causal forecast it adds nothing to stage 2's own data (§7.6.2). The best practical predictor of MPR uses MPR's own recent values and stage 2's own daily readings.

# 8. Which features deserve the most attention

Full outputs: [results/feature_focus/](results/feature_focus/).

**Can the daily readings stand in for the laboratory analyses?** Ridge and RF models estimated each COD/sugar value from the same day's readings and were tested on an unseen operating period.

- **Lab: no.** Every estimate is worse than simply carrying the previous laboratory result forward (MAE 1.23–6.56×).
- **Pilot: not for COD.**

The sugar and COD values therefore cannot be replaced by a model. They have to be analysed, and they are analysed only every ~2 days.

![Estimating the laboratory analyses from the daily readings](results/feature_focus/lab_scale/assay_estimate_performance.png)

**Feature importance** (sign-aligned GRA + SHAP; H₂/CH₄/CO₂ content excluded because they define production):

| Rank | HPR feature | Rate | MPR feature | Rate |
|---:|---|---:|---|---:|
| 1 | S1 Sugar removal | 19.6 % | **S2 ORP** | 18.2 % |
| 2 | S1 Outlet sugar | 14.0 % | S2 Outlet COD | 12.8 % |
| 3 | **S1 ORP** | 12.2 % | S2 COD removal | 10.9 % |

**Focus list.** Each variable is grouped by its GRA/SHAP rank, whether its association holds within operating periods, and how often it is available.

| Group | Lab scale | Pilot scale |
|---|---|---|
| **1. Focus first** (important, analysed only every ~2 days) | **S1 Sugar removal** (HPR #1) and **S1 Outlet sugar** (HPR #2): 54 % of the HPR importance and 35 % of the MPR importance, and no model can stand in for them | **S1 VSS** (HPR #3) and **S1 Outlet COD** (HPR #4) |
| 2. Follow daily (important and confirmed) | S2 ORP (MPR #1), S1 ORP (HPR #3) | S2 pH (MPR #1), S1 pH (HPR #2) |
| 3. Important but trend-driven: confirm first | S2 Outlet COD, S2 COD removal | S1 COD removal, S2 VSS |
| 4. Lower | pH, gas shares, inlet values | ORP, temperature |

![Focus list](results/feature_focus/lab_scale/focus_list.png)

**Lab vs pilot:**

- Stage 1 is similar at both scales (H₂ share 38 %, sugar removal ≈ 90 %), but the pilot makes half the H₂ per litre.
- Stage 2 differs most (COD removal 25 % vs 64 %).
- Only "focus on the between-stage organic load" carries over; the detailed rankings do not.

# 9. Discussion: contribution to the production process

## 9.1 Ranking (Q1) → what operators must watch

- **Stage 1:** the H₂ share of the biogas and the degree of sugar conversion carry 82 % of the explanatory power. The H₂ share is the fastest indicator: a fall warns of an H₂ loss before the daily HPR is computed.
- **Stage 2:** ORP and COD removal carry 83 %.
- **Method:** GRA alone misranks the negative indicators (CO₂, ORP). Rankings used to choose which variables to follow must preserve the sign.

## 9.2 Effects (Q2) → operating targets to test

**Stage 1:**
- keep the H₂ share above ~40 % and sugar removal above ~88 %;
- below these thresholds HPR drops by several L/L/d;
- the best observed condition was 60 % molasses at pH ≈ 6;
- in the young pilot, S1 pH above ~6.1 went with more H₂.

**Stage 2:**
- keep ORP below about −515 mV; above it, MPR fell by ~0.6 L/L/d (about 70 % of the mean MPR);
- a rising ORP is an early warning (oxygen ingress, overload, inhibition);
- COD removal above ~72 % marks well-performing days;
- in the pilot, pH recovery towards 7.3 drove CH₄.

These thresholds were observed in one run each. They are candidate setpoints to confirm, not proven optima.

## 9.3 Machine learning → estimating each stage's own output

- RF/XGBoost estimate same-day HPR and MPR from the stage's own features with CV R² 0.69–0.79, and 0.41–0.53 for a new period.
- Four features per stage suffice.
- These models can cross-check the recorded production and fill days whose value is missing. They depend on the removal %, analysed only every ~2 days.

## 9.4 Stage 1 → stage 2 (Q3) → how the stages interact

- Stage 1 does **not** predict stage 2 across operating conditions. The relation has two parts:
  - **between conditions**, a negative substrate trade-off: what stage 1 does not convert goes to stage 2;
  - **within a condition**, positive, short-range co-variation (0–2 days).
- **Operational consequences:**
  1. **Do not trade stage-1 conversion for stage-2 methane.** When stage 1 failed (pH 5.5), MPR rose to 1.21 L/L/d, but stage 2 recovered only 13 % of the lost H₂ energy, and the process energy halved (63 → 30 kJ/L/d). At lab scale the energy target is met by keeping stage 1 productive.
  2. **Within a steady condition**, a rise in stage-1 HPR or H₂ share (fall in CO₂ share) is a **qualitative cue that CH₄ will be higher in the next 1–2 days**. It does not improve a causal forecast (§7.6.2).
  3. **After any operating change, stage-1 signals say nothing reliable about stage 2** until the new relation has been learned. Stage-2-only interventions (HRT) are invisible to stage 1. Forecasting models must be retrained per condition.
  4. **To predict MPR**, use its own last three days plus stage-2 pH, ORP and gas shares, refitted daily, with an 80 % interval (§7.6.3). A measured MPR outside the interval is an alarm.
- What actually passes from stage 1 to stage 2 is the **organic load**. It is analysed only every ~2 days. This is why stage-1 signals are indirect and unstable predictors of stage 2.

## 9.5 Overall implication

Ranking, effects, machine learning and the cross-stage analysis all point to **the organic load between the stages**:

- it is the top-ranked HPR signal;
- its removal % sets MPR;
- it is what stage 1 hands to stage 2.

**The between-stage organic load deserves the most attention of all recorded features.** Following it more closely would replace the unstable, indirect stage-1 → stage-2 relation with a direct measurement. It is group 1 of the focus list at both scales.

# 10. Hypotheses for the next run

| # | Hypothesis | Test | Evidence here |
|---|---|---|---|
| H1 | Following the between-stage organic load more closely makes stage-2 output predictable | Analyse outlet sugar and COD every day for a run; test whether they beat persistence for next-day MPR | §7, §8 |
| H2 | S1 pH 6.0 gives more H₂ than pH 5.5 at 60 % molasses | Alternate ≥ 7-day pH blocks, each repeated | 8.64 vs 1.52 L/L/d, confounded with the feed-line fault |
| H3 | Keeping S1 H₂ share > 40 % and sugar removal > 88 % keeps HPR high | Log online; relate to HPR in a new run | §5.1 thresholds |
| H4 | S2 ORP below −515 mV gives ~0.6 L/L/d more CH₄ | Continuous ORP logging; ORP-controlled periods | §5.1, within-period ρ −0.24 |
| H5 | Between conditions, lower stage-1 conversion raises stage-2 CH₄ but lowers total energy | Vary stage-1 pH stepwise (each step repeated); measure sugar passed on and energy of both stages | §7.5: 5× sugar, +31 % MPR, 13 % energy recovered |
| H6 | A stronger feed raises H₂ within an operating condition | Feed-concentration steps at constant molasses share and pH | Inlet sugar ρ +0.39 |
| H7 | Pilot stage-2 performance is limited by start-up time | Run the pilot ≥ 60 days at constant feed | Pilot S2 COD removal 25 % |
| H8 | Within a steady condition, stage-1 HPR (H₂/CO₂ split) leads MPR by about 1 day, positively | Pre-register the period-adjusted Granger-type test on a new steady-state run | §7.4.4–7.4.5: within-period R² 0.32, Holm p = 0.026 |

# 11. Limitations

- **One run per scale.** Every operating change happened once and is confounded with time; the S1–S2 relation could not be tested under repeated conditions. The between-period trade-off rests on one pH change, which also coincided with a feed-line fault.
- **Within-period tests use shuffled CV on interpolated assays.** The roll-inside-period placebo controls for this, but neighbouring days still share interpolated assay values.
- **Sparse assays.** There are 35 lab and 15 pilot assay days; the others are interpolated, which favours the assay features in shuffled CV and SHAP.
- **Gas composition is partly the output.** HPR = gas flow × H₂ share.
- **Short test sets.** 16 / 6 random days and 15 forecast days give wide uncertainty.
- **Short pilot run** (29 days): no reliable model and no next-day forecast.
- **Which-day results are close.** In §6.4 the single-day skills differ by a few percent and most 95 % intervals include 0. Only yesterday's GRA features for tomorrow's MPR give a clearly significant gain. Finer rankings of days are not robust.
- **Interpolated assays in the forecasts.** §6.4 uses the same preprocessed data as every other step. A missing assay day is filled between the two measured days around it, so its value partly reflects the next measurement. Forecasts that use assay features may therefore be slightly optimistic.
- **Assumed pilot headers.** The stage-1 `CH4` columns are read as H₂; this needs confirmation.

# 12. Conclusions

1. **Q1, ranking.**
   - Lab HPR: H₂ share and sugar removal (82 % of importance).
   - Lab MPR: ORP and COD removal (83 %).
   - Pilot: COD removal and pH (S1); pH (S2).
   - Daily-change features rank low.
   - GRA alone is unreliable because it ignores sign.
2. **Q2, effects.**
   - HPR jumps by ~5 L/L/d as the H₂ share rises through 30–40 %, and by ~1.4 L/L/d above 88 % sugar removal.
   - MPR is ~0.6 L/L/d higher below −515 mV ORP and rises above 72 % COD removal.
   - Level values matter, not daily changes.
3. **Each stage's own output** is predictable at lab scale (RF/XGBoost, CV R² 0.69–0.79) with four features per stage.
   **Forecasting 1–2 days ahead** from the top-ranked features works only together with the output's own past (§6.4):
   - for MPR, yesterday's features (day t−1) are the strongest day (+8 to +14.5 %); ORP and pH act within 1 day, COD removal after 2–3 days;
   - for HPR, no earlier day adds reliably, and "tomorrow = today" is as good.
4. **Q3, stage 1 → stage 2.** Stage-1 features and output do **not** predict stage-2 output across operating conditions:
   - the shuffled R² of 0.74 is no better than the period label or misaligned data;
   - time-ordered R² ≤ −0.37; held-out period +0.27 vs +0.62 for S2's own features;
   - next-day test R² ≤ −6.9 without stage-2 data.
   The negative whole-run relation is a between-period effect (Simpson's paradox). **Within a condition**, stage 1 explains ~30 % of day-to-day MPR, leads it by ~1 day with a positive sign, and adds to stage-2 data (R² 0.25 → 0.57 at lag 1). Lowering S1 pH sent five times more sugar to stage 2, but only 13 % of the lost H₂ energy came back as CH₄.
   **Predicting stage 2:** the stable relations of MPR are stage-2 signals (COD removal +, ORP −, pH +). The best 1–3-day predictor is MPR's own past plus stage-2 daily readings (skill +10 to +21 % vs persistence over 48–50 rolling forecasts, 80 % interval coverage 79–86 %). Stage-1 signals do not improve it.
5. **For the process:**
   - predict MPR from its own last days plus stage-2 pH, ORP and gas shares (+16–21 % vs persistence, 80 % interval);
   - keep stage 1 productive: stage 2 does not make up for its losses;
   - use stage-1 H₂ share/HPR as a 1–2-day early cue for CH₄ within a steady condition;
   - watch H₂ share and ORP;
   - give the between-stage organic load the most attention: it is group 1 of the focus list at both scales;
   - test H1–H8 in a pre-registered next run.

# Appendix. File map

| Folder | Content |
|---|---|
| [results/feature_analysis/](results/feature_analysis/)`<scale>/<stage>/` | `feature_table.csv` (every feature: description, statistics, ranking, effect), `gra_vs_shap.png`, `shap_dependence.png`, `shap_beeswarm.png`, `gra_ranking.png`, `gra_sensitivity.csv`, `variable_*.png`, `cross_validation.csv/.png`, `delta_contribution.csv/.png`, `r2_table`/`mse_table` and curves per prefix, per-model test scatters, `production_timeline_3d.png` |
| [results/cross_stage/](results/cross_stage/)`<scale>/` | Stage 1 → stage 2: `cross_stage_scores.csv`, `cross_stage_r2_by_lag.png`, `cross_stage_correlation.csv/.png`, `cross_stage_shap_importance.csv`, `cross_stage_shap.png`; link tests: `period_decomposition.csv/.png`, `period_relation.csv/.png`, `placebo_shift.csv/.png`, `period_holdout.csv/.png`, `within_period.csv`, `within_period_r2.png`, `within_period_coefficients.csv`, `granger_tests.csv/.png`, `energy_by_period.csv/.png` |
| [results/stage2_prediction/](results/stage2_prediction/)`<scale>/` | Stage-2 output: `mpr_relationship.csv/.png` (whole-run vs within-period r of every signal), `rolling_forecasts.csv`, `forecast_skill.csv/.png`, `forecast_intervals.csv`, `forecast_timeline.png`, `forecast_period_errors.csv`, `forecast_equation.csv/.png` |
| [results/ranked_forecast/](results/ranked_forecast/)`<scale>/<stage>/` | HPR and MPR 1–2 days ahead from the top-5 features: `top_features.csv`, `lagged_correlation.csv/.png`, `rolling_forecasts.csv`, `forecast_skill.csv`, `day_importance.png`, `lag_ablation.csv`, `day_weights.csv/.png`, `forecast_timeline.png`, `strongest_day.csv`; top level: `strongest_day_summary.csv/.png`, `ranking_comparison.csv` |
| [results/coupled_timeseries/lab_scale/](results/coupled_timeseries/lab_scale/) | Next-day MPR forecast: 522 candidates, selected models, test metrics, timelines, delay and autocorrelation diagnostics, bootstrap benefit, importance rate, SHAP |
| [results/feature_focus/](results/feature_focus/)`<scale>/` | `monitoring_dataset.csv/.xlsx` and its dictionary, `assay_estimate_*`, `good_ranges*`, `operating_*`, `feature_importance*`, `focus_list.csv/.png`; `scale_comparison/` |
| `results/run_manifest.json` | Source hash, versions, run times and file counts |
