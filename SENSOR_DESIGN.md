# Sensor and operating-range design for the next run

*Vietnamese translation: [SENSOR_DESIGN_VI.md](SENSOR_DESIGN_VI.md).*

## Purpose and short answer

The next experiment should test a new sensor or measurement setup and chosen operating values. This analysis uses the current run to decide **what to measure** and **which values to test**. It answers three questions:

| Question | Short answer from the current run |
|---|---|
| **A.** Can existing online sensors replace the slow COD/sugar lab assays? | **No.** No soft-sensor estimate beat simply reusing the previous lab result (about 2 days old) for any of the 6 assays. The organic load leaving stage 1 is not visible to the current sensors, so it needs its own online measurement. |
| **B.** Which values of each variable go with high Hydrogen (HPR) or Methane (MPR) production? | Few associations survive inside one operating condition. The clearest are **stage-1 ORP** (more negative → more H₂), **stage-1 feed strength** (more inlet sugar/COD → more H₂) and, weakly, **stage-2 ORP**. Many whole-run "good ranges", for example high stage-2 COD removal and pH, only reflect the run's upward trend. |
| **C.** What happened when operators changed a setting? | HPR was highest at **60 % molasses with stage-1 pH ≈ 6** (8.6 L/L/d). It fell by 84 % at the **feed-line fault** (day 66) and stayed low after **pH 5.5** (day 69), but the two events overlap. MPR was highest in that last period (1.21 L/L/d). |

For the role of GRA rankings and SHAP in a patent application, see [PATENT_GRA_SHAP_VI.md](PATENT_GRA_SHAP_VI.md) (Vietnamese).

**What this establishes.** These are **hypotheses for designed experiments, not proven setpoints**. The evidence is one reactor run, 81 days, and 35 lab-assay days, with every operating change made once and confounded with time. A patent claim needs the controlled tests listed in [Hypotheses to test next](#hypotheses-to-test-in-the-next-run).

## Run and outputs

```bash
python -m hydrogen_gra.pipeline                       # all three steps (about 75 s)
python -m hydrogen_gra.pipeline --only sensor_design  # this step only (about 15 s)
python -m hydrogen_gra.sensor_design --data Data/Data.xlsx
```

Results go to [results/sensor_design/](results/sensor_design/): 13 PNG, 8 CSV and `provenance.json`.

## Data and operating periods

Only measured values are used. Lab assays are not interpolated, so they have 35 observed days each. The remark-flagged stage-1 day 58 (exhaust line disconnected) has its HPR and biogas rate set to missing. [measurement_inventory.csv](results/sensor_design/measurement_inventory.csv) lists every variable as an **online measurement** (daily: pH, ORP, gas content, biogas rate, production), a **lab assay** (COD/sugar, every ~2 days) or an **operating setting** (molasses share, stage-2 HRT).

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

![Production through operating periods](results/sensor_design/operating_periods_timeline.png)

## A. Can online sensors replace the lab assays? (soft sensor)

**Idea.** COD and sugar describe the organic load passed from stage 1 to stage 2. The previous coupled analysis found that this is the strongest daily link between the stages: stage-1 outlet COD and stage-2 COD removal change together (r = +0.83). The assays, however, are slow and sparse. If cheap online signals could estimate them, no new sensor would be needed.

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

![Soft-sensor performance](results/sensor_design/soft_sensor_performance.png)

**How to read the timelines** (`soft_sensor_<assay>.png`, for example S1 Outlet COD below). Black is the lab assay, blue the soft-sensor estimate with that period left out, and grey dashed the previous lab result. The estimate stays near the average (≈ 20 g/L). It misses the start-up values (24–27 g/L) and the jump to ≈ 22.7 g/L after day 70. The previous lab result follows both.

![S1 Outlet COD soft sensor](results/sensor_design/soft_sensor_s1_outlet_cod.png)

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

![HPR associations](results/sensor_design/good_range_association_HPR.png)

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

![MPR associations](results/sensor_design/good_range_association_MPR.png)

**How to read the association charts.** Hollow grey circles are whole-run correlations; filled blue dots with bars are within-period correlations and their intervals. A **large gap between hollow and filled** means the whole-run correlation came from the trend between operating periods. Stage-2 COD removal, outlet COD and pH are clear examples. Only filled dots whose bar does not cross 0 are usable.

**How to read the value charts** (`good_range_values_HPR.png`, `good_range_values_MPR.png`). Each panel plots one variable (x) against production (y). Coloured points are the top-25 % production days and the shaded band is the middle half of their values. The panel title gives the evidence grade, so read the band only where the title says "Candidate".

![MPR value ranges](results/sensor_design/good_range_values_MPR.png)

## C. What happened at each operating change?

[operating_periods.csv](results/sensor_design/operating_periods.csv) gives each period's mean production with a 95 % block-bootstrap interval:

| Period | HPR (L/L/d) | MPR (L/L/d) |
|---|---|---|
| Start-up, 0 % | 6.74 (4.44–9.00) | 0.49 (0.34–0.65) |
| S2 HRT 144 h | 8.98 (5.27–13.58) | **0.22** (0.16–0.34) |
| 20 % molasses | 6.02 (4.75–7.27) | 0.78 (0.66–0.91) |
| 40 % molasses | 6.66 (6.28–7.01) | 0.93 (0.85–0.99) |
| **60 %, S1 pH ≈ 6** | **8.61** (8.26–9.13) | 0.92 (0.84–0.98) |
| Feed-line fault | 2.06 (3 days) | 1.07 (3 days) |
| 60 %, S1 pH 5.5 | **1.52** (1.19–1.91) | **1.21** (1.14–1.30) |

[operating_change_effects.csv](results/sensor_design/operating_change_effects.csv) compares the 5 days after each change with the 5 days before:

![Operating change effects](results/sensor_design/operating_change_effects.png)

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

## Hypotheses to test in the next run

Each line is something the current data *suggest*, phrased as a controlled test. Every hypothesis should be written down, with its analysis method, **before** the next run starts, so the confirmation stays test-blind.

| # | Hypothesis | Suggested test | Supporting evidence here |
|---|---|---|---|
| H1 | An online organic-load measurement (COD or sugar) at the stage-1 outlet / stage-2 inlet carries information the current sensors lack | Install it alongside daily lab assays; compare with the lab values, and test whether it improves next-day MPR forecasts over the [coupled baseline](COUPLED_TIMESERIES.md) | Part A: no soft sensor beat the previous lab result. Strongest daily cross-stage link: S1 outlet COD ↔ S2 COD removal (r = +0.83) |
| H2 | Stage-1 pH 6.0 gives more H₂ than pH 5.5 at 60 % molasses | Alternate pH 6.0 / 5.5 blocks of ≥ 7 days with no equipment changes; repeat each at least twice | Part C: 8.6 vs 1.5 L/L/d, confounded with the feed-line fault |
| H3 | More negative stage-1 ORP indicates more H₂ production | Log ORP continuously; test whether ORP leads HPR changes (hours to 1 day) | Part B: within-period ρ = −0.41 |
| H4 | Stronger feed (inlet sugar/COD) increases H₂ within an operating condition | Planned feed-concentration steps at constant molasses share and pH | Part B: within-period ρ = +0.39 (sugar), +0.28 (COD) |
| H5 | Low stage-1 H₂ conversion raises stage-2 CH₄ (substrate carry-over) | Vary stage-1 conversion deliberately and measure the energy balance of both stages, with reactor volumes recorded | Part C: highest MPR (1.21) in the low-HPR period; stage-1 outlet sugar 3.4–5.5 g/L |
| H6 | More negative stage-2 ORP indicates more CH₄ production | Same as H3 for stage 2 | Part B: within-period ρ = −0.24, a weak signal |

For a patent, the useful outcome would be a **method or system** that combines these: for example, an online organic-load measurement between the stages plus a control rule (pH, feed or HRT) that is shown in repeated runs to improve hydrogen, methane or total energy over normal operation. The current data motivate that design; they do not demonstrate it. Discuss the plan with a patent attorney or your tech-transfer office before publishing or presenting these results.

## Limitations

- **One run, one start-up.** Every operating change happened once, in a fixed order and together with the passage of time. Period means and before/after differences are not causal effects.
- **Sparse assays.** COD and sugar have 35 observed days, with 1–8 per period. Within-period intervals for them are wide.
- **Same-day only.** Parts B and C use same-day values. Delayed stage-1 → stage-2 effects are covered in [COUPLED_TIMESERIES.md](COUPLED_TIMESERIES.md).
- **Bootstrap intervals** treat 3-day blocks as independent and do not include the choice of thresholds or periods. Read them as exploratory.
- **Settings vary only between periods.** Molasses share and HRT cannot be assessed within periods, which is why they appear only in part C.

## File map

| File | Content |
|---|---|
| `measurement_inventory.csv` | Every variable: unit, type (online / lab assay / setting), measured days |
| `daily_measurements.csv` | The day-by-day table used for all three parts, with operating period |
| `soft_sensor_scores.csv` | MAE, R² and ratio to carry-forward for each assay × test × method × input set |
| `soft_sensor_predictions.csv` | Lab value, previous lab value and every soft-sensor estimate per assay day |
| `soft_sensor_drivers.csv` | Standardized Ridge weights: which online inputs the estimate leans on (descriptive) |
| `soft_sensor_performance.png`, `soft_sensor_<assay>.png` | Summary chart and one timeline per assay |
| `good_ranges.csv` | Per target × variable: high-production band, medians, whole-run and within-period correlations with intervals, evidence grade |
| `good_range_association_{HPR,MPR}.png`, `good_range_values_{HPR,MPR}.png` | Association and value charts |
| `operating_periods.csv`, `operating_change_effects.csv` | Period means and before/after differences with intervals |
| `operating_periods_timeline.png`, `operating_change_effects.png` | Charts for part C |
| `provenance.json` | Source hash, variable sources, periods and their remark checks, method settings |

Code: [hydrogen_gra/sensor_design.py](hydrogen_gra/sensor_design.py). Tests: [tests/test_sensor_design.py](tests/test_sensor_design.py).
