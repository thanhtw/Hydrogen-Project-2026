// Builds the project presentation in English and Vietnamese.
//   NODE_PATH=<folder with pptxgenjs, react-icons, react, react-dom, sharp> \
//   PPTX_SKILL=<pptx skill folder> node presentation/build_deck.js
// Numbers come from results/ (see ANALYSIS_REPORT.md); figures are embedded
// from results/ as rendered by the pipeline. Both decks share them.

const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const { applyTheme } = require(path.join(process.env.PPTX_SKILL, "scripts/apply_theme.js"));

const ROOT = path.join(__dirname, "..");
const R = (p) => path.join(ROOT, "results", p);
const FG = (scale, stage, file) => R(`feature_groups/${scale}_scale/${stage}_stage/${file}`);
const CT = (file) => R(`coupled_timeseries/lab_scale/Combined/${file}`);
const SD = (file) => R(`sensor_design/${file}`);

const THEME = {
  name: "Biogas Teal",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1A2B33", lt1: "FFFFFF", dk2: "0B3C49", lt2: "EEF4F3",
    accent1: "0E7C7B", accent2: "F4A259", accent3: "0B3C49",
    accent4: "7A9E9F", accent5: "C8553D", accent6: "5C6B73",
    hlink: "0E7C7B", folHlink: "5C6B73",
  },
};
const HEX = THEME.colors;
// Fixed series colours: first series teal, second amber, third navy.
const SERIES = [HEX.accent1, HEX.accent2, HEX.dk2];

async function icon(Component, color) {
  const svg = ReactDOMServer.renderToStaticMarkup(
    React.createElement(Component, { color: "#" + color, size: 256 })
  );
  const png = await sharp(Buffer.from(svg)).resize(256, 256).png().toBuffer();
  return "image/png;base64," + png.toString("base64");
}

// ------------------------------------------------------------------ data
// Combined inputs per sheet (report §2.2, combined_features.csv).
// [input, kind, unit, source key, labS1, labS2, pilotS1, pilotS2]
const INPUTS = [
  ["H₂ content", "L", "%", "gas", 1, 1, 1, 0],
  ["ΔH₂ content", "D", "%", "gas", 1, 1, 1, 0],
  ["CO₂ content", "L", "%", "gas", 1, 0, 0, 0],
  ["ΔCO₂ content", "D", "%", "gas", 1, 0, 0, 0],
  ["CH₄ content", "L", "%", "gas", 0, 1, 0, 1],
  ["ΔCH₄ content", "D", "%", "gas", 0, 1, 0, 1],
  ["pH", "L", "–", "ph", 1, 1, 1, 1],
  ["ΔpH1", "D", "pH × 100", "ph", 1, 1, 1, 1],
  ["ORP", "L", "mV", "orp", 0, 1, 1, 1],
  ["ΔORP", "D", "mV", "orp", 1, 1, 1, 1],
  ["Sugar removal", "L", "%", "lab", 1, 1, 1, 1],
  ["COD removal", "L", "%", "lab", 1, 1, 1, 1],
];
// Per-sheet statistics: [input, measured/interpolated days, mean ± SD, SHAP share, r]
const STATS = {
  labS1: [
    ["H₂ content (%)", "79 / 0", "36.6 ± 9.9", "61 %", "+0.79"],
    ["Sugar removal (%)", "35 / 44", "91.9 ± 6.1", "21 %", "+0.46"],
    ["CO₂ content (%)", "79 / 0", "50.9 ± 8.9", "8 %", "−0.55"],
    ["COD removal (%)", "35 / 44", "11.5 ± 4.9", "5 %", "+0.65"],
    ["ΔORP (mV)", "79 / 0", "0.0 ± 15.2", "2 %", "−0.05"],
    ["ΔH₂ content (%)", "79 / 0", "−0.41 ± 3.75", "1 %", "+0.10"],
    ["pH", "79 / 0", "5.89 ± 0.21", "1 %", "+0.55"],
    ["ΔpH1 (×100)", "79 / 0", "−0.7 ± 16.5", "1 %", "+0.09"],
    ["ΔCO₂ content (%)", "79 / 0", "0.2 ± 6.7", "1 %", "−0.08"],
  ],
  labS2: [
    ["ORP (mV)", "79 / 0", "−517.6 ± 20.2", "60 %", "−0.75"],
    ["COD removal (%)", "35 / 44", "58.8 ± 19.2", "23 %", "+0.85"],
    ["ΔORP (mV)", "79 / 0", "−0.4 ± 7.7", "5 %", "+0.11"],
    ["H₂ content (%)", "79 / 0", "0.92 ± 0.19", "2 %", "0.00"],
    ["pH", "79 / 0", "7.33 ± 0.22", "2 %", "+0.65"],
    ["CH₄ content (%)", "79 / 0", "64.1 ± 4.4", "2 %", "−0.23"],
    ["ΔCH₄ content (%)", "79 / 0", "0.0 ± 5.0", "2 %", "−0.02"],
    ["ΔH₂ content (%)", "76 / 3", "0.00 ± 0.27", "2 %", "+0.09"],
    ["Sugar removal (%)", "35 / 44", "80.0 ± 8.3", "1 %", "−0.15"],
    ["ΔpH1 (×100)", "79 / 0", "0.3 ± 13.0", "1 %", "−0.12"],
  ],
  pilotS1: [
    ["COD removal (%)", "15 / 14", "17.8 ± 3.0", "33 %", "+0.48"],
    ["pH", "29 / 0", "6.19 ± 0.19", "26 %", "+0.37"],
    ["Sugar removal (%)", "15 / 14", "88.4 ± 3.9", "13 %", "+0.35"],
    ["ΔH₂ content (%)", "29 / 0", "−0.60 ± 2.91", "10 %", "+0.03"],
    ["H₂ content (%)", "29 / 0", "38.3 ± 5.3", "8 %", "+0.12"],
    ["ΔORP (mV)", "29 / 0", "5.3 ± 109.0", "5 %", "−0.07"],
    ["ORP (mV)", "29 / 0", "−466.4 ± 79.6", "3 %", "−0.12"],
    ["ΔpH1 (×100)", "29 / 0", "−17.3 ± 91.2", "2 %", "+0.41"],
  ],
  pilotS2: [
    ["pH", "29 / 0", "7.08 ± 0.28", "71 %", "+0.76"],
    ["ΔCH₄ content (%)", "29 / 0", "0.04 ± 4.97", "7 %", "+0.12"],
    ["ΔORP (mV)", "29 / 0", "−3.7 ± 21.3", "6 %", "+0.31"],
    ["ORP (mV)", "29 / 0", "−494.0 ± 14.3", "5 %", "−0.29"],
    ["Sugar removal (%)", "15 / 14", "44.4 ± 13.7", "4 %", "+0.32"],
    ["COD removal (%)", "15 / 14", "24.1 ± 10.6", "3 %", "+0.60"],
    ["CH₄ content (%)", "29 / 0", "50.3 ± 6.2", "2 %", "+0.57"],
    ["ΔpH1 (pH units)", "29 / 0", "0.03 ± 0.11", "2 %", "−0.09"],
  ],
};
// Test-split metrics, all Combined inputs (all_feature_model_metrics.csv).
const MODELS = ["SVM", "DT", "RF", "XGBoost", "KNN"];
const TEST = {
  s1: { r2: [0.59, 0.81, 0.77, 0.80, 0.70], mse: [5.78, 2.76, 3.33, 2.84, 4.25], mae: [1.85, 1.24, 1.13, 1.16, 1.43] },
  s2: { r2: [0.71, 0.60, 0.66, 0.50, 0.82], mse: [0.0203, 0.0281, 0.0236, 0.0351, 0.0125], mae: [0.124, 0.129, 0.120, 0.139, 0.089] },
};
// Cross-validated R² (cross_validation.csv), order MODELS.
const CV = {
  labS1: { sh: [0.63, 0.58, 0.69, 0.69, 0.63], to: [0.05, 0.25, 0.30, 0.41, 0.00] },
  labS2: { sh: [0.75, 0.66, 0.79, 0.77, 0.79], to: [0.33, 0.09, 0.53, 0.32, 0.47] },
  pilotS1: { sh: [-0.10, -0.84, -0.07, -0.57, 0.00], to: [-0.49, -0.82, -0.19, -0.73, -0.25] },
  pilotS2: { sh: [0.51, -0.01, 0.32, 0.04, 0.18], to: [-0.03, -0.72, 0.22, -0.12, -0.24] },
};

// ------------------------------------------------------------------ text
const TEXT = {
  en: {
    file: "Hydrogen_Project_EN.pptx",
    footer: "Hydrogen and methane production analysis",
    title: "Hydrogen and methane production: feature ranking, machine learning and time-series forecasting",
    subtitle: "Two-stage anaerobic digestion (H₂ → CH₄) · lab scale 2 L + 2 L and pilot scale 60 L + 550 L",
    date: "December 2026",
    sections: ["Introduction", "Data and method", "Feature ranking", "Machine learning", "Time series", "Sensor design", "Contribution to the process"],
    motivTitle: "Why this study",
    flow: ["Feed\n(molasses)", "Stage 1\nH₂ reactor", "Stage 2\nCH₄ reactor", "Effluent"],
    gas: ["H₂ (HPR)", "CH₄ (MPR)"],
    problems: [
      ["Slow, sparse lab assays", "COD and sugar were measured on only 35 of 81 lab days; the organic load between the stages is unknown on most days."],
      ["Many recorded variables", "Gas content, pH, ORP, assays and their daily changes: which of them actually explain production?"],
      ["Next run needs a plan", "Sensors and operating values must be chosen before the run, so a later confirmation stays unbiased."],
    ],
    rqTitle: "Four research questions",
    rq: [
      ["Q1", "Feature ranking: which inputs explain hydrogen (HPR) and methane (MPR) production?"],
      ["Q2", "Machine learning: how well do five models estimate same-day production, and with how many inputs?"],
      ["Q3", "Time series: does stage-1 information improve the next-day methane forecast?"],
      ["Q4", "Process: what do the answers mean for operating the reactors, and which sensor comes first?"],
    ],
    dataTitle: "Two runs, one workbook",
    scales: [
      ["Lab scale · 2 L + 2 L", [["81", "days"], ["35", "lab-assay days"], ["7", "operating periods"]]],
      ["Pilot scale · 60 L + 550 L", [["29", "days (official run)"], ["15", "lab-assay days"], ["3", "operating periods"]]],
    ],
    dataNote: "Missing cells are filled as in the example paper (Wang et al., 2024): linear interpolation within each run. 79 lab and 29 pilot days per stage remain.",
    combTitle: "The Combined input set: 8–10 inputs per stage",
    combHead: ["Input", "Kind", "Unit", "Measured by", "Lab S1", "Lab S2", "Pilot S1", "Pilot S2"],
    kind: { L: "Level", D: "Daily change" },
    source: { gas: "Gas analyser (online)", ph: "pH probe (online)", orp: "ORP probe (online)", lab: "Lab assay in/out (~2 days)" },
    combCount: "Inputs",
    combNote: "Combined = every input column marked in the workbook, minus exact re-encodings (|r| > 0.999): residual sugar % and residual COD % (= 100 − removal %) and ΔpH2 (= pH − reference) are dropped.",
    statTitleLab: "Combined inputs in detail: lab scale",
    statTitlePilot: "Combined inputs in detail: pilot scale",
    statHead: ["Input", "Meas. / interp. days", "Mean ± SD", "SHAP share", "r"],
    statS1: "Stage 1 → HPR 6.24 ± 3.22 L/L/d",
    statS2: "Stage 2 → MPR 0.81 ± 0.32 L/L/d",
    statPS1: "Stage 1 → HPR 3.64 ± 1.40 L/L/d",
    statPS2: "Stage 2 → MPR 0.57 ± 0.24 L/L/d",
    statNote: "Rows sorted by SHAP share. r = Pearson correlation with production. Assays are interpolated between measurements (44 of 79 lab days, 14 of 29 pilot days).",
    methodTitle: "Analysis pipeline",
    steps: [
      ["Feature ranking", "GRA (training rows) and SHAP of a Random Forest, with Pearson/Spearman correlation for the sign"],
      ["Machine learning", "SVM, DT, RF, XGBoost, KNN: random 80/20 split, 10 × 5-fold CV and time-ordered CV; GRA prefix sweep"],
      ["Time series", "Next-day MPR from stage-1 + stage-2 data; 414 candidates, forward validation, 15 untouched test days"],
      ["Sensor design", "Soft-sensor test, within-period associations, operating changes, sensor priority"],
    ],
    methodNote: "One command: python -m hydrogen_gra.pipeline · all tables and figures in results/",
    p1Divider: "Which inputs drive hydrogen and methane production?",
    r1Title: "Lab stage 1: H₂ share and sugar conversion drive HPR",
    r1Points: [
      ["H₂ content · 61 %", "Most direct online indicator of H₂ output (r = +0.79); partly the HPR formula itself."],
      ["Sugar removal · 21 %", "More complete sugar conversion, more H₂: the substrate side of dark fermentation."],
      ["CO₂ content · 8 % (−)", "More CO₂ means less H₂ (r = −0.55). GRA ranks it last because GRA ignores sign."],
    ],
    r2Title: "Lab stage 2: ORP and COD removal drive MPR",
    r2Points: [
      ["ORP · 60 % (−)", "More reduced broth, more CH₄ (r = −0.75): about −535 mV on the best quarter of days vs −519 mV otherwise."],
      ["COD removal · 23 %", "The COD removed in stage 2 is the COD turned into methane (r = +0.85)."],
      ["GRA nearly flat", "All ten GRA grades lie within 0.955–0.992, and ORP is ranked last."],
    ],
    beeTitle: "SHAP: direction and size of each input's effect",
    beeNote: "Red = high input value. Stage 1: high H₂ share and sugar removal raise HPR; high CO₂ lowers it. Stage 2: low (more negative) ORP and high COD removal raise MPR.",
    pilotRankTitle: "Pilot scale: organic load and pH lead",
    pilotRankNote: "Pilot S1: COD removal 33 %, pH 26 %, sugar removal 13 %, but the model does not generalise (CV R² ≈ 0). Pilot S2: pH 71 % (r = +0.76) as the young methanogenic reactor recovered its buffering.",
    agreeTitle: "GRA and SHAP agree only partly",
    agreeChart: "Spearman ρ between GRA rank and SHAP rank",
    agreeCats: ["Lab S1", "Lab S2", "Pilot S1", "Pilot S2"],
    agreePoints: [
      ["Sign-blind", "Deng GRA scores a strong negative relation as 'dissimilar': CO₂ (S1) and ORP (S2) are ranked last."],
      ["Compressed grades", "Mean scaling squeezes grades (lab S2: 0.955–0.992), so the GRA order is nearly arbitrary."],
      ["Decision rule", "Use SHAP plus signed correlation; GRA only after sign alignment (sensor design)."],
    ],
    p2Divider: "How well do five models estimate same-day production?",
    testTitle: "Random test split: five models compared",
    testHead: ["Model", "S1 R²", "S1 MSE", "S1 MAE", "S2 R²", "S2 MSE", "S2 MAE"],
    testNote: "All Combined inputs; 16 random test days (seed 42). MSE in (L/L/d)². One 16-day split ranks models differently from cross-validation.",
    cvTitle: "Cross-validation: tree ensembles are the most robust",
    cvNote: "Blue: 10 × 5-fold shuffled CV (mean ± SD). Orange: time-ordered 5-fold CV, the realistic score for a new period of the run.",
    cvPoints: [
      ["Lab HPR", "RF 0.69 shuffled; XGBoost 0.41 time-ordered"],
      ["Lab MPR", "KNN 0.79 shuffled; RF 0.53 time-ordered"],
    ],
    cvAllTitle: "Best cross-validated R² on each sheet",
    cvAllChart: "Best R² of the five models",
    cvAllSeries: ["Shuffled 10 × 5-fold", "Time-ordered 5-fold"],
    cvAllPoints: [
      ["Lab: predictable", "Combined inputs explain 69–79 % of the variance, 41–53 % for a new period."],
      ["Pilot HPR: not predictable", "29 days are too few: CV R² ≤ 0.00 for every model."],
      ["Pilot MPR: moderate", "SVM 0.51 shuffled, RF 0.22 time-ordered, mainly through pH."],
    ],
    prefixTitle: "Four inputs per stage are enough",
    prefixPoints: "Stage 1: the first 4 GRA inputs (H₂ content, pH, sugar removal, COD removal) give R² 0.77–0.85; adding Δ inputs brings no consistent gain. Stage 2: 7 inputs give R² 0.84 (SVM, KNN). Descriptive: the same test days choose k.",
    predTitle: "Predicted vs measured on the test days",
    predNote: "Left: XGBoost, stage 1 HPR on the 16 test days (R² 0.80). Right: measured and predicted HPR over the whole run (3D timeline). Predictions follow production across its full range.",
    deltaTitle: "Daily changes add no independent information",
    deltaChart: "Best cross-validated R², lab",
    deltaNames: ["Level", "Delta (Δ)", "Level + Delta"],
    deltaCats: ["S1 production", "S1 daily change", "S2 production"],
    deltaPoints: [
      ["Level explains level", "Level inputs give R² 0.74 (S1) and 0.80 (S2); adding Δ inputs gives no gain."],
      ["Δ alone ≈ 0", "Δ inputs predict production at R² ≈ 0 and get only 7–10 % of SHAP importance."],
      ["Only the formula part", "Δ inputs predict the daily HPR change (R² 0.33) only through ΔH₂ (r = 0.75), a factor of HPR itself."],
    ],
    p3Divider: "Does stage 1 help forecast tomorrow's methane?",
    tsDesignTitle: "Forecast design: causal, forward-validated",
    tsSteps: [
      ["Day t", "Inputs known by day t only; assays carried forward with their age"],
      ["7 input sets", "Persistence, MPR history, stage 2, + HPR, + process, + both, selected"],
      ["3 models", "Ridge, RF, XGBoost; history 1–3 days, upstream delay 0–3 days"],
      ["Day t + 1", "Forward validation on 60 days; 15 untouched test days (66–80)"],
    ],
    acfNote: "MPR is highly persistent (lag-1 autocorrelation 0.86): 'tomorrow = today' is a strong baseline.",
    tsResTitle: "Upstream HPR helps; stage-1 process signals fail",
    fcChart: "Test MSE on 15 held-out days, (L/L/d)²",
    fcCats: ["Persistence", "MPR history", "Stage 2", "+ HPR", "+ Process", "+ Both", "Selected"],
    fcPoints: [
      ["−40 %", "test error vs stage 2 alone when upstream HPR (3-day delay) is added; 18 % better than persistence"],
      ["×8", "error with stage-1 process signals: the test period is a new regime (stage 1 collapsed, MPR peaked)"],
    ],
    fcNote: "Validation still selects persistence; Ridge beats RF and XGBoost in every set.",
    benefitTitle: "Value of upstream information and its delay",
    benefitNote: "Left: test-MSE benefit over stage 2 with 95 % block-bootstrap intervals (+ HPR: +0.0098, interval +0.0069 to +0.0152). Right: validation error by upstream delay; HPR works best 3 days earlier.",
    driverTitle: "Forecast drivers: stage-2 ORP and upstream sugar",
    driverPoints: [
      ["S2 ORP", "#1 lag-aware importance (10.4 %), best 2 days ahead"],
      ["Upstream sugar", "S1 outlet sugar #3, sugar removal #6, best 5 days ahead: load reaching stage 2"],
      ["Selected model", "MPR at t and t − 1 dominate SHAP, then S2 ORP"],
    ],
    timelineTitle: "Forecasts on the test days",
    timelineNote: "Left: stage 2 with upstream inputs; the process-signal models forecast about 0.34 L/L/d too low once stage 1 collapsed. Right: the validation-selected persistence forecast.",
    p4Divider: "From important signals to the sensor to install",
    softTitle: "The organic load must be measured directly",
    softStat: "1.23–6.56×",
    softLabel: "error of online soft sensors vs. simply reusing the previous lab COD/sugar value (lab)",
    softPilot: "Pilot: same result for COD",
    goodHead: "Holds within operating periods",
    good: [
      ["S1 ORP ↔ HPR", "ρ = −0.41", "more negative ORP, more H₂"],
      ["S1 inlet sugar ↔ HPR", "ρ = +0.39", "stronger feed, more H₂"],
      ["S2 ORP ↔ MPR", "ρ = −0.24", "weak"],
    ],
    trend: "Trend only (not setpoints): S2 COD removal, S2 outlet COD, S2 pH",
    opTitle: "Operating changes: a trade-off between the stages",
    opCats: ["Start-up", "HRT 144 h", "20 %", "40 %", "60 %, pH 6", "Fault", "60 %, pH 5.5"],
    opHpr: "HPR per lab period (L/L/d)",
    opMpr: "MPR per lab period (L/L/d)",
    opPoints: [
      "Best H₂: 60 % molasses at pH ≈ 6 (8.64 L/L/d)",
      "Feed-line fault: −84 % HPR; the pH 5.5 effect cannot be separated from it",
      "MPR peaked (1.21) when H₂ collapsed: unconverted sugar moved to stage 2",
    ],
    prioTitle: "Sensor priority",
    prio: [
      ["1", "Integrate first", "Online COD/sugar analyser between the stages (plus feed analyser at lab; biomass/VSS sensor at pilot)", "priority 1 at both scales"],
      ["2", "Log continuously", "Existing ORP probes (lab) and pH probes (pilot): already online, read once a day today", "cheap indicators"],
      ["3", "Verify first", "Stage-2 outlet analyser: important only along the run's trend", "trend-driven"],
      ["4", "Lower", "Gas analysers and flow meters: needed anyway to measure production", "no added information"],
    ],
    scaleTitle: "Lab vs pilot: what carries over",
    carry: "Carries over",
    carryItems: ["Between-stage analyser is priority 1", "Online sensors cannot replace COD assays", "S2 sugar removal ↔ MPR (within periods)"],
    noCarry: "Does not carry over",
    noCarryItems: ["Importance order of shared signals (ρ = −0.68 HPR, −0.07 MPR)", "Main methane indicator: S2 ORP (lab) vs S2 pH (pilot)", "ML scores: 29 pilot days give R² ≈ 0 for HPR"],
    scaleNote: "Pilot: half the H₂ per litre (3.40 vs 6.71 L/L/d); stage 2 removes far less COD (25 % vs 64 %).",
    p5Divider: "What feature ranking, machine learning and time series mean for production",
    contribTitle: "Contribution of each analysis to the production process",
    contrib: [
      ["Feature ranking", "Which variables govern production",
        ["S1: watch the H₂/CO₂ ratio; it falls before HPR does", "S2: ORP is the early warning; keep it strongly reduced", "Pilot start-up: pH and buffering control stage 2"]],
      ["Machine learning", "A soft sensor for daily production",
        ["RF/XGBoost estimate HPR and MPR (R² 0.69–0.79)", "4 inputs per stage suffice: gas share, pH, one assay", "Bottleneck: the assay every ~2 days"]],
      ["Time series", "How stage 1 reaches stage 2",
        ["Stage-1 changes show in stage 2 after 2–3 days", "Upstream HPR improves the forecast by 40 %", "Retrain after every operating change"]],
    ],
    meetTitle: "Three analyses point to one measurement point",
    meetFlow: ["Feed", "Stage 1\nH₂", "Organic load\nbetween stages", "Stage 2\nCH₄"],
    meet: [
      ["Feature ranking", "Sugar/COD removal: #2 for lab HPR, #2 for lab MPR; 54 % of HPR sensor importance"],
      ["Machine learning", "Compact models need one organic-load assay per stage"],
      ["Time series", "Upstream sugar 2–5 days earlier drives next-day MPR"],
    ],
    meetNote: "Online sensors cannot replace it (soft sensors 1.23–6.56× worse) → install an online COD/sugar analyser between the reactors.",
    keyTitle: "Key findings",
    keys: [
      "One Combined input set (8–10 inputs per stage) describes both stages; level values carry the information.",
      "Feature ranking: H₂ share, sugar removal (+) and CO₂ (−) for HPR; ORP (−) and COD removal (+) for MPR.",
      "Machine learning: RF/XGBoost estimate lab production with CV R² 0.69–0.79; four inputs per stage suffice.",
      "Time series: stage 1 acts on stage 2 with a 2–3-day delay; upstream HPR cuts the forecast error by 40 %.",
      "Install an online COD/sugar analyser between the stages first; log ORP, pH and gas continuously.",
    ],
    nextTitle: "Next steps and limitations",
    nextHead: "Hypotheses to test in the next run",
    next: [
      ["H1", "An online between-stage organic-load analyser adds information"],
      ["H2", "S1 pH 6.0 gives more H₂ than pH 5.5 at 60 % molasses"],
      ["H3", "More negative S1 ORP indicates more H₂"],
      ["H5", "Low stage-1 conversion raises stage-2 CH₄"],
    ],
    limHead: "Limitations",
    lims: ["One run per scale; each operating change made once", "35 / 15 real assay days; the rest interpolated", "Short test sets (16 / 6 / 15 days)", "29-day pilot run too short for forecasting"],
    notes: {
      title: "Project overview: which measurements explain hydrogen and methane production, how well models estimate and forecast it, and which sensor to add next.",
      motiv: "The plant is a two-stage process. The slow lab assays leave the organic load unknown on most days, so we need to know which signals matter before designing the next run.",
      rq: "Four questions structure the talk: feature ranking, machine learning, time series, and what they mean for the process.",
      data: "Two runs of very different length. Missing cells are filled like the example paper; recorded values are not changed.",
      comb: "The project uses one input set, Combined. It takes every marked input column and removes three exact re-encodings. Lab stage 1 has no level ORP marked, only its daily change.",
      statLab: "Each input with how often it was really measured, its distribution, its SHAP share and its correlation with production. Assay inputs are interpolated on 44 of 79 days.",
      statPilot: "The pilot has 29 days, half of the assay values are interpolated, and ORP and its change have large outliers.",
      method: "One pipeline produces all results. Cross-validation was added because one random test split of 16 or 6 days is too noisy.",
      r1: "Left panel: GRA grade, right panel: mean absolute SHAP in L/L/d. Green bars are level inputs, orange bars daily changes.",
      r2: "In stage 2, ORP and COD removal carry 83 percent of the importance. GRA ranks ORP last because it is sign-blind.",
      bee: "Each dot is one day. Position is the effect on production, colour the input value.",
      pilotRank: "Pilot rankings rest on models that do not generalise; treat them as indicative.",
      agree: "Rank correlation between the two methods is low on every sheet. The cause is the sign blindness and grade compression of Deng GRA.",
      test: "Paper-style split. DT is best here but worst under cross-validation, which is why cross-validation is reported as the main score.",
      cv: "Time-ordered CV predicts contiguous blocks of days, so interpolated neighbours cannot help. It is the realistic score for a new period.",
      cvAll: "Lab data are predictable, pilot hydrogen is not, pilot methane moderately.",
      prefix: "R squared as GRA-ranked inputs are added one by one, on the same random test days.",
      pred: "Measured against predicted production on the test days for the best model of each stage.",
      delta: "Daily changes do not explain production. The only exception is the H2 content change, which is part of the HPR formula.",
      tsDesign: "The forecast only uses information available at the end of day t. Methane production is strongly autocorrelated.",
      tsRes: "Upstream HPR gives a real improvement; process signals fail because the test period is a new regime.",
      benefit: "The interval for upstream HPR excludes zero. The best delay matches the transfer time between the reactors.",
      driver: "Lag-aware importance on the development days, and SHAP of the selected forecast model.",
      timeline: "When stage 1 collapsed, stage 2 produced more methane than ever before; models that learned the old relation could not follow.",
      soft: "No soft sensor beats reusing the last lab value. The associations that hold within operating periods are the ORP and feed signals.",
      op: "Best hydrogen at 60 percent molasses and pH about 6. Methane was highest when hydrogen collapsed: a trade-off between the stages.",
      prio: "Three independent views point to the organic load between the stages; that analyser is priority 1 at both scales.",
      scale: "Only the sensor location carries over between scales; detailed rankings do not.",
      contrib: "What each analysis tells the operator: what to watch, what can be estimated, and how fast stage 1 reaches stage 2.",
      meet: "Feature ranking, machine learning and time series all point to the organic load passed between the reactors.",
      key: "Five take-away messages.",
      next: "Write the hypotheses down before the next run so the confirmation is unbiased.",
    },
  },
  vi: {
    file: "Hydrogen_Project_VI.pptx",
    footer: "Phân tích sản lượng hydro và metan",
    title: "Sản lượng hydro và metan: xếp hạng đặc trưng, học máy và dự báo chuỗi thời gian",
    subtitle: "Phân hủy kỵ khí hai giai đoạn (H₂ → CH₄) · quy mô phòng thí nghiệm 2 L + 2 L và pilot 60 L + 550 L",
    date: "Tháng 12/2026",
    sections: ["Giới thiệu", "Dữ liệu và phương pháp", "Xếp hạng đặc trưng", "Học máy", "Chuỗi thời gian", "Thiết kế cảm biến", "Đóng góp cho quá trình"],
    motivTitle: "Vì sao cần nghiên cứu này",
    flow: ["Nguồn cấp\n(rỉ đường)", "Giai đoạn 1\nbể sinh H₂", "Giai đoạn 2\nbể sinh CH₄", "Nước thải"],
    gas: ["H₂ (HPR)", "CH₄ (MPR)"],
    problems: [
      ["Phân tích PTN chậm, thưa", "COD và đường chỉ được đo 35/81 ngày; phần lớn thời gian không biết tải hữu cơ giữa hai bể."],
      ["Nhiều biến được ghi nhận", "Hàm lượng khí, pH, ORP, chỉ tiêu phân tích và thay đổi theo ngày: biến nào thực sự giải thích sản lượng?"],
      ["Lần chạy tới cần kế hoạch", "Cảm biến và giá trị vận hành phải được chọn trước khi chạy, để việc xác nhận sau đó khách quan."],
    ],
    rqTitle: "Bốn câu hỏi nghiên cứu",
    rq: [
      ["Q1", "Xếp hạng đặc trưng: biến nào giải thích sản lượng hydro (HPR) và metan (MPR)?"],
      ["Q2", "Học máy: năm mô hình ước lượng sản lượng cùng ngày tốt đến đâu, với bao nhiêu biến?"],
      ["Q3", "Chuỗi thời gian: thông tin giai đoạn 1 có cải thiện dự báo metan ngày hôm sau không?"],
      ["Q4", "Quá trình: các câu trả lời có ý nghĩa gì cho vận hành, và cảm biến nào cần trước?"],
    ],
    dataTitle: "Hai lần chạy, một tệp dữ liệu",
    scales: [
      ["Phòng thí nghiệm · 2 L + 2 L", [["81", "ngày"], ["35", "ngày có phân tích"], ["7", "giai đoạn vận hành"]]],
      ["Pilot · 60 L + 550 L", [["29", "ngày (lần chạy chính thức)"], ["15", "ngày có phân tích"], ["3", "giai đoạn vận hành"]]],
    ],
    dataNote: "Ô trống được điền như bài báo mẫu (Wang và cộng sự, 2024): nội suy tuyến tính trong từng lần chạy. Còn 79 ngày PTN và 29 ngày pilot mỗi giai đoạn.",
    combTitle: "Tập đầu vào Combined: 8–10 biến mỗi giai đoạn",
    combHead: ["Biến", "Loại", "Đơn vị", "Đo bằng", "S1 PTN", "S2 PTN", "S1 pilot", "S2 pilot"],
    kind: { L: "Mức", D: "Thay đổi/ngày" },
    source: { gas: "Phân tích khí (online)", ph: "Đầu dò pH (online)", orp: "Đầu dò ORP (online)", lab: "Phân tích PTN vào/ra (~2 ngày)" },
    combCount: "Số biến",
    combNote: "Combined = mọi cột đầu vào được đánh dấu trong tệp, bỏ các cột mã hóa lại chính xác (|r| > 0,999): residual sugar %, residual COD % (= 100 − % loại bỏ) và ΔpH2 (= pH − tham chiếu).",
    statTitleLab: "Chi tiết các biến Combined: quy mô PTN",
    statTitlePilot: "Chi tiết các biến Combined: quy mô pilot",
    statHead: ["Biến", "Ngày đo / nội suy", "TB ± ĐLC", "Tỷ lệ SHAP", "r"],
    statS1: "Giai đoạn 1 → HPR 6,24 ± 3,22 L/L/d",
    statS2: "Giai đoạn 2 → MPR 0,81 ± 0,32 L/L/d",
    statPS1: "Giai đoạn 1 → HPR 3,64 ± 1,40 L/L/d",
    statPS2: "Giai đoạn 2 → MPR 0,57 ± 0,24 L/L/d",
    statNote: "Sắp theo tỷ lệ SHAP. r = tương quan Pearson với sản lượng. Chỉ tiêu phân tích được nội suy giữa các lần đo (44/79 ngày PTN, 14/29 ngày pilot).",
    methodTitle: "Quy trình phân tích",
    steps: [
      ["Xếp hạng đặc trưng", "GRA (dòng huấn luyện) và SHAP của Random Forest, kèm tương quan Pearson/Spearman cho dấu"],
      ["Học máy", "SVM, DT, RF, XGBoost, KNN: chia ngẫu nhiên 80/20, CV 10 × 5-fold và CV theo thời gian; quét tiền tố GRA"],
      ["Chuỗi thời gian", "MPR ngày hôm sau từ dữ liệu giai đoạn 1 + 2; 414 ứng viên, kiểm định tiến, 15 ngày kiểm tra giữ nguyên"],
      ["Thiết kế cảm biến", "Kiểm tra soft sensor, liên hệ trong giai đoạn, thay đổi vận hành, ưu tiên cảm biến"],
    ],
    methodNote: "Một lệnh: python -m hydrogen_gra.pipeline · mọi bảng và biểu đồ trong results/",
    p1Divider: "Biến nào chi phối sản lượng hydro và metan?",
    r1Title: "S1 PTN: tỷ lệ H₂ và chuyển hóa đường chi phối HPR",
    r1Points: [
      ["H₂ content · 61 %", "Chỉ báo online trực tiếp nhất của sản lượng H₂ (r = +0,79); một phần chính là công thức HPR."],
      ["Sugar removal · 21 %", "Chuyển hóa đường càng triệt để, càng nhiều H₂: phía cơ chất của lên men tối."],
      ["CO₂ content · 8 % (−)", "Nhiều CO₂ nghĩa là ít H₂ (r = −0,55). GRA xếp nó cuối vì GRA không phân biệt dấu."],
    ],
    r2Title: "S2 PTN: ORP và COD removal chi phối MPR",
    r2Points: [
      ["ORP · 60 % (−)", "Môi trường càng khử, càng nhiều CH₄ (r = −0,75): khoảng −535 mV ở 1/4 số ngày tốt nhất so với −519 mV ở các ngày khác."],
      ["COD removal · 23 %", "COD được loại ở giai đoạn 2 chính là COD chuyển thành metan (r = +0,85)."],
      ["GRA gần như phẳng", "Cả mười cấp GRA nằm trong 0,955–0,992, và ORP bị xếp cuối."],
    ],
    beeTitle: "SHAP: chiều và độ lớn tác động của từng biến",
    beeNote: "Đỏ = giá trị biến cao. Giai đoạn 1: tỷ lệ H₂ và sugar removal cao làm tăng HPR; CO₂ cao làm giảm. Giai đoạn 2: ORP thấp (âm hơn) và COD removal cao làm tăng MPR.",
    pilotRankTitle: "Quy mô pilot: tải hữu cơ và pH dẫn đầu",
    pilotRankNote: "S1 pilot: COD removal 33 %, pH 26 %, sugar removal 13 %, nhưng mô hình không tổng quát hóa (R² CV ≈ 0). S2 pilot: pH 71 % (r = +0,76) khi bể sinh metan còn non hồi phục độ đệm.",
    agreeTitle: "GRA và SHAP chỉ đồng thuận một phần",
    agreeChart: "Spearman ρ giữa hạng GRA và hạng SHAP",
    agreeCats: ["S1 PTN", "S2 PTN", "S1 pilot", "S2 pilot"],
    agreePoints: [
      ["Không phân biệt dấu", "GRA Deng coi quan hệ âm mạnh là 'không giống': CO₂ (S1) và ORP (S2) bị xếp cuối."],
      ["Cấp bị nén", "Chia cho trung bình làm nén các cấp (S2 PTN: 0,955–0,992), nên thứ tự GRA gần như tùy ý."],
      ["Quy tắc quyết định", "Dùng SHAP kèm tương quan có dấu; chỉ dùng GRA sau khi căn chỉnh dấu (thiết kế cảm biến)."],
    ],
    p2Divider: "Năm mô hình ước lượng sản lượng cùng ngày tốt đến đâu?",
    testTitle: "Chia kiểm tra ngẫu nhiên: so sánh năm mô hình",
    testHead: ["Mô hình", "R² S1", "MSE S1", "MAE S1", "R² S2", "MSE S2", "MAE S2"],
    testNote: "Mọi biến Combined; 16 ngày kiểm tra ngẫu nhiên (seed 42). MSE tính bằng (L/L/d)². Một phép chia 16 ngày xếp hạng mô hình khác với kiểm định chéo.",
    cvTitle: "Kiểm định chéo: mô hình tổ hợp cây ổn định nhất",
    cvNote: "Xanh: CV xáo trộn 10 × 5-fold (TB ± ĐLC). Cam: CV 5-fold theo thời gian, điểm thực tế cho một giai đoạn mới của lần chạy.",
    cvPoints: [
      ["HPR PTN", "RF 0,69 xáo trộn; XGBoost 0,41 theo thời gian"],
      ["MPR PTN", "KNN 0,79 xáo trộn; RF 0,53 theo thời gian"],
    ],
    cvAllTitle: "R² kiểm định chéo tốt nhất trên từng trang",
    cvAllChart: "R² tốt nhất của năm mô hình",
    cvAllSeries: ["Xáo trộn 10 × 5-fold", "Theo thời gian 5-fold"],
    cvAllPoints: [
      ["PTN: dự đoán được", "Biến Combined giải thích 69–79 % phương sai, 41–53 % cho giai đoạn mới."],
      ["HPR pilot: không dự đoán được", "29 ngày là quá ít: R² CV ≤ 0,00 với mọi mô hình."],
      ["MPR pilot: vừa phải", "SVM 0,51 xáo trộn, RF 0,22 theo thời gian, chủ yếu nhờ pH."],
    ],
    prefixTitle: "Bốn biến mỗi giai đoạn là đủ",
    prefixPoints: "Giai đoạn 1: 4 biến GRA đầu (H₂ content, pH, sugar removal, COD removal) cho R² 0,77–0,85; thêm biến Δ không cải thiện ổn định. Giai đoạn 2: 7 biến cho R² 0,84 (SVM, KNN). Mang tính mô tả: cùng các ngày kiểm tra chọn k.",
    predTitle: "Dự đoán và đo trên các ngày kiểm tra",
    predNote: "Trái: XGBoost, HPR giai đoạn 1 trên 16 ngày kiểm tra (R² 0,80). Phải: HPR đo và dự đoán trong cả lần chạy (dòng thời gian 3D). Dự đoán bám theo sản lượng trên toàn khoảng giá trị.",
    deltaTitle: "Giá trị Δ không thêm thông tin độc lập",
    deltaChart: "CV R² tốt nhất, PTN",
    deltaNames: ["Mức (Level)", "Thay đổi (Δ)", "Mức + Δ"],
    deltaCats: ["S1 sản lượng", "S1 thay đổi theo ngày", "S2 sản lượng"],
    deltaPoints: [
      ["Mức giải thích mức", "Biến mức cho R² 0,74 (S1) và 0,80 (S2); thêm biến Δ không tăng điểm."],
      ["Δ một mình ≈ 0", "Biến Δ dự đoán sản lượng với R² ≈ 0 và chỉ chiếm 7–10 % mức độ quan trọng SHAP."],
      ["Chỉ phần thuộc công thức", "Biến Δ dự đoán thay đổi HPR theo ngày (R² 0,33) chỉ nhờ ΔH₂ (r = 0,75), một thừa số của chính HPR."],
    ],
    p3Divider: "Giai đoạn 1 có giúp dự báo metan ngày mai không?",
    tsDesignTitle: "Thiết kế dự báo: nhân quả, kiểm định tiến",
    tsSteps: [
      ["Ngày t", "Chỉ dùng thông tin có đến ngày t; chỉ tiêu phân tích mang tiếp kèm tuổi"],
      ["7 tập biến", "Persistence, lịch sử MPR, giai đoạn 2, + HPR, + quá trình, + cả hai, chọn lọc"],
      ["3 mô hình", "Ridge, RF, XGBoost; lịch sử 1–3 ngày, trễ thượng nguồn 0–3 ngày"],
      ["Ngày t + 1", "Kiểm định tiến trên 60 ngày; 15 ngày kiểm tra giữ nguyên (66–80)"],
    ],
    acfNote: "MPR có tính duy trì cao (tự tương quan trễ 1 là 0,86): 'ngày mai = hôm nay' là mốc so sánh mạnh.",
    tsResTitle: "HPR thượng nguồn có ích; tín hiệu S1 thì không",
    fcChart: "MSE kiểm tra trên 15 ngày giữ lại, (L/L/d)²",
    fcCats: ["Persistence", "Lịch sử MPR", "Giai đoạn 2", "+ HPR", "+ Quá trình", "+ Cả hai", "Chọn lọc"],
    fcPoints: [
      ["−40 %", "sai số kiểm tra so với chỉ giai đoạn 2 khi thêm HPR thượng nguồn (trễ 3 ngày); tốt hơn persistence 18 %"],
      ["×8", "sai số khi thêm tín hiệu quá trình giai đoạn 1: giai đoạn kiểm tra là chế độ mới (S1 sụp, MPR cực đại)"],
    ],
    fcNote: "Kiểm định vẫn chọn persistence; Ridge tốt hơn RF và XGBoost ở mọi tập.",
    benefitTitle: "Giá trị của thông tin thượng nguồn và độ trễ",
    benefitNote: "Trái: lợi ích MSE kiểm tra so với giai đoạn 2, khoảng bootstrap khối 95 % (+ HPR: +0,0098, khoảng +0,0069 đến +0,0152). Phải: sai số kiểm định theo độ trễ; HPR tốt nhất ở 3 ngày trước.",
    driverTitle: "Yếu tố chi phối dự báo: ORP S2 và đường thượng nguồn",
    driverPoints: [
      ["S2 ORP", "#1 về mức quan trọng có xét trễ (10,4 %), tốt nhất 2 ngày trước"],
      ["Đường thượng nguồn", "Đường đầu ra S1 #3, sugar removal #6, tốt nhất 5 ngày trước: tải tới giai đoạn 2"],
      ["Mô hình chọn lọc", "MPR tại t và t − 1 chi phối SHAP, sau đó là S2 ORP"],
    ],
    timelineTitle: "Dự báo trên các ngày kiểm tra",
    timelineNote: "Trái: giai đoạn 2 với biến thượng nguồn; mô hình dùng tín hiệu quá trình dự báo thấp khoảng 0,34 L/L/d khi giai đoạn 1 sụp. Phải: dự báo persistence được kiểm định chọn.",
    p4Divider: "Từ tín hiệu quan trọng đến cảm biến cần lắp đặt",
    softTitle: "Tải hữu cơ phải được đo trực tiếp",
    softStat: "1,23–6,56×",
    softLabel: "sai số của soft sensor online so với việc dùng lại giá trị COD/đường PTN gần nhất (PTN)",
    softPilot: "Pilot: kết quả tương tự với COD",
    goodHead: "Đứng vững trong từng giai đoạn vận hành",
    good: [
      ["ORP S1 ↔ HPR", "ρ = −0,41", "ORP càng âm, càng nhiều H₂"],
      ["Đường đầu vào S1 ↔ HPR", "ρ = +0,39", "nguồn cấp đậm hơn, nhiều H₂ hơn"],
      ["ORP S2 ↔ MPR", "ρ = −0,24", "yếu"],
    ],
    trend: "Chỉ theo xu hướng (không phải điểm vận hành): S2 COD removal, COD đầu ra S2, pH S2",
    opTitle: "Thay đổi vận hành: đánh đổi giữa hai giai đoạn",
    opCats: ["Khởi động", "HRT 144 h", "20 %", "40 %", "60 %, pH 6", "Sự cố", "60 %, pH 5,5"],
    opHpr: "HPR theo giai đoạn PTN (L/L/d)",
    opMpr: "MPR theo giai đoạn PTN (L/L/d)",
    opPoints: [
      "H₂ tốt nhất: 60 % rỉ đường ở pH ≈ 6 (8,64 L/L/d)",
      "Sự cố đường cấp liệu: HPR −84 %; không tách được tác động của pH 5,5",
      "MPR cao nhất (1,21) khi H₂ sụp đổ: đường chưa chuyển hóa sang giai đoạn 2",
    ],
    prioTitle: "Thứ tự ưu tiên cảm biến",
    prio: [
      ["1", "Tích hợp trước", "Thiết bị phân tích COD/đường online giữa hai bể (thêm thiết bị nguồn cấp ở PTN; cảm biến sinh khối/VSS ở pilot)", "ưu tiên 1 ở cả hai quy mô"],
      ["2", "Ghi liên tục", "Đầu dò ORP (PTN) và pH (pilot) hiện có: đã online, hiện chỉ đọc mỗi ngày một lần", "chỉ báo rẻ tiền"],
      ["3", "Kiểm chứng trước", "Thiết bị phân tích đầu ra giai đoạn 2: chỉ quan trọng theo xu hướng của lần chạy", "do xu hướng"],
      ["4", "Thấp hơn", "Thiết bị phân tích khí và lưu lượng kế: vẫn cần để đo sản lượng", "không thêm thông tin"],
    ],
    scaleTitle: "PTN và pilot: điều gì lặp lại",
    carry: "Lặp lại",
    carryItems: ["Thiết bị phân tích giữa hai bể là ưu tiên 1", "Cảm biến online không thay được phân tích COD", "S2 sugar removal ↔ MPR (trong giai đoạn)"],
    noCarry: "Không lặp lại",
    noCarryItems: ["Thứ tự quan trọng của tín hiệu chung (ρ = −0,68 HPR, −0,07 MPR)", "Chỉ báo metan chính: ORP S2 (PTN) và pH S2 (pilot)", "Điểm ML: 29 ngày pilot cho R² ≈ 0 với HPR"],
    scaleNote: "Pilot: một nửa lượng H₂ trên mỗi lít (3,40 so với 6,71 L/L/d); giai đoạn 2 loại bỏ ít COD hơn nhiều (25 % so với 64 %).",
    p5Divider: "Xếp hạng đặc trưng, học máy và chuỗi thời gian có ý nghĩa gì cho sản xuất",
    contribTitle: "Đóng góp của từng phân tích cho sản xuất",
    contrib: [
      ["Xếp hạng đặc trưng", "Biến nào chi phối sản lượng",
        ["S1: theo dõi tỷ lệ H₂/CO₂; nó giảm trước HPR", "S2: ORP là cảnh báo sớm; giữ môi trường khử mạnh", "Khởi động pilot: pH và độ đệm điều khiển S2"]],
      ["Học máy", "Soft sensor cho sản lượng hằng ngày",
        ["RF/XGBoost ước lượng HPR và MPR (R² 0,69–0,79)", "4 biến mỗi giai đoạn là đủ: tỷ lệ khí, pH, một chỉ tiêu", "Nút thắt: phân tích ~2 ngày một lần"]],
      ["Chuỗi thời gian", "Giai đoạn 1 tới giai đoạn 2 thế nào",
        ["Thay đổi ở S1 hiện ra ở S2 sau 2–3 ngày", "HPR thượng nguồn cải thiện dự báo 40 %", "Huấn luyện lại sau mỗi thay đổi vận hành"]],
    ],
    meetTitle: "Ba phân tích cùng chỉ tới một điểm đo",
    meetFlow: ["Nguồn cấp", "Giai đoạn 1\nH₂", "Tải hữu cơ\ngiữa hai bể", "Giai đoạn 2\nCH₄"],
    meet: [
      ["Xếp hạng đặc trưng", "Sugar/COD removal: #2 cho HPR PTN, #2 cho MPR PTN; 54 % mức quan trọng cảm biến HPR"],
      ["Học máy", "Mô hình gọn cần một chỉ tiêu tải hữu cơ mỗi giai đoạn"],
      ["Chuỗi thời gian", "Đường thượng nguồn 2–5 ngày trước chi phối MPR ngày hôm sau"],
    ],
    meetNote: "Cảm biến online không thay được nó (soft sensor kém hơn 1,23–6,56×) → lắp thiết bị phân tích COD/đường online giữa hai bể.",
    keyTitle: "Phát hiện chính",
    keys: [
      "Một tập đầu vào Combined (8–10 biến mỗi giai đoạn) mô tả cả hai giai đoạn; giá trị mức mang thông tin.",
      "Xếp hạng đặc trưng: tỷ lệ H₂, sugar removal (+) và CO₂ (−) cho HPR; ORP (−) và COD removal (+) cho MPR.",
      "Học máy: RF/XGBoost ước lượng sản lượng PTN với R² CV 0,69–0,79; bốn biến mỗi giai đoạn là đủ.",
      "Chuỗi thời gian: giai đoạn 1 tác động lên giai đoạn 2 sau 2–3 ngày; HPR thượng nguồn giảm sai số dự báo 40 %.",
      "Lắp trước thiết bị phân tích COD/đường online giữa hai bể; ghi ORP, pH và khí liên tục.",
    ],
    nextTitle: "Bước tiếp theo và hạn chế",
    nextHead: "Giả thuyết cần kiểm tra ở lần chạy tới",
    next: [
      ["H1", "Thiết bị phân tích tải hữu cơ online giữa hai bể mang thêm thông tin"],
      ["H2", "pH S1 6,0 cho nhiều H₂ hơn pH 5,5 ở 60 % rỉ đường"],
      ["H3", "ORP S1 càng âm cho thấy càng nhiều H₂"],
      ["H5", "Chuyển hóa thấp ở giai đoạn 1 làm tăng CH₄ ở giai đoạn 2"],
    ],
    limHead: "Hạn chế",
    lims: ["Mỗi quy mô một lần chạy; mỗi thay đổi vận hành một lần", "35 / 15 ngày phân tích thật; phần còn lại nội suy", "Tập kiểm tra ngắn (16 / 6 / 15 ngày)", "Lần chạy pilot 29 ngày quá ngắn để dự báo"],
    notes: {
      title: "Tổng quan dự án: phép đo nào giải thích sản lượng hydro và metan, mô hình ước lượng và dự báo tốt đến đâu, và nên thêm cảm biến nào.",
      motiv: "Hệ thống gồm hai giai đoạn. Phân tích PTN chậm khiến phần lớn thời gian không biết tải hữu cơ, nên cần biết tín hiệu nào quan trọng trước khi thiết kế lần chạy tới.",
      rq: "Bốn câu hỏi định hướng bài trình bày: xếp hạng đặc trưng, học máy, chuỗi thời gian và ý nghĩa cho quá trình.",
      data: "Hai lần chạy có độ dài rất khác nhau. Ô trống được điền như bài báo mẫu; giá trị đã ghi không bị thay đổi.",
      comb: "Dự án dùng một tập đầu vào là Combined. Nó lấy mọi cột đầu vào được đánh dấu và bỏ ba cột mã hóa lại. Giai đoạn 1 PTN không có ORP mức, chỉ có thay đổi theo ngày.",
      statLab: "Mỗi biến kèm số ngày đo thật, phân bố, tỷ lệ SHAP và tương quan với sản lượng. Chỉ tiêu phân tích được nội suy 44/79 ngày.",
      statPilot: "Pilot có 29 ngày, một nửa giá trị phân tích là nội suy, và ORP cùng thay đổi của nó có ngoại lai lớn.",
      method: "Một quy trình tạo toàn bộ kết quả. Kiểm định chéo được thêm vì một phép chia ngẫu nhiên 16 hoặc 6 ngày quá nhiễu.",
      r1: "Bên trái: cấp GRA, bên phải: |SHAP| trung bình theo L/L/d. Thanh xanh là biến mức, thanh cam là thay đổi theo ngày.",
      r2: "Ở giai đoạn 2, ORP và COD removal chiếm 83 phần trăm mức quan trọng. GRA xếp ORP cuối vì không phân biệt dấu.",
      bee: "Mỗi chấm là một ngày. Vị trí là tác động lên sản lượng, màu là giá trị của biến.",
      pilotRank: "Xếp hạng pilot dựa trên mô hình không tổng quát hóa; chỉ mang tính tham khảo.",
      agree: "Tương quan hạng giữa hai phương pháp thấp ở mọi trang. Nguyên nhân là GRA Deng không phân biệt dấu và nén các cấp.",
      test: "Phép chia theo bài báo. DT tốt nhất ở đây nhưng kém nhất khi kiểm định chéo, vì vậy kiểm định chéo là điểm chính.",
      cv: "CV theo thời gian dự đoán các khối ngày liên tiếp, nên các ngày lân cận nội suy không giúp được. Đây là điểm thực tế cho giai đoạn mới.",
      cvAll: "Dữ liệu PTN dự đoán được, hydro pilot thì không, metan pilot ở mức vừa phải.",
      prefix: "R bình phương khi thêm lần lượt các biến theo GRA, trên cùng các ngày kiểm tra ngẫu nhiên.",
      pred: "Sản lượng đo so với dự đoán trên các ngày kiểm tra cho mô hình tốt nhất của mỗi giai đoạn.",
      delta: "Thay đổi theo ngày không giải thích sản lượng. Ngoại lệ duy nhất là thay đổi hàm lượng H2, vốn thuộc công thức HPR.",
      tsDesign: "Dự báo chỉ dùng thông tin có ở cuối ngày t. Sản lượng metan tự tương quan mạnh.",
      tsRes: "HPR thượng nguồn cải thiện thật sự; tín hiệu quá trình thất bại vì giai đoạn kiểm tra là chế độ vận hành mới.",
      benefit: "Khoảng tin cậy của HPR thượng nguồn không chứa 0. Độ trễ tốt nhất khớp với thời gian chuyển giữa hai bể.",
      driver: "Mức quan trọng có xét trễ trên ngày phát triển, và SHAP của mô hình dự báo được chọn.",
      timeline: "Khi giai đoạn 1 sụp, giai đoạn 2 sinh metan nhiều hơn bao giờ hết; mô hình học quan hệ cũ không theo kịp.",
      soft: "Không soft sensor nào tốt hơn việc dùng lại giá trị PTN gần nhất. Các liên hệ đứng vững trong giai đoạn là ORP và tín hiệu nguồn cấp.",
      op: "Hydro tốt nhất ở 60 phần trăm rỉ đường và pH khoảng 6. Metan cao nhất khi hydro sụp đổ: một sự đánh đổi giữa hai giai đoạn.",
      prio: "Ba góc nhìn độc lập cùng chỉ tới tải hữu cơ giữa hai bể; thiết bị phân tích đó là ưu tiên 1 ở cả hai quy mô.",
      scale: "Chỉ vị trí cảm biến lặp lại giữa hai quy mô; các xếp hạng chi tiết thì không.",
      contrib: "Mỗi phân tích cho người vận hành biết: cần theo dõi gì, ước lượng được gì, và giai đoạn 1 tới giai đoạn 2 nhanh thế nào.",
      meet: "Xếp hạng đặc trưng, học máy và chuỗi thời gian cùng chỉ tới tải hữu cơ chuyển giữa hai bể.",
      key: "Năm thông điệp chính.",
      next: "Ghi lại giả thuyết trước lần chạy tới để việc xác nhận khách quan.",
    },
  },
};

// Decimal commas in Vietnamese labels and table cells.
const fmt = (lang, digits) => (lang === "vi" ? `#,##0.${"0".repeat(digits)}` : `0.${"0".repeat(digits)}`);
const num = (lang, s) => (lang === "vi" ? String(s).replace(/(\d)\.(\d)/g, "$1,$2") : String(s));

// ------------------------------------------------------------------ deck
async function build(lang) {
  const L = TEXT[lang];
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5 in
  pres.title = L.title;
  pres.author = "Hydrogen project";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = pres.SchemeColor;

  const footer = (dark) => [
    { text: { text: L.footer, options: { x: 0.6, y: 7.0, w: 8, h: 0.3, fontSize: 10, color: dark ? C.background2 : C.accent6, isTextBox: true } } },
  ];
  const slideNum = (dark) => ({ x: 12.1, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: dark ? C.background2 : C.accent6, align: "right" });

  pres.defineSlideMaster({
    title: "Title", background: { color: C.text2 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 1.6, w: 11.7, h: 2.3, fontSize: 40, bold: true, color: C.background1, valign: "bottom", fontFace: THEME.headFontFace }, text: "" } },
      { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.1, w: 11.7, h: 0.9, fontSize: 18, color: C.background2, valign: "top" }, text: "" } },
      ...footer(true),
    ],
  });
  pres.defineSlideMaster({
    title: "Section", background: { color: C.accent1 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.6, w: 11.7, h: 1.2, fontSize: 40, bold: true, color: C.background1, valign: "bottom", fontFace: THEME.headFontFace }, text: "" } },
      { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.9, w: 11.7, h: 0.8, fontSize: 20, color: C.background1, valign: "top" }, text: "" } },
      ...footer(true),
    ],
    slideNumber: slideNum(true),
  });
  pres.defineSlideMaster({
    title: "Content", background: { color: C.background1 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.3, w: 12.1, h: 0.9, fontSize: 30, bold: true, color: C.text2, valign: "middle", fontFace: THEME.headFontFace }, text: "" } },
      ...footer(false),
    ],
    slideNumber: slideNum(false),
  });
  pres.defineSlideMaster({
    title: "Dark", background: { color: C.text2 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.3, w: 12.1, h: 0.9, fontSize: 30, bold: true, color: C.background1, valign: "middle", fontFace: THEME.headFontFace }, text: "" } },
      ...footer(true),
    ],
    slideNumber: slideNum(true),
  });

  const icons = {
    flask: await icon(fa.FaFlask, "FFFFFF"),
    list: await icon(fa.FaListUl, "FFFFFF"),
    calendar: await icon(fa.FaCalendarCheck, "FFFFFF"),
    filter: await icon(fa.FaSortAmountDown, "FFFFFF"),
    chart: await icon(fa.FaChartBar, "FFFFFF"),
    sensor: await icon(fa.FaSatelliteDish, "FFFFFF"),
    forecast: await icon(fa.FaChartLine, "FFFFFF"),
    check: await icon(fa.FaCheck, "FFFFFF"),
    times: await icon(fa.FaTimes, "FFFFFF"),
    lab: await icon(fa.FaVial, "FFFFFF"),
    industry: await icon(fa.FaIndustry, "FFFFFF"),
    brain: await icon(fa.FaProjectDiagram, "FFFFFF"),
  };
  const circleIcon = (slide, img, x, y, d, fill, name) => {
    slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill }, objectName: name + " circle" });
    slide.addImage({ data: img, x: x + d * 0.25, y: y + d * 0.25, w: d * 0.5, h: d * 0.5, objectName: name + " icon", altText: name });
  };
  const card = (slide, x, y, w, h, name, fill = C.background2) =>
    slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill }, line: { color: fill }, objectName: name });
  const text = (slide, value, opts) => slide.addText(value, { isTextBox: true, margin: 0, color: C.text1, fontSize: 14, valign: "top", ...opts });
  const chartBase = (title) => ({
    showTitle: true, title, titleFontSize: 13, titleColor: HEX.dk1, titleFontFace: "+mn-lt",
    catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt", legendFontFace: "+mn-lt",
    catAxisLabelColor: HEX.accent6, valAxisLabelColor: HEX.accent6, catAxisLabelFontSize: 11, valAxisLabelFontSize: 10,
    valGridLine: { color: "D9E2E1", size: 0.5 }, catGridLine: { style: "none" },
    showValue: true, dataLabelFontSize: 10, dataLabelColor: HEX.dk1, dataLabelPosition: "outEnd",
    legendFontSize: 11, legendColor: HEX.dk1,
  });
  // Place a result figure inside a box, keeping its aspect ratio (centred).
  const figure = async (slide, file, x, y, w, h, name) => {
    const meta = await sharp(file).metadata();
    const ratio = meta.width / meta.height;
    let iw = w, ih = w / ratio;
    if (ih > h) { ih = h; iw = h * ratio; }
    slide.addImage({ path: file, x: x + (w - iw) / 2, y: y + (h - ih) / 2, w: iw, h: ih, objectName: name, altText: name });
  };
  // Right-hand column of point cards next to a figure.
  const pointCards = (slide, points, x, w, y0 = 1.45, hEach = 1.65, gap = 0.2) => points.forEach(([head, body], i) => {
    const y = y0 + i * (hEach + gap);
    card(slide, x, y, w, hEach, "Point " + (i + 1));
    text(slide, head, { x: x + 0.25, y: y + 0.15, w: w - 0.5, h: 0.45, fontSize: 17, bold: true, color: C.accent1 });
    text(slide, body, { x: x + 0.25, y: y + 0.62, w: w - 0.5, h: hEach - 0.75, fontSize: 14 });
  });
  const noteBar = (slide, value, y = 6.05, h = 0.75) => {
    card(slide, 0.6, y, 12.1, h, "Takeaway");
    text(slide, value, { x: 0.85, y, w: 11.6, h, fontSize: 14, valign: "middle", color: C.text2 });
  };
  const S = L.sections;
  const sec = (i) => { pres.addSection({ title: S[i] }); return S[i]; };
  const divider = (i, body) => {
    const s = pres.addSlide({ masterName: "Section", sectionTitle: S[i] });
    s.addText(S[i], { placeholder: "title" });
    s.addText(body, { placeholder: "body" });
  };
  const content = (sectionTitle, title, notes) => {
    const s = pres.addSlide({ masterName: "Content", sectionTitle });
    s.addText(title, { placeholder: "title" });
    if (notes) s.addNotes(notes);
    return s;
  };
  // Table styling (hex only inside tables).
  const th = (t, extra = {}) => ({ text: t, options: { bold: true, color: HEX.lt1, fill: { color: HEX.dk2 }, align: "center", valign: "middle", ...extra } });
  const td = (t, extra = {}) => ({ text: num(lang, t), options: { color: HEX.dk1, valign: "middle", ...extra } });
  const tableOpts = (x, y, w, colW, fontSize = 12, rowH = 0.32) => ({
    x, y, w, colW, fontSize, fontFace: THEME.bodyFontFace, rowH, margin: 0.04,
    border: { type: "solid", pt: 0.5, color: "D9E2E1" },
  });
  const zebra = (rows) => rows.map((row, i) => row.map((c) => ({ ...c, options: { ...c.options, fill: { color: i % 2 ? "FFFFFF" : HEX.lt2 } } })));

  // 1 Title
  let sectionTitle = sec(0);
  let s = pres.addSlide({ masterName: "Title", sectionTitle });
  s.addText(L.title, { placeholder: "title" });
  s.addText(`${L.subtitle}\n${L.date}`, { placeholder: "body" });
  s.addNotes(L.notes.title);

  // 2 Motivation
  s = content(sectionTitle, L.motivTitle, L.notes.motiv);
  const fx = [0.6, 3.75, 6.9, 10.05];
  L.flow.forEach((label, i) => {
    const reactor = i === 1 || i === 2;
    card(s, fx[i], 1.85, 2.65, 1.15, "Process step " + (i + 1), reactor ? C.accent1 : C.background2);
    text(s, label, { x: fx[i], y: 1.85, w: 2.65, h: 1.15, align: "center", valign: "middle", fontSize: 15, bold: reactor, color: reactor ? C.background1 : C.text2 });
    if (i < 3) s.addShape(pres.shapes.RIGHT_ARROW, { x: fx[i] + 2.72, y: 2.27, w: 0.38, h: 0.32, fill: { color: C.accent4 }, line: { color: C.accent4 }, objectName: "Flow arrow " + (i + 1) });
  });
  [1, 2].forEach((i, k) => {
    s.addShape(pres.shapes.UP_ARROW, { x: fx[i] + 1.17, y: 1.3, w: 0.3, h: 0.5, fill: { color: C.accent2 }, line: { color: C.accent2 }, objectName: "Gas arrow " + k });
    text(s, L.gas[k], { x: fx[i] + 1.55, y: 1.33, w: 1.3, h: 0.45, fontSize: 13, bold: true, color: C.text2, valign: "middle" });
  });
  [icons.flask, icons.list, icons.calendar].forEach((img, i) => {
    const [head, body] = L.problems[i];
    const x = 0.6 + i * 4.1;
    card(s, x, 3.45, 3.85, 3.2, "Problem card " + (i + 1));
    circleIcon(s, img, x + 0.3, 3.7, 0.7, C.accent1, "Problem " + (i + 1));
    text(s, head, { x: x + 0.3, y: 4.55, w: 3.3, h: 0.75, fontSize: 18, bold: true, color: C.text2, valign: "bottom" });
    text(s, body, { x: x + 0.3, y: 5.4, w: 3.3, h: 1.2, fontSize: 14 });
  });

  // 3 Research questions
  s = content(sectionTitle, L.rqTitle, L.notes.rq);
  L.rq.forEach(([q, body], i) => {
    const x = 0.6 + (i % 2) * 6.15, y = 1.6 + Math.floor(i / 2) * 2.6;
    card(s, x, y, 5.95, 2.35, "Question card " + q);
    const fill = i === 3 ? C.accent2 : C.accent1;
    s.addShape(pres.shapes.OVAL, { x: x + 0.3, y: y + 0.3, w: 0.85, h: 0.85, fill: { color: fill }, line: { color: fill }, objectName: q + " badge" });
    text(s, q, { x: x + 0.3, y: y + 0.3, w: 0.85, h: 0.85, align: "center", valign: "middle", fontSize: 20, bold: true, color: C.background1 });
    text(s, body, { x: x + 1.45, y: y + 0.3, w: 4.2, h: 1.8, fontSize: 17, valign: "middle", color: C.text2 });
  });

  // 4 Data
  sectionTitle = sec(1);
  s = content(sectionTitle, L.dataTitle, L.notes.data);
  L.scales.forEach(([head, stats], i) => {
    const x = 0.6 + i * 6.15;
    card(s, x, 1.55, 5.95, 3.9, "Scale card " + (i + 1));
    circleIcon(s, i === 0 ? icons.lab : icons.industry, x + 0.3, 1.8, 0.7, i === 0 ? C.accent1 : C.text2, head);
    text(s, head, { x: x + 1.2, y: 1.8, w: 4.5, h: 0.7, fontSize: 20, bold: true, color: C.text2, valign: "middle" });
    stats.forEach(([value, label], k) => {
      const sx = x + 0.3 + k * 1.88;
      text(s, value, { x: sx, y: 2.85, w: 1.8, h: 1.1, fontSize: 54, bold: true, color: i === 0 ? C.accent1 : C.text2, fontFace: THEME.headFontFace });
      text(s, label, { x: sx, y: 4.0, w: 1.75, h: 1.2, fontSize: 14, color: C.accent6 });
    });
  });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 5.75, w: 12.1, h: 0.95, rectRadius: 0.08, fill: { color: C.background1 }, line: { color: C.accent4, width: 1 }, objectName: "Missing-data frame" });
  text(s, L.dataNote, { x: 0.9, y: 5.75, w: 11.5, h: 0.95, fontSize: 14, valign: "middle", color: C.text2 });

  // 5 Combined input set overview
  s = content(sectionTitle, L.combTitle, L.notes.comb);
  {
    const mark = (v) => td(v ? "✓" : "", { align: "center", bold: true, color: HEX.accent1 });
    const rows = INPUTS.map(([name, kind, unit, src, ...cols]) => [
      td(name, { bold: true }), td(L.kind[kind], { color: kind === "D" ? HEX.accent6 : HEX.dk1 }), td(unit, { align: "center" }), td(L.source[src]), ...cols.map(mark),
    ]);
    const counts = [0, 1, 2, 3].map((k) => INPUTS.reduce((a, r) => a + r[4 + k], 0));
    const body = zebra(rows);
    body.push([td(L.combCount, { bold: true }), td(""), td(""), td(""), ...counts.map((c) => td(String(c), { align: "center", bold: true }))]);
    s.addTable([L.combHead.map((h) => th(h)), ...body], tableOpts(0.6, 1.35, 12.1, [2.1, 1.6, 1.0, 3.0, 1.1, 1.1, 1.1, 1.1], 12, 0.33));
    text(s, L.combNote, { x: 0.6, y: 6.25, w: 12.1, h: 0.6, fontSize: 13, italic: true, color: C.accent6, valign: "middle" });
  }

  // 6-7 Combined inputs in detail
  const statTable = (rows, x, y, head) => {
    text(s, head, { x, y, w: 5.95, h: 0.4, fontSize: 16, bold: true, color: C.accent1, valign: "middle" });
    const body = zebra(rows.map(([a, b, c, d, e]) => [td(a, { bold: true }), td(b, { align: "center" }), td(c, { align: "right" }), td(d, { align: "right" }), td(e, { align: "right" })]));
    s.addTable([L.statHead.map((h) => th(h)), ...body], tableOpts(x, y + 0.45, 5.95, [1.85, 1.15, 1.35, 0.85, 0.75], 12, 0.36));
  };
  s = content(sectionTitle, L.statTitleLab, L.notes.statLab);
  statTable(STATS.labS1, 0.6, 1.35, L.statS1);
  statTable(STATS.labS2, 6.75, 1.35, L.statS2);
  text(s, L.statNote, { x: 0.6, y: 6.3, w: 12.1, h: 0.55, fontSize: 13, italic: true, color: C.accent6, valign: "middle" });
  s = content(sectionTitle, L.statTitlePilot, L.notes.statPilot);
  statTable(STATS.pilotS1, 0.6, 1.35, L.statPS1);
  statTable(STATS.pilotS2, 6.75, 1.35, L.statPS2);
  text(s, L.statNote, { x: 0.6, y: 6.3, w: 12.1, h: 0.55, fontSize: 13, italic: true, color: C.accent6, valign: "middle" });

  // 8 Method
  s = content(sectionTitle, L.methodTitle, L.notes.method);
  [icons.filter, icons.chart, icons.forecast, icons.sensor].forEach((img, i) => {
    const [head, body] = L.steps[i];
    const x = 0.6 + i * 3.1;
    card(s, x, 1.6, 2.85, 4.45, "Step card " + (i + 1));
    circleIcon(s, img, x + 0.3, 1.85, 0.8, i === 3 ? C.accent2 : C.accent1, head);
    text(s, String(i + 1), { x: x + 2.0, y: 1.85, w: 0.6, h: 0.8, fontSize: 36, bold: true, color: C.accent4, align: "right", fontFace: THEME.headFontFace });
    text(s, head, { x: x + 0.3, y: 2.85, w: 2.3, h: 0.8, fontSize: 18, bold: true, color: C.text2, valign: "bottom" });
    text(s, body, { x: x + 0.3, y: 3.8, w: 2.3, h: 2.15, fontSize: 14 });
    if (i < 3) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + 2.88, y: 3.6, w: 0.2, h: 0.3, fill: { color: C.accent4 }, line: { color: C.accent4 }, objectName: "Step arrow " + (i + 1) });
  });
  text(s, L.methodNote, { x: 0.6, y: 6.3, w: 12.1, h: 0.4, fontSize: 13, italic: true, color: C.accent6 });

  // ---------------- Feature ranking
  sectionTitle = sec(2);
  divider(2, L.p1Divider);

  s = content(sectionTitle, L.r1Title, L.notes.r1);
  await figure(s, FG("lab", "1st", "Combined/gra_vs_shap.png"), 0.5, 1.4, 8.0, 5.4, "GRA vs SHAP, lab stage 1");
  pointCards(s, L.r1Points, 8.7, 4.0);

  s = content(sectionTitle, L.r2Title, L.notes.r2);
  await figure(s, FG("lab", "2nd", "Combined/gra_vs_shap.png"), 0.5, 1.4, 8.0, 5.4, "GRA vs SHAP, lab stage 2");
  pointCards(s, L.r2Points, 8.7, 4.0);

  s = content(sectionTitle, L.beeTitle, L.notes.bee);
  await figure(s, FG("lab", "1st", "Combined/shap_beeswarm.png"), 0.5, 1.35, 6.1, 4.55, "SHAP beeswarm, lab stage 1");
  await figure(s, FG("lab", "2nd", "Combined/shap_beeswarm.png"), 6.75, 1.35, 6.1, 4.55, "SHAP beeswarm, lab stage 2");
  noteBar(s, L.beeNote, 6.0, 0.85);

  s = content(sectionTitle, L.pilotRankTitle, L.notes.pilotRank);
  await figure(s, FG("pilot", "1st", "Combined/gra_vs_shap.png"), 0.5, 1.35, 6.1, 4.55, "GRA vs SHAP, pilot stage 1");
  await figure(s, FG("pilot", "2nd", "Combined/gra_vs_shap.png"), 6.75, 1.35, 6.1, 4.55, "GRA vs SHAP, pilot stage 2");
  noteBar(s, L.pilotRankNote, 6.0, 0.85);

  s = content(sectionTitle, L.agreeTitle, L.notes.agree);
  s.addChart(pres.charts.BAR, [{ name: L.agreeChart, labels: L.agreeCats, values: [0.40, -0.13, -0.02, 0.17] }],
    { ...chartBase(L.agreeChart), x: 0.6, y: 1.45, w: 6.4, h: 5.2, barDir: "col", barGapWidthPct: 60, chartColors: [HEX.accent4],
      valAxisMinVal: -1, valAxisMaxVal: 1, valAxisLabelFormatCode: fmt(lang, 1), dataLabelFormatCode: fmt(lang, 2),
      showLegend: false, objectName: "GRA-SHAP agreement chart", altText: L.agreeChart });
  pointCards(s, L.agreePoints, 7.35, 5.35, 1.45, 1.6, 0.2);

  // ---------------- Machine learning
  sectionTitle = sec(3);
  divider(3, L.p2Divider);

  s = content(sectionTitle, L.testTitle, L.notes.test);
  {
    const best = (arr, low) => arr.indexOf(low ? Math.min(...arr) : Math.max(...arr));
    const b = { r1: best(TEST.s1.r2), m1: best(TEST.s1.mse, true), a1: best(TEST.s1.mae, true), r2: best(TEST.s2.r2), m2: best(TEST.s2.mse, true), a2: best(TEST.s2.mae, true) };
    const cell = (v, d, isBest) => td(v.toFixed(d), { align: "right", bold: isBest, color: isBest ? HEX.accent1 : HEX.dk1 });
    const rows = MODELS.map((m, i) => [td(m, { bold: true }),
      cell(TEST.s1.r2[i], 2, b.r1 === i), cell(TEST.s1.mse[i], 2, b.m1 === i), cell(TEST.s1.mae[i], 2, b.a1 === i),
      cell(TEST.s2.r2[i], 2, b.r2 === i), cell(TEST.s2.mse[i], 4, b.m2 === i), cell(TEST.s2.mae[i], 3, b.a2 === i)]);
    s.addTable([L.testHead.map((h) => th(h)), ...zebra(rows)], tableOpts(0.6, 1.5, 7.2, [1.2, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0], 14, 0.5));
    await figure(s, FG("lab", "2nd", "Combined/KNN_predicted_vs_measured.png"), 8.1, 1.4, 4.6, 4.5, "KNN predicted vs measured, lab stage 2");
    noteBar(s, L.testNote, 6.05, 0.75);
  }

  s = content(sectionTitle, L.cvTitle, L.notes.cv);
  await figure(s, FG("lab", "1st", "cross_validation.png"), 0.5, 1.35, 6.1, 3.8, "Cross-validation, lab stage 1");
  await figure(s, FG("lab", "2nd", "cross_validation.png"), 6.75, 1.35, 6.1, 3.8, "Cross-validation, lab stage 2");
  L.cvPoints.forEach(([head, body], i) => {
    const x = 0.6 + i * 6.15;
    card(s, x, 5.3, 5.95, 0.7, "CV point " + (i + 1));
    text(s, head, { x: x + 0.25, y: 5.3, w: 1.6, h: 0.7, fontSize: 16, bold: true, color: C.accent1, valign: "middle" });
    text(s, num(lang, body), { x: x + 1.9, y: 5.3, w: 3.9, h: 0.7, fontSize: 14, valign: "middle" });
  });
  text(s, L.cvNote, { x: 0.6, y: 6.15, w: 12.1, h: 0.65, fontSize: 13, italic: true, color: C.accent6, valign: "middle" });

  s = content(sectionTitle, L.cvAllTitle, L.notes.cvAll);
  {
    const sheets = ["labS1", "labS2", "pilotS1", "pilotS2"];
    s.addChart(pres.charts.BAR, [
      { name: L.cvAllSeries[0], labels: L.agreeCats, values: sheets.map((k) => Math.max(...CV[k].sh)) },
      { name: L.cvAllSeries[1], labels: L.agreeCats, values: sheets.map((k) => Math.max(...CV[k].to)) },
    ], { ...chartBase(L.cvAllChart), x: 0.6, y: 1.45, w: 6.6, h: 5.2, barDir: "col", barGapWidthPct: 60, chartColors: SERIES.slice(0, 2),
         valAxisMinVal: -0.4, valAxisMaxVal: 1, valAxisLabelFormatCode: fmt(lang, 1), dataLabelFormatCode: fmt(lang, 2),
         showLegend: true, legendPos: "b", objectName: "Best CV chart", altText: L.cvAllChart });
    pointCards(s, L.cvAllPoints, 7.55, 5.15, 1.45, 1.6, 0.2);
  }

  s = content(sectionTitle, L.prefixTitle, L.notes.prefix);
  await figure(s, FG("lab", "1st", "Combined/r2_vs_feature_count.png"), 0.5, 1.35, 6.1, 4.4, "R² vs number of inputs, lab stage 1");
  await figure(s, FG("lab", "2nd", "Combined/r2_vs_feature_count.png"), 6.75, 1.35, 6.1, 4.4, "R² vs number of inputs, lab stage 2");
  noteBar(s, L.prefixPoints, 5.9, 0.95);

  s = content(sectionTitle, L.predTitle, L.notes.pred);
  await figure(s, FG("lab", "1st", "Combined/XGBoost_predicted_vs_measured.png"), 0.5, 1.35, 6.1, 4.55, "XGBoost predicted vs measured, lab stage 1");
  await figure(s, FG("lab", "1st", "Combined/production_timeline_3d.png"), 6.75, 1.35, 6.1, 4.55, "3D production timeline, lab stage 1");
  noteBar(s, L.predNote, 6.0, 0.85);

  s = content(sectionTitle, L.deltaTitle, L.notes.delta);
  s.addChart(pres.charts.BAR, [
    { name: L.deltaNames[0], labels: L.deltaCats, values: [0.74, -0.06, 0.80] },
    { name: L.deltaNames[1], labels: L.deltaCats, values: [-0.05, 0.33, 0.03] },
    { name: L.deltaNames[2], labels: L.deltaCats, values: [0.70, 0.28, 0.79] },
  ], { ...chartBase(L.deltaChart), x: 0.6, y: 1.45, w: 6.6, h: 5.2, barDir: "col", barGapWidthPct: 60, chartColors: SERIES,
       valAxisMinVal: -0.2, valAxisMaxVal: 1, valAxisLabelFormatCode: fmt(lang, 1), dataLabelFormatCode: fmt(lang, 2),
       showLegend: true, legendPos: "b", objectName: "Level vs delta chart", altText: L.deltaChart });
  pointCards(s, L.deltaPoints, 7.55, 5.15, 1.45, 1.6, 0.2);

  // ---------------- Time series
  sectionTitle = sec(4);
  divider(4, L.p3Divider);

  s = content(sectionTitle, L.tsDesignTitle, L.notes.tsDesign);
  L.tsSteps.forEach(([head, body], i) => {
    const y = 1.45 + i * 1.12;
    card(s, 0.6, y, 6.3, 0.98, "Design step " + (i + 1), i === 0 || i === 3 ? C.text2 : C.background2);
    const dark = i === 0 || i === 3;
    text(s, head, { x: 0.85, y, w: 1.6, h: 0.98, fontSize: 16, bold: true, valign: "middle", color: dark ? C.accent2 : C.accent1 });
    text(s, body, { x: 2.5, y, w: 4.25, h: 0.98, fontSize: 14, valign: "middle", color: dark ? C.background1 : C.text1 });
  });
  await figure(s, CT("development_mpr_acf.png"), 7.15, 1.4, 5.6, 3.7, "MPR autocorrelation");
  text(s, L.acfNote, { x: 7.15, y: 5.3, w: 5.55, h: 0.9, fontSize: 14, italic: true, color: C.text2 });

  s = content(sectionTitle, L.tsResTitle, L.notes.tsRes);
  s.addChart(pres.charts.BAR, [{ name: L.fcChart, labels: L.fcCats, values: [0.0181, 0.0164, 0.0246, 0.0148, 0.1520, 0.1596, 0.0167] }],
    { ...chartBase(L.fcChart), x: 0.6, y: 1.45, w: 7.6, h: 5.2, barDir: "col", barGapWidthPct: 40,
      chartColors: [HEX.accent4, HEX.accent4, HEX.accent4, HEX.accent1, HEX.accent5, HEX.accent5, HEX.accent4],
      valAxisMinVal: 0, valAxisLabelFormatCode: fmt(lang, 2), dataLabelFormatCode: fmt(lang, 3), catAxisLabelFontSize: 10,
      showLegend: false, objectName: "Forecast error chart", altText: L.fcChart });
  L.fcPoints.forEach(([stat, label], i) => {
    const y = 1.5 + i * 2.15;
    card(s, 8.55, y, 4.15, 1.95, "Forecast stat " + (i + 1));
    text(s, stat, { x: 8.8, y: y + 0.15, w: 3.7, h: 0.75, fontSize: 40, bold: true, color: i === 0 ? C.accent1 : C.accent5, fontFace: THEME.headFontFace });
    text(s, label, { x: 8.8, y: y + 0.9, w: 3.7, h: 1.0, fontSize: 14 });
  });
  text(s, L.fcNote, { x: 8.55, y: 5.95, w: 4.15, h: 0.7, fontSize: 14, italic: true, color: C.accent6 });

  s = content(sectionTitle, L.benefitTitle, L.notes.benefit);
  await figure(s, CT("upstream_benefit_uncertainty.png"), 0.5, 1.35, 6.1, 4.5, "Upstream benefit with intervals");
  await figure(s, CT("delay_validation_mse.png"), 6.75, 1.35, 6.1, 4.5, "Validation MSE by upstream delay");
  noteBar(s, L.benefitNote, 5.95, 0.9);

  s = content(sectionTitle, L.driverTitle, L.notes.driver);
  await figure(s, CT("feature_importance_rate.png"), 0.5, 1.35, 4.6, 5.5, "Lag-aware importance rate for next-day MPR");
  await figure(s, CT("selected_shap_beeswarm.png"), 5.2, 1.35, 4.2, 2.6, "SHAP of the selected forecast model");
  await figure(s, CT("lagged_correlation.png"), 5.2, 4.1, 4.2, 2.7, "Lagged correlation of upstream signals with MPR");
  pointCards(s, L.driverPoints, 9.6, 3.1, 1.45, 1.65, 0.2);

  s = content(sectionTitle, L.timelineTitle, L.notes.timeline);
  await figure(s, CT("timeline_stage2_both.png"), 0.5, 1.35, 6.1, 4.5, "Forecast timeline, stage 2 with upstream inputs");
  await figure(s, CT("selected_forecast_timeline.png"), 6.75, 1.35, 6.1, 4.5, "Validation-selected forecast");
  noteBar(s, L.timelineNote, 5.95, 0.9);

  // ---------------- Sensor design
  sectionTitle = sec(5);
  divider(5, L.p4Divider);

  s = content(sectionTitle, L.softTitle, L.notes.soft);
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 1.55, w: 4.9, h: 5.1, rectRadius: 0.08, fill: { color: C.text2 }, line: { color: C.text2 }, objectName: "Soft-sensor stat card" });
  text(s, L.softStat, { x: 0.9, y: 2.0, w: 4.4, h: 1.3, fontSize: 54, bold: true, color: C.accent2, fontFace: THEME.headFontFace });
  text(s, L.softLabel, { x: 0.9, y: 3.4, w: 4.3, h: 1.6, fontSize: 17, color: C.background1 });
  text(s, L.softPilot, { x: 0.9, y: 5.6, w: 4.3, h: 0.6, fontSize: 15, italic: true, color: C.background2 });
  text(s, L.goodHead, { x: 5.9, y: 1.55, w: 6.8, h: 0.5, fontSize: 19, bold: true, color: C.text2 });
  L.good.forEach(([sig, rho, meaning], i) => {
    const y = 2.2 + i * 1.1;
    card(s, 5.9, y, 6.8, 0.95, "Association " + (i + 1));
    circleIcon(s, icons.check, 6.1, y + 0.17, 0.6, C.accent1, sig);
    text(s, sig, { x: 6.9, y, w: 2.9, h: 0.95, fontSize: 15, bold: true, color: C.text2, valign: "middle" });
    text(s, rho, { x: 9.8, y, w: 1.2, h: 0.95, fontSize: 15, bold: true, color: C.accent1, valign: "middle" });
    text(s, meaning, { x: 11.0, y, w: 1.6, h: 0.95, fontSize: 12, color: C.accent6, valign: "middle" });
  });
  card(s, 5.9, 5.65, 6.8, 1.0, "Trend-only note");
  circleIcon(s, icons.times, 6.1, 5.85, 0.6, C.accent5, "Trend only");
  text(s, L.trend, { x: 6.9, y: 5.65, w: 5.6, h: 1.0, fontSize: 14, valign: "middle" });

  s = content(sectionTitle, L.opTitle, L.notes.op);
  const pchart = (title, values, x, color, digits) => s.addChart(pres.charts.BAR, [{ name: title, labels: L.opCats, values }],
    { ...chartBase(title), x, y: 1.45, w: 6.0, h: 3.7, barDir: "col", barGapWidthPct: 40, chartColors: [color],
      valAxisMinVal: 0, valAxisLabelFormatCode: fmt(lang, digits === 2 ? 1 : 0), dataLabelFormatCode: fmt(lang, digits),
      catAxisLabelFontSize: 10, showLegend: false, objectName: title, altText: title });
  pchart(L.opHpr, [6.74, 8.98, 6.02, 6.66, 8.64, 2.06, 1.52], 0.6, HEX.accent1, 1);
  pchart(L.opMpr, [0.49, 0.22, 0.78, 0.93, 0.92, 1.07, 1.21], 6.7, HEX.dk2, 2);
  L.opPoints.forEach((p, i) => {
    const x = 0.6 + i * 4.1;
    card(s, x, 5.4, 3.85, 1.3, "Operating finding " + (i + 1), i === 2 ? C.text2 : C.background2);
    text(s, p, { x: x + 0.25, y: 5.4, w: 3.4, h: 1.3, fontSize: 14, valign: "middle", bold: i === 2, color: i === 2 ? C.background1 : C.text1 });
  });

  s = content(sectionTitle, L.prioTitle, L.notes.prio);
  const pFill = [C.accent1, C.accent2, C.accent4, C.accent6];
  L.prio.forEach(([n, head, body, tag], i) => {
    const y = 1.5 + i * 1.3;
    const dark = i === 0;
    card(s, 0.6, y, 12.1, 1.15, "Priority row " + n, dark ? C.text2 : C.background2);
    s.addShape(pres.shapes.OVAL, { x: 0.85, y: y + 0.17, w: 0.8, h: 0.8, fill: { color: pFill[i] }, line: { color: pFill[i] }, objectName: "Priority badge " + n });
    text(s, n, { x: 0.85, y: y + 0.17, w: 0.8, h: 0.8, align: "center", valign: "middle", fontSize: 22, bold: true, color: C.background1 });
    text(s, head, { x: 1.95, y, w: 2.3, h: 1.15, fontSize: 18, bold: true, valign: "middle", color: dark ? C.background1 : C.text2 });
    text(s, body, { x: 4.3, y, w: 5.55, h: 1.15, fontSize: 14, valign: "middle", color: dark ? C.background1 : C.text1 });
    text(s, tag, { x: 9.95, y, w: 2.55, h: 1.15, fontSize: 13, italic: true, valign: "middle", align: "right", color: dark ? C.accent2 : C.accent6 });
  });

  s = content(sectionTitle, L.scaleTitle, L.notes.scale);
  [[L.carry, L.carryItems, icons.check, C.accent1], [L.noCarry, L.noCarryItems, icons.times, C.accent5]].forEach(([head, items, img, color], i) => {
    const x = 0.6 + i * 6.15;
    card(s, x, 1.55, 5.95, 3.6, head);
    circleIcon(s, img, x + 0.3, 1.8, 0.7, color, head);
    text(s, head, { x: x + 1.2, y: 1.8, w: 4.4, h: 0.7, fontSize: 20, bold: true, color: C.text2, valign: "middle" });
    text(s, items.map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < items.length - 1 } })),
      { x: x + 0.35, y: 2.75, w: 5.3, h: 2.2, fontSize: 16, paraSpaceAfter: 10 });
  });
  text(s, L.scaleNote, { x: 0.6, y: 5.45, w: 12.1, h: 0.8, fontSize: 15, italic: true, color: C.text2, valign: "middle" });

  // ---------------- Contribution to the process
  sectionTitle = sec(6);
  divider(6, L.p5Divider);

  s = content(sectionTitle, L.contribTitle, L.notes.contrib);
  [icons.filter, icons.brain, icons.forecast].forEach((img, i) => {
    const [head, sub, items] = L.contrib[i];
    const x = 0.6 + i * 4.1;
    card(s, x, 1.45, 3.85, 5.25, "Contribution " + (i + 1));
    circleIcon(s, img, x + 0.3, 1.7, 0.75, i === 2 ? C.accent2 : C.accent1, head);
    text(s, head, { x: x + 1.2, y: 1.7, w: 2.5, h: 0.75, fontSize: 19, bold: true, color: C.text2, valign: "middle" });
    text(s, sub, { x: x + 0.3, y: 2.6, w: 3.3, h: 0.7, fontSize: 15, italic: true, color: C.accent1, valign: "middle" });
    text(s, items.map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < items.length - 1 } })),
      { x: x + 0.3, y: 3.4, w: 3.3, h: 3.1, fontSize: 15, paraSpaceAfter: 10 });
  });

  s = content(sectionTitle, L.meetTitle, L.notes.meet);
  {
    const xs = [0.6, 3.3, 6.0, 9.85];
    const ws = [2.3, 2.3, 3.45, 2.85];
    L.meetFlow.forEach((label, i) => {
      const focus = i === 2;
      card(s, xs[i], 1.5, ws[i], 1.15, "Flow box " + (i + 1), focus ? C.accent2 : i === 0 ? C.background2 : C.accent1);
      text(s, label, { x: xs[i], y: 1.5, w: ws[i], h: 1.15, align: "center", valign: "middle", fontSize: 16, bold: true, color: i === 0 ? C.text2 : focus ? C.text1 : C.background1 });
      if (i < 3) s.addShape(pres.shapes.RIGHT_ARROW, { x: xs[i] + ws[i] + 0.06, y: 1.92, w: xs[i + 1] - xs[i] - ws[i] - 0.12, h: 0.3, fill: { color: C.accent4 }, line: { color: C.accent4 }, objectName: "Flow arrow " + (i + 1) });
    });
    s.addShape(pres.shapes.DOWN_ARROW, { x: 7.5, y: 2.75, w: 0.45, h: 0.45, fill: { color: C.accent2 }, line: { color: C.accent2 }, objectName: "Evidence arrow" });
    [icons.filter, icons.brain, icons.forecast].forEach((img, i) => {
      const [head, body] = L.meet[i];
      const x = 0.6 + i * 4.1;
      card(s, x, 3.35, 3.85, 2.15, "Evidence " + (i + 1));
      circleIcon(s, img, x + 0.25, 3.55, 0.6, C.accent1, head);
      text(s, head, { x: x + 1.0, y: 3.55, w: 2.7, h: 0.6, fontSize: 17, bold: true, color: C.text2, valign: "middle" });
      text(s, body, { x: x + 0.25, y: 4.3, w: 3.4, h: 1.1, fontSize: 14 });
    });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 5.75, w: 12.1, h: 0.95, rectRadius: 0.08, fill: { color: C.text2 }, line: { color: C.text2 }, objectName: "Conclusion callout" });
    text(s, L.meetNote, { x: 0.9, y: 5.75, w: 11.5, h: 0.95, fontSize: 16, bold: true, color: C.background1, valign: "middle" });
  }

  s = pres.addSlide({ masterName: "Dark", sectionTitle });
  s.addText(L.keyTitle, { placeholder: "title" });
  L.keys.forEach((k, i) => {
    const y = 1.5 + i * 1.03;
    const fill = i === 4 ? C.accent2 : C.accent1;
    s.addShape(pres.shapes.OVAL, { x: 0.6, y: y + 0.1, w: 0.7, h: 0.7, fill: { color: fill }, line: { color: fill }, objectName: "Finding badge " + (i + 1) });
    text(s, String(i + 1), { x: 0.6, y: y + 0.1, w: 0.7, h: 0.7, align: "center", valign: "middle", fontSize: 20, bold: true, color: C.background1 });
    text(s, k, { x: 1.6, y, w: 11.1, h: 0.9, fontSize: 18, valign: "middle", color: C.background1, bold: i === 4 });
  });
  s.addNotes(L.notes.key);

  s = content(sectionTitle, L.nextTitle, L.notes.next);
  text(s, L.nextHead, { x: 0.6, y: 1.5, w: 7.4, h: 0.5, fontSize: 19, bold: true, color: C.text2 });
  L.next.forEach(([h, body], i) => {
    const y = 2.15 + i * 1.1;
    card(s, 0.6, y, 7.4, 0.95, "Hypothesis " + h);
    s.addShape(pres.shapes.OVAL, { x: 0.8, y: y + 0.15, w: 0.65, h: 0.65, fill: { color: C.accent1 }, line: { color: C.accent1 }, objectName: h + " badge" });
    text(s, h, { x: 0.8, y: y + 0.15, w: 0.65, h: 0.65, align: "center", valign: "middle", fontSize: 14, bold: true, color: C.background1 });
    text(s, body, { x: 1.65, y, w: 6.2, h: 0.95, fontSize: 15, valign: "middle" });
  });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 8.4, y: 1.5, w: 4.3, h: 5.15, rectRadius: 0.08, fill: { color: C.text2 }, line: { color: C.text2 }, objectName: "Limitations card" });
  text(s, L.limHead, { x: 8.7, y: 1.75, w: 3.8, h: 0.5, fontSize: 19, bold: true, color: C.accent2 });
  text(s, L.lims.map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < L.lims.length - 1 } })),
    { x: 8.7, y: 2.45, w: 3.8, h: 3.9, fontSize: 15, color: C.background1, paraSpaceAfter: 12 });

  const out = path.join(__dirname, L.file);
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("written", out);
}

(async () => {
  for (const lang of ["en", "vi"]) await build(lang);
})();
