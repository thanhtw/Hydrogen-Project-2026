# Hydrogen and methane production: feature analysis and sensor design

*Vietnamese translation: [ANALYSIS_REPORT_VI.md](ANALYSIS_REPORT_VI.md). How to run the code: [README.md](README.md).*

This report has two main parts, in order:

1. **Feature analysis.** Which workbook inputs explain hydrogen production (HPR, stage 1) and methane production (MPR, stage 2)? Do the marked groups `Feature` and `UseFeature` need to be analysed separately?
2. **Sensor design.** Which signals and operating values go with high production, and which physical sensor should be integrated first in the next run?

A short third part covers the next-day methane forecast, which uses the same data over time.

All production rates and errors are in L/L/d (MSE in (L/L/d)²). S1 and S2 mean stage 1 (the H₂ reactor) and stage 2 (the CH₄ reactor).

## Summary

| Question | Answer on the current data |
|---|---|
| Should `Feature` and `UseFeature` be analysed separately? | **No.** UseFeature re-encodes three of Feature's signals: pH (as ΔpH2), sugar and COD (as removal % instead of residual %). Its other four inputs are daily changes, which hardly relate to same-day production (\|r\| ≤ 0.1 in lab stage 1). The analysis now uses one **Combined** set: the union of the two groups with those duplicates removed ([§1.2](#12-feature-usefeature-or-combined)). |
| Is Combined better? | It scores the same as Feature (best cross-validated R² 0.69 vs 0.73 in lab stage 1, 0.79 vs 0.80 in stage 2), and both clearly beat UseFeature. It is preferred because it contains every marked signal exactly once and lets the ranking decide, not because it scores higher. |
| What do daily-change (Δ) values add over level values? | **Nothing independent.** Level inputs explain production (R² 0.74 / 0.80); Δ inputs alone give ≈ 0 and adding them gives no gain. Their only signal is ΔH₂ → change in HPR, which is part of the production formula ([§1.4](#14-level-values-vs-daily-change-δ-values)). |
| Which inputs matter (lab)? | Stage 1: H₂ content, then sugar removal and CO₂ content (SHAP). Stage 2: ORP, then COD removal. Daily changes add almost nothing. |
| Pilot scale | 29 days. No model predicts pilot HPR under cross-validation (R² ≈ 0). Pilot MPR reaches R² 0.51 (SVM). The single 6-day test split gives misleading scores. |
| Which sensor first? | An online **COD/sugar (organic-load) analyser between the stages**. This is priority 1 at both scales ([§2.5](#25-sensor-priority)). |
| Does stage-1 information improve next-day MPR? | Slightly, and only through HPR itself: test MSE 0.0148 vs 0.0247 without it. Simply repeating today's MPR is still chosen by validation ([§3](#part-3-next-day-methane-forecast)). |

**What this establishes.** Each scale is one run, and every operating change was made once and is confounded with time. The rankings are **hypotheses for the next experiment, not proven setpoints or causal effects** ([§5](#5-limitations)).

## 0. Data and preprocessing

The workbook `Data/Data-v2.xlsx` holds two two-stage runs.

| Scale | Reactors | Run analysed | Lab-assay days (COD/sugar) |
|---|---|---|---:|
| Lab | 2 L + 2 L | days 0–80 (81 days) | 35 |
| Pilot | 60 L + 550 L | official run, days 0–28 (29 days); a failed 5-day start is excluded | 15 |

The pilot stage-1 sheet labels its gas columns `CH4 conetnt` / `Methane production rate`, but they hold the H₂ share and hydrogen production. The loader renames the headers; the values are untouched.

**Missing data: one rule, in the preprocessing step.** Every value in the workbook is used as recorded. Operator remarks such as `排氣管線未接，數據缺失` (day 58, lab stage 1) do not change or drop any value. Cells that are actually empty are filled the way the example paper does (Wang et al., *Int. J. Hydrogen Energy* 68 (2024) 388–397, §2.1):

- **Method:** pandas linear `interpolate()` along cultivation time, inside each run. Runs are never joined.
- **Inputs:** filled in pandas' default forward direction. In practice these are mainly the lab assays, measured every ~2 days, so 44 of 79 lab days have interpolated assay values.
- **Production (the Label):** filled only between two measured days, never extrapolated. No production value is missing in the current workbook.
- **Dropped:** rows still incomplete after filling, i.e. days 0–1, before the first assay.

This leaves **79 lab days per stage** (63 training / 16 test in the paper-style split, seed 42) and **29 pilot days** (23 / 6). Interpolated assays are straight lines between real measurements, not new measurements. Code: [hydrogen_gra/preprocessing.py](hydrogen_gra/preprocessing.py).

# Part 1. Feature analysis

## 1.1 Method

The workflow follows the example paper and adds two checks:

- **GRA** (grey relational grade, Deng, ξ = 0.5, min–max then mean scaling). It orders the inputs. **It is computed on the training rows only**, because the order decides which prefixes are tested on the test rows.
- **SHAP.** A 100-tree Random Forest is fitted on the training rows, and TreeSHAP explains it in L/L/d.
- **Five models** (SVM, DT, RF, XGBoost, KNN with 5 neighbours) for every GRA prefix *k* = 1 … all inputs. This is the paper-style random 80/20 split with MinMax scalers fitted on the training rows.
- **Added: cross-validation.** One random test split of 16 (lab) or 6 (pilot) days is too noisy to choose between input sets. Each set and model is therefore also scored by:
  - **10 × 5-fold shuffled CV:** the mean R² is the main comparison score;
  - **time-ordered 5-fold CV:** contiguous blocks of days, so an interpolated assay day cannot be predicted from its own neighbours. This is the stricter score.

## 1.2 Feature, UseFeature or Combined?

**What the workbook groups contain (lab stage 1):**

| Signal | Feature | UseFeature | Combined |
|---|---|---|---|
| H₂ content, CO₂ content | ✓ | | ✓ |
| pH | ✓ | as ΔpH2_normalization = (pH − reference) × 100 | ✓ (pH) |
| Sugar | Residual sugar % | Sugar removal % = 100 − residual | ✓ (removal %) |
| COD | Residual COD % | COD removal % = 100 − residual | ✓ (removal %) |
| Daily changes ΔH₂, ΔCO₂, ΔpH1, ΔORP | | ✓ | ✓ |

The loader detects exact re-encodings (|r| > 0.999 between two inputs) and keeps the direct form. The dropped pairs are recorded in `analysis.json` (`combined_duplicates_dropped`). The same three duplicates occur on every sheet. On the pilot stage-2 sheet, pH and ΔpH2 are even both marked `Feature`.

**Scores** ([feature_set_comparison.csv](results/feature_groups/lab_scale/1st_stage/feature_set_comparison.csv), one per stage folder):

| Sheet | Input set (inputs) | Best CV R² (model) | Mean CV R² of 5 models | Best time-ordered CV R² |
|---|---|---:|---:|---:|
| Lab S1 (HPR) | Feature (5) | **0.73** (SVM) | **0.66** | 0.41 |
| | UseFeature (7) | 0.61 (RF) | 0.52 | 0.12 |
| | Combined (9) | 0.69 (RF) | 0.64 | **0.41** |
| Lab S2 (MPR) | Feature (6) | **0.80** (KNN) | 0.73 | **0.56** |
| | UseFeature (7) | 0.74 (KNN) | 0.69 | 0.55 |
| | Combined (10) | 0.79 (KNN) | **0.75** | 0.53 |
| Pilot S1 (HPR) | all three sets | 0.00 to 0.03 | −0.17 to −0.31 | < 0 |
| Pilot S2 (MPR) | Feature / UseFeature / Combined | 0.51 / 0.42 / 0.51 (SVM) | 0.21 / 0.11 / 0.21 | 0.23 / 0.13 / 0.22 |

![Input sets compared, lab stage 1](results/feature_groups/lab_scale/1st_stage/feature_set_comparison.png)

**Reading:**

- **UseFeature is the weakest set** on every sheet. Its unique inputs, the daily changes, carry little same-day information. Its useful content (pH, sugar, COD) is already in Feature.
- **Combined ≈ Feature.** The differences (≤ 0.04 in best CV R²) are within the spread between CV repeats (SD 0.01–0.13). Adding the daily changes neither helps nor clearly hurts.
- **Time-ordered CV is much lower than shuffled CV** (lab S1: 0.41 vs 0.73). Part of the shuffled score comes from interpolated assay days whose neighbours are in the training data, and from the run's slow trend. The time-ordered score is the realistic one for a new run.
- **Pilot.** HPR cannot be predicted from these inputs on 29 days. The paper-style 6-day test split nevertheless shows all-input R² up to 0.59 for pilot S1 and −5.4 to 0.25 for pilot S2: **a single 6-day split cannot be interpreted.**

**Decision.** Keep one Combined set. The separate Feature/UseFeature analyses are no longer produced; the comparison table above is kept as the evidence.

## 1.3 Which inputs matter (Combined, lab scale)

Files: [results/feature_groups/lab_scale/1st_stage/Combined/](results/feature_groups/lab_scale/1st_stage/Combined/) and `2nd_stage/Combined/`.

| Stage | GRA order (training rows) | Mean \|SHAP\| (L/L/d), top inputs |
|---|---|---|
| S1 → HPR | H₂ content 0.885, pH 0.836, Sugar removal 0.828, COD removal 0.818, ΔH₂ 0.780, ΔpH1, ΔORP, ΔCO₂, CO₂ content 0.678 | **H₂ content 1.82**, Sugar removal 0.62, CO₂ content 0.24, COD removal 0.15; all others ≤ 0.06 |
| S2 → MPR | COD removal 0.992, pH 0.989, ΔH₂, ΔCH₄, ΔpH1, ΔORP, CH₄ content, Sugar removal, H₂ content 0.957, ORP 0.955 | **ORP 0.224**, COD removal 0.085; all others ≤ 0.02 |

![Stage-1 SHAP](results/feature_groups/lab_scale/1st_stage/Combined/shap_beeswarm.png)

**Reading:**

- **Stage 1.** H₂ content dominates. It is partly the target's own formula (HPR = gas flow × H₂ share ÷ volume), so its importance is expected and not an independent explanation (Part 2 therefore excludes it). After it come the organic-load signals: sugar and COD removal.
- **Stage 2.** ORP and COD removal carry nearly all of the model's information.
- **GRA and SHAP disagree.** Deng GRA ignores sign. It puts ORP last in stage 2 and CO₂ content last in stage 1, although both correlate strongly (negatively) with production. The stage-2 grades lie within 0.037 of each other, so the GRA order there is nearly arbitrary. The min–max-only GRA agrees only moderately (Spearman 0.60 for S1, 0.53 for S2; `gra_sensitivity.csv`). **Do not use the GRA order on its own.**

**Paper-style prefix sweep** (`r2_table.csv`; random 16-day test, reused for every prefix):

- **Stage 1:** the first 4 GRA inputs (H₂ content, pH, sugar and COD removal) reach R² 0.79–0.85 with SVM, DT and RF. All 9 inputs give 0.59–0.81.
- **Stage 2:** 7 inputs give R² 0.84 (SVM, KNN). All 10 inputs give 0.50–0.82 (KNN best, MSE 0.0125).

Because the test rows are reused to pick *k*, the best prefix is descriptive, not a validated minimum set.

## 1.4 Level values vs daily-change (Δ) values

The workbook's `UseFeature` group was meant to be the change (Δ) view and `Feature` the level view. Strictly, UseFeature also holds two levels (the removal %) and ΔpH2_normalization, which is pH minus a fixed reference, i.e. a level too. So this analysis splits the Combined set by what each input *is*:

- **Level:** the value on the day: gas content, pH, ORP, sugar and COD removal %.
- **Delta:** today minus yesterday: ΔH₂ (or ΔCH₄), ΔCO₂, ΔpH1, ΔORP.

**Question.** What does a Delta input contribute beyond the Level inputs? Each set (Level, Delta, Level + Delta) is scored, with the five models under 5 × 5-fold and time-ordered CV, for two targets:

- **production level** on the same day, as in §1.2–1.3;
- **daily change in production** (today minus yesterday), which is what a change input naturally describes.

A second variant removes the produced gas's own content and its change (H₂ for stage 1, CH₄ for stage 2), because production = gas flow × content.

Files: `delta_contribution.csv/.png`, `delta_contribution_models.csv` and `delta_correlation.csv` in each stage folder, for example [lab stage 1](results/feature_groups/lab_scale/1st_stage/delta_contribution.csv).

| Lab, best CV R² | Level | Delta | Level + Delta | Delta share of SHAP |
|---|---:|---:|---:|---:|
| S1, production level | **0.74** | −0.05 | 0.70 | 7 % |
| S1, daily change | −0.06 | **0.33** | 0.28 | 74 % |
| S1, daily change, without H₂ content / ΔH₂ | −0.20 | −0.21 | −0.24 | — |
| S2, production level | **0.80** | 0.03 | 0.79 | 10 % |
| S2, daily change | −0.12 | 0.09 | −0.16 | 56 % |

![Level vs Delta inputs, lab stage 1](results/feature_groups/lab_scale/1st_stage/delta_contribution.png)

**Findings:**

1. **Production level is explained by Level inputs only.** On their own, the Delta inputs score R² ≈ 0 at both stages. Adding them to the Level inputs does not raise the score (0.74 → 0.70 and 0.80 → 0.79). The Random Forest gives them only 7–10 % of its SHAP importance.
2. **A change explains a change, but only through the formula.** In lab stage 1, the Delta inputs predict the daily change in HPR (R² 0.33; 0.22 time-ordered). That comes entirely from ΔH₂ content (r = +0.75 with the HPR change), which is the change in a factor of HPR itself. Without ΔH₂ and H₂ content, nothing predicts the daily change (R² < 0).
3. **The process deltas carry no same-day signal.** ΔCO₂, ΔpH1 and ΔORP have |r| ≤ 0.17 with production and with its change, in stage 1 and stage 2 alike.
4. **Pilot:** no input set explains the daily change, and Delta inputs add nothing to the level model (pilot S2: Level 0.51, Level + Delta 0.48).

**Why.** A daily difference keeps the measurement noise of two days but removes the slowly changing state of the reactor, which is what production follows. The level values of pH, ORP and the organic load describe that state. A process change such as a pH step shows up in production over several days, not as a same-day matching jump.

**Consequence.** Keep the Level inputs as the core input set. The Δ columns can stay in Combined (they do not hurt much) but should not be expected to add information. If changes are wanted, use them for a change target with the right lag, e.g. Part 3's next-day forecast. There, too, the upstream process changes did not help.

## 1.5 What Part 1 does and does not establish

- It shows **which recorded signals move with same-day production in this run**. It is a soft-sensor (nowcast) view, not a forecast.
- Interpolation runs over the whole series before the random split, so shuffled scores are optimistic; the time-ordered CV shows by how much.
- **Lab stage-1 ORP is not marked in either group**, although ORP is a key stage-1 signal in Part 2. Only ΔORP is marked. Marking `ORP (mV)` as an input for stage 1 is recommended.

# Part 2. Sensor design

Part 2 works on **physical sensor signals** rather than the workbook groups. It adds the measurements that were not marked (inlet/outlet COD and sugar, ORP, biogas, settings) and maps each signal to the sensor that would deliver it. Full outputs: [results/sensor_design/](results/sensor_design/), one folder per scale plus `scale_comparison/`. Each scale also has a monitoring dataset, `sensor_dataset.csv`/`.xlsx`, with every signal per day and its sensor, and a flag for whether each value was measured or interpolated.

**Sensor map** ([sensor_catalog.py](hydrogen_gra/sensor_catalog.py)):

| Sensor | Location | Now | Signals |
|---|---|---|---|
| S1 / S2 pH probe, ORP probe | reactor | online | pH, ORP |
| S1 / S2 gas analyser + flow meter | gas line | online | gas shares, biogas rate, **HPR / MPR (outputs)** |
| Feed COD/sugar analyser | stage-1 inlet | lab assay | Inlet sugar, Inlet COD |
| Between-stage COD/sugar analyser | stage-1 outlet = stage-2 inlet | lab assay | S1 Outlet sugar/COD, and with the other analysers the S1 and S2 removal % |
| S2 outlet COD/sugar analyser | stage-2 outlet | lab assay | S2 Outlet sugar/COD |
| Temperature probes, VSS (biomass) | reactors | pilot only | Temperature (online), VSS (lab assay) |

**Lab operating periods** (from the workbook remarks, checked at run time): start-up (days 0–12); S2 HRT 144 h (13–19); 20 % molasses (20–36); 40 % (37–50); 60 % at S1 pH ≈ 6 (51–65); feed-line fault (66–68); 60 % at S1 pH 5.5 (69–80).

![Production through the lab operating periods](results/sensor_design/lab_scale/operating_periods_timeline.png)

## 2.1 A. Can online sensors replace the lab assays?

For each COD/sugar assay, Ridge and Random Forest models estimate the assay from same-day online signals. They are tested on an unseen operating period and on the days after day 65. The baseline is carrying the previous lab result forward.

- **Lab: no.** Every soft sensor is worse than the previous lab value (MAE ratio 1.23–6.56).
- **Pilot: not for COD** (ratio ≥ 0.98). For stage-1 outlet sugar a forest beats the previous value (0.57–0.64), but only on 4–9 test days.

So the organic load passed between the stages **has to be measured directly**.

![Soft-sensor performance](results/sensor_design/lab_scale/soft_sensor_performance.png)

## 2.2 B. Which values go with high production?

A **whole-run** Spearman correlation is compared with a **within-period** correlation, computed after removing each operating period's mean. The within-period interval is a 95 % block bootstrap. Only signals whose within-period interval excludes 0 are candidates; a signal that moves only with the run's trend is not.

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

Pilot candidates: S1 pH (+0.29) and S1 VSS (+0.64) for HPR; S2 pH (+0.51) and S1 Outlet COD (+0.56) for MPR. The only association that holds within periods at both scales is S2 sugar removal ↔ MPR (negative).

![HPR associations](results/sensor_design/lab_scale/good_range_association_HPR.png)

## 2.3 C. What did the operating changes do?

| Lab period | HPR (95 % interval) | MPR |
|---|---|---|
| 40 % molasses | 6.66 (6.28–7.01) | 0.93 |
| **60 % molasses, S1 pH ≈ 6** | **8.64** (8.33–9.12) | 0.92 |
| Feed-line fault (3 days) | 2.06 | 1.07 |
| 60 % molasses, S1 pH 5.5 | **1.52** (1.19–1.91) | **1.21** |

- **Best H₂ condition:** 60 % molasses at pH ≈ 6. Raising molasses from 40 to 60 % raised HPR by 15 %.
- **Feed-line fault:** HPR fell by 84 %. The pH change to 5.5 came 3 days later, so **the pH effect cannot be separated from the fault**.
- **Stage trade-off:** MPR was highest exactly when stage-1 H₂ production collapsed, suggesting that unconverted sugar moved on to stage 2.
- **Pilot:** sealing the leaking lids raised measured HPR by 67 %, which is partly measurement recovery. HPR then fell from day 14 under 0.25 ml/L antifoam, which was cut on day 22 *because of* that fall.

## 2.4 D. Which signals matter most? (GRA + SHAP)

Both targets are ranked on the 79 lab days (assays interpolated as in §0). The ranking combines two methods:

- **GRA, sign-aligned.** Negatively related signals are mirrored first, which fixes the sign problem seen in §1.3.
- **SHAP** of a small forest.

H₂/CH₄ content and stage-1 CO₂ content are excluded because they define production. **Importance rate %** is the averaged, normalised score.

| Rank | HPR signal (sensor) | Rate | Rank on measured days only | MPR signal (sensor) | Rate |
|---:|---|---:|---:|---|---:|
| 1 | S1 Sugar removal (feed + between-stage analysers) | 19.6 % | 3 | **S2 ORP** (S2 ORP probe) | 18.2 % |
| 2 | S1 Outlet sugar (between-stage analyser) | 14.0 % | 5 | S2 Outlet COD (S2 outlet analyser) | 12.8 % |
| 3 | **S1 ORP** (S1 ORP probe) | 12.2 % | **1** | S2 COD removal | 10.9 % |
| 4 | S1 Inlet sugar (feed analyser) | 12.1 % | 6 | HPR (same day) | 9.6 % |
| 5 | S1 pH | 11.3 % | 2 | S1 pH | 8.9 % |

**Reliability:**

- **HPR ranking: weak.**
  - GRA and SHAP disagree (ρ = −0.52).
  - The forest fails on an unseen operating period (R² −0.16).
  - The order changes on measured-only days (ρ = +0.57).
  - The robust reading is "organic-load signals plus S1 ORP", not an exact order.
- **MPR ranking: moderate.**
  - The top 4 are the same on measured days (ρ = +0.90).
  - The forest keeps R² 0.61 on an unseen period.
  - S2 Outlet COD and S2 COD removal are trend-only (part B).
- **Pilot.**
  - HPR: S1 COD removal, S1 pH, S1 VSS.
  - MPR: S2 pH, S1 Outlet COD, S2 VSS.
  - The shared signals rank in unrelated orders at the two scales (ρ = −0.68 for HPR, −0.07 for MPR), so every ranking is run-specific.

![HPR sensor-signal importance](results/sensor_design/lab_scale/feature_importance_HPR.png)

## 2.5 Sensor priority

A sensor is ranked **priority 1** only if three things hold:

1. one of its signals is in the top 3 for HPR or MPR;
2. that signal holds within operating periods (part B);
3. it is not already measured online.

| Priority | Lab scale | Pilot scale |
|---|---|---|
| **1. Integrate first** | **Between-stage COD/sugar analyser**: 54 % of the HPR and 35 % of the MPR importance rate; cannot be soft-sensed (A). **Feed COD/sugar analyser**: needed for removal %; S1 Inlet sugar holds within periods | **Between-stage COD/sugar analyser**: 44 % HPR / 34 % MPR. **Stage-1 VSS (biomass) sensor**: S1 VSS holds within periods (ρ = +0.64) |
| 2. Already online: log continuously | S2 ORP probe (MPR #1), S1 ORP probe (HPR #3, #1 on measured days) | S1 and S2 pH probes (HPR #2, MPR #1) |
| 3. Trend-driven: verify first | S2 outlet COD/sugar analyser | Feed analyser (the feed was constant), S2 VSS |
| 4. Lower | pH probes, gas analysers + flow meters (needed anyway to measure production) | ORP and temperature probes, gas analysers |

![Sensor priority](results/sensor_design/lab_scale/sensor_priority.png)

**Conclusion.** Three independent views point to the same measurement point, **the organic load leaving stage 1 and entering stage 2**:

- importance (D);
- within-period association (B);
- failed soft sensors (A).

It is also the only priority-1 sensor at both scales. If only one new sensor can be added, it should be an online COD (or sugar/organic-load) analyser between the stages. The existing pH and ORP probes should be logged continuously rather than once a day.

## 2.6 Lab scale vs pilot scale

Files: [results/sensor_design/scale_comparison/](results/sensor_design/scale_comparison/).

- **Stage 1 is similar** at both scales: H₂ share 38 %, sugar removal ≈ 90 %. The pilot produces about half the H₂ per litre (3.40 vs 6.71 L/L/d) and is less reducing (S1 ORP −465 vs −529 mV).
- **Stage 2 differs most.** The pilot removes far less COD (25 % vs 64 %) and sugar (42 % vs 82 %), and its CH₄ share is lower (53 % vs 64 %). A young culture (29 days), the larger reactor and start-up leaks are possible reasons; the data cannot separate them.
- **What carries over:** the between-stage analyser as priority 1, and "online sensors cannot replace the COD analysers". **What does not:** the importance order of shared signals.
- **A correction.** The daily link between S1 outlet COD and S2 COD removal (r = +0.79) is largely arithmetic: the workbook's stage-2 inlet COD *is* the stage-1 outlet COD.

# Part 3. Next-day methane forecast

**Question.** At the end of day *t*, does stage-1 information improve the forecast of stage-2 MPR on day *t*+1?

**Design.**

- **Data:** lab scale only. The 29-day pilot run is too short (`results/coupled_timeseries/pilot_scale/Combined/not_run.json`).
- **Inputs:** only data available by day *t*. Assays are carried forward from their last measurement, not interpolated.
- **Validation:** forward validation on 60 development days.
- **Test:** the final 15 days (66–80), kept untouched.
- **Comparisons:**
  - persistence (repeat today's MPR);
  - MPR history;
  - stage-2 Combined signals;
  - stage-2 signals plus upstream **HPR**, stage-1 **process** signals, or **both**;
  - an importance-selected set from both stages.

Files: [results/coupled_timeseries/lab_scale/Combined/](results/coupled_timeseries/lab_scale/Combined/).

| Input set (best model by validation) | Validation MSE | Test MSE | Test R² | vs persistence |
|---|---:|---:|---:|---:|
| **Persistence** (chosen by validation) | **0.0133** | 0.0181 | −0.07 | — |
| MPR history (Ridge) | 0.0681 | 0.0164 | 0.03 | +9 % |
| Stage 2 (Ridge) | 0.0871 | 0.0247 | −0.46 | −36 % |
| **+ HPR** (Ridge, 3-day delay) | 0.0804 | **0.0148** | **0.12** | **+18 %** |
| + Process (Ridge) | 0.0686 | 0.1520 | −7.99 | −740 % |
| + Both (Ridge) | 0.0609 | 0.1596 | −8.45 | −782 % |
| Selected S1+S2 (S2 ORP, S2 H₂ content) | 0.0674 | 0.0167 | 0.01 | +8 % |

![Test MSE by input set](results/coupled_timeseries/lab_scale/Combined/test_mse_comparison.png)

**Reading:**

- **Persistence is still the validated choice.** Learned models train on only 14 days in the first validation fold, which inflates their validation error.
- **Upstream HPR helps a little.** It lowers the test error against Stage 2 by 0.0098 (block-bootstrap interval 0.0069–0.0152), consistent with the same-day within-period link in §2.2.
- **Stage-1 process signals make forecasts much worse.** The test period is a new regime: MPR is higher than ever, while stage-1 sugar removal and HPR have collapsed (§2.3). Models that learned the development-period relationships extrapolate and forecast about 0.34 L/L/d too low on average.
- **The next unobserved day (81)** is forecast at 1.223 L/L/d, the persistence value.

One run and 15 correlated test days do not establish a reliable minimum measurement set.

# 4. Hypotheses for the next run

Write these down, with their analysis method, **before** the next run starts, so the confirmation stays test-blind.

| # | Hypothesis | Test | Evidence here |
|---|---|---|---|
| H1 | An online organic-load analyser between the stages carries information the current sensors lack | Install it alongside daily lab assays; check agreement and whether it improves next-day MPR over persistence | 2.1, 2.4, 2.5; priority 1 at both scales |
| H2 | S1 pH 6.0 gives more H₂ than pH 5.5 at 60 % molasses | Alternate ≥ 7-day pH blocks, each repeated, with no equipment changes | 8.64 vs 1.52 L/L/d, confounded with the feed-line fault |
| H3 | More negative S1 ORP indicates more H₂ | Log ORP continuously; test whether it leads HPR | Within-period ρ −0.41; HPR #1 on measured days; same direction at pilot (n.s.) |
| H4 | A stronger feed raises H₂ within an operating condition | Feed-concentration steps at constant molasses share and pH | Inlet sugar ρ +0.39 |
| H5 | Low stage-1 conversion raises stage-2 CH₄ (substrate carry-over) | Vary stage-1 conversion; measure the energy balance of both stages | Highest MPR in the low-HPR period |
| H6 | More negative S2 ORP indicates more CH₄ | As H3, for stage 2 | Within-period ρ −0.24; MPR #1 (lab only) |
| H7 | Stage-1 biomass (VSS) tracks H₂ production | Daily VSS plus a candidate online biomass sensor at the pilot | Pilot ρ +0.64 |
| H8 | Silicone antifoam at 0.25 ml/L suppresses H₂ | Alternate antifoam doses with sealed lids | Pilot HPR decline from day 14; confounded with time |
| H9 | Pilot stage-2 performance is limited by start-up time | Run the pilot ≥ 60 days at constant feed | Pilot S2 COD removal 25 % after 29 days |

For a patent, see [PATENT_GRA_SHAP_VI.md](PATENT_GRA_SHAP_VI.md): GRA/SHAP rankings explain the choice of sensor location, but the evidence needed is a confirmation run (H1).

# 5. Limitations

- **One run per scale.** Every operating change happened once, in a fixed order. Lab-vs-pilot differences are not effects of scale alone.
- **Sparse assays.** There are 35 lab and 15 pilot assay days. Interpolated assay values are straight lines, and they favour the assay signals in random-split scores and SHAP. Compare the time-ordered CV and `rank_measured_only`.
- **Gas composition is partly the target.** HPR = gas flow × H₂ share. Part 1 keeps H₂ content as marked in the workbook; Part 2 excludes it.
- **Short pilot run** (29 days). Its ML scores are not interpretable, and no next-day forecast was possible.
- **Assumed pilot headers.** The stage-1 `CH4` columns are read as H₂; this needs confirmation from the experiment owner.
- **Bootstrap intervals** are exploratory: 3-day blocks are treated as independent, and the choice of periods and thresholds is not included.

# 6. File map

| Folder | Content |
|---|---|
| [results/feature_groups/](results/feature_groups/)`<scale>/<stage>/` | `feature_set_comparison.csv/.png` (Feature vs UseFeature vs Combined), `delta_contribution.csv/.png` (level vs Δ inputs), and `Combined/` with: GRA chart and sensitivity, SHAP beeswarm, one scatter per input, R²/MSE tables and curves per prefix, per-model test scatters, R² bar chart, 3D timeline, prediction CSVs |
| [results/sensor_design/](results/sensor_design/)`<scale>/` | Monitoring dataset, soft sensors (A), good ranges (B), operating periods and changes (C), GRA + SHAP importance and sensor priority (D), `provenance.json` |
| [results/sensor_design/scale_comparison/](results/sensor_design/scale_comparison/) | Lab vs pilot: design, signal distributions, importance and priority comparison, cross-stage links |
| [results/coupled_timeseries/lab_scale/Combined/](results/coupled_timeseries/lab_scale/Combined/) | Next-day MPR forecast: validation and test metrics, timelines, delay and autocorrelation diagnostics, bootstrap benefit, SHAP, cross-stage correlation |
| `results/run_manifest.json` | Source hash, versions, run times and file counts |

Internal models and provenance (`analysis.json`, `machine_learning.json`, `provenance.json`) are under `.analysis/`.
