# Sensor and operating-range design for the next run

*Vietnamese translation: [SENSOR_DESIGN_VI.md](SENSOR_DESIGN_VI.md).*

## Purpose and short answer

The next experiment should test a new sensor or measurement setup and chosen operating values. This analysis uses the existing runs to decide **what to measure** and **which values to test**. The workbook `Data/Data-v2.xlsx` now holds two two-stage runs, analysed separately with the same method:

- **Lab scale** (2 L + 2 L reactors, 81 days, 35 lab-assay days): parts A–D below.
- **Pilot scale** (60 L + 550 L reactors, 29 days of the official run, 15 lab-assay days): [Pilot scale](#pilot-scale-parts-ad).

A third section compares them: [Lab scale vs pilot scale](#lab-scale-vs-pilot-scale).

| Question | Lab scale | Pilot scale |
|---|---|---|
| **A.** Can existing online sensors replace the slow COD/sugar lab assays? | **No.** No soft sensor beat reusing the previous lab result for any of the 6 assays | **Not for COD.** For stage-1 outlet sugar a forest beat the previous lab result (error ratio 0.57–0.64), but only on 4–9 test days |
| **B.** Which values go with high Hydrogen (HPR) or Methane (MPR) production within one operating condition? | More negative **stage-1 ORP**, stronger **feed**, weakly more negative **stage-2 ORP** | Higher **stage-1 pH**, more **stage-1 biomass (VSS)**, higher **stage-2 pH**, higher **stage-1 outlet COD** (for MPR) |
| **C.** What did operating changes do? | Best HPR at 60 % molasses, pH ≈ 6 (8.6 L/L/d); feed-line fault −84 % | Sealing the leaking lids raised measured HPR by 67 %. HPR then fell from day 14; antifoam was cut on day 22 *because of* that fall |
| **D.** Which sensor signals matter most (GRA + SHAP), and which sensor first? | Organic-load signals for HPR; S2 ORP probe for MPR | S1 COD removal, S1 pH, S1 VSS for HPR; S2 pH, S1 outlet COD, S2 VSS for MPR |
| **Sensor to integrate first** | **Between-stage COD/sugar analyser** (+ feed analyser) | **Between-stage COD/sugar analyser** (+ stage-1 biomass/VSS sensor) |

**The one conclusion that holds at both scales:** integrate an online COD/sugar (organic-load) analyser **between the stages**. The detailed rankings do not carry over from lab to pilot: shared signals rank in almost unrelated orders (ρ = −0.64 for HPR, −0.07 for MPR). Treat every ranking as specific to its run.

For the role of GRA rankings and SHAP in a patent application, see [PATENT_GRA_SHAP_VI.md](PATENT_GRA_SHAP_VI.md) (Vietnamese).

**What this establishes.** These are **hypotheses for designed experiments, not proven setpoints**. Each scale is one run. Every operating change was made once and is confounded with time, and the two runs used different feeds and durations. A patent claim needs the controlled tests listed in [Hypotheses to test next](#hypotheses-to-test-in-the-next-run).

## Run and outputs

```bash
python -m hydrogen_gra.pipeline                       # all three steps (about 2½ min)
python -m hydrogen_gra.sensor_design                  # this step only (about 70 s)
python -m hydrogen_gra.sensor_design --data Data/Data-v2.xlsx
```

Results go to [results/sensor_design/](results/sensor_design/), one folder per scale plus the comparison:

| Folder | Content |
|---|---|
| [lab_scale/](results/sensor_design/lab_scale/) | Parts 0 and A–D for the lab run: 18 PNG, 13 CSV, 1 XLSX, `provenance.json` |
| [pilot_scale/](results/sensor_design/pilot_scale/) | The same files for the pilot run |
| [scale_comparison/](results/sensor_design/scale_comparison/) | Lab vs pilot: 3 PNG, 7 CSV |

Every table has a `sensor` column, and every chart labels a signal as `signal [sensor]`, so each result can be traced to the physical sensor that delivers it. Chart titles start with the scale.

## Data and operating periods

Both scales are prepared the same way. The lab scale is described here; pilot details are in [Pilot scale](#pilot-scale-parts-ad). Parts A–C use measured values only: lab assays are not interpolated, so they have 35 observed days each. Part D fills the assay gaps by the example paper's linear interpolation (see [part D](#d-which-sensor-signals-matter-most-and-which-sensor-comes-first-gra--shap)). The remark-flagged stage-1 day 58 (exhaust line disconnected) has its HPR and biogas rate set to missing. [measurement_inventory.csv](results/sensor_design/lab_scale/measurement_inventory.csv) lists every variable as an **online measurement** (daily: pH, ORP, gas content, biogas rate, production), a **lab assay** (COD/sugar, every ~2 days) or an **operating setting** (molasses share, stage-2 HRT).

### Monitoring dataset and sensor map

Once the data are processed, the step writes one file that holds **every input and output signal per day**, so the run can be followed without opening the workbook:

| File | Content |
|---|---|
| [sensor_dataset.csv](results/sensor_design/lab_scale/sensor_dataset.csv) | One row per cultivation day: operating period, whether the lab assays were measured that day, the day-58 flag, then all 26 signals. Lab assays are filled by linear interpolation as in part D. Production and online sensors are never filled. Each column header carries the unit and the sensor, for example `S1 ORP (mV) [S1 ORP probe]` |
| [sensor_dataset.xlsx](results/sensor_design/lab_scale/sensor_dataset.xlsx) | The same data for Excel, with four sheets: `dataset` (as the CSV), `measured` (no interpolation), `value_source` (measured / interpolated / missing / setting for every cell) and `dictionary` |
| [sensor_dataset_dictionary.csv](results/sensor_design/lab_scale/sensor_dataset_dictionary.csv) | One row per signal: unit, sensor, location, status (online sensor / lab assay now / setting), role (input or output for HPR and MPR), measured, interpolated and missing days, source sheet and column |

Each signal maps to one physical sensor ([sensor_catalog.py](hydrogen_gra/sensor_catalog.py)):

| Sensor | Location | Status now | Signals |
|---|---|---|---|
| S1 pH probe / S1 ORP probe | stage-1 reactor | online | S1 pH / S1 ORP |
| S1 gas analyser + flow meter | stage-1 gas line | online | S1 H₂, CO₂ content, S1 biogas rate, **HPR (output)** |
| Feed COD/sugar analyser | stage-1 inlet | lab assay now | S1 Inlet sugar, S1 Inlet COD (+ S1 removal) |
| Between-stage COD/sugar analyser | stage-1 outlet / stage-2 inlet | lab assay now | S1 Outlet sugar, S1 Outlet COD (+ S1 and S2 removal) |
| S2 pH probe / S2 ORP probe | stage-2 reactor | online | S2 pH / S2 ORP |
| S2 gas analyser + flow meter | stage-2 gas line | online | S2 CH₄, H₂, CO₂, N₂ content, S2 biogas rate, **MPR (output)** |
| S2 outlet COD/sugar analyser | stage-2 outlet | lab assay now | S2 Outlet sugar, S2 Outlet COD (+ S2 removal) |
| S1 / S2 temperature probe | stage-1 / stage-2 reactor | online (pilot only) | S1 / S2 Temperature |
| S1 / S2 biomass (VSS) sensor | stage-1 / stage-2 reactor | lab assay now (pilot only) | S1 / S2 VSS |
| (settings, no sensor) | feed recipe / S2 feed pump / antifoam dosing | setting | Molasses share, S2 HRT (lab); antifoam dose (pilot) |

Removal percentages need the upstream and the downstream analyser. In chart labels, the gas analyser + flow meter is shortened to "gas sensor", and ", lab now" marks a sensor that does not exist yet (the signal is a lab assay today).

### Operating periods (lab scale)

Operating periods come from the workbook remarks. The code checks at run time that each remark exists on its day.

| Period | Days | Remark (sheet) | Molasses | S1 pH | S2 HRT |
|---|---|---|---:|---:|---:|
| Start-up | 0–12 | 啟槽 start-up (S1) | 0 % | 6.0 | 60 h |
| S2 HRT 144 h | 13–19 | 減緩HRT slow HRT (S2) | 0 → 20 % on day 15 | 6.0 | 144 h |
| 20 % molasses | 20–36 | 恢復HRT restore HRT (S2) | 20 % | 5.8 | 64 h |
| 40 % molasses | 37–50 | 40%糖蜜 (S1) | 40 % | 6.0 | 64 h |
| 60 %, pH ≈ 6 | 51–65 | 60%糖蜜 (S1) | 60 % | 6.0 | 64 h |
| Feed-line fault | 66–68 | 進料管發現些許氣泡 / 更換進料管線, bubbles in / replaced feed line (S1, days 65 and 67) | 60 % | 6.0 | 64 h |
| 60 %, pH 5.5 | 69–80 | pH改5.5 (S1) | 60 % | 5.5 | 64 h |

![Production through operating periods](results/sensor_design/lab_scale/operating_periods_timeline.png)

Parts A–D below are the **lab scale** (results in [results/sensor_design/lab_scale/](results/sensor_design/lab_scale/)). The pilot scale follows in [Pilot scale](#pilot-scale-parts-ad).

## A. Can online sensors replace the lab assays? (soft sensor)

**Idea.** COD and sugar describe the organic load passed from stage 1 to stage 2. Stage-2 COD removal is computed from it: the stage-2 inlet COD in the workbook *is* the stage-1 outlet COD. So stage-2 removal cannot be known without measuring between the stages. (The day-to-day "link" r = +0.83 reported earlier is largely this arithmetic; see [Cross-stage links and a correction](#cross-stage-links-and-a-correction).) The assays, however, are slow and sparse. If cheap online signals could estimate them, no new sensor would be needed.

**Method.** For each assay, Ridge and Random Forest models estimate the value from same-day online measurements of both stages: pH, ORP, gas contents, biogas rates, HPR and MPR. The molasses share and stage-2 HRT are also inputs. The models are tested in two ways:

- **Unseen operating period**: calibrate on all other periods, then estimate the held-out period. This asks whether the estimate transfers to a new condition.
- **After day 65**: calibrate on days ≤ 65, then estimate the later days. This is the realistic deployment test.

The baseline is **carrying the previous lab result forward**, which is what an operator knows today without a soft sensor. All methods are scored on the same assay days.

**Result.** The chart shows each soft sensor's error divided by the baseline's error (the MAE ratio), so below 1 means the soft sensor is better. **Every ratio is above 1.**

| Assay | Unseen period | After day 65 |
|---|---:|---:|
| S1 Outlet sugar | 3.63 | 3.33 |
| S1 Sugar removal | 3.58 | 3.19 |
| S1 Outlet COD | 1.59 | 2.36 |
| S1 COD removal | 1.23 | 4.60 |
| S2 Outlet COD | 3.01 | 5.86 |
| S2 COD removal | 1.97 | 6.56 |

(Best of Ridge and Random Forest. Without molasses and HRT as inputs the best ratios are the same: 1.23 and 2.38. See the `inputs` column of `soft_sensor_scores.csv`.)

![Soft-sensor performance](results/sensor_design/lab_scale/soft_sensor_performance.png)

**How to read the timelines** (`soft_sensor_<assay>.png`, for example S1 Outlet COD below). Black is the lab assay, blue the soft-sensor estimate with that period left out, and grey dashed the previous lab result. The estimate stays near the average (≈ 20 g/L). It misses the start-up values (24–27 g/L) and the jump to ≈ 22.7 g/L after day 70. The previous lab result follows both.

![S1 Outlet COD soft sensor](results/sensor_design/lab_scale/soft_sensor_s1_outlet_cod.png)

**Meaning for the sensor design.** The organic load passed between the stages cannot be inferred from pH, ORP, gas composition or gas flow in this system. To follow it in real time, it has to be **measured directly**, for example with an online COD or organic-load measurement at the stage-1 outlet / stage-2 inlet. This is the clearest argument from this data for a new measurement point. Whether such an online measurement improves control is not shown here; it has to be tested in the next run.

## B. Which values go with high production? (good ranges)

**Method.** For each target (HPR, MPR) and each variable, on the same day:

1. **High-production days** are the top 25 % of production. The shaded band in `good_range_values_*.png` is the middle half of the variable's values on those days. It is descriptive, not an optimum.
2. **Whole-run association**: Spearman correlation over all days. This includes the run's slow trends: MPR rose almost steadily, and 81–89 % of the high-MPR days fall after day 50.
3. **Within-period association**: the same correlation after subtracting each operating period's average from both series. This asks whether, *under one operating condition*, days with a higher value of the variable also have higher production. The 95 % interval comes from a block bootstrap (blocks of 3 days kept inside periods).

**Evidence grade** (the panel titles in the charts and the `evidence` column of the CSV):

| Grade | Rule | Meaning |
|---|---|---|
| Candidate: holds within periods | Within-period interval excludes 0, same sign as whole-run | Worth testing as an operating indicator |
| Holds within periods; opposite to whole-run trend | Within-period interval excludes 0, opposite sign | The whole-run correlation is a trend artifact; the within-period direction is the relevant one |
| Trend only | Whole-run \|ρ\| ≥ 0.4, within-period interval includes 0 | Moves with the run's trend, not day to day. Do **not** use it as a setpoint |
| Weak | Neither | No usable signal |
| Part of the production calculation | H₂ / CH₄ content | Production = gas flow × content, so this is not an independent explanation |

### Hydrogen production (stage 1)

| Variable | Within-period ρ (95 % interval) | Whole-run ρ | Grade | Direction for testing |
|---|---:|---:|---|---|
| **S1 ORP** | −0.41 (−0.59 to −0.11) | −0.39 | Candidate | More negative ORP ↔ more H₂ |
| S1 CO₂ content | −0.50 (−0.66 to −0.34) | −0.57 | Candidate | Mirror of H₂ content (gas shares; H₂ + CO₂ ≈ 88 %) |
| **S1 Inlet sugar** | +0.39 (+0.22 to +0.67) | +0.14 | Candidate | Stronger feed ↔ more H₂ |
| S1 Inlet COD | +0.28 (+0.08 to +0.47) | +0.17 | Candidate | Same as inlet sugar |
| S1 COD removal | +0.32 (+0.05 to +0.50) | +0.53 | Candidate | More COD converted ↔ more H₂ |
| S1 Outlet sugar | +0.41 (+0.19 to +0.51) | −0.17 | Opposite to trend | Follows inlet sugar: a stronger feed leaves more sugar *and* gives more H₂ |
| S1 Sugar removal | −0.27 (−0.36 to −0.05) | +0.26 | Opposite to trend | Same explanation |
| S1 pH | +0.09 (−0.07 to +0.33) | +0.39 | Weak | No day-to-day signal within a pH setting; see part C for the setpoint change |
| S1 Outlet COD | −0.09 (−0.30 to +0.17) | −0.25 | Weak | — |

![HPR associations](results/sensor_design/lab_scale/good_range_association_HPR.png)

### Methane production (stage 2)

| Variable | Within-period ρ (95 % interval) | Whole-run ρ | Grade | Direction for testing |
|---|---:|---:|---|---|
| **S2 ORP** | −0.24 (−0.53 to −0.06) | −0.80 | Candidate (weak) | More negative ORP ↔ more CH₄. High-MPR band −536 to −533 mV, other days median −517 mV |
| S2 CO₂ content | +0.36 (+0.23 to +0.51) | +0.03 | Candidate | Higher CO₂ share on high-gas days; a gas-composition effect |
| S2 Sugar removal | −0.21 (−0.42 to −0.02) | −0.13 | Candidate (weak) | — |
| **HPR (same day)** | +0.26 (+0.03 to +0.47) | −0.31 | Opposite to trend | Within a condition, both stages produce more on the same days. The negative whole-run value comes from the pH 5.5 period (low HPR, high MPR) |
| S2 COD removal | +0.32 (−0.03 to +0.51) | +0.86 | Trend only | The high-MPR band of 76–89 % reflects the late period, not a target to aim for |
| S2 Outlet COD | −0.30 (−0.52 to +0.04) | −0.86 | Trend only | Same |
| S2 pH | +0.12 (−0.10 to +0.38) | +0.72 | Trend only | Same |
| S1 Outlet COD / sugar, S1 pH | \|ρ\| ≤ 0.29, intervals include 0 | | Weak | Same-day stage-1 values; delayed effects are covered in [COUPLED_TIMESERIES.md](COUPLED_TIMESERIES.md) |

![MPR associations](results/sensor_design/lab_scale/good_range_association_MPR.png)

**How to read the association charts.** Hollow grey circles are whole-run correlations; filled blue dots with bars are within-period correlations and their intervals. A **large gap between hollow and filled** means the whole-run correlation came from the trend between operating periods. Stage-2 COD removal, outlet COD and pH are clear examples. Only filled dots whose bar does not cross 0 are usable.

**How to read the value charts** (`good_range_values_HPR.png`, `good_range_values_MPR.png`). Each panel plots one variable (x) against production (y). Coloured points are the top-25 % production days and the shaded band is the middle half of their values. The panel title gives the evidence grade, so read the band only where the title says "Candidate".

![MPR value ranges](results/sensor_design/lab_scale/good_range_values_MPR.png)

## C. What happened at each operating change?

[operating_periods.csv](results/sensor_design/lab_scale/operating_periods.csv) gives each period's mean production with a 95 % block-bootstrap interval:

| Period | HPR (L/L/d) | MPR (L/L/d) |
|---|---|---|
| Start-up, 0 % | 6.74 (4.44–9.00) | 0.49 (0.34–0.65) |
| S2 HRT 144 h | 8.98 (5.27–13.58) | **0.22** (0.16–0.34) |
| 20 % molasses | 6.02 (4.75–7.27) | 0.78 (0.66–0.91) |
| 40 % molasses | 6.66 (6.28–7.01) | 0.93 (0.85–0.99) |
| **60 %, S1 pH ≈ 6** | **8.61** (8.26–9.13) | 0.92 (0.84–0.98) |
| Feed-line fault | 2.06 (3 days) | 1.07 (3 days) |
| 60 %, S1 pH 5.5 | **1.52** (1.19–1.91) | **1.21** (1.14–1.30) |

[operating_change_effects.csv](results/sensor_design/lab_scale/operating_change_effects.csv) compares the 5 days after each change with the 5 days before:

![Operating change effects](results/sensor_design/lab_scale/operating_change_effects.png)

| Change | HPR change | MPR change | Caveat |
|---|---|---|---|
| S2 HRT 60 → 144 h (day 13) | — | −0.03 (−0.07 to +0.10) | MPR was already falling (0.85 on day 3 → 0.07 on day 13). The HRT increase was probably a *response* to that fall |
| S2 HRT 144 → 64 h (day 20) | — | **+0.34** (+0.19 to +0.41) | The 20 % molasses feed started on day 15, inside the 144 h window |
| Molasses 20 → 40 % (day 37) | −0.75 (−1.44 to −0.09) | 0.00 | Small |
| Molasses 40 → 60 % (day 51) | **+1.00** (+0.28 to +1.46), +15 % | −0.12 short-term | MPR returned to ≈ 0.92 within the period |
| Feed-line fault (day 66) | **−7.55** (−8.71 to −6.69), −84 % | +0.05 | An equipment fault, not a setting |
| S1 pH 6 → 5.5 (day 69) | −3.66 (−6.92 to −1.23) | +0.06 | The 5 days before already include the fault, so the pH effect **cannot be separated** from the fault |

**Meaning.**

- **Stage 1.** Within this run, the best hydrogen condition observed is 60 % molasses at pH ≈ 6.0. After the fault, HPR never recovered at pH 5.5. Whether pH 5.5 itself suppresses H₂ is untested, because the pH change came 3 days after the fault.
- **Stage 2.** MPR was highest exactly when stage-1 hydrogen production collapsed. A likely explanation is that sugar unconverted in stage 1 reached stage 2 (stage-1 outlet sugar was 3.4–5.5 g/L) and was converted to methane there. This suggests a **trade-off between the stages**: the operating point that maximizes H₂ may not maximize CH₄ or total energy. Comparing total energy needs the two reactors' working volumes, which are not in the workbook.

## D. Which sensor signals matter most, and which sensor comes first? (GRA + SHAP)

**Missing values: the example paper's method.** The lab assays (COD/sugar) were taken only on 35 of the 81 days. Part D fills the gaps the way the example paper does (Wang et al., *Int. J. Hydrogen Energy* 68 (2024) 388–397, §2.1). That method is pandas' linear `interpolate()` with its default forward direction, applied along the single reactor run:
- **Filled:** lab assays on days 2–80 that fall between two measured assay days.
- **Never filled:** production (HPR, MPR) and the online sensors. The remark-flagged day 58 has no HPR, so it is dropped from the HPR ranking.
- **Dropped:** days 0–1, which come before the first assay.

That leaves **78 days for HPR and 79 for MPR** (35 measured plus 43–44 with interpolated assays). Interpolation adds no new measurements: the filled values are straight lines between the real assays. The same ranking on the 35 measured days only is kept as `rank_measured_only` to show how much the result depends on this step.

**Method.** For each target, every candidate sensor signal is ranked by two methods on those days.

- **GRA** (grey relational grade; Deng, ξ = 0.5, min–max scaling) measures how closely a signal's day-to-day shape follows production. Deng GRA ignores sign, so a signal that falls as production rises (for example ORP) would look dissimilar. Each such signal is therefore **mirrored** (x → −x) before the grade is computed. The grade then measures similarity in the direction the signal actually moves. The original paper-style grade (min–max + mean division, not mirrored) is kept as `gra_rank_paper_style` for comparison.
- **SHAP** is the average absolute contribution of each signal to a small Random Forest's estimate (300 trees, depth 3), in L/L/d. It describes what the model leans on. To show whether that model means anything outside the days it was fitted on, the forest is also scored on each **held-out operating period**.
- **Composite score**: each method's score is divided by its maximum, then the two are averaged. **Importance rate %** is the composite divided by the sum, the same definition as in the coupled step.
- **Stability**: 200 block-bootstrap resamples (blocks of 3 days, inside periods) record how often each signal lands in each method's top 3 (`gra_top3_share`, `shap_top3_share`).

Excluded from the ranking:
- Operating settings (molasses, HRT); these are covered in part C.
- H₂ and CH₄ content, because production = gas flow × content.
- Stage-1 CO₂ content: H₂ + CO₂ ≈ 88 % of stage-1 gas, so it is a mirror of H₂ content and would otherwise rank first for trivial reasons.

The gas analysers and flow meters are needed in any case, because they define production.

### Hydrogen production (stage 1)

| Rank | Signal | Sensor | Importance rate | GRA rank | SHAP rank | Rank on measured days only | Holds within periods (part B) |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | **S1 Sugar removal** | feed + between-stage COD/sugar analysers (lab now) | 19.9 % | 7 | 1 | 3 | ✓ (opposite to trend) |
| 2 | S1 Outlet sugar | between-stage COD/sugar analyser (lab now) | 13.7 % | 8 | 2 | 5 | ✓ (opposite to trend) |
| 3 | **S1 Inlet sugar** | feed COD/sugar analyser (lab now) | 12.1 % | 3 | 4 | 6 | ✓ |
| 4 | **S1 ORP** | S1 ORP probe (online) | 11.7 % | 5 | 3 | 1 | ✓ (ρ = −0.41) |
| 5 | S1 COD removal | feed + between-stage COD/sugar analysers (lab now) | 11.6 % | 2 | 5 | 4 | ✓ |
| 6 | S1 pH | S1 pH probe (online) | 11.5 % | 1 | 7 | 2 | — (weak) |
| 7 | S1 Inlet COD | feed COD/sugar analyser (lab now) | 10.3 % | 4 | 8 | 8 | ✓ |
| 8 | S1 Outlet COD | between-stage COD/sugar analyser (lab now) | 9.3 % | 6 | 6 | 7 | — |

![HPR sensor-signal importance](results/sensor_design/lab_scale/feature_importance_HPR.png)

**How to read the importance chart.** Each row label gives the rank, the signal and, in brackets, the sensor that delivers it. "lab now" means the signal is only measured in the lab today, so the sensor would be a new, proposed analyser. ✓ marks signals whose association holds within operating periods (part B). The three panels show the GRA grade, mean |SHAP| and the combined importance rate. The number in brackets after each bar is that method's own rank.

**Reliability.** This ranking is **weak**:
- GRA and SHAP disagree (rank correlation −0.64). GRA puts S1 pH, S1 COD removal and S1 Inlet sugar first. SHAP puts the sugar signals first, and most of the composite's top-2 comes from SHAP alone.
- The forest fits the 78 days well (R² 0.86) but fails on an unseen operating period (R² −0.17). Its SHAP values therefore describe these days, not a rule that transfers.
- The order depends on interpolation: it agrees only moderately with the measured-days ranking (ρ = +0.40). On measured days only, **S1 ORP is #1** and S1 pH #2. The interpolated sugar series are smooth lines that follow the run's trend, and a forest can fit such lines easily. So the rise of the sugar signals is partly an effect of interpolation.
- The bootstrap shares give the stable part of the picture:
  - S1 Sugar removal is in SHAP's top 3 in 92 % of resamples (GRA: 2 %).
  - S1 COD removal is in GRA's top 3 in 100 % of resamples, and S1 pH in 91 %.
  - S1 Inlet sugar is the only signal often in both top 3s (GRA 62 %, SHAP 53 %).
  - S1 ORP is in the top 3 in 30 % (GRA) and 42 % (SHAP).

The robust conclusion for stage 1 is therefore **"the organic-load signals (feed and between-stage COD/sugar) carry most of the information"**. It is not a precise order. The paper-style GRA again ranks pH first, which shows how much the GRA preprocessing matters ([README §4](README.md#4-gra-shap-and-variable-scatter-plots)).

### Methane production (stage 2)

| Rank | Signal | Sensor | Importance rate | GRA rank | SHAP rank | Rank on measured days only | Holds within periods (part B) |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | **S2 ORP** | S2 ORP probe (online) | 18.2 % | 6 | 1 | 1 | ✓ (weak, ρ = −0.24) |
| 2 | S2 Outlet COD | S2 outlet COD/sugar analyser (lab now) | 12.8 % | 1 | 2 | 2 | — (trend only) |
| 3 | S2 COD removal | between-stage + S2 outlet analysers (lab now) | 10.9 % | 2 | 4 | 3 | — (trend only) |
| 4 | HPR (same day) | S1 gas analyser + flow meter (online) | 9.6 % | 3 | 5 | 4 | ✓ (opposite to trend) |
| 5 | S1 pH | S1 pH probe (online) | 8.9 % | 4 | 7 | 8 | — |
| 6 | S2 pH | S2 pH probe (online) | 8.6 % | 5 | 9 | 5 | — (trend only) |
| 7 | S1 Outlet sugar | between-stage COD/sugar analyser (lab now) | 8.3 % | 8 | 3 | 7 | — |
| 8 | S2 Sugar removal | between-stage + S2 outlet analysers (lab now) | 8.2 % | 7 | 10 | 6 | ✓ (weak) |
| 9 | S2 CO₂ content | S2 gas analyser + flow meter (online) | 7.3 % | 10 | 6 | 10 | ✓ |
| 10 | S1 Outlet COD | between-stage COD/sugar analyser (lab now) | 7.2 % | 9 | 8 | 9 | — |

![MPR sensor-signal importance](results/sensor_design/lab_scale/feature_importance_MPR.png)

**Reliability.** This ranking is **moderate** and barely affected by interpolation:
- The top 4 are the same as on measured days only (ρ = +0.90).
- GRA and SHAP partly agree (ρ = +0.33).
- The forest keeps some skill on an unseen operating period (R² 0.61).
- S2 Outlet COD is in both methods' top 3 in 94–100 % of resamples, and S2 COD removal in 100 % (GRA). However, part B showed that their link to MPR is the run's trend and disappears within operating periods. They are **important for describing this run, not proven control variables**.
- S2 ORP is in SHAP's top 3 in every resample, but in GRA's top 3 in only 5 % of them.

**How to read the SHAP charts** (`shap_beeswarm_HPR.png`, `shap_beeswarm_MPR.png`). Row labels name the signal and, in brackets, its sensor. Each dot is one day (assays interpolated as above). Horizontal position is how much that signal raised (right) or lowered (left) the forest's estimate, in L/L/d; colour is the signal's value (red high, blue low). In the MPR chart, red (less negative) S2 ORP sits far to the left: days with less negative ORP get a lower methane estimate. That matches the direction from part B.

![MPR SHAP](results/sensor_design/lab_scale/shap_beeswarm_MPR.png)

### Sensor priority

Signals are rolled up to the physical sensor that would deliver them online ([sensor_priority.csv](results/sensor_design/lab_scale/sensor_priority.csv)). Removal percentages need both the upstream and the downstream analyser, so they count for both. The priority rule uses three facts at once:

1. **Importance**: is one of the sensor's signals in the top 3 for HPR or MPR?
2. **Evidence**: does that same signal's association hold within operating periods (part B), rather than only along the run's trend?
3. **Status**: is the signal already measured online, or only in the lab?

| Priority | Sensor (location) | Now | Why |
|---|---|---|---|
| **1. Integrate first** | **Between-stage COD/sugar analyser** (stage-1 outlet / stage-2 inlet) | lab only | S1 Sugar removal (HPR #1) and S1 Outlet sugar (HPR #2) hold within periods; its signals carry 54 % of the HPR and 35 % of the MPR importance rate; part A shows they **cannot be estimated** from existing sensors; stage-2 removal is computed from its outlet value; also priority 1 at the pilot scale |
| **1. Integrate first** | **Feed COD/sugar analyser** (stage-1 inlet) | lab only | S1 Inlet sugar is HPR #3 and holds within periods; needed with the between-stage analyser to compute removal; its signals carry 54 % of the HPR importance rate |
| 2. Already online: use as indicator | S2 ORP probe | online | MPR #1 on both interpolated and measured days, holds within periods (weakly). Log it continuously, not once a day |
| 3. Important but trend-driven | S2 outlet COD/sugar analyser | lab only | MPR #2/#3, but trend only; verify in the next run before relying on it |
| 4. Lower priority (by rule) | S1 ORP probe | online | HPR #4 here, but **#1 on measured days only** and holds within periods (ρ = −0.41). It is already installed, so keep logging it continuously; H3 still tests it |
| 4. Lower priority | S1 pH probe | online | HPR #6; GRA #1 but no within-period signal. pH is better treated as a setpoint to test (part C, H2) |
| 4. Lower priority | S1 and S2 gas analysers + flow meters, S2 pH probe | online | Needed anyway to measure production; add little explanatory information beyond it |

![Sensor priority](results/sensor_design/lab_scale/sensor_priority.png)

**Meaning.** Three independent views point to the same measurement point:
- GRA and SHAP importance (part D);
- the within-period association (part B);
- the failed soft sensors (part A).

That point is **the organic load leaving stage 1 and entering stage 2**. If only one new sensor can be integrated, it should be an online COD (or sugar/organic-load) analyser **between the stages**. Adding a second one on the feed allows removal to be calculated online. Both existing ORP probes should be logged at high frequency: S2 ORP is the top signal for methane, and S1 ORP is the top online signal for hydrogen on the measured days.

These rankings come from one run with 35 real assay days; the other assay days are interpolated. They set the priority for the next experiment (H1, H3, H6); they do not prove that the sensor improves production.

## Pilot scale: parts A–D

The pilot plant has a 60 L hydrogen reactor and a 550 L methane reactor. Its sheets start with a failed 5-day start: the lids were not sealed, the methane-recycle motor (M6) and the alkali pump failed, and the culture ran as a batch. The official run starts when the motor was replaced (`M6馬達完成更換，正式啟動`, day 0). **Only the official run, days 0–28, is analysed.** Lab assays (COD, sugar, VSS) were taken every 2 days: 15 days.

Pilot-specific points:
- **Gas headers.** The stage-1 sheet labels its gas columns `CH4 conetnt` and `Methane production rate`. The values are the H₂ share and hydrogen production (acidogenic reactor at pH ≈ 6, H₂ 31–52 %), so they are read as such. The correction is recorded in `provenance.json` (`header_corrections`).
- **New signals:** reactor temperature in both stages (online, 36–38 °C) and VSS (biomass) in both stages (lab assay). The VSS unit is written as mg/L in the workbook, but the values (1.4–6 and 7.6–18) look like g/L.
- **Not measured at the pilot:** CO₂, H₂ and N₂ shares of stage-2 gas, stage-1 CO₂ share, stage-2 HRT, molasses share.
- **Constant feed.** Inlet sugar is 20 g/L on every assay day, so it is not ranked. Stage-1 sugar removal is then just a rescaled outlet sugar.
- **Antifoam** dose is the only setting that changed. It is derived from the remarks: 0, then 0.25 ml/L from day 4, then 0.05 ml/L from day 22.
- **One ORP outlier:** S1 ORP reads −98 mV on day 9 (otherwise −545 to −420 mV), the day the methane tank was resealed. It is kept, because no remark marks it as faulty, but it weakens every ORP result.

### Pilot operating periods

| Period | Days | Remarks (stage-1 sheet) | Antifoam | S1 pH | S2 pH |
|---|---|---|---:|---:|---:|
| Start-up, lid leaks | 0–11 | Official start (day 0). Lids sealed with silicone, burst twice by gas pressure, re-sealed with plastic and tape (days 1–8). Gas–liquid separator added (day 2). Methane-tank gas leak (day 9), fixed (day 10). Hydrogen-tank leak fixed (`產氫槽漏液問氣確認處理完成`, day 11) | 0 → 0.25 ml/L (day 4) | 6.28 | 6.83 |
| Sealed, antifoam 0.25 ml/L | 12–21 | — | 0.25 ml/L | 6.21 | 7.26 |
| Antifoam 0.05 ml/L | 22–28 | Gas output and H₂ share falling; white particles in the residual-substrate and VSS samples, suspected silicone antifoam; antifoam cut to 0.05 ml/L (day 22). No NaHCO₃ buffer added (day 26) | 0.05 ml/L | 5.98 | 7.26 |

The code checks every boundary and setting change against its remark on that day in the official run (`period_remark_checks` in `provenance.json`).

![Pilot production through operating periods](results/sensor_design/pilot_scale/operating_periods_timeline.png)

### Pilot A. Soft sensor

The same test as lab part A, with two differences. The chronological split is at day 20, because the run is shorter. The "unseen period" test can hold out only the second and third periods: holding out the first would leave fewer than 10 calibration days.

| Assay | Unseen period (9 days) | After day 20 (4 days) |
|---|---:|---:|
| S1 Outlet sugar | **0.64** (RF) | **0.57** (RF) |
| S1 Sugar removal | **0.63** (RF) | **0.58** (RF) |
| S1 Outlet COD | 1.03 (Ridge) | 1.58 (Ridge) |
| S1 COD removal | 0.98 (Ridge) | 1.01 (Ridge) |
| S2 Outlet COD | 1.12 (RF) | 2.74 (Ridge) |
| S2 COD removal | 1.33 (RF) | 2.65 (Ridge) |

(MAE ratio to the previous lab result; below 1 = soft sensor better. Online inputs only: 0.60–0.68 for outlet sugar and sugar removal, ≥ 1.07 for every COD assay.)

**Meaning.** For **COD** the pilot repeats the lab result: the online sensors cannot replace the analyser. For stage-1 **outlet sugar** the forest is better than the stale lab value. Its estimate leans on the stage-1 H₂ share, the stage-2 CH₄ share and the antifoam dose (`soft_sensor_drivers.csv`). That is a hint worth retesting, not a result: it rests on 4–9 days, and outlet sugar barely moved after the start-up (1.7–2.8 g/L), so the previous-lab-result baseline is penalised mostly by the day-0 value of 5.7 g/L.

![Pilot soft-sensor performance](results/sensor_design/pilot_scale/soft_sensor_performance.png)

### Pilot B. Good ranges

Same method as lab part B, with 3 operating periods and 15 assay days, so the intervals are wide.

| Target | Signal | Within-period ρ (95 % interval) | Whole-run ρ | Grade | High-production band (middle half) |
|---|---|---:|---:|---|---|
| HPR | **S1 pH** | +0.29 (+0.08 to +0.51) | +0.55 | Candidate | pH 6.20–6.35 |
| HPR | **S1 VSS** | +0.64 (+0.16 to +0.69) | +0.34 | Candidate | 5.2–5.7 |
| HPR | S1 ORP | −0.31 (−0.57 to +0.10) | −0.19 | Weak (same direction as the lab) | — |
| HPR | S1 COD removal | +0.51 (−0.12 to +0.53) | +0.50 | Trend only | — |
| HPR | S1 Outlet COD | −0.50 (−0.53 to +0.05) | −0.50 | Trend only | — |
| HPR | S1 Temperature, outlet sugar, sugar removal, inlet COD | \|ρ\| ≤ 0.31, intervals include 0 | | Weak | — |
| MPR | **S2 pH** | +0.51 (+0.21 to +0.86) | +0.76 | Candidate | pH 7.26–7.29 |
| MPR | **S1 Outlet COD** | +0.56 (+0.14 to +0.71) | +0.71 | Candidate | 24.6–24.9 g/L |
| MPR | S1 pH | −0.20 (−0.50 to −0.03) | −0.48 | Candidate (weak) | — |
| MPR | S2 Sugar removal | −0.42 (−0.74 to −0.04) | +0.42 | Opposite to trend | — |
| MPR | S2 COD removal, S2 Outlet COD, S2 VSS, S1 outlet sugar | | | Trend only | — |
| MPR | S2 ORP, S2 Temperature, HPR | \|ρ\| ≤ 0.34, intervals include 0 | | Weak | — |

![Pilot HPR associations](results/sensor_design/pilot_scale/good_range_association_HPR.png)

**Meaning.** In the pilot, **pH** carries the clearest day-to-day signal in both stages, and stage-1 **biomass** (VSS) goes with hydrogen production. Temperature was held at 36–38 °C and shows no association. The ORP direction matches the lab (more negative ↔ more H₂), but it is not significant here.

### Pilot C. Operating changes

| Period | HPR (L/L/d) | MPR (L/L/d) |
|---|---|---|
| Start-up, lid leaks (0–11) | 3.36 (2.54–4.27) | 0.36 (0.26–0.52) |
| Sealed, antifoam 0.25 ml/L (12–21) | **4.66** (4.11–5.36) | 0.66 (0.57–0.75) |
| Antifoam 0.05 ml/L (22–28) | 2.65 (2.54–2.67) | **0.78** (0.77–0.81) |

| Change | HPR change (5 days after − before) | MPR change | Caveat |
|---|---|---|---|
| Lids sealed (day 12) | **+2.10** (+1.65 to +3.55), +67 % | +0.11 (−0.07 to +0.18) | Gas escaped through the leaks before, so part of the rise is **measurement recovery**, not more production |
| Antifoam 0.25 → 0.05 ml/L (day 22) | −1.49 (−1.86 to −1.36), −36 % | +0.06 | HPR had been falling since day 14 (6.3 → 3.4 L/L/d by day 21). The remark says the dose was cut *because* gas and H₂ fell, so this is not an effect of the cut. HPR did not recover in the following 7 days |
| No NaHCO₃ buffer (day 26) | −0.14 (−0.36 to +0.10) | −0.02 | No visible effect in the 3 remaining days |

![Pilot operating change effects](results/sensor_design/pilot_scale/operating_change_effects.png)

**Meaning.** The pilot's main lessons are about **equipment**: lid sealing and gas-tightness decide what is measured. Hydrogen production also declined from day 14 while antifoam (silicone oil) was dosed at 0.25 ml/L, and white particles were seen in the samples. Whether the antifoam suppresses hydrogen production is a hypothesis to test (H8), not something this run can separate from time. Methane production rose steadily through the run, as in the lab start-up.

### Pilot D. Sensor-signal importance (GRA + SHAP)

Same method as lab part D: the example paper's linear interpolation of the assays, giving 29 days (15 measured, 14 interpolated). The constant inlet sugar is excluded.

| Rank | HPR signal | Sensor | Rate | GRA | SHAP | Measured-only rank | Holds (B) |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | **S1 COD removal** | feed + between-stage analysers (lab now) | 17.4 % | 2 | 1 | 2 | — (trend) |
| 2 | **S1 pH** | S1 pH probe (online) | 16.2 % | 1 | 2 | 1 | ✓ |
| 3 | **S1 VSS** | S1 biomass (VSS) sensor (lab now) | 12.1 % | 5 | 3 | 5 | ✓ |
| 4 | S1 Outlet COD | between-stage analyser (lab now) | 11.1 % | 3 | 4 | 3 | — (trend) |
| 5 | S1 Temperature | S1 temperature probe (online) | 9.7 % | 4 | 6 | 4 | — |
| 6–9 | S1 Inlet COD, Outlet sugar, ORP, Sugar removal | | 7.9–9.7 % | | | | |

| Rank | MPR signal | Sensor | Rate | GRA | SHAP | Measured-only rank | Holds (B) |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | **S2 pH** | S2 pH probe (online) | 17.2 % | 2 | 1 | 1 | ✓ |
| 2 | **S1 Outlet COD** | between-stage analyser (lab now) | 10.2 % | 3 | 2 | 3 | ✓ |
| 3 | S2 VSS | S2 biomass (VSS) sensor (lab now) | 9.7 % | 1 | 5 | 2 | — (trend) |
| 4 | S2 COD removal | between-stage + S2 outlet analysers (lab now) | 9.7 % | 4 | 3 | 4 | — (trend) |
| 5–11 | S1 pH, S2 ORP, S2 Outlet COD, S2 Temperature, S2 Sugar removal, HPR, S1 Outlet sugar | | 7.0–8.1 % | | | | |

![Pilot HPR importance](results/sensor_design/pilot_scale/feature_importance_HPR.png)

**Reliability.**
- **HPR.** GRA and SHAP agree well (ρ = +0.85), and the order barely depends on interpolation (ρ = +0.88 against the measured-only order). But the forest fails on an unseen period (R² −0.63). S1 pH is in the top 3 in 98 % (GRA) and 82 % (SHAP) of bootstrap resamples, and S1 Outlet COD in 82 % / 56 %.
- **MPR.** GRA and SHAP partly agree (+0.54), and the order is stable against interpolation (+0.90). The forest fails on an unseen period (R² −0.16). S2 pH is in the top 3 in 86 % / 90 % of resamples.

### Pilot sensor priority

| Priority | Sensor | Now | Why |
|---|---|---|---|
| **1. Integrate first** | **Between-stage COD/sugar analyser** | lab only | S1 COD removal HPR #1, S1 Outlet COD MPR #2 and holds within periods; its signals carry 44 % of the HPR and 34 % of the MPR importance rate |
| **1. Integrate first** | **Stage-1 biomass (VSS) sensor** | lab only | S1 VSS HPR #3 and holds within periods (ρ = +0.64) |
| 2. Already online: use as indicator | S1 pH probe, S2 pH probe | online | HPR #2 and MPR #1, both hold within periods. Log them continuously |
| 3. Important but trend-driven | Feed COD/sugar analyser, S2 biomass (VSS) sensor | lab only | Top 3, but only along the run's trend. The feed was constant in this run, so the feed analyser could not be tested properly |
| 4. Lower priority | S2 outlet analyser, temperature probes, ORP probes, gas analysers + flow meters | | Not in the top 3 |

![Pilot sensor priority](results/sensor_design/pilot_scale/sensor_priority.png)

All pilot result files have the same names as the lab files, in [results/sensor_design/pilot_scale/](results/sensor_design/pilot_scale/), including the monitoring dataset [sensor_dataset.xlsx](results/sensor_design/pilot_scale/sensor_dataset.xlsx).

## Lab scale vs pilot scale

Files: [results/sensor_design/scale_comparison/](results/sensor_design/scale_comparison/). Every comparison is descriptive. Each scale is one run, with a different feed, duration and set of operating events, so **a difference between the columns cannot be attributed to scale alone**.

### How the two runs differ in design and operation

| | Lab scale | Pilot scale |
|---|---|---|
| Reactors (working volume) | 2 L + 2 L | 60 L + 550 L (30× and 275× larger) |
| Stage-2 / stage-1 volume | 1 | 9.2 (at the same flow, liquid stays about 9× longer in stage 2 than in stage 1; HRT itself is not recorded for the pilot) |
| Run analysed | one run, days 0–80 (81 days) | official run, days 0–28 (29 days), after a failed 5-day start |
| Lab-assay days | 35 (every 2 days) | 15 (every 2 days) |
| Feed | molasses share stepped 0 → 20 → 40 → 60 %; inlet sugar 16.7–30.0 g/L, inlet COD 20.6–29.0 g/L | constant: inlet sugar 20 g/L, inlet COD 28.3–29.8 g/L |
| What changed during the run | stage-2 HRT (60 → 144 → 64 h), molasses share, stage-1 pH setpoint (6 → 5.5), feed-line fault | equipment: lid sealing; antifoam dose (0.25 → 0.05 ml/L); buffer omitted once |
| Signals only at this scale | S1 CO₂ share; S2 H₂, CO₂, N₂ shares; S2 HRT; molasses share | S1 and S2 temperature (37.2 °C median); S1 and S2 VSS; antifoam dose |
| Operating problems | exhaust line disconnected (day 58), feed-line fault (day 66) | lid and seal leaks (days 1–11), methane-tank gas leak (day 9), foaming and antifoam |

[scale_design.csv](results/sensor_design/scale_comparison/scale_design.csv) lists these facts as computed from the data.

### How the measured values differ

Medians over each run. "Lab, first 29 days" uses the lab run at the same age as the pilot run (both in start-up). Full table, with quartiles and the share of pilot values inside the lab range: [scale_signal_comparison.csv](results/sensor_design/scale_comparison/scale_signal_comparison.csv).

| Signal | Lab, whole run | Lab, first 29 days | Pilot | Reading |
|---|---:|---:|---:|---|
| HPR (L/L/d) | 6.71 | 5.70 | **3.40** | The pilot produces about half as much hydrogen per litre of reactor, even at the same run age |
| S1 H₂ share (%) | 38.2 | 44.2 | 38.1 | Similar gas quality; the pilot makes less gas per litre |
| MPR (L/L/d) | 0.89 | 0.44 | **0.59** | Above the lab at the same age, below the lab's mature level |
| S2 CH₄ share (%) | 64.2 | 67.7 | **52.7** | Clearly lower methane share in the pilot biogas |
| S1 pH | 5.97 | 5.97 | 6.15 | Pilot stage 1 runs slightly less acidic |
| S2 pH | 7.38 | 7.23 | 7.22 | Similar at the same age |
| S1 ORP (mV) | −529 | −536 | **−465** | Pilot stage 1 is clearly less reducing |
| S2 ORP (mV) | −521 | −501 | −497 | Similar at the same age |
| S1 inlet COD (g/L) | 23.4 | 24.3 | 28.9 | Stronger feed in the pilot |
| S1 COD removal (%) | 12.1 | 13.7 | 16.0 | Similar, low in both |
| S1 sugar removal (%) | 95.2 | 89.3 | 89.9 | Similar at the same age |
| S2 COD removal (%) | 63.5 | 37.5 | **24.7** | Pilot stage 2 removes far less COD |
| S2 sugar removal (%) | 81.6 | 83.6 | **42.2** | … and half as much of the sugar it receives |
| S2 outlet COD (g/L) | 7.3 | 14.5 | **18.3** | Much more organic load leaves the pilot |

![Signal distributions, lab vs pilot](results/sensor_design/scale_comparison/scale_signal_comparison.png)

![Production per litre, lab vs pilot](results/sensor_design/scale_comparison/scale_production_timeline.png)

**Reading.** Stage 1 behaves similarly at both scales: same H₂ share, similar sugar and COD removal. But the pilot produces less hydrogen per litre and is less reducing (ORP about 70 mV higher). Stage 2 is where the scales differ most. Despite a stage-2 reactor 9× larger than stage 1, the pilot methane reactor converts much less of its load: about half the sugar removal and 40 % of the COD removal of the mature lab reactor, and a lower CH₄ share. A young methanogenic culture (29 days), the larger reactor's mixing, and gas leaks during start-up are plausible reasons. The data cannot separate them.

### Which results carry over from lab to pilot

| Result | Lab | Pilot | Carries over? |
|---|---|---|---|
| Online sensors cannot replace the **COD** analysers (A) | yes | yes | **Yes** |
| Online sensors cannot replace the **sugar** analyser (A) | yes | no: a forest beat the previous lab result on 4–9 days | Unclear |
| More negative S1 ORP ↔ more H₂ (B) | holds within periods (ρ = −0.41) | same direction, not significant (ρ = −0.31) | Direction only |
| S2 sugar removal ↔ MPR within periods (B) | negative | negative | **Yes** (the only association significant at both scales) |
| pH ↔ production within periods (B) | weak or trend only | holds in both stages | No: pilot only |
| Importance order of shared signals (D) | — | — | **No.** Rank agreement ρ = −0.64 (HPR, 7 shared signals), −0.07 (MPR, 9 shared) |
| Between-stage COD/sugar analyser is priority 1 | yes | yes | **Yes** |
| Feed analyser is priority 1 | yes | 3 (feed was constant, so it could not show an effect) | Not tested at the pilot |
| S2 ORP probe as main methane indicator | MPR #1 | MPR #6 | No |

Details: [scale_association_comparison.csv](results/sensor_design/scale_comparison/scale_association_comparison.csv), [scale_importance_comparison.csv](results/sensor_design/scale_comparison/scale_importance_comparison.csv), [scale_sensor_priority.csv](results/sensor_design/scale_comparison/scale_sensor_priority.csv), [scale_soft_sensor_comparison.csv](results/sensor_design/scale_comparison/scale_soft_sensor_comparison.csv).

![Importance ranks, lab vs pilot](results/sensor_design/scale_comparison/scale_importance_comparison.png)

**How to read the rank chart.** Each line joins a signal's rank at the lab scale (left) and the pilot scale (right), among the signals measured at both. Parallel lines would mean the order carries over. Crossing lines, as here, mean it does not.

### Cross-stage links and a correction

[scale_cross_stage_links.csv](results/sensor_design/scale_comparison/scale_cross_stage_links.csv) gives the same-day links between the stages on measured days:

| Link | Lab r (levels / changes) | Pilot r (levels / changes) |
|---|---:|---:|
| S1 outlet COD ↔ S2 COD removal | −0.01 / **+0.79** | +0.39 / −0.03 |
| S1 outlet sugar ↔ S2 sugar removal | +0.64 / +0.55 | +0.79 / +0.92 |
| HPR ↔ MPR | −0.38 / +0.02 | −0.08 / +0.05 |

**Correction to earlier versions of this page.** The lab "change" correlation between stage-1 outlet COD and stage-2 COD removal (+0.83 in the coupled analysis, +0.79 here) was described as the strongest daily coupling between the stages. **It is largely arithmetic.** At both scales the workbook's stage-2 inlet COD and sugar *are* the stage-1 outlet values. So stage-2 removal = 100 × (1 − S2 outlet / S1 outlet) contains the stage-1 measurement. The link still matters for sensor design: stage-2 removal cannot be computed without the between-stage measurement. But it is not independent evidence that the stages respond to each other, and it does not appear at the pilot scale.

### What this means for the sensor design

1. **Between-stage organic-load measurement** is the only priority-1 sensor at both scales. It is also the only point that delivers both stage-1 conversion and stage-2 load. It remains the first sensor to integrate.
2. **Rankings are run-specific.** Which signal ranks 1st or 3rd changed completely between the runs. Use part D to choose what to *test*, not to claim an order.
3. **Add biomass and keep temperature at the pilot.** The pilot shows that stage-1 VSS goes with hydrogen production within periods. VSS and temperature were not recorded in the lab, so this is new information that only the pilot provides.
4. **Log pH and ORP continuously in both stages.** pH is the clearest pilot indicator and ORP the clearest lab indicator. Both are cheap, already installed, and only recorded once a day.
5. **Equipment first at pilot scale.** Lid sealing changed measured hydrogen production by 67 %. A gas-tightness check (and a remark-based "data reliable" flag) should be part of the next pilot protocol, before any sensor comparison.

## Hypotheses to test in the next run

Each line is something the current data *suggest*, phrased as a controlled test. Every hypothesis should be written down, with its analysis method, **before** the next run starts, so the confirmation stays test-blind.

| # | Hypothesis | Suggested test | Supporting evidence here |
|---|---|---|---|
| H1 | An online organic-load measurement (COD or sugar) at the stage-1 outlet / stage-2 inlet carries information the current sensors lack | Install it alongside daily lab assays; compare with the lab values, and test whether it improves next-day MPR forecasts over the [coupled baseline](COUPLED_TIMESERIES.md) | Part A: no soft sensor beat the previous lab result. Part D: top priority sensor by GRA/SHAP importance (S1 Sugar removal HPR #1). Pilot: the same analyser is priority 1; COD soft sensors fail there too |
| H2 | Stage-1 pH 6.0 gives more H₂ than pH 5.5 at 60 % molasses (pilot: higher stage-1 pH within 5.8–6.5 goes with more H₂) | Alternate pH 6.0 / 5.5 blocks of ≥ 7 days with no equipment changes; repeat each at least twice | Part C: 8.6 vs 1.5 L/L/d, confounded with the feed-line fault. Pilot B: within-period ρ = +0.29 for S1 pH, and S1 pH is HPR #2 |
| H3 | More negative stage-1 ORP indicates more H₂ production | Log ORP continuously; test whether ORP leads HPR changes (hours to 1 day) | Part B: within-period ρ = −0.41. Part D: HPR #1 on measured days only, #4 with interpolated assays. Pilot: same direction (ρ = −0.31), not significant |
| H4 | Stronger feed (inlet sugar/COD) increases H₂ within an operating condition | Planned feed-concentration steps at constant molasses share and pH | Part B: within-period ρ = +0.39 (sugar), +0.28 (COD) |
| H5 | Low stage-1 H₂ conversion raises stage-2 CH₄ (substrate carry-over) | Vary stage-1 conversion deliberately and measure the energy balance of both stages, with reactor volumes recorded | Part C: highest MPR (1.21) in the low-HPR period; stage-1 outlet sugar 3.4–5.5 g/L |
| H6 | More negative stage-2 ORP indicates more CH₄ production | Same as H3 for stage 2 | Part B: within-period ρ = −0.24, a weak signal. Part D: MPR rank #1 (SHAP). Pilot: not significant, MPR #6 |
| H7 | Stage-1 biomass (VSS) indicates hydrogen production, and an online biomass sensor (for example suspended solids or turbidity) can track it | Measure VSS daily alongside a candidate online biomass sensor at the pilot | Pilot B: within-period ρ = +0.64; pilot D: HPR #3, sensor priority 1. Not measured in the lab |
| H8 | Silicone antifoam at 0.25 ml/L suppresses hydrogen production | Alternate antifoam doses (for example 0 / 0.05 / 0.25 ml/L) in blocks of ≥ 7 days at constant feed, with lids sealed | Pilot C: HPR fell from 6.3 to 3.4 L/L/d over days 14–21 at 0.25 ml/L; white particles in samples; no recovery in 7 days at 0.05 ml/L. Confounded with time |
| H9 | Stage-2 performance at pilot scale is limited by start-up time, not by the design | Run the pilot ≥ 60 days at constant feed and compare stage-2 COD removal and CH₄ share with the mature lab values (64 %, 64 %) | Lab vs pilot: pilot S2 COD removal 25 % and CH₄ share 53 % after 29 days; the lab was at 38 % and 68 % at the same age |

For a patent, the useful outcome would be a **method or system** that combines these: for example, an online organic-load measurement between the stages plus a control rule (pH, feed or HRT) that is shown in repeated runs to improve hydrogen, methane or total energy over normal operation. The current data motivate that design; they do not demonstrate it. Discuss the plan with a patent attorney or your tech-transfer office before publishing or presenting these results.

## Limitations

- **One run per scale.** The lab and pilot runs differ in feed, duration and events, so lab-vs-pilot differences are not effects of scale alone. Within each run, every operating change happened once, in a fixed order and together with the passage of time. Period means and before/after differences are not causal effects.
- **Sparse assays.** COD and sugar have 35 observed days in the lab run (1–8 per period) and 15 in the pilot run (4–6 per period). Within-period intervals for them are wide, and very wide at the pilot.
- **Short pilot run.** 29 days, 3 operating periods, start-up only. The pilot "unseen period" soft-sensor test holds out only 2 of 3 periods, and its forests fail on unseen periods for both targets. The pilot cannot support the coupled next-day forecast at all ([COUPLED_TIMESERIES.md](COUPLED_TIMESERIES.md)).
- **Pilot leaks.** During days 1–11 gas escaped through leaking lids, so measured production is too low. These days are kept as an operating period, not removed.
- **Assumed pilot headers.** The pilot stage-1 gas columns are read as H₂ although the sheet says CH₄; confirm with the experiment owner.
- **Interpolated assays in part D.** Following the example paper, part D fills 43–44 assay days by straight lines between measurements. These values are not measurements. They smooth the series and can favour the assay signals in SHAP (compare `rank_measured_only`). The leave-one-period-out score of the forest is also slightly optimistic, because filled values next to a period boundary borrow from the neighbouring period.
- **Same-day only.** Parts B, C and D use same-day values. Delayed stage-1 → stage-2 effects are covered in [COUPLED_TIMESERIES.md](COUPLED_TIMESERIES.md).
- **Bootstrap intervals** treat 3-day blocks as independent and do not include the choice of thresholds or periods. Read them as exploratory.
- **GRA and SHAP are descriptive.** In the lab they run on 78–79 days (35 with measured assays), in the pilot on 29 (15 measured). The forests do not transfer to an unseen period at the lab (HPR) or at the pilot (both targets), and the rankings do not carry over between the scales. The ranks are importance *within this run*, not causal effects.
- **Settings vary only between periods.** Molasses share and HRT cannot be assessed within periods, which is why they appear only in part C.

## File map

`lab_scale/` and `pilot_scale/` contain the same files (listed below). `scale_comparison/` holds `scale_design.csv`, `scale_signal_comparison.csv`/`.png`, `scale_production_timeline.png`, `scale_cross_stage_links.csv`, `scale_importance_comparison.csv`/`.png`, `scale_association_comparison.csv`, `scale_sensor_priority.csv` and `scale_soft_sensor_comparison.csv`.

| File | Content |
|---|---|
| `sensor_dataset.csv`, `sensor_dataset.xlsx`, `sensor_dataset_dictionary.csv` | Monitoring dataset: every input and output signal per day with its sensor, measured vs interpolated flags, and the signal dictionary (see [Monitoring dataset](#monitoring-dataset-and-sensor-map)) |
| `measurement_inventory.csv` | Every variable: sensor, sensor location, unit, type (online / lab assay / setting), measured days |
| `daily_measurements.csv` | The day-by-day measured table (no interpolation), with operating period |
| `soft_sensor_scores.csv` | MAE, R² and ratio to carry-forward for each assay × test × method × input set, with the sensor the assay stands for (`sensor_to_replace`) |
| `soft_sensor_predictions.csv` | Lab value, previous lab value and every soft-sensor estimate per assay day |
| `soft_sensor_drivers.csv` | Standardized Ridge weights: which online inputs (and their sensors, `input_sensor`) the estimate leans on (descriptive) |
| `soft_sensor_performance.png`, `soft_sensor_<assay>.png` | Summary chart and one timeline per assay |
| `good_ranges.csv` | Per target × variable, with its sensor and status: high-production band, medians, whole-run and within-period correlations with intervals, evidence grade |
| `good_range_association_{HPR,MPR}.png`, `good_range_values_{HPR,MPR}.png` | Association and value charts |
| `operating_periods.csv`, `operating_change_effects.csv` | Period means and before/after differences with intervals |
| `operating_periods_timeline.png`, `operating_change_effects.png` | Charts for part C |
| `feature_importance.csv` | Per target × signal: sensor, location and status, sign-aligned GRA grade and rank, paper-style GRA rank, mean \|SHAP\|, composite score, importance rate %, bootstrap top-3 shares, rank on measured days only |
| `feature_importance_shap_values.csv` | SHAP value per day and signal, with base value and an `interpolated` flag for days with filled assays |
| `sensor_priority.csv` | Per physical sensor: location, online/lab status, variables, best rank, importance-rate sums, priority group and reasons |
| `feature_importance_{HPR,MPR}.png`, `shap_beeswarm_{HPR,MPR}.png`, `sensor_priority.png` | Charts for part D |
| `provenance.json` | Source hash, variable sources, sensor map, periods and their remark checks, interpolation and method settings |

Code: [hydrogen_gra/sensor_design.py](hydrogen_gra/sensor_design.py), [sensor_importance.py](hydrogen_gra/sensor_importance.py) (part D), [sensor_catalog.py](hydrogen_gra/sensor_catalog.py) (sensor map), [sensor_scales.py](hydrogen_gra/sensor_scales.py) (lab and pilot settings) and [scale_comparison.py](hydrogen_gra/scale_comparison.py). Tests: [tests/test_sensor_design.py](tests/test_sensor_design.py).
