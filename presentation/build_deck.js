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
const FA = (scale, stage, file) => R(`feature_analysis/${scale}_scale/${stage}_stage/${file}`);
const CS = (scale, file) => R(`cross_stage/${scale}_scale/${file}`);
const CT = (file) => R(`coupled_timeseries/lab_scale/${file}`);
const SP = (file) => R(`stage2_prediction/lab_scale/${file}`);
const RF = (file) => R(`ranked_forecast/${file}`);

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
const SERIES = [HEX.accent1, HEX.accent2, HEX.dk2];

async function icon(Component, color) {
  const svg = ReactDOMServer.renderToStaticMarkup(
    React.createElement(Component, { color: "#" + color, size: 256 })
  );
  const png = await sharp(Buffer.from(svg)).resize(256, 256).png().toBuffer();
  return "image/png;base64," + png.toString("base64");
}

// ------------------------------------------------------------------ data
// Features per sheet (report §2.2, feature_table.csv).
// [feature, kind, unit, source key, labS1, labS2, pilotS1, pilotS2]
const FEATURES = [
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
// [feature, measured/interpolated days, mean ± SD, SHAP share, r]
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
const MODELS = ["SVM", "DT", "RF", "XGBoost", "KNN"];
const TEST = {
  s1: { r2: [0.59, 0.81, 0.77, 0.80, 0.70], mse: [5.78, 2.76, 3.33, 2.84, 4.25], mae: [1.85, 1.24, 1.13, 1.16, 1.43] },
  s2: { r2: [0.71, 0.60, 0.66, 0.50, 0.82], mse: [0.0203, 0.0281, 0.0236, 0.0351, 0.0125], mae: [0.124, 0.129, 0.120, 0.139, 0.089] },
};
const CV = {
  labS1: { sh: [0.63, 0.58, 0.69, 0.69, 0.63], to: [0.05, 0.25, 0.30, 0.41, 0.00] },
  labS2: { sh: [0.75, 0.66, 0.79, 0.77, 0.79], to: [0.33, 0.09, 0.53, 0.32, 0.47] },
  pilotS1: { sh: [-0.10, -0.84, -0.07, -0.57, 0.00], to: [-0.49, -0.82, -0.19, -0.73, -0.25] },
  pilotS2: { sh: [0.51, -0.01, 0.32, 0.04, 0.18], to: [-0.03, -0.72, 0.22, -0.12, -0.24] },
};
// Feature effects: [stage, feature, effect L/L/d, threshold / shape key]
const EFFECTS = [
  ["Lab S1 → HPR", "H₂ content", "+4.93", "s1h2"],
  ["", "Sugar removal", "+1.35", "s1sugar"],
  ["", "COD removal", "+0.46", "s1cod"],
  ["", "CO₂ content", "+0.38", "s1co2"],
  ["Lab S2 → MPR", "ORP", "−0.59", "s2orp"],
  ["", "COD removal", "+0.18", "s2cod"],
  ["Pilot S1 → HPR", "COD removal", "+0.89", "ps1cod"],
  ["", "pH", "+0.66", "ps1ph"],
  ["Pilot S2 → MPR", "pH", "+0.42", "ps2ph"],
];
// Next-day forecast (selected_models.csv): [config key, model, h, d, inputs, val MSE, test MSE, test R², skill]
const FORECAST = [
  ["s1_hpr", "Ridge", 3, 2, 3, "0.1826", "0.1336", "−6.91", "−638 %"],
  ["s1_features", "Ridge", 2, 3, 30, "0.0791", "0.5893", "−33.9", "−3158 %"],
  ["s1_all", "Ridge", 3, 2, 48, "0.0650", "0.7856", "−45.5", "−4243 %"],
  ["persistence", "—", 1, "—", 1, "0.0133", "0.0181", "−0.07", "0"],
  ["mpr_history", "Ridge", 3, "—", 3, "0.0681", "0.0164", "0.03", "+9 %"],
  ["stage2", "Ridge", 3, "—", 39, "0.0871", "0.0246", "−0.46", "−36 %"],
  ["stage2_hpr", "Ridge", 3, 3, 42, "0.0804", "0.0148", "0.12", "+18 %"],
  ["stage2_process", "Ridge", 3, 2, 84, "0.0686", "0.1520", "−7.99", "−740 %"],
  ["stage2_both", "Ridge", 3, 2, 87, "0.0609", "0.1596", "−8.45", "−782 %"],
  ["selected", "Ridge", 2, 2, 6, "0.0674", "0.0167", "0.01", "+8 %"],
];
// Ridge coefficients of the best model (stage 2 + HPR), L/L/d per 1 SD.
const COEF = [
  ["MPR(t−1)", 0.059], ["MPR(t)", 0.056], ["MPR(t−2)", 0.034], ["S2 sugar removal(t−2)", -0.028],
  ["S2 pH(t)", 0.026], ["HPR(t−4)", -0.025], ["HPR(t−3)", -0.025], ["S2 ΔpH1(t)", 0.023],
];

// ------------------------------------------------------------------ text
const TEXT = {
  en: {
    file: "Hydrogen_Project_EN.pptx",
    footer: "Hydrogen and methane production analysis",
    title: "Which features drive hydrogen and methane production, and can stage 1 predict stage 2?",
    subtitle: "Two-stage anaerobic digestion (H₂ → CH₄) · lab scale 2 L + 2 L and pilot scale 60 L + 550 L",
    date: "December 2026",
    sections: ["Introduction", "Data and method", "Q1 · Feature ranking", "Q2 · Feature effects", "Each stage's own output", "Q3 · Stage 1 → stage 2", "Feature focus", "Contribution to the process"],
    motivTitle: "Why this study",
    flow: ["Feed\n(molasses)", "Stage 1\nH₂ reactor", "Stage 2\nCH₄ reactor", "Effluent"],
    gas: ["H₂ (HPR)", "CH₄ (MPR)"],
    problems: [
      ["Slow, sparse laboratory analyses", "COD and sugar were measured on only 35 of 81 lab days; the organic load between the stages is unknown on most days."],
      ["Many recorded features", "Gas content, pH, ORP, laboratory analyses and their daily changes: which of them actually drive production?"],
      ["Two linked reactors", "Stage 2 receives what stage 1 leaves. Can stage 1 tell us what stage 2 will produce?"],
    ],
    rqTitle: "Main questions",
    rq: [
      ["Q1", "Ranking: which features are most important for stage-1 output (HPR) and stage-2 output (MPR)?"],
      ["Q2", "Effect: in which direction, by how much and with what shape does each feature change the output of S1 and S2?"],
      ["Q3", "Stage 1 → stage 2: can S1 features and S1 output predict S2 output, on the same day or the next day?"],
      ["Q4", "Process: what do the answers mean for operating the reactors, and which features deserve the most attention?"],
    ],
    dataTitle: "Two runs, one workbook",
    scales: [
      ["Lab scale · 2 L + 2 L", [["81", "days"], ["35", "analysis days"], ["7", "operating periods"]]],
      ["Pilot scale · 60 L + 550 L", [["29", "days (official run)"], ["15", "analysis days"], ["3", "operating periods"]]],
    ],
    dataNote: "Missing cells are filled as in the example paper (Wang et al., 2024): linear interpolation within each run. 79 lab and 29 pilot days per stage remain.",
    featTitle: "The features of each stage: 8–10 recorded inputs",
    featHead: ["Feature", "Kind", "Unit", "Measured by", "Lab S1", "Lab S2", "Pilot S1", "Pilot S2"],
    kind: { L: "Level", D: "Daily change" },
    source: { gas: "Gas analyzer", ph: "pH analyzer", orp: "ORP analyzer", lab: "Laboratory analysis (~2 days)" },
    featCount: "Features",
    featNote: "Features are the workbook's own input columns. Residual sugar % and residual COD % (= 100 − removal %) and ΔpH2 (= pH − reference) are the same signals and are used once, in direct form.",
    statTitleLab: "Features in detail: lab scale",
    statTitlePilot: "Features in detail: pilot scale",
    statHead: ["Feature", "Meas. / interp. days", "Mean ± SD", "SHAP share", "r"],
    statS1: "Stage 1 → HPR 6.24 ± 3.22 L/L/d",
    statS2: "Stage 2 → MPR 0.81 ± 0.32 L/L/d",
    statPS1: "Stage 1 → HPR 3.64 ± 1.40 L/L/d",
    statPS2: "Stage 2 → MPR 0.57 ± 0.24 L/L/d",
    statNote: "Rows sorted by SHAP share. r = Pearson correlation with production. Laboratory values are interpolated between measurements (44 of 79 lab days, 14 of 29 pilot days).",
    methodTitle: "Analysis pipeline",
    steps: [
      ["Ranking and effect (Q1, Q2)", "GRA on training rows; SHAP of a Random Forest; effect = SHAP in top − bottom quartile; dependence plots"],
      ["Each stage's own output", "SVM, DT, RF, XGBoost, KNN; random split, 10 × 5-fold CV and time-ordered CV"],
      ["Stage 1 → stage 2 (Q3)", "Five models, lags 0–3 days; placebo, held-out period, within-period and Granger-type tests"],
      ["Next-day time series (Q3)", "Persistence, Ridge, RF, XGBoost; 522 candidates; forward validation; 15 untouched test days"],
    ],
    methodNote: "One command: python -m hydrogen_gra.pipeline · all tables and figures in results/",
    q1Divider: "Which features are most important for HPR and MPR?",
    r1Title: "Lab stage 1: H₂ share and sugar conversion lead",
    r1Points: [
      ["H₂ content · 61 %", "Most direct online indicator of H₂ output (r = +0.79); partly the HPR formula itself."],
      ["Sugar removal · 21 %", "Substrate side of dark fermentation: more complete sugar conversion, more H₂."],
      ["CO₂ · 8 %, COD · 5 %", "GRA ranks CO₂ last (grade 0.678) because GRA ignores the sign (r = −0.55)."],
    ],
    r2Title: "Lab stage 2: ORP and COD removal lead",
    r2Points: [
      ["ORP · 60 %", "Redox state of the methanogenic broth (r = −0.75)."],
      ["COD removal · 23 %", "The COD removed in stage 2 is the COD turned into methane (r = +0.85)."],
      ["GRA nearly flat", "All ten GRA grades lie within 0.955–0.992; GRA ranks ORP last."],
    ],
    pilotRankTitle: "Pilot scale: organic load and pH lead",
    pilotRankNote: "Pilot S1: COD removal 33 %, pH 26 %, sugar removal 13 %, but the model does not generalise (CV R² ≈ 0). Pilot S2: pH 71 % (r = +0.76) as the young methanogenic reactor recovered its buffering.",
    agreeTitle: "GRA and SHAP agree only partly",
    agreeChart: "Spearman ρ between GRA rank and SHAP rank",
    agreeCats: ["Lab S1", "Lab S2", "Pilot S1", "Pilot S2"],
    agreePoints: [
      ["Sign-blind", "Deng GRA scores a strong negative relation as 'dissimilar': CO₂ (S1) and ORP (S2) are ranked last."],
      ["Compressed grades", "Mean scaling squeezes grades (lab S2: 0.955–0.992), so the GRA order is nearly arbitrary."],
      ["Decision rule", "Rank with SHAP plus signed correlation; use GRA only after sign alignment."],
    ],
    q2Divider: "How does each feature change the output of stage 1 and stage 2?",
    effTitle: "Effect size: how much each feature moves the output",
    effHead: ["Stage → output", "Feature", "Effect low → high (L/L/d)", "Shape / threshold"],
    shape: {
      s1h2: "S-shaped: steep rise between 30 % and 40 %, plateau above",
      s1sugar: "Step at ~88 %: −1.3 below, +0.2 to +0.7 above",
      s1cod: "Gradual rise, steeper above ~17 %",
      s1co2: "Small, non-monotonic (peak at 52–57 %)",
      s2orp: "Threshold at ~−515 mV: more reduced → +0.6 L/L/d",
      s2cod: "Flat to ~72 %, then step up",
      ps1cod: "Rise above ~19 %",
      ps1ph: "Step at pH ≈ 6.1",
      ps2ph: "Higher pH (recovery to 7.3) → more CH₄",
    },
    effNote: "Effect = mean SHAP value on days in the feature's top quartile minus its bottom quartile, in L/L/d of the stage's output. Positive = raises output.",
    dep1Title: "Stage 1: HPR rises above ~40 % H₂ and ~88 % sugar removal",
    dep1Note: "Each dot is one day: x = feature value, y = its SHAP effect on HPR; red = running mean. H₂ share and sugar removal show thresholds; COD removal acts gradually; CO₂ adds little once H₂ is known.",
    dep2Title: "Stage 2: MPR is higher when ORP is below about −515 mV",
    dep2Note: "Below −515 mV the SHAP effect of ORP is +0.15 to +0.2 L/L/d, above it −0.4: a 0.6 L/L/d swing, about 70 % of mean MPR. COD removal above ~72 % adds +0.2 L/L/d.",
    beeTitle: "SHAP over all days: direction of each feature",
    beeNote: "Red = high feature value. Stage 1: high H₂ share and sugar removal push HPR up. Stage 2: low (more negative) ORP and high COD removal push MPR up. Daily changes stay near zero.",
    deltaTitle: "Level values carry the effect; daily changes do not",
    deltaChart: "Best cross-validated R², lab",
    deltaNames: ["Level", "Delta (Δ)", "Level + Delta"],
    deltaCats: ["S1 production", "S1 daily change", "S2 production"],
    deltaPoints: [
      ["Level explains level", "Level features give R² 0.74 (S1) and 0.80 (S2); adding Δ gives no gain."],
      ["Δ alone ≈ 0", "Δ features predict production at R² ≈ 0 and get only 7–10 % of SHAP importance."],
      ["Only the formula part", "Δ predicts the daily HPR change (R² 0.33) only through ΔH₂ (r = 0.75), a factor of HPR itself."],
    ],
    opTitle: "Operating values: best H₂ at 60 % molasses, pH ≈ 6",
    opCats: ["Start-up", "HRT 144 h", "20 %", "40 %", "60 %, pH 6", "Fault", "60 %, pH 5.5"],
    opHpr: "HPR per lab period (L/L/d)",
    opMpr: "MPR per lab period (L/L/d)",
    opPoints: [
      "Best H₂: 60 % molasses at pH ≈ 6 (8.64 L/L/d); 40 → 60 % molasses added 15 %",
      "Feed-line fault, then pH 5.5: HPR −84 %; the two causes cannot be separated",
      "MPR peaked (1.21) when H₂ collapsed: unconverted sugar moved to stage 2",
    ],
    mlDivider: "How well do the features predict each stage's own output?",
    testTitle: "Random test split: five models compared",
    testHead: ["Model", "S1 R²", "S1 MSE", "S1 MAE", "S2 R²", "S2 MSE", "S2 MAE"],
    testNote: "All features; 16 random test days (seed 42). MSE in (L/L/d)². One 16-day split ranks models differently from cross-validation.",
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
      ["Lab: predictable", "Features explain 69–79 % of the variance, 41–53 % for a new period."],
      ["Pilot HPR: not predictable", "29 days are too few: CV R² ≤ 0.00 for every model."],
      ["Pilot MPR: moderate", "SVM 0.51 shuffled, RF 0.22 time-ordered, mainly through pH."],
    ],
    dayTitle: "Forecasting 1–2 days ahead: which day of the top features matters?",
    dayHead: ["Inputs (+ own output t…t−2)", "HPR 1 d", "HPR 2 d", "MPR 1 d", "MPR 2 d"],
    dayRows: [
      ["Own output only", "−6", "−23", "+4", "0"],
      ["+ features of day t", "−4", "−12", "+5", "+6"],
      ["+ features of day t−1", "+4", "−1", "+8", "+7"],
      ["+ features of day t−2", "+2", "+5", "+8", "+5"],
      ["+ features of day t−3", "−3", "−27", "+4", "+10"],
      ["+ days t…t−1", "−1", "−5", "+1", "+4"],
      ["+ days t…t−3 (full)", "−22", "−19", "−2", "−2"],
      ["Features only, no own output", "−67", "−113", "−13", "−19"],
    ],
    dayNote: "Lab, skill vs 'output stays the same' (%), top-5 SHAP features, 48 / 47 rolling forecasts (days 33–80), preprocessed data. Ridge refitted daily on the days already known.",
    dayPoints: [
      ["MPR: yesterday (t−1)", "+8 % with the SHAP top 5; +14.5 % with the GRA top 5 (95 % interval +5.5 to +21.6 %), the one significant gain."],
      ["HPR: no reliable day", "Best: yesterday, +4 % (within noise). 'Tomorrow = today' is as good; more days fit noise."],
      ["Own output first", "Without the output's own past every set loses to persistence."],
    ],
    hprDayTitle: "HPR: no earlier day adds reliably; HPR itself carries the forecast",
    hprDayNote: "Best single day: t−1 (+4 %, 1 day), t−2 (+5 %, 2 days), intervals include 0. Removing HPR's own past raises the error 37–79 %. H₂ content within periods: r +0.57 at 1 day → +0.29 at 5 days, but HPR itself has r +0.79.",
    mprDayTitle: "MPR: ORP and pH act the next day, COD removal after 2–3 days",
    mprDayPoints: [
      ["Fast: ORP, pH", "Within-period r at 1 day: ORP −0.39, pH +0.34; pH fades after 1 day."],
      ["Delayed: COD removal", "r +0.28 at 1 day → +0.39 at 3 days: degradation of the load takes days."],
      ["MPR itself", "r +0.57 at 1 day; alone +4 % vs persistence; removing it raises the error 11–17 %."],
    ],
    prefixTitle: "Four features per stage are enough",
    prefixPoints: "Stage 1: the first 4 GRA features (H₂ content, pH, sugar removal, COD removal) give R² 0.77–0.85; adding Δ features brings no consistent gain. Stage 2: 7 features give R² 0.84 (SVM, KNN). Descriptive: the same test days choose k.",
    q3Divider: "Can stage-1 features and stage-1 output predict stage-2 output?",
    corrTitle: "Over the whole run, every strong stage-1 signal is negative",
    corrNote: "Pearson r of stage-1 signals on day t − lag with MPR on day t. Lab: S1 H₂ content −0.53 to −0.65, HPR −0.38 to −0.44, sugar and COD removal −0.1 to −0.4. These whole-run values mix differences between operating periods with day-to-day variation within them; the link tests that follow separate the two.",
    lagTitle: "Same-day and lagged prediction: shuffled CV misleads",
    lagPoints: [
      ["Shuffled: 0.74", "S1 features + HPR explain MPR when days are shuffled (RF, lag 0)."],
      ["Time-ordered: −0.37", "Predicting later days fails at every lag (−0.37 to −0.84): both stages only shared the same operating periods."],
      ["S1 adds nothing", "S2 features alone: 0.53 time-ordered; S2 + S1: 0.27."],
    ],
    shapS1Title: "What the stage-1 → MPR model uses: period signals",
    shapS1Points: [
      ["S1 H₂ content · 36 %", "High H₂ share in stage 1 → MPR −0.33 L/L/d."],
      ["S1 sugar removal · 26 %", "More sugar converted in stage 1 → MPR −0.32 L/L/d."],
      ["Meaning", "Mostly differences between operating periods, not a day-by-day effect (next slides). Pilot: S1 H₂ content r = −0.76."],
    ],
    tsDesignTitle: "Time-series forecast: how the inputs are built",
    tsSteps: [
      ["Target", "MPR on day t + 1, decided at the end of day t; 75 samples (target days 6–80)"],
      ["History h", "1–3 past days of each signal: MPR, stage-2 features, laboratory values with their 'age'"],
      ["Delay d", "Stage-1 signals from day t − d (d = 0–3): time for effluent to reach stage 2"],
      ["No look-ahead", "Laboratory values carried forward, never interpolated; daily changes never carried"],
    ],
    acfNote: "MPR is highly persistent (lag-1 autocorrelation 0.86), so 'tomorrow = today' is the benchmark every model must beat.",
    tsModelTitle: "The four forecasting models",
    tsModels: [
      ["Persistence", "MPR(t+1) = MPR(t). No parameters. The benchmark: skill = 1 − MSE / MSE(persistence)."],
      ["Ridge regression", "Linear: MPR = β₀ + Σ βⱼ·zⱼ on standardised inputs, penalty α = 10 shrinks β. Handles up to 87 correlated lags on 14–60 days; each β reads as L/L/d per 1 SD."],
      ["Random Forest", "80 shallow trees (depth ≤ 3, ≥ 3 days per leaf), averaged. Captures thresholds, but cannot predict outside the training range."],
      ["XGBoost", "60 boosted trees (depth 2, learning rate 0.05, L2 λ = 5), each correcting the previous residuals. Conservative for a short series; same range limit."],
    ],
    tsSelTitle: "Ten input sets, 522 candidates, forward validation",
    cfgHead: ["Configuration", "Uses", "Question"],
    cfgs: [
      ["S1: HPR only", "upstream HPR", "Can S1 output alone forecast MPR?"],
      ["S1: features only", "upstream S1 features", "Can S1 features alone?"],
      ["S1: features + HPR", "all of stage 1", "Can everything from S1?"],
      ["Persistence / MPR history", "MPR(t), MPR(t−1), …", "How far does MPR's own past go?"],
      ["Stage 2", "MPR history + S2 features", "What S2 knows about itself"],
      ["Stage 2 + HPR / Process / Both", "+ upstream S1 blocks", "Does S1 add to S2?"],
      ["Selected S1 + S2", "top-k signals, ranked inside each fold", "Does a small set work better?"],
    ],
    selSteps: [
      "Development: 60 days (target days 6–65); test: 15 untouched days (66–80)",
      "Expanding-window validation: 3 folds, 1-day gap, 45 validation forecasts",
      "Grid: history 1–3 × delay 0–3 × top-k 1–8 × 3 models = 522 candidates",
      "Best per configuration by validation MSE, refitted, scored once on the test days",
    ],
    tsResTitle: "Next-day forecast: stage 1 alone fails",
    resHead: ["Configuration", "Model", "h", "d", "Inputs", "Val. MSE", "Test MSE", "Test R²", "Skill"],
    cfgLabel: { s1_hpr: "S1: HPR only", s1_features: "S1: features only", s1_all: "S1: features + HPR", persistence: "Persistence (selected)", mpr_history: "MPR history", stage2: "Stage 2", stage2_hpr: "Stage 2 + HPR", stage2_process: "Stage 2 + Process", stage2_both: "Stage 2 + Both", selected: "Selected S1 + S2" },
    resNote: "Test R² below 0 = worse than predicting the mean. Skill = improvement over persistence. RF/XGBoost stage-1-only forecasts are also poor (test R² −16.4 to −31.1).",
    coefTitle: "Best model: upstream HPR enters negatively after 3–4 days",
    coefChart: "Ridge coefficients, stage 2 + HPR (L/L/d per 1 SD)",
    coefSeries: ["Raises MPR", "Lowers MPR"],
    coefPoints: [
      ["MPR's own past first", "MPR(t), MPR(t−1), MPR(t−2) carry the largest weights: methane output is persistent."],
      ["HPR(t−3), HPR(t−4): −0.025", "Encodes the between-period shift that dominates all 15 test days; within a period the lead is positive (Granger-type test)."],
      ["Gain", "Adding HPR cuts the test error vs stage 2 alone by 40 % (95 % interval excludes 0)."],
    ],
    benefitTitle: "Value of upstream information and its delay",
    benefitNote: "Left: test-MSE benefit over stage 2 with 95 % block-bootstrap intervals (symmetric log scale). Only Stage 2 + HPR is clearly positive (+0.0098); every stage-1-only set is clearly negative. Right: validation error by delay; HPR works best 3 days earlier.",
    timelineTitle: "Why stage-1 forecasts fail: the test period is a new regime",
    timelineNote: "Days 66–80: feed-line fault, then pH 5.5. Stage-1 sugar removal and HPR collapsed while MPR rose to its highest values. Models using stage-1 signals extrapolated the old relation and forecast ~0.34 L/L/d too low (left); persistence followed MPR (right).",
    simpTitle: "Inside each operating period the sign reverses",
    simpNote: "Lab, S1 on day t vs MPR on day t. Whole run (dashed): HPR r = −0.40, H₂ content −0.53. Inside periods (coloured lines): HPR +0.16, H₂ content +0.37; HPR is positive in 6 of 7 periods. Periods alone explain 78 % of MPR variance.",
    placeboTitle: "Placebo: the shuffled R² of 0.74 is timing, not stage 1",
    placeboPoints: [
      ["Period label alone: 0.74", "The operating-period label, or the day number (0.87), predicts MPR as well as all stage-1 data (0.76)."],
      ["Shifted S1 data: 0.60", "S1 rows shifted ≥ 7 days (wrong days, same trends) still score 0.60 on average; 95th percentile 0.78; p = 0.12."],
      ["Meaning", "The shuffled score shows where in the run a day is. Pilot: 0.54 vs 0.11 shifted (p = 0.06), on 29 days."],
    ],
    holdTitle: "An unseen operating period: stage 1 transfers only partly",
    holdNote: "Leave-one-period-out, lab. S1 features + HPR: R² +0.27 (baseline −0.24). S2's own features: +0.62; adding S1 gives no gain. Stage 1 fails where stage 2 changed on its own (start-up, HRT 144 h) and in the unseen pH 5.5 regime.",
    withinTitle: "Within a period, stage 1 adds 1–2 days ahead",
    withinPoints: [
      ["S1 explains ~30 %", "of day-to-day MPR deviations (lag 0: R² 0.32, placebo 95th pct 0.11, p = 0.005), as much as S2's own features (0.29)."],
      ["Adds to S2 at lag 1–2", "S2 + S1: R² 0.25 → 0.57 (lag 1) and 0.07 → 0.37 (lag 2). Same day: no gain."],
      ["Carrier", "The H₂/CO₂ split of S1 gas: S1 CO₂ content −0.083 L/L/d per SD (within r −0.50), S1 H₂ content r +0.37."],
    ],
    grangerTitle: "Does stage 1 lead stage 2? Only weakly, by 1 day",
    grangerNote: "Next-day MPR on its own 2 lags ± a S1 signal 1–5 days earlier (Holm-corrected). Without period dummies, S1 H₂ content leads negatively (p = 0.004): the period effect. With them, HPR leads by 1 day, positively (+0.059 L/L/d per SD, Holm p = 0.026, ΔR² 1 %). Negative control MPR → HPR: not significant.",
    relTitle: "What MPR moves with: only stage-2 signals are stable",
    relPoints: [
      ["Stable: stage 2", "COD removal +0.89 / +0.47, ORP −0.73 / −0.31, pH +0.65 / +0.30 (whole run / within periods)."],
      ["Reverses: stage 1", "S1 H₂ content (t−1) −0.55 / +0.38; HPR (t−1) −0.37 / +0.26. Always report both levels."],
      ["Substrate passed on", "S1 outlet sugar of the day before: within-period r = +0.41 (34 measured days)."],
    ],
    fcTitle: "Predicting MPR: its own past + stage-2 daily readings",
    fcPoints: [
      ["AR + S2: +16 / +21 / +10 %", "Skill vs persistence 1, 2, 3 days ahead, 48–50 rolling forecasts (days 31–80); 95 % intervals include 0."],
      ["Stage 1 makes it worse", "AR + S1: −1 / −24 / −65 %. Deviations from the 7-day mean do not help either."],
      ["Pilot: persistence", "On 14–16 forecasts no model beats 'tomorrow = today'."],
    ],
    eqTitle: "Next-day MPR equation and its 80 % interval",
    eqNote: "MPR(t+1) = −1.957 + 0.337·MPR(t) + 0.213·MPR(t−1) + 0.139·MPR(t−2) + 0.228·pH₂ − 0.0022·ORP₂ − 0.0075·CH₄₂ − 0.112·H₂,₂ − 0.0009·CO₂,₂ (pH units, mV, %). 80 % interval ±0.14 L/L/d; coverage 80 / 79 / 86 % at 1 / 2 / 3 days. Refit daily; a value outside the interval is an alarm.",
    energyTitle: "Stage 2 recovers only 13 % of lost H₂ energy",
    energyPoints: [
      ["5× more sugar passed on", "From pH ≈ 6 to pH 5.5: S1 outlet sugar 0.82 → 4.00 g/L; S2 COD removal 70 → 86 %; MPR +31 %."],
      ["Energy halved", "H₂ −154 kJ/d, CH₄ +21 kJ/d: total 63 → 30 kJ per L reactor per day."],
      ["Scale-dependent", "Lab: H₂ carries 68–92 % of the energy. Pilot (550 L stage 2): CH₄ carries 77–90 %."],
    ],
    q3AnsTitle: "Answer to Q3",
    q3Ans: [
      ["Across conditions: no", "Shuffled R² 0.74 = period label alone; shifted S1 data 0.60 (p = 0.12). Held-out period +0.27 vs +0.62 for S2's own features. Next-day S1-only test R² ≤ −6.9."],
      ["Simpson's paradox", "Whole run r = −0.40 (HPR), but positive inside 6 of 7 periods. Periods explain 78 % of MPR: the negative sign is between periods only."],
      ["Within a condition: small, real", "S1 explains ~30 % of day-to-day MPR (p = 0.005); 1–2 days earlier it adds to S2 (R² 0.25 → 0.57). HPR leads MPR by 1 day, positively (Holm p = 0.026)."],
      ["Physical link", "Lower S1 pH sent 5× more sugar to S2: MPR +31 %, but only 13 % of the lost H₂ energy came back. The load between the stages is analysed only every ~2 days. To predict MPR: its own past + S2 pH, ORP, gas (+16 % next day)."],
    ],
    sdDivider: "From important signals to the features that need the most attention",
    softTitle: "The organic load must be measured directly",
    softStat: "1.23–6.56×",
    softLabel: "error of estimates from the daily readings vs. simply reusing the previous laboratory COD/sugar value (lab)",
    softPilot: "Pilot: same result for COD",
    goodHead: "Holds within operating periods",
    good: [
      ["S1 ORP ↔ HPR", "ρ = −0.41", "more negative ORP, more H₂"],
      ["S1 inlet sugar ↔ HPR", "ρ = +0.39", "stronger feed, more H₂"],
      ["S2 ORP ↔ MPR", "ρ = −0.24", "weak"],
    ],
    trend: "Trend only (not setpoints): S2 COD removal, S2 outlet COD, S2 pH",
    prioTitle: "Focus list: which features deserve the most attention",
    prio: [
      ["1", "Focus first", "S1 sugar removal and outlet sugar (lab): 54 % of the HPR importance, analysed only every ~2 days. Pilot: S1 VSS and outlet COD", "group 1 at both scales"],
      ["2", "Follow daily", "S2 ORP and S1 ORP (lab); S2 pH and S1 pH (pilot): important and confirmed within operating periods", "already read daily"],
      ["3", "Verify first", "S2 outlet COD and S2 COD removal: important only along the run's trend", "trend-driven"],
      ["4", "Lower", "pH, gas shares and inlet values (lab); ORP and temperature (pilot)", "no added information"],
    ],
    scaleTitle: "Lab vs pilot: what carries over",
    carry: "Carries over",
    carryItems: ["The between-stage organic load is group 1", "The daily readings cannot replace the COD analyses", "S1 H₂ share negatively linked to MPR over the run"],
    noCarry: "Does not carry over",
    noCarryItems: ["Importance order of shared signals (ρ = −0.68 HPR, −0.07 MPR)", "Main methane indicator: S2 ORP (lab) vs S2 pH (pilot)", "ML scores: 29 pilot days give R² ≈ 0 for HPR"],
    scaleNote: "Pilot: half the H₂ per litre (3.40 vs 6.71 L/L/d); stage 2 removes far less COD (25 % vs 64 %).",
    pDivider: "What the answers mean for production",
    contribTitle: "Contribution of each analysis to the production process",
    contrib: [
      ["Ranking + effects", "What to watch and target",
        ["S1: keep H₂ share > 40 %, sugar removal > 88 %", "S2: keep ORP below −515 mV; rising ORP = warning", "Best tested condition: 60 % molasses, pH ≈ 6"]],
      ["Machine learning", "An estimate of each stage's own output",
        ["RF/XGBoost estimate HPR and MPR (R² 0.69–0.79)", "Next-day MPR: own past + S2 pH, ORP, gas (+16 % vs persistence)", "Bottleneck: the analysis every ~2 days"]],
      ["Stage 1 → stage 2", "How the stages interact",
        ["S1 does not predict S2 across operating conditions", "Within a condition, S1 H₂ share/HPR is a 1–2-day early cue for CH₄", "Keep S1 productive: S2 recovered only 13 % of lost H₂ energy"]],
    ],
    meetTitle: "All analyses point to one measurement",
    meetFlow: ["Feed", "Stage 1\nH₂", "Organic load\nbetween stages", "Stage 2\nCH₄"],
    meet: [
      ["Ranking + effects", "Sugar/COD removal: #2 for lab HPR and MPR; MPR rises above 72 % COD removal"],
      ["Machine learning", "Each stage's model needs one organic-load analysis"],
      ["Stage 1 → stage 2", "Across conditions S1 reaches S2 through the load it passes on (5× sugar at pH 5.5)"],
    ],
    meetNote: "The daily readings cannot replace it (estimates 1.23–6.56× worse) → give the between-stage organic load the most attention.",
    keyTitle: "Key findings",
    keys: [
      "Q1: H₂ share and sugar removal drive HPR (82 %); ORP and COD removal drive MPR (83 %). GRA alone misranks.",
      "Q2: HPR rises ~5 L/L/d through 30–40 % H₂ share; MPR is 0.6 L/L/d higher below −515 mV ORP.",
      "Each stage's own output is predictable at lab scale (CV R² 0.69–0.79). 1–2 days ahead the top features need the output's own past: for MPR yesterday's features are strongest (+8 to +14.5 % vs persistence); for HPR 'tomorrow = today' is as good.",
      "Q3: stage 1 does not predict stage 2 across conditions (Simpson's paradox); within a condition it is a small, positive 1–2-day cue.",
      "Give the between-stage organic load the most attention; keep stage 1 productive (stage 2 recovers only 13 % of lost H₂ energy).",
    ],
    nextTitle: "Next steps and limitations",
    nextHead: "Hypotheses to test in the next run",
    next: [
      ["H1", "Following the between-stage organic load more closely makes S2 output predictable"],
      ["H4", "S2 ORP below −515 mV gives ~0.6 L/L/d more CH₄"],
      ["H5", "Lower S1 conversion raises S2 CH₄ but lowers total energy"],
      ["H8", "Within a steady condition, S1 HPR leads MPR by ~1 day, positively"],
    ],
    limHead: "Limitations",
    lims: ["One run per scale; each operating change made once", "35 / 15 real analysis days; the rest interpolated", "Short test sets (16 / 6 / 15 days)", "29-day pilot run too short for forecasting"],
    notes: {
      title: "This talk answers three questions about a two-stage hydrogen and methane process. First, which recorded features are most important for each reactor's output. Second, how each feature changes the output, including its direction and size. Third, whether the features and output of the hydrogen reactor can predict what the methane reactor will produce. At the end I explain what the answers mean for operating the plant and which features deserve the most attention.",
      motiv: "The plant has two reactors in series. Molasses is fed to stage 1, which produces hydrogen; its effluent goes to stage 2, which produces methane. Three practical problems motivate the study. The organic load, COD and sugar, is measured by slow lab assays on fewer than half the days. Many variables are logged, and we need to know which of them matter. And because stage 2 lives on what stage 1 leaves, we want to know whether stage 1 can tell us in advance what stage 2 will do.",
      rq: "These are the questions that structure the talk. Q1 ranks the features by importance for each stage. Q2 quantifies the effect of each feature: does it raise or lower production, by how many litres per litre per day, and is there a threshold. Q3 tests directly whether stage-1 features and the stage-1 output, HPR, predict stage-2 output, MPR, on the same day and the next day. Q4 translates the answers into process decisions.",
      data: "There are two runs. The lab run has 81 days with seven operating periods; the pilot run has 29 days. COD and sugar were assayed on 35 lab days and 15 pilot days. Following the example paper, empty cells are filled by linear interpolation inside each run; recorded values and operator remarks are never changed. After preprocessing, 79 lab days and 29 pilot days remain per stage.",
      feat: "This table lists every feature of each stage. The features are the original input columns of the workbook. Level features are the value on the day; daily-change features are today minus yesterday. Gas shares come from the gas analyzer, pH and ORP from the pH and ORP analyzers, and sugar and COD removal from laboratory analyses of inlet and outlet. Three columns in the workbook, residual sugar, residual COD and delta pH2, are exact transforms of removal percent and pH, so each signal is used only once. Note that lab stage 1 has no level ORP marked as an input, only its daily change.",
      statLab: "Here are the lab features in detail, sorted by their SHAP share. For each feature you see how many of the 79 days were really measured and how many were interpolated, the mean and standard deviation, the share of SHAP importance and the correlation with production. The assay features are interpolated on 44 of 79 days, which matters when interpreting their importance. In stage 1, H2 content alone carries 61 percent; in stage 2, ORP carries 60 percent.",
      statPilot: "The pilot has only 29 days and half of the assay values are interpolated. Stage-1 ORP and its daily change contain large outliers, up to minus 98 millivolts and plus or minus 400 millivolts. In stage 1 the organic-load features lead; in stage 2, pH alone carries 71 percent of the importance.",
      method: "The pipeline has four analysis blocks. Block one ranks the features with grey relational analysis and SHAP, and measures each feature's effect as the difference in SHAP between its high and low quartile. Block two tests how well five standard models predict each stage's own output, with cross-validation added because a single random split of 16 days is too noisy. Block three answers Q3 on the same day and with lags of up to three days, and then tests whether the link survives the shared operating periods. Block four answers Q3 as a real forecast: tomorrow's methane from today's information, with strict forward validation and an untouched test period.",
      r1: "The left panel shows the GRA grade, the right panel the mean absolute SHAP value in L/L/d; green bars are level features, orange bars daily changes. H2 content carries 61 percent of the importance, sugar removal 21 percent. H2 share is partly the HPR formula, because HPR equals biogas flow times H2 share, so it is the most direct online indicator rather than an independent cause. GRA puts CO2 last although it is strongly correlated, because GRA does not see the sign of a relation.",
      r2: "In stage 2, ORP and COD removal together carry 83 percent of the importance. ORP describes how reduced the broth is, which methanogens need. COD removal is the part of the load actually converted. GRA grades are almost identical, between 0.955 and 0.992, and GRA ranks ORP last, so GRA alone would give a wrong ranking here.",
      pilotRank: "At pilot scale, COD removal and pH lead in stage 1 and pH dominates stage 2. These rankings rest on models that do not generalise on 29 days, so treat them as indicative. The pH effect in stage 2 reflects the start-up of a young methanogenic culture recovering its buffering.",
      agree: "The bar chart shows the rank correlation between the GRA order and the SHAP order on each sheet. It is low everywhere, and negative in two cases. There are two reasons: GRA treats a strong negative relation as dissimilar, and the mean scaling compresses the grades. My decision rule is therefore to rank with SHAP plus a signed correlation, and to use GRA only after aligning its sign.",
      eff: "This table answers Q2 in numbers. For each important feature, the effect is how much the predicted output changes when the feature moves from its low quartile to its high quartile. In lab stage 1, H2 share is worth almost 5 L/L/d and sugar removal 1.35. In lab stage 2, ORP is worth 0.6 L/L/d, negative because a more negative ORP raises methane, and COD removal 0.18. The last column gives the shape and threshold read from the dependence plots on the next slides.",
      dep1: "These dependence plots show how HPR responds to each of the four most important stage-1 features. H2 share acts like a switch: below about 30 percent the effect is around minus 3, above 40 percent around plus 2. Sugar removal has a step near 88 percent. COD removal acts gradually. CO2 has a small, non-monotonic effect; its negative raw correlation comes from H2 and CO2 sharing the biogas.",
      dep2: "For stage 2, ORP shows a clear threshold near minus 515 millivolts. Below it the reactor is reduced enough for methanogens and the effect is positive; above it MPR is about 0.6 L/L/d lower, roughly 70 percent of the mean MPR. COD removal adds about 0.2 L/L/d once it exceeds about 72 percent. These are candidate setpoints observed in one run, not proven optima.",
      bee: "The beeswarm plots show every day as a dot: position is the effect on production, colour the feature value. They confirm the direction of each effect over the whole run. Daily-change features stay close to zero in both stages.",
      delta: "Here I test whether daily changes add information. Level features explain production with R2 0.74 and 0.80. Daily changes alone give about zero, and adding them never helps. Their only signal, the H2 change predicting the HPR change, is part of the HPR formula. A daily difference keeps the noise of two days and loses the slowly changing state of the reactor, which is what production follows.",
      op: "The operating periods give the effect of process conditions. The best hydrogen was at 60 percent molasses and pH about 6, 8.64 L/L/d; increasing molasses from 40 to 60 percent added 15 percent. After the feed-line fault and the switch to pH 5.5, HPR fell by 84 percent, and the two causes cannot be separated. Methane was highest in that same period, because the sugar not converted in stage 1 went to stage 2. This trade-off returns in Q3.",
      test: "This is the paper-style random split with all features. KNN is best for MPR with R2 0.82, and decision tree and XGBoost for HPR. Because a single 16-day split can rank models differently, the next slides use cross-validation as the main score.",
      cv: "Blue bars are shuffled cross-validation, orange bars time-ordered cross-validation, which predicts contiguous blocks of days and is the realistic score for a new period. RF and XGBoost are the most robust. The time-ordered score is lower because shuffled folds benefit from the run's slow trend and from interpolated neighbours.",
      cvAll: "Across the four sheets, lab data are predictable, pilot hydrogen is not, and pilot methane is moderate. With 29 days the pilot cannot support reliable models.",
      day: "Now the forecasting question in its operational form: can the most important features, the top five by SHAP from Q1, forecast HPR and MPR tomorrow and the day after, and which earlier day of those features carries the signal? The data are the same preprocessed data as in every other analysis, with missing assay days filled by interpolation in the preprocessing step. At the end of every day, a Ridge model is refitted only on days whose answer is already known, and it forecasts one and two days ahead, 48 times per horizon across five operating periods. Each model predicts the change from today, so the yardstick is persistence: tomorrow equals today. Each row adds the top features of one day, or of a window of days, to the output's own last three values. Read the columns. For MPR, the best single day is yesterday, t minus 1: plus 8 percent with the SHAP top five, and with the GRA top five plus 14.5 percent, with a 95 percent interval from plus 5.5 to plus 21.6, the one clearly significant gain. For two days ahead, readings from t minus 3 help most. For HPR, no day adds reliably; the best, yesterday, gives plus 4 percent, well within noise, and adding more days makes it worse because the model starts fitting noise. The bottom row is the key lesson: without the output's own past, the features alone lose to persistence.",
      hprDay: "This slide explains the HPR result. Left panel: one day of the top features at a time. Yesterday helps most for tomorrow and t minus 2 for the day after, but every bar's interval crosses zero. Middle panel: growing the window. Every extra day makes the forecast worse. Right panel: remove one day from the full model and see how the error changes. Removing any feature day lowers the error, so no day is needed; only removing HPR's own past hurts, by 37 to 79 percent. The lagged correlations explain why. The hydrogen share is related to HPR one day later, plus 0.57 within periods, fading to plus 0.29 after five days, but HPR itself is related to the next day at plus 0.79, so it already carries that information. HPR moves in steps between operating periods, and 'tomorrow equals today' has an error of about ten percent of the mean. For HPR, persistence is the practical forecast.",
      mprDay: "This slide explains MPR through the lagged correlations within operating periods, where the shared schedule is removed. Each column is the number of days between the feature reading and the methane output. ORP is the strongest fast signal: minus 0.39 one day later, meaning a more reduced reactor gives more methane the next day. pH acts the next day too, plus 0.34, and fades after that. COD removal is different: its correlation grows from plus 0.28 at one day to plus 0.39 at three days, so its effect arrives two to three days later. That fits both the biology, the organic load takes days to be degraded to methane, and the sampling, COD is assayed about every second day. Together this explains why yesterday's readings are the strongest day for tomorrow's methane, and why readings from three days earlier help the two-day forecast. MPR's own past is the most persistent signal; on its own it beats persistence by 4 percent, and removing it raises the error by 11 to 17 percent. The practical rule: forecast MPR from its own last three days plus yesterday's pH, COD removal and ORP. At pilot scale, with 29 days, no set beats persistence consistently, so these day rankings are lab results only.",
      prefix: "R squared as features are added one by one in GRA order, on the same random test days. Four features per stage, gas share, pH and one assay-based removal, reach the accuracy of the full set. This is descriptive, because the same test days were used to pick the best number.",
      corr: "Now Q3. The heatmaps show the correlation of each stage-1 signal on day t minus lag with MPR on day t, for lags of zero to three days. At lab scale every strong stage-1 signal is negative over the whole run: H2 share, HPR, pH and the removal percentages. On days after stage 1 converted a lot of substrate to hydrogen, stage 2 produced less methane. At pilot scale, stage-1 H2 share is also negative, at minus 0.76. Keep in mind that these are whole-run correlations over a run with seven operating periods; in a few slides I will separate the differences between periods from the day-to-day relation inside them, and the picture changes.",
      lag: "Here five models predict MPR from stage-1 information. With shuffled cross-validation, stage-1 features plus HPR reach R2 0.74, which looks good. But with time-ordered cross-validation, predicting later days from earlier ones, they fall to between minus 0.37 and minus 0.84, worse than predicting the mean, at every lag. The reason is that both stages followed the same sequence of operating periods, so a shuffled model only learns which period a day belongs to. Adding stage 1 to stage 2's own features also makes the time-ordered score worse, from 0.53 to 0.27.",
      shapS1: "SHAP of the stage-1 to MPR model shows what it relies on: stage-1 H2 share and sugar removal, both with negative effects of about 0.3 L/L/d. At first sight this looks like a trade-off, where what stage 1 turns into hydrogen is no longer available to stage 2. But these SHAP effects are computed over the whole run, so they mainly reflect which operating period a day belongs to. The next slides test that directly.",
      tsDesign: "The strict test of Q3 is a forecast. At the end of day t we forecast MPR for day t plus 1. History h sets how many past days of each signal are used. Delay d shifts the stage-1 signals back by up to three days, because the stage-1 effluent needs time to reach stage 2. Assays are carried forward from their last measurement and never interpolated, so no future information leaks in. The autocorrelation plot shows MPR is very persistent, which makes repeating today's value a strong benchmark.",
      tsModel: "Four forecasting models are compared. Persistence simply repeats today's MPR. Ridge regression is a linear model on standardised inputs with a penalty that shrinks the coefficients, which is necessary because we have up to 87 correlated lagged inputs and only 14 to 60 training days. Its coefficients can be read as litres per litre per day per standard deviation of an input. Random Forest averages shallow trees and can capture thresholds, but it cannot predict values outside the range it saw in training. XGBoost adds small trees step by step, each correcting the previous error; we used conservative settings for a short series.",
      tsSel: "Ten input configurations are compared. Three use stage 1 only, which tests Q3 directly. The others start from MPR's own past and stage 2, and then add stage-1 output, stage-1 features or both. The 60 development days are used for expanding-window validation, with 45 validation forecasts. All 522 combinations of history, delay, number of selected signals and model are scored. The best candidate of each configuration is refitted on all development days and scored once on the 15 untouched test days.",
      tsRes: "The test results answer Q3 for forecasting. All three stage-1-only forecasts fail badly, with test R2 between minus 6.9 and minus 45. Persistence is chosen by validation. The best test score comes from stage 2 plus upstream HPR with a three-day delay: R2 0.12 and an 18 percent improvement over persistence. Adding stage-1 process features makes the forecast about eight times worse.",
      coef: "The Ridge coefficients of the best model show what it learned. The largest weights are on MPR's own last three days. Upstream HPR enters with negative weights at three and four days: a day of high hydrogen production in stage 1 is followed three to four days later by slightly lower methane in stage 2. This matches the between-period direction of the correlations. It helped on the test days because all 15 lie in one regime, after the fault and at pH 5.5, where hydrogen had collapsed and methane was high. I will show shortly that within a stable period the lead is positive and acts within one day, so this negative weight should not be read as a day-to-day mechanism.",
      benefit: "The left plot shows the test-error benefit of each configuration compared with stage 2 alone, with bootstrap intervals, on a symmetric log scale. Only stage 2 plus HPR is clearly positive; all stage-1-only sets are clearly negative. The right plot shows that HPR helps most when taken three days earlier, consistent with the transfer time between the reactors.",
      timeline: "This explains the failure. In the test period the feed line failed and the stage-1 pH was lowered to 5.5. Stage-1 sugar removal and HPR collapsed, while stage 2 produced the most methane of the run, because the unconverted sugar reached it. Models that learned the earlier relation extrapolated it and forecast too low. Persistence simply followed MPR.",
      simp: "This is the key result for Q3. Each dot is a lab day, coloured by operating period. The dashed black line is the whole-run fit, which is negative: r minus 0.40 for HPR and minus 0.53 for H2 share. That is the negative relation of the previous slides. But look inside each period, the coloured lines: in six of the seven periods the relation is positive. More hydrogen in stage 1 goes with more methane in stage 2 on the same day. The whole-run line is negative only because the periods sit in different places: start-up and the stage-2 HRT change had high stage-1 H2 share but low methane, because stage 2 itself was immature or being changed. The pH 5.5 period had low stage-1 output and the highest methane. This is a Simpson's paradox. The operating periods alone explain 78 percent of the methane variance, so any whole-run correlation mostly compares period averages.",
      placebo: "If stage 1 really carried day-specific information about stage 2, a model with the correct day pairing should beat a model with the wrong pairing. So I shifted the stage-1 rows in a circle by seven days or more. A shift keeps every trend and autocorrelation but pairs each methane day with the wrong stage-1 day. The grey histogram shows 33 shifts: on average they still reach R2 0.60, and the 95th percentile is 0.78. The correct pairing reaches 0.76, which is not significantly better, p equals 0.12. The operating-period label alone reaches 0.74 and the day number alone 0.87. So the shuffled score of 0.74 measures that stage 1 tells the model where in the run a day is. At pilot scale the correct pairing is clearly above the shifted ones, 0.54 against 0.11, so the pilot same-day link is more than timing, but on only 29 days.",
      hold: "The honest test of whether a relation transfers to a new condition is to hold out a whole operating period, train on the others and predict it. Grey bars are the naive baseline, the mean of the other periods, with pooled R2 minus 0.24. Stage-1 features plus HPR, brown, reach plus 0.27: so stage 1 does carry some information that transfers. But stage 2's own features, teal, reach 0.62, and adding stage 1 to them gives nothing extra. Stage 1 fails most where stage 2 changed on its own, at start-up and in the HRT 144-hour period, which stage 1 simply cannot see, and in the pH 5.5 period, a regime the model never saw. HPR alone carries no transferable information.",
      within: "Now I remove the period effect. Each period's mean is subtracted from every variable, so the models only have to explain the day-to-day deviations of methane from its period average. The shaded band is the placebo: stage-1 rows rolled inside each period, 200 times. Stage-1 features plus HPR, brown, explain about 30 percent of these deviations, far above the placebo, p equals 0.005. That is as much as stage 2's own features. More importantly, the dark-blue line shows that stage-1 data from one or two days earlier add to stage 2's own features: R2 rises from 0.25 to 0.57 at lag 1 and from 0.07 to 0.37 at lag 2. On the same day they add nothing. The Ridge coefficients show the carrier is the hydrogen to carbon-dioxide split of the stage-1 gas: lower CO2 share, meaning higher H2 share, goes with more methane. So within a stable condition, stage 1 does contain real, short-range information about stage 2.",
      granger: "Does stage 1 lead stage 2 in time? This is a Granger-type test: next-day methane is regressed on its own two previous days, with and without one stage-1 signal taken one to five days earlier. The y-axis is the p-value on a log scale; below the dashed line is significant. Left, without period adjustment, stage-1 H2 share seems to lead methane strongly, with a negative sign; that is again the period effect. Right, with period dummies, that signal disappears, and HPR leads methane by one day with a positive sign: plus 0.059 litres per litre per day per standard deviation, Holm-corrected p 0.026, adding about one percent of explained variance. The grey dotted line is a negative control: methane predicting next-day hydrogen, which is physically impossible in a feed-forward process. It is not significant, so the test is not just picking up a shared drift. At pilot scale no test is significant.",
      energy: "Finally, what physically passes between the stages, and what is it worth? Each bar is the energy from both reactors per litre of total reactor volume per day, using lower heating values. When stage-1 pH was lowered to 5.5 at 60 percent molasses, stage 1 passed on five times more sugar, 0.82 to 4.0 grams per litre, stage 2 removed more COD and produced 31 percent more methane. So the between-period trade-off is real. But in energy, stage 1 lost 154 kilojoules per day of hydrogen and stage 2 gained only 21: stage 2 recovered 13 percent of the loss, and the energy of the whole process halved. At lab scale hydrogen carries most of the energy; at pilot scale, with a 550-litre methane reactor, methane carries most of it. This is a single event, combined with a feed-line fault, so it is a hypothesis to test.",
      rel: "Now the practical side of Q3: with everything we measure, what is methane output related to, and how should we report it? Each row is one signal; blue is the correlation over the whole run, red the correlation within operating periods. The rule for reporting is simple: give both numbers, and say when the sign changes. Only three relations keep their sign at both levels, and all three are stage-2 signals: COD removal, positive; ORP, negative, meaning a more reduced reactor gives more methane; and pH, positive. Every stage-1 output signal flips sign, so it must never be reported as stage 1 lowering stage 2 without the within-period result. The one physically direct stage-1 relation is yesterday's outlet sugar, the substrate passed on: within periods, more sugar leaving stage 1 goes with more methane the next day.",
      fc: "How can we predict methane output in practice? I ran a rolling-origin evaluation: at the end of every day from day 30, each model is refitted on the days already known and forecasts methane one, two and three days ahead, using only signals known that day. That gives about 50 honest forecasts per horizon across five operating periods, instead of 15 test days in one regime. The thick teal line is the winner: methane's own last three days plus stage 2's own daily readings, pH, ORP and gas shares, in a Ridge model. It beats tomorrow-equals-today by 16, 21 and 10 percent. The shaded band is its bootstrap interval, which still includes zero, so the gain is promising but not yet proven. Every set that adds stage-1 signals is worse, especially further ahead. At pilot scale nothing beats persistence.",
      eq: "This is the model written out so an operator can use it. Left: the coefficients per standard deviation. The largest weights are methane's own last three days, which sum to less than one, so methane tends to drift back towards its level rather than continue a jump. Stage-2 pH raises tomorrow's methane by about 0.23 L/L/d per pH unit, and ORP lowers it by about 0.02 per 10 millivolts more positive: the same directions as in Q2. The equation is in the box. Right: the next-day forecast refitted every day, with an 80 percent interval built from the model's own earlier errors. The interval really covers 80, 79 and 86 percent of days at one to three days ahead, plus or minus about 0.14 L/L/d. In practice: refit the model daily, report the forecast with its interval, treat a measured value outside it as an alarm, and fall back to persistence for about a week after an operating change.",
      q3Ans: "To summarise Q3 in four points. First, across operating conditions stage 1 does not predict stage 2: the shuffled score of 0.74 is matched by the period label alone and almost by misaligned data; a held-out period gives 0.27 against 0.62 for stage 2's own features; and next-day forecasts from stage 1 alone fail. Second, the negative whole-run relation is a Simpson's paradox: it holds between periods, while inside six of seven periods the relation is positive. Third, within a stable condition stage 1 carries a small but real signal: about 30 percent of the day-to-day methane variation, it adds to stage-2 data one to two days ahead, and hydrogen output leads methane by one day with a positive sign. Fourth, the physical link between conditions is the substrate passed on: lowering stage-1 pH sent five times more sugar to stage 2, but only 13 percent of the lost hydrogen energy came back as methane. That load is analysed only every two days, which leads to the question of which features deserve the most attention.",
      soft: "Can the daily readings replace the laboratory analyses? No estimate beats simply reusing the last laboratory value, at lab scale for all analyses and at pilot scale for COD. The associations that hold within operating periods are stage-1 ORP and feed strength for hydrogen and stage-2 ORP for methane.",
      prio: "The focus list groups each variable by its importance, by whether its association holds within operating periods, and by how often it is available. The between-stage COD and sugar values are group 1 at both scales: they carry the most importance and are analysed only every two days. ORP and pH are already read daily and are confirmed within periods, so they belong in the follow-daily group.",
      scale: "Between scales, the attention on the between-stage organic load and the negative link between stage-1 H2 share and MPR carry over. The detailed importance order does not.",
      contrib: "This slide translates the answers into process actions. Ranking and effects give targets: keep the stage-1 H2 share above 40 percent and sugar removal above 88 percent, keep stage-2 ORP below minus 515 millivolts. Machine learning gives an estimate of each stage's own production, limited by how often the laboratory analyses are done, and a daily methane forecast from methane's own past and the stage-2 pH, ORP and gas readings, with an 80 percent interval. The stage-1 to stage-2 analysis shows that stage 1 does not predict stage 2 across operating conditions, so models must be retrained after every change. Within a steady condition, a rise in stage-1 hydrogen share or output is an early cue that methane will rise in the next one to two days. And stage 1 should be kept productive: when it failed, stage 2 recovered only 13 percent of the lost hydrogen energy.",
      meet: "All analyses point to the same unmeasured quantity: the organic load leaving stage 1 and entering stage 2. It ranks high for both outputs, each stage's model needs it, and across operating conditions it is the physical path from stage 1 to stage 2: at pH 5.5, five times more sugar reached stage 2. The COD and sugar values between the reactors therefore deserve the most attention of all recorded features.",
      key: "Five take-away messages, one for each question and one for the action.",
      next: "The hypotheses should be written down before the next run so that the confirmation is unbiased. The most important is H1: with the organic load between the stages measured online, does stage-2 output become predictable?",
      dividers: {
        q1: "Part one answers Q1: which features matter most. I compare two ranking methods, grey relational analysis and SHAP, for each stage and scale, and show where they disagree and why.",
        q2: "Part two answers Q2: how each feature acts. Importance alone does not say whether a feature raises or lowers production or by how much, so here I quantify the effect in litres per litre per day and show the thresholds.",
        ml: "Before turning to stage 2, I check how reliable the models are for each stage's own output. This tells us how much to trust the rankings and effects, and whether a model could estimate daily production.",
        q3: "Part three answers Q3, the central question: can what we measure in stage 1, its features and its hydrogen output, predict the methane output of stage 2? I test it in three ways: same-day and lagged prediction with the five models, a strict next-day forecast with time-series models, and a set of tests that ask whether the link is real or only reflects the operating schedule both reactors shared: a placebo, a held-out period, within-period prediction, Granger-type tests and an energy balance.",
        sd: "The next part turns the findings into a monitoring decision: which measurements carry the most information and which of them deserve the most attention.",
        p: "The last part summarises what the three answers mean for running the two reactors, and what to test in the next run.",
      },
    },
  },
  vi: {
    file: "Hydrogen_Project_VI.pptx",
    footer: "Phân tích sản lượng hydro và metan",
    title: "Đặc trưng nào chi phối sản lượng hydro và metan, và giai đoạn 1 có dự đoán được giai đoạn 2?",
    subtitle: "Phân hủy kỵ khí hai giai đoạn (H₂ → CH₄) · quy mô phòng thí nghiệm 2 L + 2 L và pilot 60 L + 550 L",
    date: "Tháng 12/2026",
    sections: ["Giới thiệu", "Dữ liệu và phương pháp", "Q1 · Xếp hạng đặc trưng", "Q2 · Tác động của đặc trưng", "Đầu ra của từng giai đoạn", "Q3 · Giai đoạn 1 → giai đoạn 2", "Đặc trưng cần chú ý", "Đóng góp cho quá trình"],
    motivTitle: "Vì sao cần nghiên cứu này",
    flow: ["Nguồn cấp\n(rỉ đường)", "Giai đoạn 1\nbể sinh H₂", "Giai đoạn 2\nbể sinh CH₄", "Nước thải"],
    gas: ["H₂ (HPR)", "CH₄ (MPR)"],
    problems: [
      ["Phân tích PTN chậm, thưa", "COD và đường chỉ được đo 35/81 ngày; phần lớn thời gian không biết tải hữu cơ giữa hai bể."],
      ["Nhiều đặc trưng được ghi", "Hàm lượng khí, pH, ORP, chỉ tiêu phân tích và thay đổi theo ngày: đặc trưng nào thực sự chi phối sản lượng?"],
      ["Hai bể liên kết", "Giai đoạn 2 nhận phần giai đoạn 1 để lại. Giai đoạn 1 có cho biết giai đoạn 2 sẽ sinh bao nhiêu không?"],
    ],
    rqTitle: "Các câu hỏi chính",
    rq: [
      ["Q1", "Xếp hạng: đặc trưng nào quan trọng nhất cho đầu ra giai đoạn 1 (HPR) và giai đoạn 2 (MPR)?"],
      ["Q2", "Tác động: mỗi đặc trưng thay đổi đầu ra S1, S2 theo chiều nào, bao nhiêu và với hình dạng nào?"],
      ["Q3", "Giai đoạn 1 → giai đoạn 2: đặc trưng và đầu ra S1 có dự đoán được đầu ra S2, cùng ngày hoặc ngày hôm sau?"],
      ["Q4", "Quá trình: các câu trả lời có ý nghĩa gì cho vận hành, và đặc trưng nào đáng được chú ý nhất?"],
    ],
    dataTitle: "Hai lần chạy, một tệp dữ liệu",
    scales: [
      ["Phòng thí nghiệm · 2 L + 2 L", [["81", "ngày"], ["35", "ngày có phân tích"], ["7", "giai đoạn vận hành"]]],
      ["Pilot · 60 L + 550 L", [["29", "ngày (lần chạy chính thức)"], ["15", "ngày có phân tích"], ["3", "giai đoạn vận hành"]]],
    ],
    dataNote: "Ô trống được điền như bài báo mẫu (Wang và cộng sự, 2024): nội suy tuyến tính trong từng lần chạy. Còn 79 ngày PTN và 29 ngày pilot mỗi giai đoạn.",
    featTitle: "Đặc trưng của từng giai đoạn: 8–10 đầu vào đã ghi",
    featHead: ["Đặc trưng", "Loại", "Đơn vị", "Đo bằng", "S1 PTN", "S2 PTN", "S1 pilot", "S2 pilot"],
    kind: { L: "Mức", D: "Thay đổi/ngày" },
    source: { gas: "Thiết bị phân tích khí", ph: "Thiết bị phân tích pH", orp: "Thiết bị phân tích ORP", lab: "Phân tích phòng thí nghiệm (~2 ngày)" },
    featCount: "Số đặc trưng",
    featNote: "Đặc trưng là các cột đầu vào gốc của tệp. Residual sugar %, residual COD % (= 100 − % loại bỏ) và ΔpH2 (= pH − tham chiếu) là cùng tín hiệu nên chỉ được dùng một lần, ở dạng trực tiếp.",
    statTitleLab: "Chi tiết đặc trưng: quy mô PTN",
    statTitlePilot: "Chi tiết đặc trưng: quy mô pilot",
    statHead: ["Đặc trưng", "Ngày đo / nội suy", "TB ± ĐLC", "Tỷ lệ SHAP", "r"],
    statS1: "Giai đoạn 1 → HPR 6,24 ± 3,22 L/L/d",
    statS2: "Giai đoạn 2 → MPR 0,81 ± 0,32 L/L/d",
    statPS1: "Giai đoạn 1 → HPR 3,64 ± 1,40 L/L/d",
    statPS2: "Giai đoạn 2 → MPR 0,57 ± 0,24 L/L/d",
    statNote: "Sắp theo tỷ lệ SHAP. r = tương quan Pearson với sản lượng. Chỉ tiêu phân tích được nội suy giữa các lần đo (44/79 ngày PTN, 14/29 ngày pilot).",
    methodTitle: "Quy trình phân tích",
    steps: [
      ["Xếp hạng và tác động (Q1, Q2)", "GRA trên dòng huấn luyện; SHAP của Random Forest; tác động = SHAP tứ phân vị cao − thấp; biểu đồ phụ thuộc"],
      ["Đầu ra của từng giai đoạn", "SVM, DT, RF, XGBoost, KNN; chia ngẫu nhiên, CV 10 × 5-fold và CV theo thời gian"],
      ["Giai đoạn 1 → 2 (Q3)", "Năm mô hình, trễ 0–3 ngày; giả dược, bỏ một giai đoạn, trong giai đoạn và kiểm tra kiểu Granger"],
      ["Chuỗi thời gian (Q3)", "Persistence, Ridge, RF, XGBoost; 522 ứng viên; kiểm định tiến; 15 ngày kiểm tra giữ nguyên"],
    ],
    methodNote: "Một lệnh: python -m hydrogen_gra.pipeline · mọi bảng và biểu đồ trong results/",
    q1Divider: "Đặc trưng nào quan trọng nhất cho HPR và MPR?",
    r1Title: "S1 PTN: tỷ lệ H₂ và chuyển hóa đường dẫn đầu",
    r1Points: [
      ["H₂ content · 61 %", "Chỉ báo online trực tiếp nhất của sản lượng H₂ (r = +0,79); một phần chính là công thức HPR."],
      ["Sugar removal · 21 %", "Phía cơ chất của lên men tối: chuyển hóa đường càng triệt để, càng nhiều H₂."],
      ["CO₂ · 8 %, COD · 5 %", "GRA xếp CO₂ cuối (cấp 0,678) vì GRA không phân biệt dấu (r = −0,55)."],
    ],
    r2Title: "S2 PTN: ORP và COD removal dẫn đầu",
    r2Points: [
      ["ORP · 60 %", "Trạng thái oxy hóa–khử của bể sinh metan (r = −0,75)."],
      ["COD removal · 23 %", "COD được loại ở giai đoạn 2 chính là COD chuyển thành metan (r = +0,85)."],
      ["GRA gần như phẳng", "Mười cấp GRA nằm trong 0,955–0,992; GRA xếp ORP cuối."],
    ],
    pilotRankTitle: "Quy mô pilot: tải hữu cơ và pH dẫn đầu",
    pilotRankNote: "S1 pilot: COD removal 33 %, pH 26 %, sugar removal 13 %, nhưng mô hình không tổng quát hóa (R² CV ≈ 0). S2 pilot: pH 71 % (r = +0,76) khi bể sinh metan còn non hồi phục độ đệm.",
    agreeTitle: "GRA và SHAP chỉ đồng thuận một phần",
    agreeChart: "Spearman ρ giữa hạng GRA và hạng SHAP",
    agreeCats: ["S1 PTN", "S2 PTN", "S1 pilot", "S2 pilot"],
    agreePoints: [
      ["Không phân biệt dấu", "GRA Deng coi quan hệ âm mạnh là 'không giống': CO₂ (S1) và ORP (S2) bị xếp cuối."],
      ["Cấp bị nén", "Chia cho trung bình làm nén các cấp (S2 PTN: 0,955–0,992), nên thứ tự GRA gần như tùy ý."],
      ["Quy tắc quyết định", "Xếp hạng bằng SHAP kèm tương quan có dấu; chỉ dùng GRA sau khi căn chỉnh dấu."],
    ],
    q2Divider: "Mỗi đặc trưng thay đổi đầu ra giai đoạn 1 và giai đoạn 2 thế nào?",
    effTitle: "Độ lớn tác động của từng đặc trưng lên đầu ra",
    effHead: ["Giai đoạn → đầu ra", "Đặc trưng", "Tác động thấp → cao (L/L/d)", "Hình dạng / ngưỡng"],
    shape: {
      s1h2: "Hình chữ S: tăng dốc từ 30 % đến 40 %, bão hòa phía trên",
      s1sugar: "Bậc ở ~88 %: −1,3 phía dưới, +0,2 đến +0,7 phía trên",
      s1cod: "Tăng dần, dốc hơn trên ~17 %",
      s1co2: "Nhỏ, không đơn điệu (đỉnh ở 52–57 %)",
      s2orp: "Ngưỡng ~−515 mV: khử hơn → +0,6 L/L/d",
      s2cod: "Phẳng tới ~72 %, sau đó bậc lên",
      ps1cod: "Tăng trên ~19 %",
      ps1ph: "Bậc ở pH ≈ 6,1",
      ps2ph: "pH cao hơn (hồi phục về 7,3) → nhiều CH₄ hơn",
    },
    effNote: "Tác động = trung bình SHAP trên các ngày đặc trưng ở tứ phân vị cao trừ tứ phân vị thấp, tính bằng L/L/d đầu ra. Dương = làm tăng đầu ra.",
    dep1Title: "S1: HPR tăng khi H₂ > ~40 % và sugar removal > ~88 %",
    dep1Note: "Mỗi chấm là một ngày: x = giá trị đặc trưng, y = tác động SHAP lên HPR; đỏ = trung bình trượt. Tỷ lệ H₂ và sugar removal có ngưỡng; COD removal tác động dần; CO₂ thêm rất ít khi đã biết H₂.",
    dep2Title: "Giai đoạn 2: MPR cao hơn khi ORP dưới khoảng −515 mV",
    dep2Note: "Dưới −515 mV tác động SHAP của ORP là +0,15 đến +0,2 L/L/d, trên đó −0,4: chênh 0,6 L/L/d, khoảng 70 % MPR trung bình. COD removal trên ~72 % thêm +0,2 L/L/d.",
    beeTitle: "SHAP trên mọi ngày: chiều tác động của từng đặc trưng",
    beeNote: "Đỏ = giá trị đặc trưng cao. Giai đoạn 1: tỷ lệ H₂ và sugar removal cao đẩy HPR lên. Giai đoạn 2: ORP thấp (âm hơn) và COD removal cao đẩy MPR lên. Thay đổi theo ngày gần 0.",
    deltaTitle: "Giá trị mức mang tác động; thay đổi theo ngày thì không",
    deltaChart: "CV R² tốt nhất, PTN",
    deltaNames: ["Mức (Level)", "Thay đổi (Δ)", "Mức + Δ"],
    deltaCats: ["S1 sản lượng", "S1 thay đổi theo ngày", "S2 sản lượng"],
    deltaPoints: [
      ["Mức giải thích mức", "Đặc trưng mức cho R² 0,74 (S1) và 0,80 (S2); thêm Δ không tăng điểm."],
      ["Δ một mình ≈ 0", "Đặc trưng Δ dự đoán sản lượng với R² ≈ 0 và chỉ chiếm 7–10 % mức quan trọng SHAP."],
      ["Chỉ phần thuộc công thức", "Δ dự đoán thay đổi HPR (R² 0,33) chỉ nhờ ΔH₂ (r = 0,75), một thừa số của chính HPR."],
    ],
    opTitle: "Giá trị vận hành: H₂ tốt nhất ở 60 % rỉ đường, pH ≈ 6",
    opCats: ["Khởi động", "HRT 144 h", "20 %", "40 %", "60 %, pH 6", "Sự cố", "60 %, pH 5,5"],
    opHpr: "HPR theo giai đoạn PTN (L/L/d)",
    opMpr: "MPR theo giai đoạn PTN (L/L/d)",
    opPoints: [
      "H₂ tốt nhất: 60 % rỉ đường ở pH ≈ 6 (8,64 L/L/d); 40 → 60 % rỉ đường thêm 15 %",
      "Sự cố cấp liệu, rồi pH 5,5: HPR −84 %; không tách được hai nguyên nhân",
      "MPR cao nhất (1,21) khi H₂ sụp: đường chưa chuyển hóa sang giai đoạn 2",
    ],
    mlDivider: "Đặc trưng dự đoán đầu ra của chính từng giai đoạn tốt đến đâu?",
    testTitle: "Chia kiểm tra ngẫu nhiên: so sánh năm mô hình",
    testHead: ["Mô hình", "R² S1", "MSE S1", "MAE S1", "R² S2", "MSE S2", "MAE S2"],
    testNote: "Mọi đặc trưng; 16 ngày kiểm tra ngẫu nhiên (seed 42). MSE tính bằng (L/L/d)². Một phép chia 16 ngày xếp hạng mô hình khác với kiểm định chéo.",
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
      ["PTN: dự đoán được", "Đặc trưng giải thích 69–79 % phương sai, 41–53 % cho giai đoạn mới."],
      ["HPR pilot: không dự đoán được", "29 ngày là quá ít: R² CV ≤ 0,00 với mọi mô hình."],
      ["MPR pilot: vừa phải", "SVM 0,51 xáo trộn, RF 0,22 theo thời gian, chủ yếu nhờ pH."],
    ],
    dayTitle: "Dự báo trước 1–2 ngày: ngày nào của đặc trưng hàng đầu quan trọng?",
    dayHead: ["Đầu vào (+ đầu ra t…t−2)", "HPR 1 ng", "HPR 2 ng", "MPR 1 ng", "MPR 2 ng"],
    dayRows: [
      ["Chỉ đầu ra của chính nó", "−6", "−23", "+4", "0"],
      ["+ đặc trưng ngày t", "−4", "−12", "+5", "+6"],
      ["+ đặc trưng ngày t−1", "+4", "−1", "+8", "+7"],
      ["+ đặc trưng ngày t−2", "+2", "+5", "+8", "+5"],
      ["+ đặc trưng ngày t−3", "−3", "−27", "+4", "+10"],
      ["+ các ngày t…t−1", "−1", "−5", "+1", "+4"],
      ["+ các ngày t…t−3 (đầy đủ)", "−22", "−19", "−2", "−2"],
      ["Chỉ đặc trưng, không đầu ra", "−67", "−113", "−13", "−19"],
    ],
    dayNote: "PTN, kỹ năng so với 'đầu ra giữ nguyên' (%), 5 đặc trưng SHAP hàng đầu, 48 / 47 dự báo trượt (ngày 33–80), dữ liệu đã tiền xử lý. Ridge khớp lại hằng ngày trên các ngày đã biết.",
    dayPoints: [
      ["MPR: hôm qua (t−1)", "+8 % với 5 đặc trưng SHAP đầu; +14,5 % với 5 đặc trưng GRA đầu (khoảng 95 % +5,5 đến +21,6 %), mức lợi duy nhất có ý nghĩa."],
      ["HPR: không ngày nào chắc", "Tốt nhất: hôm qua, +4 % (trong nhiễu). 'Ngày mai = hôm nay' tốt ngang; thêm ngày chỉ khớp nhiễu."],
      ["Đầu ra trước tiên", "Không có quá khứ của chính đầu ra, mọi tập đều thua persistence."],
    ],
    hprDayTitle: "HPR: không ngày nào thêm chắc chắn; chính HPR mang dự báo",
    hprDayNote: "Ngày đơn lẻ tốt nhất: t−1 (+4 %, 1 ngày), t−2 (+5 %, 2 ngày), khoảng tin cậy chứa 0. Bỏ quá khứ của HPR làm sai số tăng 37–79 %. H₂ content trong giai đoạn: r +0,57 ở 1 ngày → +0,29 ở 5 ngày, nhưng chính HPR có r +0,79.",
    mprDayTitle: "MPR: ORP và pH tác động ngày hôm sau, COD removal sau 2–3 ngày",
    mprDayPoints: [
      ["Nhanh: ORP, pH", "r trong giai đoạn ở 1 ngày: ORP −0,39, pH +0,34; pH yếu đi sau 1 ngày."],
      ["Trễ: COD removal", "r +0,28 ở 1 ngày → +0,39 ở 3 ngày: phân hủy tải hữu cơ mất vài ngày."],
      ["Chính MPR", "r +0,57 ở 1 ngày; riêng nó +4 % so với persistence; bỏ nó làm sai số tăng 11–17 %."],
    ],
    prefixTitle: "Bốn đặc trưng mỗi giai đoạn là đủ",
    prefixPoints: "Giai đoạn 1: 4 đặc trưng GRA đầu (H₂ content, pH, sugar removal, COD removal) cho R² 0,77–0,85; thêm Δ không cải thiện ổn định. Giai đoạn 2: 7 đặc trưng cho R² 0,84 (SVM, KNN). Mang tính mô tả: cùng các ngày kiểm tra chọn k.",
    q3Divider: "Đặc trưng và đầu ra giai đoạn 1 có dự đoán được đầu ra giai đoạn 2 không?",
    corrTitle: "Xét cả lần chạy, mọi tín hiệu S1 mạnh đều âm",
    corrNote: "Pearson r của tín hiệu S1 ngày t − trễ với MPR ngày t. PTN: H₂ content S1 −0,53 đến −0,65, HPR −0,38 đến −0,44, sugar và COD removal −0,1 đến −0,4. Giá trị cả lần chạy trộn khác biệt giữa các giai đoạn vận hành với biến động ngày-qua-ngày trong giai đoạn; các kiểm tra liên kết tiếp theo tách hai phần này.",
    lagTitle: "Dự đoán cùng ngày và có trễ: CV xáo trộn gây hiểu nhầm",
    lagPoints: [
      ["Xáo trộn: 0,74", "Đặc trưng S1 + HPR giải thích MPR khi các ngày bị xáo trộn (RF, trễ 0)."],
      ["Theo thời gian: −0,37", "Dự đoán các ngày sau thất bại ở mọi độ trễ (−0,37 đến −0,84): hai giai đoạn chỉ cùng đi theo các giai đoạn vận hành."],
      ["S1 không thêm gì", "Riêng đặc trưng S2: 0,53 theo thời gian; S2 + S1: 0,27."],
    ],
    shapS1Title: "Mô hình S1 → MPR dùng gì: tín hiệu giai đoạn",
    shapS1Points: [
      ["H₂ content S1 · 36 %", "Tỷ lệ H₂ cao ở S1 → MPR −0,33 L/L/d."],
      ["Sugar removal S1 · 26 %", "Chuyển hóa nhiều đường ở S1 → MPR −0,32 L/L/d."],
      ["Ý nghĩa", "Chủ yếu là khác biệt giữa các giai đoạn vận hành, không phải tác động theo ngày (các trang sau). Pilot: H₂ content S1 r = −0,76."],
    ],
    tsDesignTitle: "Dự báo chuỗi thời gian: cách xây dựng đầu vào",
    tsSteps: [
      ["Mục tiêu", "MPR ngày t + 1, quyết định cuối ngày t; 75 mẫu (ngày mục tiêu 6–80)"],
      ["Lịch sử h", "1–3 ngày quá khứ của mỗi tín hiệu: MPR, đặc trưng S2, chỉ tiêu phân tích kèm 'tuổi'"],
      ["Trễ d", "Tín hiệu S1 từ ngày t − d (d = 0–3): thời gian dòng thải tới giai đoạn 2"],
      ["Không nhìn trước", "Chỉ tiêu mang tiếp, không nội suy; thay đổi theo ngày không mang tiếp"],
    ],
    acfNote: "MPR có tính duy trì cao (tự tương quan trễ 1 là 0,86), nên 'ngày mai = hôm nay' là mốc mà mọi mô hình phải vượt.",
    tsModelTitle: "Bốn mô hình dự báo",
    tsModels: [
      ["Persistence", "MPR(t+1) = MPR(t). Không có tham số. Là mốc so sánh: kỹ năng = 1 − MSE / MSE(persistence)."],
      ["Hồi quy Ridge", "Tuyến tính: MPR = β₀ + Σ βⱼ·zⱼ trên đầu vào chuẩn hóa, phạt α = 10 co β. Xử lý tới 87 biến trễ tương quan trên 14–60 ngày; mỗi β đọc là L/L/d trên 1 ĐLC."],
      ["Random Forest", "80 cây nông (độ sâu ≤ 3, ≥ 3 ngày mỗi lá), lấy trung bình. Nắm được ngưỡng, nhưng không dự đoán được ngoài khoảng huấn luyện."],
      ["XGBoost", "60 cây tăng cường (độ sâu 2, tốc độ học 0,05, L2 λ = 5), mỗi cây sửa phần dư trước. Thận trọng cho chuỗi ngắn; cùng giới hạn khoảng."],
    ],
    tsSelTitle: "Mười cấu hình đầu vào, 522 ứng viên, kiểm định tiến",
    cfgHead: ["Cấu hình", "Dùng", "Câu hỏi"],
    cfgs: [
      ["S1: chỉ HPR", "HPR thượng nguồn", "Đầu ra S1 một mình có dự báo được MPR?"],
      ["S1: chỉ đặc trưng", "đặc trưng S1 thượng nguồn", "Đặc trưng S1 một mình thì sao?"],
      ["S1: đặc trưng + HPR", "toàn bộ giai đoạn 1", "Mọi thông tin từ S1 thì sao?"],
      ["Persistence / lịch sử MPR", "MPR(t), MPR(t−1), …", "Quá khứ của MPR đi được bao xa?"],
      ["Giai đoạn 2", "lịch sử MPR + đặc trưng S2", "S2 tự biết gì về mình"],
      ["Giai đoạn 2 + HPR / Quá trình / Cả hai", "+ các khối S1 thượng nguồn", "S1 có thêm gì cho S2?"],
      ["S1 + S2 chọn lọc", "k tín hiệu đầu, xếp hạng trong từng fold", "Tập nhỏ có tốt hơn không?"],
    ],
    selSteps: [
      "Phát triển: 60 ngày (ngày mục tiêu 6–65); kiểm tra: 15 ngày giữ nguyên (66–80)",
      "Kiểm định cửa sổ mở rộng: 3 fold, cách 1 ngày, 45 dự báo kiểm định",
      "Lưới: lịch sử 1–3 × trễ 0–3 × top-k 1–8 × 3 mô hình = 522 ứng viên",
      "Chọn tốt nhất mỗi cấu hình theo MSE kiểm định, khớp lại, chấm một lần trên ngày kiểm tra",
    ],
    tsResTitle: "Dự báo ngày hôm sau: chỉ dùng S1 thì thất bại",
    resHead: ["Cấu hình", "Mô hình", "h", "d", "Số đầu vào", "MSE kiểm định", "MSE kiểm tra", "R² kiểm tra", "Kỹ năng"],
    cfgLabel: { s1_hpr: "S1: chỉ HPR", s1_features: "S1: chỉ đặc trưng", s1_all: "S1: đặc trưng + HPR", persistence: "Persistence (được chọn)", mpr_history: "Lịch sử MPR", stage2: "Giai đoạn 2", stage2_hpr: "Giai đoạn 2 + HPR", stage2_process: "Giai đoạn 2 + Quá trình", stage2_both: "Giai đoạn 2 + Cả hai", selected: "S1 + S2 chọn lọc" },
    resNote: "R² kiểm tra dưới 0 = tệ hơn dự đoán bằng trung bình. Kỹ năng = cải thiện so với persistence. Dự báo chỉ từ S1 bằng RF/XGBoost cũng kém (R² kiểm tra −16,4 đến −31,1).",
    coefTitle: "Hệ số Ridge: HPR thượng nguồn âm sau 3–4 ngày",
    coefChart: "Hệ số Ridge, giai đoạn 2 + HPR (L/L/d trên 1 ĐLC)",
    coefSeries: ["Làm tăng MPR", "Làm giảm MPR"],
    coefPoints: [
      ["Quá khứ MPR trước tiên", "MPR(t), MPR(t−1), MPR(t−2) có trọng số lớn nhất: sản lượng metan có tính duy trì."],
      ["HPR(t−3), HPR(t−4): −0,025", "Mã hóa sự chuyển giữa các giai đoạn chi phối cả 15 ngày kiểm tra; trong một giai đoạn độ dẫn là dương (kiểm tra kiểu Granger)."],
      ["Lợi ích", "Thêm HPR giảm sai số kiểm tra so với chỉ giai đoạn 2 là 40 % (khoảng 95 % không chứa 0)."],
    ],
    benefitTitle: "Giá trị của thông tin thượng nguồn và độ trễ",
    benefitNote: "Trái: lợi ích MSE kiểm tra so với giai đoạn 2, khoảng bootstrap khối 95 % (thang log đối xứng). Chỉ giai đoạn 2 + HPR dương rõ (+0,0098); mọi tập chỉ S1 đều âm rõ. Phải: sai số kiểm định theo độ trễ; HPR tốt nhất ở 3 ngày trước.",
    timelineTitle: "Vì sao dự báo từ S1 thất bại: chế độ vận hành mới",
    timelineNote: "Ngày 66–80: sự cố cấp liệu, rồi pH 5,5. Sugar removal và HPR S1 sụp trong khi MPR đạt mức cao nhất. Mô hình dùng tín hiệu S1 ngoại suy quan hệ cũ và dự báo thấp ~0,34 L/L/d (trái); persistence bám theo MPR (phải).",
    simpTitle: "Trong mỗi giai đoạn vận hành, dấu đảo ngược",
    simpNote: "PTN, S1 ngày t so với MPR ngày t. Cả lần chạy (nét đứt): HPR r = −0,40, H₂ content −0,53. Trong giai đoạn (đường màu): HPR +0,16, H₂ content +0,37; HPR dương ở 6 trên 7 giai đoạn. Riêng các giai đoạn giải thích 78 % phương sai MPR.",
    placeboTitle: "Giả dược: R² xáo trộn 0,74 là thời điểm, không phải S1",
    placeboPoints: [
      ["Chỉ nhãn giai đoạn: 0,74", "Nhãn giai đoạn vận hành, hay số thứ tự ngày (0,87), dự đoán MPR tốt ngang mọi dữ liệu S1 (0,76)."],
      ["Dữ liệu S1 dịch ngày: 0,60", "Dòng S1 dịch ≥ 7 ngày (sai ngày, cùng xu hướng) vẫn đạt trung bình 0,60; phân vị 95 là 0,78; p = 0,12."],
      ["Ý nghĩa", "Điểm xáo trộn cho biết một ngày nằm đâu trong lần chạy. Pilot: 0,54 so với 0,11 khi dịch (p = 0,06), trên 29 ngày."],
    ],
    holdTitle: "Giai đoạn chưa gặp: S1 chỉ chuyển được một phần",
    holdNote: "Bỏ một giai đoạn, PTN. S1 features + HPR: R² +0,27 (mốc −0,24). Đặc trưng riêng S2: +0,62; thêm S1 không cải thiện. S1 thất bại khi S2 tự thay đổi (khởi động, HRT 144 h) và ở chế độ pH 5,5 chưa gặp.",
    withinTitle: "Trong một giai đoạn, S1 bổ sung trước 1–2 ngày",
    withinPoints: [
      ["S1 giải thích ~30 %", "độ lệch MPR ngày-qua-ngày (trễ 0: R² 0,32, phân vị 95 giả dược 0,11, p = 0,005), ngang đặc trưng riêng S2 (0,29)."],
      ["Bổ sung cho S2 ở trễ 1–2", "S2 + S1: R² 0,25 → 0,57 (trễ 1) và 0,07 → 0,37 (trễ 2). Cùng ngày: không thêm."],
      ["Tín hiệu mang thông tin", "Tỷ lệ H₂/CO₂ trong khí S1: CO₂ content S1 −0,083 L/L/d trên 1 ĐLC (r trong giai đoạn −0,50), H₂ content S1 r +0,37."],
    ],
    grangerTitle: "S1 có đi trước S2? Chỉ yếu, khoảng 1 ngày",
    grangerNote: "MPR ngày hôm sau theo 2 trễ của chính nó ± một tín hiệu S1 1–5 ngày trước (hiệu chỉnh Holm). Không có biến giả giai đoạn, H₂ content S1 dẫn trước theo chiều âm (p = 0,004): hiệu ứng giai đoạn. Có biến giả, HPR dẫn trước 1 ngày, chiều dương (+0,059 L/L/d trên 1 ĐLC, Holm p = 0,026, ΔR² 1 %). Đối chứng âm MPR → HPR: không có ý nghĩa.",
    relTitle: "MPR biến động cùng gì: chỉ tín hiệu S2 ổn định",
    relPoints: [
      ["Ổn định: giai đoạn 2", "COD removal +0,89 / +0,47, ORP −0,73 / −0,31, pH +0,65 / +0,30 (cả lần chạy / trong giai đoạn)."],
      ["Đảo dấu: giai đoạn 1", "H₂ content S1 (t−1) −0,55 / +0,38; HPR (t−1) −0,37 / +0,26. Luôn báo cáo cả hai mức."],
      ["Cơ chất chuyển sang", "Đường đầu ra S1 ngày trước: r trong giai đoạn = +0,41 (34 ngày có đo)."],
    ],
    fcTitle: "Dự đoán MPR: quá khứ của nó + phép đo hằng ngày của S2",
    fcPoints: [
      ["AR + S2: +16 / +21 / +10 %", "Kỹ năng so với persistence trước 1, 2, 3 ngày, 48–50 dự báo trượt (ngày 31–80); khoảng 95 % chứa 0."],
      ["Giai đoạn 1 làm kém đi", "AR + S1: −1 / −24 / −65 %. Độ lệch khỏi trung bình 7 ngày cũng không giúp."],
      ["Pilot: persistence", "Trên 14–16 dự báo, không mô hình nào vượt 'ngày mai = hôm nay'."],
    ],
    eqTitle: "Phương trình MPR ngày hôm sau và khoảng 80 %",
    eqNote: "MPR(t+1) = −1,957 + 0,337·MPR(t) + 0,213·MPR(t−1) + 0,139·MPR(t−2) + 0,228·pH₂ − 0,0022·ORP₂ − 0,0075·CH₄₂ − 0,112·H₂,₂ − 0,0009·CO₂,₂ (đơn vị pH, mV, %). Khoảng 80 % ±0,14 L/L/d; độ phủ 80 / 79 / 86 % ở 1 / 2 / 3 ngày. Khớp lại hằng ngày; giá trị ngoài khoảng là cảnh báo.",
    energyTitle: "Giai đoạn 2 chỉ bù 13 % năng lượng H₂ đã mất",
    energyPoints: [
      ["Đường chuyển đi gấp 5 lần", "Từ pH ≈ 6 sang pH 5,5: đường đầu ra S1 0,82 → 4,00 g/L; COD removal S2 70 → 86 %; MPR +31 %."],
      ["Năng lượng giảm một nửa", "H₂ −154 kJ/d, CH₄ +21 kJ/d: tổng 63 → 30 kJ trên L bể mỗi ngày."],
      ["Phụ thuộc quy mô", "PTN: H₂ mang 68–92 % năng lượng. Pilot (bể S2 550 L): CH₄ mang 77–90 %."],
    ],
    q3AnsTitle: "Trả lời Q3",
    q3Ans: [
      ["Qua các điều kiện: không", "R² xáo trộn 0,74 = riêng nhãn giai đoạn; dữ liệu S1 dịch ngày 0,60 (p = 0,12). Bỏ một giai đoạn +0,27 so với +0,62 của đặc trưng riêng S2. Ngày hôm sau chỉ S1: R² ≤ −6,9."],
      ["Nghịch lý Simpson", "Cả lần chạy r = −0,40 (HPR), nhưng dương trong 6 trên 7 giai đoạn. Giai đoạn giải thích 78 % MPR: dấu âm chỉ có giữa các giai đoạn."],
      ["Trong một điều kiện: nhỏ, thật", "S1 giải thích ~30 % MPR ngày-qua-ngày (p = 0,005); từ 1–2 ngày trước nó bổ sung cho S2 (R² 0,25 → 0,57). HPR dẫn trước MPR 1 ngày, chiều dương (Holm p = 0,026)."],
      ["Liên kết vật lý", "Hạ pH S1 đưa lượng đường gấp 5 lần sang S2: MPR +31 %, nhưng chỉ 13 % năng lượng H₂ mất được bù. Tải giữa hai bể chỉ được phân tích khoảng 2 ngày một lần. Dự đoán MPR: quá khứ của nó + pH, ORP, khí S2 (+16 % ngày mai)."],
    ],
    sdDivider: "Từ tín hiệu quan trọng đến đặc trưng đáng được chú ý nhất",
    softTitle: "Tải hữu cơ phải được đo trực tiếp",
    softStat: "1,23–6,56×",
    softLabel: "sai số của ước lượng từ các phép đo hằng ngày so với việc dùng lại giá trị COD/đường phòng thí nghiệm gần nhất (PTN)",
    softPilot: "Pilot: kết quả tương tự với COD",
    goodHead: "Đứng vững trong từng giai đoạn vận hành",
    good: [
      ["ORP S1 ↔ HPR", "ρ = −0,41", "ORP càng âm, càng nhiều H₂"],
      ["Đường đầu vào S1 ↔ HPR", "ρ = +0,39", "nguồn cấp đậm hơn, nhiều H₂ hơn"],
      ["ORP S2 ↔ MPR", "ρ = −0,24", "yếu"],
    ],
    trend: "Chỉ theo xu hướng (không phải điểm vận hành): S2 COD removal, COD đầu ra S2, pH S2",
    prioTitle: "Danh sách cần chú ý: đặc trưng nào quan trọng nhất",
    prio: [
      ["1", "Chú ý trước hết", "S1 sugar removal và outlet sugar (PTN): 54 % mức quan trọng của HPR, chỉ phân tích khoảng 2 ngày một lần. Pilot: S1 VSS và outlet COD", "nhóm 1 ở cả hai quy mô"],
      ["2", "Theo dõi hằng ngày", "ORP S2 và S1 (PTN); pH S2 và S1 (pilot): quan trọng và được xác nhận trong từng giai đoạn vận hành", "đã đo hằng ngày"],
      ["3", "Kiểm chứng trước", "COD đầu ra S2 và S2 COD removal: chỉ quan trọng theo xu hướng của lần chạy", "do xu hướng"],
      ["4", "Thấp hơn", "pH, tỷ lệ khí và giá trị đầu vào (PTN); ORP và nhiệt độ (pilot)", "không thêm thông tin"],
    ],
    scaleTitle: "PTN và pilot: điều gì lặp lại",
    carry: "Lặp lại",
    carryItems: ["Tải hữu cơ giữa hai bể là nhóm 1", "Các phép đo hằng ngày không thay được phân tích COD", "Tỷ lệ H₂ S1 liên hệ âm với MPR qua cả lần chạy"],
    noCarry: "Không lặp lại",
    noCarryItems: ["Thứ tự quan trọng của tín hiệu chung (ρ = −0,68 HPR, −0,07 MPR)", "Chỉ báo metan chính: ORP S2 (PTN) và pH S2 (pilot)", "Điểm ML: 29 ngày pilot cho R² ≈ 0 với HPR"],
    scaleNote: "Pilot: một nửa lượng H₂ trên mỗi lít (3,40 so với 6,71 L/L/d); giai đoạn 2 loại bỏ ít COD hơn nhiều (25 % so với 64 %).",
    pDivider: "Các câu trả lời có ý nghĩa gì cho sản xuất",
    contribTitle: "Đóng góp của từng phân tích cho sản xuất",
    contrib: [
      ["Xếp hạng + tác động", "Cần theo dõi và nhắm tới gì",
        ["S1: giữ tỷ lệ H₂ > 40 %, sugar removal > 88 %", "S2: giữ ORP dưới −515 mV; ORP tăng = cảnh báo", "Điều kiện tốt nhất: 60 % rỉ đường, pH ≈ 6"]],
      ["Học máy", "Ước lượng đầu ra của chính từng giai đoạn",
        ["RF/XGBoost ước lượng HPR và MPR (R² 0,69–0,79)", "MPR ngày mai: quá khứ + pH, ORP, khí S2 (+16 % so với persistence)", "Nút thắt: phân tích ~2 ngày một lần"]],
      ["Giai đoạn 1 → 2", "Hai giai đoạn tương tác thế nào",
        ["S1 không dự đoán được S2 qua các điều kiện vận hành", "Trong một điều kiện, tỷ lệ H₂/HPR S1 là dấu hiệu sớm 1–2 ngày cho CH₄", "Giữ S1 hoạt động tốt: S2 chỉ bù 13 % năng lượng H₂ mất"]],
    ],
    meetTitle: "Mọi phân tích cùng chỉ tới một điểm đo",
    meetFlow: ["Nguồn cấp", "Giai đoạn 1\nH₂", "Tải hữu cơ\ngiữa hai bể", "Giai đoạn 2\nCH₄"],
    meet: [
      ["Xếp hạng + tác động", "Sugar/COD removal: #2 cho HPR và MPR PTN; MPR tăng khi COD removal > 72 %"],
      ["Học máy", "Mô hình của mỗi giai đoạn cần một chỉ tiêu tải hữu cơ"],
      ["Giai đoạn 1 → 2", "Qua các điều kiện, S1 tới S2 qua tải hữu cơ chuyển sang (đường ×5 ở pH 5,5)"],
    ],
    meetNote: "Các phép đo hằng ngày không thay được nó (ước lượng kém hơn 1,23–6,56×) → dành sự chú ý nhiều nhất cho tải hữu cơ giữa hai bể.",
    keyTitle: "Phát hiện chính",
    keys: [
      "Q1: tỷ lệ H₂ và sugar removal chi phối HPR (82 %); ORP và COD removal chi phối MPR (83 %). GRA một mình xếp sai.",
      "Q2: HPR tăng ~5 L/L/d khi tỷ lệ H₂ qua 30–40 %; MPR cao hơn 0,6 L/L/d khi ORP dưới −515 mV.",
      "Đầu ra của chính từng giai đoạn dự đoán được ở PTN (R² CV 0,69–0,79). Trước 1–2 ngày, đặc trưng hàng đầu cần quá khứ của chính đầu ra: với MPR đặc trưng hôm qua mạnh nhất (+8 đến +14,5 % so với persistence); với HPR 'ngày mai = hôm nay' tốt ngang.",
      "Q3: giai đoạn 1 không dự đoán được giai đoạn 2 qua các điều kiện (nghịch lý Simpson); trong một điều kiện nó là dấu hiệu nhỏ, dương, trước 1–2 ngày.",
      "Dành sự chú ý nhiều nhất cho tải hữu cơ giữa hai bể; giữ giai đoạn 1 hoạt động tốt (giai đoạn 2 chỉ bù 13 % năng lượng H₂ mất).",
    ],
    nextTitle: "Bước tiếp theo và hạn chế",
    nextHead: "Giả thuyết cần kiểm tra ở lần chạy tới",
    next: [
      ["H1", "Theo dõi tải hữu cơ giữa hai bể sát hơn làm đầu ra S2 dự đoán được"],
      ["H4", "ORP S2 dưới −515 mV cho thêm ~0,6 L/L/d CH₄"],
      ["H5", "Chuyển hóa S1 thấp hơn làm tăng CH₄ ở S2 nhưng giảm tổng năng lượng"],
      ["H8", "Trong điều kiện ổn định, HPR S1 dẫn trước MPR ~1 ngày, chiều dương"],
    ],
    limHead: "Hạn chế",
    lims: ["Mỗi quy mô một lần chạy; mỗi thay đổi vận hành một lần", "35 / 15 ngày phân tích thật; phần còn lại nội suy", "Tập kiểm tra ngắn (16 / 6 / 15 ngày)", "Lần chạy pilot 29 ngày quá ngắn để dự báo"],
    notes: {
      title: "Bài trình bày trả lời ba câu hỏi về quá trình sinh hydro và metan hai giai đoạn. Thứ nhất, đặc trưng đã ghi nào quan trọng nhất cho đầu ra của mỗi bể. Thứ hai, mỗi đặc trưng thay đổi đầu ra thế nào, gồm chiều và độ lớn. Thứ ba, đặc trưng và đầu ra của bể hydro có dự đoán được bể metan sẽ sinh bao nhiêu không. Cuối cùng tôi giải thích ý nghĩa cho vận hành và đặc trưng nào đáng được chú ý nhất.",
      motiv: "Hệ thống gồm hai bể nối tiếp. Rỉ đường được cấp vào giai đoạn 1 sinh hydro; dòng ra chảy sang giai đoạn 2 sinh metan. Ba vấn đề thực tế dẫn tới nghiên cứu này. Tải hữu cơ, tức COD và đường, chỉ được phân tích chậm trên chưa tới một nửa số ngày. Có rất nhiều biến được ghi, và cần biết biến nào quan trọng. Và vì giai đoạn 2 sống nhờ phần giai đoạn 1 để lại, ta muốn biết giai đoạn 1 có báo trước được giai đoạn 2 sẽ hoạt động ra sao không.",
      rq: "Đây là các câu hỏi định hướng bài trình bày. Q1 xếp hạng mức quan trọng của đặc trưng cho từng giai đoạn. Q2 định lượng tác động của từng đặc trưng: làm tăng hay giảm sản lượng, bao nhiêu lít trên lít mỗi ngày, có ngưỡng hay không. Q3 kiểm tra trực tiếp xem đặc trưng giai đoạn 1 và đầu ra HPR có dự đoán được đầu ra MPR của giai đoạn 2, cùng ngày và ngày hôm sau. Q4 chuyển các câu trả lời thành quyết định vận hành.",
      data: "Có hai lần chạy. Lần chạy PTN dài 81 ngày với bảy giai đoạn vận hành; lần chạy pilot dài 29 ngày. COD và đường được phân tích 35 ngày ở PTN và 15 ngày ở pilot. Theo bài báo mẫu, ô trống được điền bằng nội suy tuyến tính trong từng lần chạy; giá trị đã ghi và ghi chú vận hành không bao giờ bị thay đổi. Sau tiền xử lý còn 79 ngày PTN và 29 ngày pilot mỗi giai đoạn.",
      feat: "Bảng liệt kê mọi đặc trưng của từng giai đoạn. Đặc trưng là các cột đầu vào gốc của tệp. Đặc trưng mức là giá trị trong ngày; đặc trưng thay đổi là hôm nay trừ hôm qua. Tỷ lệ khí đến từ thiết bị phân tích khí, pH và ORP từ thiết bị phân tích pH và ORP, còn % loại bỏ đường và COD từ phân tích phòng thí nghiệm đầu vào và đầu ra. Ba cột trong tệp là residual sugar, residual COD và delta pH2 là biến đổi chính xác của % loại bỏ và pH, nên mỗi tín hiệu chỉ dùng một lần. Lưu ý giai đoạn 1 PTN không có ORP mức được đánh dấu, chỉ có thay đổi theo ngày.",
      statLab: "Đây là chi tiết đặc trưng PTN, sắp theo tỷ lệ SHAP. Với mỗi đặc trưng có số ngày đo thật và nội suy trong 79 ngày, trung bình và độ lệch chuẩn, tỷ lệ mức quan trọng SHAP và tương quan với sản lượng. Các chỉ tiêu phân tích được nội suy 44/79 ngày, cần lưu ý khi diễn giải mức quan trọng của chúng. Ở giai đoạn 1, riêng H2 content chiếm 61 phần trăm; ở giai đoạn 2, ORP chiếm 60 phần trăm.",
      statPilot: "Pilot chỉ có 29 ngày và một nửa giá trị phân tích là nội suy. ORP giai đoạn 1 và thay đổi của nó có ngoại lai lớn, tới âm 98 milivôn và cộng trừ 400 milivôn. Ở giai đoạn 1 các đặc trưng tải hữu cơ dẫn đầu; ở giai đoạn 2, riêng pH chiếm 71 phần trăm.",
      method: "Quy trình có bốn khối phân tích. Khối một xếp hạng đặc trưng bằng GRA và SHAP, và đo tác động của mỗi đặc trưng bằng chênh lệch SHAP giữa tứ phân vị cao và thấp. Khối hai kiểm tra năm mô hình chuẩn dự đoán đầu ra của chính từng giai đoạn tốt đến đâu, có thêm kiểm định chéo vì một phép chia ngẫu nhiên 16 ngày quá nhiễu. Khối ba trả lời Q3 cùng ngày và với độ trễ tới ba ngày, rồi kiểm tra liên kết có đứng vững khi tính tới các giai đoạn vận hành chung không. Khối bốn trả lời Q3 như một dự báo thật: metan ngày mai từ thông tin hôm nay, với kiểm định tiến chặt chẽ và giai đoạn kiểm tra giữ nguyên.",
      r1: "Bảng trái là cấp GRA, bảng phải là trị tuyệt đối SHAP trung bình theo L/L/d; thanh xanh là đặc trưng mức, thanh cam là thay đổi theo ngày. H2 content chiếm 61 phần trăm, sugar removal 21 phần trăm. Tỷ lệ H2 một phần là công thức HPR, vì HPR bằng lưu lượng biogas nhân tỷ lệ H2, nên nó là chỉ báo online trực tiếp nhất chứ không phải nguyên nhân độc lập. GRA xếp CO2 cuối dù tương quan mạnh, vì GRA không thấy dấu của quan hệ.",
      r2: "Ở giai đoạn 2, ORP và COD removal cộng lại chiếm 83 phần trăm. ORP mô tả mức khử của môi trường, thứ vi khuẩn sinh metan cần. COD removal là phần tải thực sự được chuyển hóa. Các cấp GRA gần như bằng nhau, từ 0,955 đến 0,992, và GRA xếp ORP cuối, nên riêng GRA sẽ cho xếp hạng sai ở đây.",
      pilotRank: "Ở pilot, COD removal và pH dẫn đầu ở giai đoạn 1, pH chi phối giai đoạn 2. Các xếp hạng này dựa trên mô hình không tổng quát hóa với 29 ngày, nên chỉ mang tính tham khảo. Tác động của pH ở giai đoạn 2 phản ánh việc khởi động một quần thể sinh metan còn non đang hồi phục độ đệm.",
      agree: "Biểu đồ cột là tương quan hạng giữa thứ tự GRA và thứ tự SHAP trên từng trang. Nó thấp ở mọi nơi và âm ở hai trường hợp. Có hai lý do: GRA coi quan hệ âm mạnh là không giống nhau, và việc chia cho trung bình làm nén các cấp. Vì vậy quy tắc của tôi là xếp hạng bằng SHAP kèm tương quan có dấu, và chỉ dùng GRA sau khi căn chỉnh dấu.",
      eff: "Bảng này trả lời Q2 bằng con số. Với mỗi đặc trưng quan trọng, tác động là mức thay đổi của đầu ra dự đoán khi đặc trưng đi từ tứ phân vị thấp lên tứ phân vị cao. Ở giai đoạn 1 PTN, tỷ lệ H2 đáng gần 5 L/L/d và sugar removal 1,35. Ở giai đoạn 2 PTN, ORP đáng 0,6 L/L/d, mang dấu âm vì ORP âm hơn làm tăng metan, và COD removal 0,18. Cột cuối cho hình dạng và ngưỡng, đọc từ biểu đồ phụ thuộc ở các trang sau.",
      dep1: "Các biểu đồ phụ thuộc cho thấy HPR phản ứng thế nào với bốn đặc trưng quan trọng nhất của giai đoạn 1. Tỷ lệ H2 hoạt động như một công tắc: dưới khoảng 30 phần trăm tác động khoảng âm 3, trên 40 phần trăm khoảng cộng 2. Sugar removal có một bậc gần 88 phần trăm. COD removal tác động dần dần. CO2 có tác động nhỏ, không đơn điệu; tương quan thô âm của nó đến từ việc H2 và CO2 cùng chia biogas.",
      dep2: "Với giai đoạn 2, ORP có ngưỡng rõ gần âm 515 milivôn. Dưới ngưỡng, bể đủ khử cho vi khuẩn sinh metan và tác động dương; trên ngưỡng MPR thấp hơn khoảng 0,6 L/L/d, khoảng 70 phần trăm MPR trung bình. COD removal thêm khoảng 0,2 L/L/d khi vượt khoảng 72 phần trăm. Đây là điểm vận hành ứng viên quan sát trong một lần chạy, chưa phải tối ưu đã chứng minh.",
      bee: "Biểu đồ beeswarm cho thấy mỗi ngày là một chấm: vị trí là tác động lên sản lượng, màu là giá trị đặc trưng. Chúng xác nhận chiều tác động của từng đặc trưng trên cả lần chạy. Các đặc trưng thay đổi theo ngày nằm gần 0 ở cả hai giai đoạn.",
      delta: "Ở đây tôi kiểm tra thay đổi theo ngày có thêm thông tin không. Đặc trưng mức giải thích sản lượng với R2 0,74 và 0,80. Thay đổi theo ngày một mình cho khoảng 0, và thêm vào không bao giờ giúp. Tín hiệu duy nhất của chúng, thay đổi H2 dự đoán thay đổi HPR, thuộc về công thức HPR. Hiệu số theo ngày giữ nhiễu của hai ngày và mất trạng thái thay đổi chậm của bể, vốn là thứ sản lượng đi theo.",
      op: "Các giai đoạn vận hành cho thấy tác động của điều kiện quá trình. Hydro tốt nhất ở 60 phần trăm rỉ đường và pH khoảng 6, 8,64 L/L/d; tăng rỉ đường từ 40 lên 60 phần trăm thêm 15 phần trăm. Sau sự cố đường cấp liệu và chuyển sang pH 5,5, HPR giảm 84 phần trăm, và không tách được hai nguyên nhân. Metan lại cao nhất đúng giai đoạn đó, vì đường không được chuyển hóa ở giai đoạn 1 đã sang giai đoạn 2. Sự đánh đổi này sẽ quay lại ở Q3.",
      test: "Đây là phép chia ngẫu nhiên theo bài báo với mọi đặc trưng. KNN tốt nhất cho MPR với R2 0,82, cây quyết định và XGBoost cho HPR. Vì một phép chia 16 ngày có thể xếp hạng mô hình khác đi, các trang sau dùng kiểm định chéo làm điểm chính.",
      cv: "Cột xanh là kiểm định chéo xáo trộn, cột cam là kiểm định chéo theo thời gian, dự đoán các khối ngày liên tiếp và là điểm thực tế cho một giai đoạn mới. RF và XGBoost ổn định nhất. Điểm theo thời gian thấp hơn vì fold xáo trộn được lợi từ xu hướng chậm của lần chạy và từ các ngày lân cận nội suy.",
      cvAll: "Trên bốn trang, dữ liệu PTN dự đoán được, hydro pilot thì không, metan pilot ở mức vừa phải. Với 29 ngày, pilot không đủ cho mô hình tin cậy.",
      day: "Giờ là câu hỏi dự báo ở dạng vận hành: các đặc trưng quan trọng nhất, năm đặc trưng SHAP hàng đầu từ Q1, có dự báo được HPR và MPR ngày mai và ngày kia không, và ngày nào trước đó của chúng mang tín hiệu? Dữ liệu là cùng dữ liệu đã tiền xử lý như mọi phân tích khác, các ngày phân tích bị thiếu được lấp bằng nội suy trong bước tiền xử lý. Cuối mỗi ngày, mô hình Ridge được khớp lại chỉ trên các ngày đã biết đáp án, rồi dự báo trước một và hai ngày, 48 lần mỗi tầm qua năm giai đoạn vận hành. Mỗi mô hình dự đoán mức thay đổi so với hôm nay, nên thước đo là persistence: ngày mai bằng hôm nay. Mỗi dòng thêm đặc trưng hàng đầu của một ngày, hoặc một cửa sổ ngày, vào ba giá trị gần nhất của chính đầu ra. Đọc theo cột. Với MPR, ngày đơn lẻ tốt nhất là hôm qua, t trừ 1: cộng 8 phần trăm với năm đặc trưng SHAP đầu, và với năm đặc trưng GRA đầu là cộng 14,5 phần trăm, khoảng 95 phần trăm từ cộng 5,5 đến cộng 21,6, mức lợi duy nhất có ý nghĩa rõ. Khi dự báo trước hai ngày, số đọc ngày t trừ 3 giúp nhiều nhất. Với HPR, không ngày nào thêm được một cách tin cậy; tốt nhất là hôm qua, cộng 4 phần trăm, nằm trong nhiễu, và thêm nhiều ngày làm kết quả kém đi vì mô hình bắt đầu khớp nhiễu. Dòng cuối là bài học chính: không có quá khứ của chính đầu ra, riêng đặc trưng thua persistence.",
      hprDay: "Slide này giải thích kết quả HPR. Ô trái: từng ngày một của đặc trưng hàng đầu. Hôm qua giúp nhiều nhất cho ngày mai và t trừ 2 cho ngày kia, nhưng khoảng tin cậy của mọi cột đều cắt qua không. Ô giữa: mở rộng cửa sổ. Mỗi ngày thêm vào đều làm dự báo kém đi. Ô phải: bỏ một ngày khỏi mô hình đầy đủ và xem sai số đổi thế nào. Bỏ bất kỳ ngày đặc trưng nào cũng làm sai số giảm, nên không ngày nào cần thiết; chỉ bỏ quá khứ của chính HPR là có hại, tăng 37 đến 79 phần trăm. Tương quan trễ giải thích vì sao. Tỷ lệ hydro liên hệ với HPR một ngày sau, cộng 0,57 trong giai đoạn, giảm còn cộng 0,29 sau năm ngày, nhưng chính HPR liên hệ với ngày hôm sau ở cộng 0,79, nên nó đã chứa thông tin đó. HPR thay đổi theo bậc giữa các giai đoạn vận hành, và 'ngày mai bằng hôm nay' có sai số khoảng mười phần trăm của trung bình. Với HPR, persistence là dự báo thực tế.",
      mprDay: "Slide này giải thích MPR qua tương quan trễ trong giai đoạn vận hành, nơi lịch vận hành chung đã được loại bỏ. Mỗi cột là số ngày giữa lần đọc đặc trưng và sản lượng metan. ORP là tín hiệu nhanh mạnh nhất: âm 0,39 sau một ngày, nghĩa là bể khử hơn cho nhiều metan hơn vào ngày hôm sau. pH cũng tác động ngày hôm sau, cộng 0,34, rồi yếu đi. COD removal khác: tương quan của nó tăng từ cộng 0,28 ở một ngày lên cộng 0,39 ở ba ngày, nên tác động đến sau hai đến ba ngày. Điều này hợp với cả sinh học, tải hữu cơ cần vài ngày để phân hủy thành metan, và với tần suất lấy mẫu, COD được phân tích khoảng hai ngày một lần. Gộp lại, điều này giải thích vì sao số đọc hôm qua là ngày mạnh nhất cho metan ngày mai, và vì sao số đọc ba ngày trước giúp dự báo hai ngày. Quá khứ của chính MPR là tín hiệu bền nhất; riêng nó đã vượt persistence 4 phần trăm, và bỏ nó làm sai số tăng 11 đến 17 phần trăm. Quy tắc thực tế: dự báo MPR từ ba ngày gần nhất của nó cộng pH, COD removal và ORP của hôm qua. Ở quy mô pilot, với 29 ngày, không tập nào vượt persistence một cách nhất quán, nên thứ tự ngày này chỉ là kết quả PTN.",
      prefix: "R bình phương khi thêm lần lượt các đặc trưng theo thứ tự GRA, trên cùng các ngày kiểm tra ngẫu nhiên. Bốn đặc trưng mỗi giai đoạn, gồm tỷ lệ khí, pH và một % loại bỏ từ phân tích, đạt độ chính xác của toàn bộ tập. Đây là kết quả mô tả vì cùng các ngày kiểm tra được dùng để chọn số đặc trưng tốt nhất.",
      corr: "Bây giờ là Q3. Bản đồ nhiệt cho tương quan của từng tín hiệu giai đoạn 1 ngày t trừ trễ với MPR ngày t, với độ trễ từ 0 đến 3 ngày. Ở PTN, xét cả lần chạy, mọi tín hiệu giai đoạn 1 mạnh đều âm: tỷ lệ H2, HPR, pH và các % loại bỏ. Sau những ngày giai đoạn 1 chuyển nhiều cơ chất thành hydro, giai đoạn 2 sinh ít metan hơn. Ở pilot, tỷ lệ H2 giai đoạn 1 cũng âm, âm 0,76. Cần nhớ đây là tương quan cả lần chạy trên một lần chạy có bảy giai đoạn vận hành; vài trang sau tôi sẽ tách khác biệt giữa các giai đoạn khỏi quan hệ ngày-qua-ngày bên trong chúng, và bức tranh sẽ thay đổi.",
      lag: "Ở đây năm mô hình dự đoán MPR từ thông tin giai đoạn 1. Với kiểm định chéo xáo trộn, đặc trưng giai đoạn 1 cộng HPR đạt R2 0,74, trông khá tốt. Nhưng với kiểm định theo thời gian, tức dự đoán các ngày sau từ các ngày trước, chúng giảm còn âm 0,37 đến âm 0,84, tệ hơn dự đoán bằng trung bình, ở mọi độ trễ. Lý do là cả hai giai đoạn cùng đi theo một chuỗi giai đoạn vận hành, nên mô hình xáo trộn chỉ học được một ngày thuộc giai đoạn nào. Thêm giai đoạn 1 vào đặc trưng riêng của giai đoạn 2 cũng làm điểm theo thời gian kém đi, từ 0,53 xuống 0,27.",
      shapS1: "SHAP của mô hình từ giai đoạn 1 tới MPR cho thấy nó dựa vào đâu: tỷ lệ H2 và sugar removal của giai đoạn 1, cả hai có tác động âm khoảng 0,3 L/L/d. Thoạt nhìn đây giống một sự đánh đổi, khi phần giai đoạn 1 chuyển thành hydro không còn cho giai đoạn 2. Nhưng các tác động SHAP này tính trên cả lần chạy, nên chủ yếu phản ánh một ngày thuộc giai đoạn vận hành nào. Các trang sau kiểm tra trực tiếp điều đó.",
      tsDesign: "Kiểm tra chặt chẽ của Q3 là một dự báo. Cuối ngày t ta dự báo MPR cho ngày t cộng 1. Lịch sử h quy định số ngày quá khứ của mỗi tín hiệu. Độ trễ d lùi tín hiệu giai đoạn 1 tới ba ngày, vì dòng ra giai đoạn 1 cần thời gian để tới giai đoạn 2. Chỉ tiêu phân tích được mang tiếp từ lần đo gần nhất và không bao giờ nội suy, nên không có thông tin tương lai lọt vào. Biểu đồ tự tương quan cho thấy MPR rất bền, nên lặp lại giá trị hôm nay là mốc so sánh mạnh.",
      tsModel: "So sánh bốn mô hình dự báo. Persistence chỉ lặp lại MPR hôm nay. Hồi quy Ridge là mô hình tuyến tính trên đầu vào chuẩn hóa với hình phạt co các hệ số, cần thiết vì có tới 87 biến trễ tương quan nhưng chỉ 14 đến 60 ngày huấn luyện. Hệ số của nó đọc được là lít trên lít mỗi ngày trên một độ lệch chuẩn của đầu vào. Random Forest lấy trung bình các cây nông và nắm được ngưỡng, nhưng không dự đoán được giá trị ngoài khoảng đã thấy khi huấn luyện. XGBoost cộng dần các cây nhỏ, mỗi cây sửa sai số trước; chúng tôi dùng thiết lập thận trọng cho chuỗi ngắn.",
      tsSel: "So sánh mười cấu hình đầu vào. Ba cấu hình chỉ dùng giai đoạn 1, kiểm tra trực tiếp Q3. Các cấu hình khác bắt đầu từ quá khứ MPR và giai đoạn 2, rồi thêm đầu ra, đặc trưng hoặc cả hai của giai đoạn 1. 60 ngày phát triển dùng cho kiểm định cửa sổ mở rộng với 45 dự báo kiểm định. Cả 522 tổ hợp lịch sử, độ trễ, số tín hiệu chọn và mô hình đều được chấm. Ứng viên tốt nhất mỗi cấu hình được khớp lại trên toàn bộ ngày phát triển và chấm một lần trên 15 ngày kiểm tra giữ nguyên.",
      tsRes: "Kết quả kiểm tra trả lời Q3 cho dự báo. Cả ba dự báo chỉ từ giai đoạn 1 đều thất bại nặng, R2 kiểm tra từ âm 6,9 đến âm 45. Persistence được kiểm định chọn. Điểm kiểm tra tốt nhất đến từ giai đoạn 2 cộng HPR thượng nguồn trễ ba ngày: R2 0,12 và cải thiện 18 phần trăm so với persistence. Thêm đặc trưng quá trình giai đoạn 1 làm dự báo tệ hơn khoảng tám lần.",
      coef: "Hệ số Ridge của mô hình tốt nhất cho thấy nó học được gì. Trọng số lớn nhất nằm ở ba ngày gần nhất của chính MPR. HPR thượng nguồn có trọng số âm ở ba và bốn ngày: một ngày sinh nhiều hydro ở giai đoạn 1 được theo sau ba đến bốn ngày bởi metan thấp hơn một chút ở giai đoạn 2. Điều này khớp với chiều giữa các giai đoạn của tương quan. Nó giúp ích trên các ngày kiểm tra vì cả 15 ngày nằm trong một chế độ, sau sự cố và ở pH 5,5, khi hydro đã sụp đổ và metan cao. Tôi sẽ cho thấy ngay sau đây rằng trong một giai đoạn ổn định, độ dẫn là dương và tác động trong vòng một ngày, nên không nên đọc trọng số âm này như một cơ chế theo ngày.",
      benefit: "Biểu đồ trái cho lợi ích sai số kiểm tra của từng cấu hình so với chỉ giai đoạn 2, kèm khoảng bootstrap, trên thang log đối xứng. Chỉ giai đoạn 2 cộng HPR dương rõ; mọi tập chỉ giai đoạn 1 đều âm rõ. Biểu đồ phải cho thấy HPR giúp nhiều nhất khi lấy từ ba ngày trước, phù hợp với thời gian chuyển giữa hai bể.",
      timeline: "Đây là lời giải thích cho thất bại. Trong giai đoạn kiểm tra, đường cấp liệu gặp sự cố và pH giai đoạn 1 bị hạ xuống 5,5. Sugar removal và HPR giai đoạn 1 sụp đổ, trong khi giai đoạn 2 sinh nhiều metan nhất cả lần chạy vì đường chưa chuyển hóa tới được nó. Mô hình học quan hệ cũ đã ngoại suy và dự báo quá thấp. Persistence chỉ đơn giản bám theo MPR.",
      simp: "Đây là kết quả then chốt của Q3. Mỗi điểm là một ngày ở PTN, tô màu theo giai đoạn vận hành. Đường đen nét đứt là đường khớp cả lần chạy, và nó âm: r âm 0,40 với HPR và âm 0,53 với tỷ lệ H2. Đó là quan hệ âm ở các trang trước. Nhưng nhìn vào bên trong từng giai đoạn, tức các đường màu: ở sáu trên bảy giai đoạn quan hệ là dương. Nhiều hydro hơn ở giai đoạn 1 đi cùng nhiều metan hơn ở giai đoạn 2 trong cùng ngày. Đường cả lần chạy âm chỉ vì các giai đoạn nằm ở những vị trí khác nhau: khởi động và lúc đổi HRT giai đoạn 2 có tỷ lệ H2 giai đoạn 1 cao nhưng metan thấp, vì chính giai đoạn 2 còn non hoặc đang bị thay đổi. Giai đoạn pH 5,5 có đầu ra giai đoạn 1 thấp và metan cao nhất. Đây là nghịch lý Simpson. Riêng các giai đoạn vận hành đã giải thích 78 phần trăm phương sai metan, nên mọi tương quan cả lần chạy chủ yếu là so sánh các giá trị trung bình giai đoạn.",
      placebo: "Nếu giai đoạn 1 thực sự mang thông tin theo từng ngày về giai đoạn 2, mô hình ghép đúng ngày phải tốt hơn mô hình ghép sai ngày. Vì vậy tôi dịch vòng các dòng giai đoạn 1 đi bảy ngày trở lên. Phép dịch giữ mọi xu hướng và tự tương quan nhưng ghép mỗi ngày metan với sai ngày giai đoạn 1. Biểu đồ cột xám cho 33 phép dịch: trung bình vẫn đạt R2 0,60, và phân vị 95 là 0,78. Cách ghép đúng đạt 0,76, không tốt hơn có ý nghĩa, p bằng 0,12. Riêng nhãn giai đoạn vận hành đạt 0,74 và riêng số thứ tự ngày đạt 0,87. Vậy điểm xáo trộn 0,74 chỉ đo việc giai đoạn 1 cho mô hình biết một ngày nằm ở đâu trong lần chạy. Ở pilot, cách ghép đúng cao hơn rõ các phép dịch, 0,54 so với 0,11, nên liên kết cùng ngày ở pilot không chỉ là thời điểm, nhưng chỉ trên 29 ngày.",
      hold: "Phép kiểm tra trung thực cho việc một quan hệ có chuyển sang được điều kiện mới hay không là giữ lại nguyên một giai đoạn vận hành, huấn luyện trên các giai đoạn khác rồi dự đoán nó. Cột xám là mốc đơn giản, trung bình các giai đoạn khác, với R2 gộp âm 0,24. Đặc trưng giai đoạn 1 cộng HPR, màu nâu, đạt cộng 0,27: vậy giai đoạn 1 có mang một phần thông tin chuyển được. Nhưng đặc trưng riêng của giai đoạn 2, màu xanh két, đạt 0,62, và thêm giai đoạn 1 vào không được gì thêm. Giai đoạn 1 thất bại nhiều nhất ở chỗ giai đoạn 2 tự thay đổi, lúc khởi động và giai đoạn HRT 144 giờ, điều giai đoạn 1 không thể thấy, và ở giai đoạn pH 5,5, một chế độ mô hình chưa từng gặp. Riêng HPR không mang thông tin chuyển được.",
      within: "Bây giờ tôi loại bỏ hiệu ứng giai đoạn. Trung bình của mỗi giai đoạn được trừ khỏi mọi biến, nên mô hình chỉ còn phải giải thích độ lệch ngày-qua-ngày của metan so với trung bình giai đoạn. Dải tô màu là giả dược: các dòng giai đoạn 1 được xoay vòng bên trong mỗi giai đoạn, 200 lần. Đặc trưng giai đoạn 1 cộng HPR, màu nâu, giải thích khoảng 30 phần trăm các độ lệch này, cao hơn hẳn giả dược, p bằng 0,005. Mức đó ngang với đặc trưng riêng của giai đoạn 2. Quan trọng hơn, đường xanh đậm cho thấy dữ liệu giai đoạn 1 từ một hoặc hai ngày trước bổ sung cho đặc trưng riêng của giai đoạn 2: R2 tăng từ 0,25 lên 0,57 ở trễ 1 và từ 0,07 lên 0,37 ở trễ 2. Cùng ngày thì không thêm gì. Hệ số Ridge cho thấy tín hiệu mang thông tin là tỷ lệ hydro so với CO2 trong khí giai đoạn 1: tỷ lệ CO2 thấp hơn, tức tỷ lệ H2 cao hơn, đi cùng nhiều metan hơn. Vậy trong một điều kiện ổn định, giai đoạn 1 có chứa thông tin thật, tầm ngắn về giai đoạn 2.",
      granger: "Giai đoạn 1 có đi trước giai đoạn 2 về thời gian không? Đây là phép kiểm tra kiểu Granger: metan ngày hôm sau được hồi quy theo hai ngày trước của chính nó, có và không có một tín hiệu giai đoạn 1 lấy một đến năm ngày trước. Trục tung là giá trị p theo thang log; dưới đường nét đứt là có ý nghĩa. Bên trái, không hiệu chỉnh giai đoạn, tỷ lệ H2 giai đoạn 1 có vẻ dẫn trước metan mạnh, theo chiều âm; đó lại là hiệu ứng giai đoạn. Bên phải, có biến giả giai đoạn, tín hiệu đó biến mất, và HPR dẫn trước metan một ngày theo chiều dương: cộng 0,059 lít trên lít mỗi ngày cho mỗi độ lệch chuẩn, p sau hiệu chỉnh Holm 0,026, thêm khoảng một phần trăm phương sai giải thích. Đường chấm xám là đối chứng âm: metan dự đoán hydro ngày hôm sau, điều không thể xảy ra về mặt vật lý trong quá trình nối tiếp một chiều. Nó không có ý nghĩa, nên phép kiểm tra không chỉ bắt xu hướng trôi chung. Ở pilot không phép kiểm tra nào có ý nghĩa.",
      energy: "Cuối cùng, thứ gì thực sự chuyển giữa hai giai đoạn, và nó đáng giá bao nhiêu? Mỗi cột là năng lượng từ cả hai bể trên mỗi lít tổng thể tích bể mỗi ngày, theo nhiệt trị thấp. Khi hạ pH giai đoạn 1 xuống 5,5 ở 60 phần trăm rỉ đường, giai đoạn 1 chuyển đi lượng đường gấp năm lần, từ 0,82 lên 4,0 gam mỗi lít, giai đoạn 2 loại bỏ nhiều COD hơn và sinh thêm 31 phần trăm metan. Vậy sự đánh đổi giữa các giai đoạn là có thật. Nhưng về năng lượng, giai đoạn 1 mất 154 kilojun mỗi ngày từ hydro, còn giai đoạn 2 chỉ thêm 21: giai đoạn 2 bù được 13 phần trăm phần mất, và năng lượng của cả quá trình giảm một nửa. Ở PTN hydro mang phần lớn năng lượng; ở pilot, với bể metan 550 lít, metan mang phần lớn. Đây là một sự kiện duy nhất, trùng với sự cố cấp liệu, nên là giả thuyết cần kiểm chứng.",
      rel: "Bây giờ là mặt thực tế của Q3: với mọi thứ ta đo, sản lượng metan liên quan tới gì, và nên báo cáo thế nào? Mỗi dòng là một tín hiệu; màu xanh là tương quan cả lần chạy, màu đỏ là tương quan trong giai đoạn vận hành. Quy tắc báo cáo đơn giản: đưa cả hai số và nói rõ khi dấu đổi. Chỉ ba quan hệ giữ dấu ở cả hai mức, và cả ba đều là tín hiệu giai đoạn 2: COD removal, dương; ORP, âm, tức bể khử hơn cho nhiều metan hơn; và pH, dương. Mọi tín hiệu đầu ra giai đoạn 1 đều đổi dấu, nên không bao giờ được báo cáo là giai đoạn 1 làm giảm giai đoạn 2 mà không kèm kết quả trong giai đoạn. Quan hệ giai đoạn 1 trực tiếp về mặt vật lý duy nhất là đường đầu ra hôm qua, tức cơ chất được chuyển sang: trong giai đoạn, nhiều đường rời giai đoạn 1 hơn đi cùng nhiều metan hơn ngày hôm sau.",
      fc: "Trong thực tế, ta dự đoán sản lượng metan thế nào? Tôi chạy đánh giá gốc trượt: cuối mỗi ngày từ ngày 30, mỗi mô hình được khớp lại trên các ngày đã biết và dự báo metan trước một, hai và ba ngày, chỉ dùng tín hiệu đã biết vào ngày đó. Cách này cho khoảng 50 dự báo trung thực mỗi tầm qua năm giai đoạn vận hành, thay vì 15 ngày kiểm tra trong một chế độ. Đường xanh két đậm là tập thắng: ba ngày gần nhất của metan cộng các phép đo hằng ngày của giai đoạn 2, pH, ORP và tỷ lệ khí, trong mô hình Ridge. Nó vượt ngày-mai-bằng-hôm-nay 16, 21 và 10 phần trăm. Dải tô màu là khoảng bootstrap của nó, vẫn chứa số không, nên mức lợi đầy hứa hẹn nhưng chưa được chứng minh. Mọi tập thêm tín hiệu giai đoạn 1 đều kém hơn, nhất là ở tầm xa. Ở pilot không gì vượt được persistence.",
      eq: "Đây là mô hình được viết ra để người vận hành dùng được. Bên trái: hệ số trên mỗi độ lệch chuẩn. Trọng số lớn nhất là ba ngày gần nhất của metan, tổng nhỏ hơn một, nên metan có xu hướng quay về mức của nó chứ không tiếp tục một bước nhảy. pH giai đoạn 2 làm metan ngày mai tăng khoảng 0,23 L/L/d mỗi đơn vị pH, còn ORP làm giảm khoảng 0,02 khi dương hơn 10 milivôn: cùng chiều với Q2. Phương trình nằm trong khung. Bên phải: dự báo ngày hôm sau khớp lại mỗi ngày, kèm khoảng 80 phần trăm dựng từ các sai số trước đó của chính mô hình. Khoảng này thực sự phủ 80, 79 và 86 phần trăm số ngày ở tầm một đến ba ngày, cộng trừ khoảng 0,14 L/L/d. Trong thực tế: khớp lại mô hình hằng ngày, báo cáo dự báo kèm khoảng, coi giá trị đo ngoài khoảng là cảnh báo, và dùng persistence khoảng một tuần sau mỗi thay đổi vận hành.",
      q3Ans: "Tóm tắt Q3 trong bốn ý. Thứ nhất, qua các điều kiện vận hành giai đoạn 1 không dự đoán được giai đoạn 2: điểm xáo trộn 0,74 được riêng nhãn giai đoạn đạt bằng, và dữ liệu lệch ngày đạt gần bằng; giữ lại một giai đoạn cho 0,27 so với 0,62 của đặc trưng riêng giai đoạn 2; và dự báo ngày hôm sau chỉ từ giai đoạn 1 thất bại. Thứ hai, quan hệ âm cả lần chạy là nghịch lý Simpson: nó đúng giữa các giai đoạn, còn trong sáu trên bảy giai đoạn quan hệ là dương. Thứ ba, trong một điều kiện ổn định giai đoạn 1 mang một tín hiệu nhỏ nhưng thật: khoảng 30 phần trăm biến động metan ngày-qua-ngày, nó bổ sung cho dữ liệu giai đoạn 2 trước một đến hai ngày, và sản lượng hydro dẫn trước metan một ngày với dấu dương. Thứ tư, liên kết vật lý giữa các điều kiện là cơ chất được chuyển sang: hạ pH giai đoạn 1 đưa lượng đường gấp năm lần sang giai đoạn 2, nhưng chỉ 13 phần trăm năng lượng hydro đã mất được bù bằng metan. Tải đó chỉ được phân tích khoảng hai ngày một lần, điều dẫn tới câu hỏi đặc trưng nào đáng được chú ý nhất.",
      soft: "Các phép đo hằng ngày có thay được phân tích phòng thí nghiệm không? Không ước lượng nào tốt hơn việc dùng lại giá trị phòng thí nghiệm gần nhất, ở PTN với mọi chỉ tiêu và ở pilot với COD. Các liên hệ đứng vững trong từng giai đoạn là ORP giai đoạn 1 và độ đậm nguồn cấp cho hydro, và ORP giai đoạn 2 cho metan.",
      prio: "Danh sách cần chú ý xếp mỗi biến theo mức quan trọng, theo việc liên hệ của nó có giữ được trong từng giai đoạn vận hành hay không, và theo tần suất nó có sẵn. Giá trị COD và đường giữa hai bể là nhóm 1 ở cả hai quy mô: chúng mang mức quan trọng lớn nhất mà chỉ được phân tích khoảng hai ngày một lần. ORP và pH vốn đã được đọc hằng ngày và được xác nhận trong từng giai đoạn, nên thuộc nhóm theo dõi hằng ngày.",
      scale: "Giữa hai quy mô, sự chú ý dành cho tải hữu cơ giữa hai bể và liên hệ âm giữa tỷ lệ H2 giai đoạn 1 và MPR được lặp lại. Thứ tự quan trọng chi tiết thì không.",
      contrib: "Trang này chuyển câu trả lời thành hành động vận hành. Xếp hạng và tác động cho mục tiêu: giữ tỷ lệ H2 giai đoạn 1 trên 40 phần trăm và sugar removal trên 88 phần trăm, giữ ORP giai đoạn 2 dưới âm 515 milivôn. Học máy cho một ước lượng về sản lượng của chính từng giai đoạn, bị giới hạn bởi tần suất phân tích phòng thí nghiệm, và một dự báo metan hằng ngày từ quá khứ của metan và các phép đo pH, ORP, khí hằng ngày của giai đoạn 2, kèm khoảng 80 phần trăm. Phân tích giai đoạn 1 tới giai đoạn 2 cho thấy giai đoạn 1 không dự đoán được giai đoạn 2 qua các điều kiện vận hành, nên mô hình phải huấn luyện lại sau mỗi thay đổi. Trong một điều kiện ổn định, tỷ lệ hay sản lượng hydro giai đoạn 1 tăng là dấu hiệu sớm rằng metan sẽ tăng trong một đến hai ngày tới. Và cần giữ giai đoạn 1 hoạt động tốt: khi nó thất bại, giai đoạn 2 chỉ bù 13 phần trăm năng lượng hydro đã mất.",
      meet: "Mọi phân tích cùng chỉ tới một đại lượng chưa được đo: tải hữu cơ rời giai đoạn 1 và vào giai đoạn 2. Nó xếp hạng cao cho cả hai đầu ra, mô hình của mỗi giai đoạn cần nó, và qua các điều kiện vận hành nó là con đường vật lý từ giai đoạn 1 sang giai đoạn 2: ở pH 5,5, lượng đường tới giai đoạn 2 gấp năm lần. Vì vậy giá trị COD và đường giữa hai bể đáng được chú ý nhất trong mọi đặc trưng được ghi.",
      key: "Năm thông điệp chính, mỗi thông điệp cho một câu hỏi và một cho hành động.",
      next: "Các giả thuyết nên được ghi lại trước lần chạy tới để việc xác nhận khách quan. Quan trọng nhất là H1: khi tải hữu cơ giữa hai bể được đo online, đầu ra giai đoạn 2 có trở nên dự đoán được không?",
      dividers: {
        q1: "Phần một trả lời Q1: đặc trưng nào quan trọng nhất. Tôi so sánh hai phương pháp xếp hạng, phân tích quan hệ xám và SHAP, cho từng giai đoạn và quy mô, và chỉ ra chỗ chúng bất đồng cùng lý do.",
        q2: "Phần hai trả lời Q2: mỗi đặc trưng tác động ra sao. Mức quan trọng không cho biết đặc trưng làm tăng hay giảm sản lượng và bao nhiêu, nên ở đây tôi định lượng tác động theo lít trên lít mỗi ngày và chỉ ra các ngưỡng.",
        ml: "Trước khi sang giai đoạn 2, tôi kiểm tra mô hình tin cậy đến đâu với đầu ra của chính từng giai đoạn. Điều này cho biết mức tin cậy của xếp hạng và tác động, và liệu mô hình có thể ước lượng sản lượng hằng ngày.",
        q3: "Phần ba trả lời Q3, câu hỏi trung tâm: những gì đo được ở giai đoạn 1, gồm đặc trưng và sản lượng hydro, có dự đoán được sản lượng metan của giai đoạn 2 không? Tôi kiểm tra theo ba cách: dự đoán cùng ngày và có trễ bằng năm mô hình, dự báo ngày hôm sau chặt chẽ bằng mô hình chuỗi thời gian, và một loạt kiểm tra xem liên kết là thật hay chỉ phản ánh lịch vận hành chung của hai bể: giả dược, bỏ một giai đoạn, dự đoán trong giai đoạn, kiểm tra kiểu Granger và cân bằng năng lượng.",
        sd: "Phần tiếp theo chuyển các phát hiện thành quyết định về theo dõi: phép đo nào mang nhiều thông tin nhất và phép đo nào đáng được chú ý nhất.",
        p: "Phần cuối tóm tắt ý nghĩa của ba câu trả lời cho việc vận hành hai bể, và những gì cần kiểm tra ở lần chạy tới.",
      },
    },
  },
};

// Decimal commas in Vietnamese labels and table cells.
const fmt = (lang, digits) => (lang === "vi" ? `#,##0.${"0".repeat(digits)}` : `0.${"0".repeat(digits)}`);
const num = (lang, s) => (lang === "vi" ? String(s).replace(/(\d)\.(\d)/g, "$1,$2") : String(s));

// ------------------------------------------------------------------ deck
async function build(lang) {
  const L = TEXT[lang];
  const N = L.notes;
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
      { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 1.4, w: 11.7, h: 2.5, fontSize: 38, bold: true, color: C.background1, valign: "bottom", fontFace: THEME.headFontFace }, text: "" } },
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
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.3, w: 12.1, h: 0.9, fontSize: 28, bold: true, color: C.text2, valign: "middle", fontFace: THEME.headFontFace }, text: "" } },
      ...footer(false),
    ],
    slideNumber: slideNum(false),
  });
  pres.defineSlideMaster({
    title: "Dark", background: { color: C.text2 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.3, w: 12.1, h: 0.9, fontSize: 28, bold: true, color: C.background1, valign: "middle", fontFace: THEME.headFontFace }, text: "" } },
      ...footer(true),
    ],
    slideNumber: slideNum(true),
  });

  const icons = {
    flask: await icon(fa.FaFlask, "FFFFFF"),
    list: await icon(fa.FaListUl, "FFFFFF"),
    link: await icon(fa.FaLink, "FFFFFF"),
    rank: await icon(fa.FaSortAmountDown, "FFFFFF"),
    chart: await icon(fa.FaChartBar, "FFFFFF"),
    forecast: await icon(fa.FaChartLine, "FFFFFF"),
    arrows: await icon(fa.FaExchangeAlt, "FFFFFF"),
    check: await icon(fa.FaCheck, "FFFFFF"),
    times: await icon(fa.FaTimes, "FFFFFF"),
    lab: await icon(fa.FaVial, "FFFFFF"),
    industry: await icon(fa.FaIndustry, "FFFFFF"),
    brain: await icon(fa.FaProjectDiagram, "FFFFFF"),
    equal: await icon(fa.FaEquals, "FFFFFF"),
    line: await icon(fa.FaSlash, "FFFFFF"),
    tree: await icon(fa.FaTree, "FFFFFF"),
    layers: await icon(fa.FaLayerGroup, "FFFFFF"),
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
  const figure = async (slide, file, x, y, w, h, name) => {
    const meta = await sharp(file).metadata();
    const ratio = meta.width / meta.height;
    let iw = w, ih = w / ratio;
    if (ih > h) { ih = h; iw = h * ratio; }
    slide.addImage({ path: file, x: x + (w - iw) / 2, y: y + (h - ih) / 2, w: iw, h: ih, objectName: name, altText: name });
  };
  const pointCards = (slide, points, x, w, y0 = 1.45, hEach = 1.65, gap = 0.2) => points.forEach(([head, body], i) => {
    const y = y0 + i * (hEach + gap);
    card(slide, x, y, w, hEach, "Point " + (i + 1));
    text(slide, head, { x: x + 0.25, y: y + 0.15, w: w - 0.5, h: 0.45, fontSize: 16, bold: true, color: C.accent1 });
    text(slide, body, { x: x + 0.25, y: y + 0.6, w: w - 0.5, h: hEach - 0.7, fontSize: 14 });
  });
  const noteBar = (slide, value, y = 6.05, h = 0.75) => {
    card(slide, 0.6, y, 12.1, h, "Takeaway");
    text(slide, value, { x: 0.85, y, w: 11.6, h, fontSize: 14, valign: "middle", color: C.text2 });
  };
  const S = L.sections;
  const sec = (i) => { pres.addSection({ title: S[i] }); return S[i]; };
  const divider = (i, body, notes) => {
    const s = pres.addSlide({ masterName: "Section", sectionTitle: S[i] });
    s.addText(S[i], { placeholder: "title" });
    s.addText(body, { placeholder: "body" });
    s.addNotes(notes);
  };
  const content = (sectionTitle, title, notes) => {
    const s = pres.addSlide({ masterName: "Content", sectionTitle });
    s.addText(title, { placeholder: "title" });
    if (notes) s.addNotes(notes);
    return s;
  };
  const th = (t, extra = {}) => ({ text: t, options: { bold: true, color: HEX.lt1, fill: { color: HEX.dk2 }, align: "center", valign: "middle", ...extra } });
  const td = (t, extra = {}) => ({ text: num(lang, t), options: { color: HEX.dk1, valign: "middle", ...extra } });
  const tableOpts = (x, y, w, colW, fontSize = 12, rowH = 0.32) => ({
    x, y, w, colW, fontSize, fontFace: THEME.bodyFontFace, rowH, margin: 0.04,
    border: { type: "solid", pt: 0.5, color: "D9E2E1" },
  });
  const zebra = (rows) => rows.map((row, i) => row.map((c) => ({ ...c, options: { ...c.options, fill: { color: i % 2 ? "FFFFFF" : HEX.lt2 } } })));
  const twoFigures = async (sectionTitle, title, notes, a, b, note, figH = 4.55, noteY = 6.0, noteH = 0.85) => {
    const s = content(sectionTitle, title, notes);
    await figure(s, a[0], 0.5, 1.35, 6.1, figH, a[1]);
    await figure(s, b[0], 6.75, 1.35, 6.1, figH, b[1]);
    noteBar(s, note, noteY, noteH);
    return s;
  };

  // ---------------- Introduction
  let sectionTitle = sec(0);
  let s = pres.addSlide({ masterName: "Title", sectionTitle });
  s.addText(L.title, { placeholder: "title" });
  s.addText(`${L.subtitle}\n${L.date}`, { placeholder: "body" });
  s.addNotes(N.title);

  s = content(sectionTitle, L.motivTitle, N.motiv);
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
  [icons.flask, icons.list, icons.link].forEach((img, i) => {
    const [head, body] = L.problems[i];
    const x = 0.6 + i * 4.1;
    card(s, x, 3.45, 3.85, 3.2, "Problem card " + (i + 1));
    circleIcon(s, img, x + 0.3, 3.7, 0.7, C.accent1, "Problem " + (i + 1));
    text(s, head, { x: x + 0.3, y: 4.55, w: 3.3, h: 0.75, fontSize: 18, bold: true, color: C.text2, valign: "bottom" });
    text(s, body, { x: x + 0.3, y: 5.4, w: 3.3, h: 1.2, fontSize: 14 });
  });

  s = content(sectionTitle, L.rqTitle, N.rq);
  L.rq.forEach(([q, body], i) => {
    const x = 0.6 + (i % 2) * 6.15, y = 1.6 + Math.floor(i / 2) * 2.6;
    card(s, x, y, 5.95, 2.35, "Question card " + q, i === 2 ? C.text2 : C.background2);
    const fill = i === 3 ? C.accent2 : C.accent1;
    s.addShape(pres.shapes.OVAL, { x: x + 0.3, y: y + 0.3, w: 0.85, h: 0.85, fill: { color: fill }, line: { color: fill }, objectName: q + " badge" });
    text(s, q, { x: x + 0.3, y: y + 0.3, w: 0.85, h: 0.85, align: "center", valign: "middle", fontSize: 20, bold: true, color: C.background1 });
    text(s, body, { x: x + 1.45, y: y + 0.3, w: 4.2, h: 1.8, fontSize: 17, valign: "middle", color: i === 2 ? C.background1 : C.text2 });
  });

  // ---------------- Data and method
  sectionTitle = sec(1);
  s = content(sectionTitle, L.dataTitle, N.data);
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

  s = content(sectionTitle, L.featTitle, N.feat);
  {
    const mark = (v) => td(v ? "✓" : "", { align: "center", bold: true, color: HEX.accent1 });
    const rows = FEATURES.map(([name, kind, unit, src, ...cols]) => [
      td(name, { bold: true }), td(L.kind[kind], { color: kind === "D" ? HEX.accent6 : HEX.dk1 }), td(unit, { align: "center" }), td(L.source[src]), ...cols.map(mark),
    ]);
    const counts = [0, 1, 2, 3].map((k) => FEATURES.reduce((a, r) => a + r[4 + k], 0));
    const body = zebra(rows);
    body.push([td(L.featCount, { bold: true }), td(""), td(""), td(""), ...counts.map((c) => td(String(c), { align: "center", bold: true }))]);
    s.addTable([L.featHead.map((h) => th(h)), ...body], tableOpts(0.6, 1.35, 12.1, [2.1, 1.6, 1.0, 3.0, 1.1, 1.1, 1.1, 1.1], 12, 0.33));
    text(s, L.featNote, { x: 0.6, y: 6.25, w: 12.1, h: 0.6, fontSize: 13, italic: true, color: C.accent6, valign: "middle" });
  }

  const statTable = (rows, x, y, head) => {
    text(s, head, { x, y, w: 5.95, h: 0.4, fontSize: 16, bold: true, color: C.accent1, valign: "middle" });
    const body = zebra(rows.map(([a, b, c, d, e]) => [td(a, { bold: true }), td(b, { align: "center" }), td(c, { align: "right" }), td(d, { align: "right" }), td(e, { align: "right" })]));
    s.addTable([L.statHead.map((h) => th(h)), ...body], tableOpts(x, y + 0.45, 5.95, [1.85, 1.15, 1.35, 0.85, 0.75], 12, 0.36));
  };
  s = content(sectionTitle, L.statTitleLab, N.statLab);
  statTable(STATS.labS1, 0.6, 1.35, L.statS1);
  statTable(STATS.labS2, 6.75, 1.35, L.statS2);
  text(s, L.statNote, { x: 0.6, y: 6.3, w: 12.1, h: 0.55, fontSize: 13, italic: true, color: C.accent6, valign: "middle" });
  s = content(sectionTitle, L.statTitlePilot, N.statPilot);
  statTable(STATS.pilotS1, 0.6, 1.35, L.statPS1);
  statTable(STATS.pilotS2, 6.75, 1.35, L.statPS2);
  text(s, L.statNote, { x: 0.6, y: 6.3, w: 12.1, h: 0.55, fontSize: 13, italic: true, color: C.accent6, valign: "middle" });

  s = content(sectionTitle, L.methodTitle, N.method);
  [icons.rank, icons.chart, icons.arrows, icons.forecast].forEach((img, i) => {
    const [head, body] = L.steps[i];
    const x = 0.6 + i * 3.1;
    card(s, x, 1.6, 2.85, 4.45, "Step card " + (i + 1));
    circleIcon(s, img, x + 0.3, 1.85, 0.8, i >= 2 ? C.accent2 : C.accent1, head);
    text(s, String(i + 1), { x: x + 2.0, y: 1.85, w: 0.6, h: 0.8, fontSize: 36, bold: true, color: C.accent4, align: "right", fontFace: THEME.headFontFace });
    text(s, head, { x: x + 0.3, y: 2.8, w: 2.3, h: 0.9, fontSize: 17, bold: true, color: C.text2, valign: "bottom" });
    text(s, body, { x: x + 0.3, y: 3.85, w: 2.3, h: 2.1, fontSize: 14 });
    if (i < 3) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + 2.88, y: 3.6, w: 0.2, h: 0.3, fill: { color: C.accent4 }, line: { color: C.accent4 }, objectName: "Step arrow " + (i + 1) });
  });
  text(s, L.methodNote, { x: 0.6, y: 6.3, w: 12.1, h: 0.4, fontSize: 13, italic: true, color: C.accent6 });

  // ---------------- Q1 ranking
  sectionTitle = sec(2);
  divider(2, L.q1Divider, N.dividers.q1);
  s = content(sectionTitle, L.r1Title, N.r1);
  await figure(s, FA("lab", "1st", "gra_vs_shap.png"), 0.5, 1.4, 8.0, 5.4, "GRA vs SHAP, lab stage 1");
  pointCards(s, L.r1Points, 8.7, 4.0);
  s = content(sectionTitle, L.r2Title, N.r2);
  await figure(s, FA("lab", "2nd", "gra_vs_shap.png"), 0.5, 1.4, 8.0, 5.4, "GRA vs SHAP, lab stage 2");
  pointCards(s, L.r2Points, 8.7, 4.0);
  await twoFigures(sectionTitle, L.pilotRankTitle, N.pilotRank,
    [FA("pilot", "1st", "gra_vs_shap.png"), "GRA vs SHAP, pilot stage 1"], [FA("pilot", "2nd", "gra_vs_shap.png"), "GRA vs SHAP, pilot stage 2"], L.pilotRankNote);
  s = content(sectionTitle, L.agreeTitle, N.agree);
  s.addChart(pres.charts.BAR, [{ name: L.agreeChart, labels: L.agreeCats, values: [0.40, -0.13, -0.02, 0.17] }],
    { ...chartBase(L.agreeChart), x: 0.6, y: 1.45, w: 6.4, h: 5.2, barDir: "col", barGapWidthPct: 60, chartColors: [HEX.accent4],
      valAxisMinVal: -1, valAxisMaxVal: 1, valAxisLabelFormatCode: fmt(lang, 1), dataLabelFormatCode: fmt(lang, 2),
      showLegend: false, objectName: "GRA-SHAP agreement chart", altText: L.agreeChart });
  pointCards(s, L.agreePoints, 7.35, 5.35, 1.45, 1.6, 0.2);

  // ---------------- Q2 effects
  sectionTitle = sec(3);
  divider(3, L.q2Divider, N.dividers.q2);
  s = content(sectionTitle, L.effTitle, N.eff);
  {
    const rows = EFFECTS.map(([stage, feat, eff, key]) => [
      td(stage, { bold: true }), td(feat), td(eff, { align: "center", bold: true, color: eff.startsWith("−") ? HEX.accent5 : HEX.accent1 }), td(L.shape[key]),
    ]);
    s.addTable([L.effHead.map((h) => th(h)), ...zebra(rows)], tableOpts(0.6, 1.4, 12.1, [2.4, 2.1, 2.4, 5.2], 14, 0.44));
    text(s, L.effNote, { x: 0.6, y: 6.15, w: 12.1, h: 0.65, fontSize: 13, italic: true, color: C.accent6, valign: "middle" });
  }
  s = content(sectionTitle, L.dep1Title, N.dep1);
  await figure(s, FA("lab", "1st", "shap_dependence.png"), 0.5, 1.4, 12.3, 4.3, "SHAP dependence, lab stage 1");
  noteBar(s, L.dep1Note, 5.85, 0.95);
  s = content(sectionTitle, L.dep2Title, N.dep2);
  await figure(s, FA("lab", "2nd", "shap_dependence.png"), 0.5, 1.4, 12.3, 4.3, "SHAP dependence, lab stage 2");
  noteBar(s, L.dep2Note, 5.85, 0.95);
  await twoFigures(sectionTitle, L.beeTitle, N.bee,
    [FA("lab", "1st", "shap_beeswarm.png"), "SHAP beeswarm, lab stage 1"], [FA("lab", "2nd", "shap_beeswarm.png"), "SHAP beeswarm, lab stage 2"], L.beeNote);
  s = content(sectionTitle, L.deltaTitle, N.delta);
  s.addChart(pres.charts.BAR, [
    { name: L.deltaNames[0], labels: L.deltaCats, values: [0.74, -0.06, 0.80] },
    { name: L.deltaNames[1], labels: L.deltaCats, values: [-0.05, 0.33, 0.03] },
    { name: L.deltaNames[2], labels: L.deltaCats, values: [0.70, 0.28, 0.79] },
  ], { ...chartBase(L.deltaChart), x: 0.6, y: 1.45, w: 6.6, h: 5.2, barDir: "col", barGapWidthPct: 60, chartColors: SERIES,
       valAxisMinVal: -0.2, valAxisMaxVal: 1, valAxisLabelFormatCode: fmt(lang, 1), dataLabelFormatCode: fmt(lang, 2),
       showLegend: true, legendPos: "b", objectName: "Level vs delta chart", altText: L.deltaChart });
  pointCards(s, L.deltaPoints, 7.55, 5.15, 1.45, 1.6, 0.2);
  s = content(sectionTitle, L.opTitle, N.op);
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

  // ---------------- Each stage's own output
  sectionTitle = sec(4);
  divider(4, L.mlDivider, N.dividers.ml);
  s = content(sectionTitle, L.testTitle, N.test);
  {
    const best = (arr, low) => arr.indexOf(low ? Math.min(...arr) : Math.max(...arr));
    const b = { r1: best(TEST.s1.r2), m1: best(TEST.s1.mse, true), a1: best(TEST.s1.mae, true), r2: best(TEST.s2.r2), m2: best(TEST.s2.mse, true), a2: best(TEST.s2.mae, true) };
    const cell = (v, d, isBest) => td(v.toFixed(d), { align: "right", bold: isBest, color: isBest ? HEX.accent1 : HEX.dk1 });
    const rows = MODELS.map((m, i) => [td(m, { bold: true }),
      cell(TEST.s1.r2[i], 2, b.r1 === i), cell(TEST.s1.mse[i], 2, b.m1 === i), cell(TEST.s1.mae[i], 2, b.a1 === i),
      cell(TEST.s2.r2[i], 2, b.r2 === i), cell(TEST.s2.mse[i], 4, b.m2 === i), cell(TEST.s2.mae[i], 3, b.a2 === i)]);
    s.addTable([L.testHead.map((h) => th(h)), ...zebra(rows)], tableOpts(0.6, 1.5, 7.2, [1.2, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0], 14, 0.5));
    await figure(s, FA("lab", "2nd", "KNN_predicted_vs_measured.png"), 8.1, 1.4, 4.6, 4.5, "KNN predicted vs measured, lab stage 2");
    noteBar(s, L.testNote, 6.05, 0.75);
  }
  s = content(sectionTitle, L.cvTitle, N.cv);
  await figure(s, FA("lab", "1st", "cross_validation.png"), 0.5, 1.35, 6.1, 3.8, "Cross-validation, lab stage 1");
  await figure(s, FA("lab", "2nd", "cross_validation.png"), 6.75, 1.35, 6.1, 3.8, "Cross-validation, lab stage 2");
  L.cvPoints.forEach(([head, body], i) => {
    const x = 0.6 + i * 6.15;
    card(s, x, 5.3, 5.95, 0.7, "CV point " + (i + 1));
    text(s, head, { x: x + 0.25, y: 5.3, w: 1.6, h: 0.7, fontSize: 16, bold: true, color: C.accent1, valign: "middle" });
    text(s, num(lang, body), { x: x + 1.9, y: 5.3, w: 3.9, h: 0.7, fontSize: 14, valign: "middle" });
  });
  text(s, L.cvNote, { x: 0.6, y: 6.15, w: 12.1, h: 0.65, fontSize: 13, italic: true, color: C.accent6, valign: "middle" });
  s = content(sectionTitle, L.cvAllTitle, N.cvAll);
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
  await twoFigures(sectionTitle, L.prefixTitle, N.prefix,
    [FA("lab", "1st", "r2_vs_feature_count.png"), "R² vs number of features, lab stage 1"], [FA("lab", "2nd", "r2_vs_feature_count.png"), "R² vs number of features, lab stage 2"],
    L.prefixPoints, 4.4, 5.9, 0.95);

  // Forecast 1–2 days ahead from the top-ranked features: which day matters
  s = content(sectionTitle, L.dayTitle, N.day);
  {
    const good = (v) => v.startsWith("+") && v !== "+0";
    const rows = L.dayRows.map(([a, ...v]) => [td(a, { bold: true }), ...v.map((x) => td(x, { align: "right", bold: good(x), color: good(x) ? HEX.accent1 : x.startsWith("−") ? HEX.accent5 : HEX.dk1 }))]);
    s.addTable([L.dayHead.map((h) => th(h)), ...zebra(rows)], tableOpts(0.6, 1.4, 7.7, [3.3, 1.1, 1.1, 1.1, 1.1], 14, 0.46));
    text(s, L.dayNote, { x: 0.6, y: 5.75, w: 7.7, h: 1.0, fontSize: 12, italic: true, color: C.accent6 });
  }
  pointCards(s, L.dayPoints, 8.6, 4.1, 1.4, 1.65, 0.2);
  s = content(sectionTitle, L.hprDayTitle, N.hprDay);
  await figure(s, RF("lab_scale/1st_stage/day_importance.png"), 0.5, 1.35, 12.3, 4.4, "Which day of the top features helps forecast HPR, lab");
  noteBar(s, L.hprDayNote, 5.95, 0.9);
  s = content(sectionTitle, L.mprDayTitle, N.mprDay);
  await figure(s, RF("lab_scale/2nd_stage/lagged_correlation.png"), 0.35, 1.4, 8.9, 5.3, "Lagged correlation of the top features with MPR, lab");
  pointCards(s, L.mprDayPoints, 9.4, 3.4, 1.45, 1.65, 0.2);

  // ---------------- Q3 stage 1 -> stage 2
  sectionTitle = sec(5);
  divider(5, L.q3Divider, N.dividers.q3);
  await twoFigures(sectionTitle, L.corrTitle, N.corr,
    [CS("lab", "cross_stage_correlation.png"), "Stage-1 signals vs MPR by lag, lab"], [CS("pilot", "cross_stage_correlation.png"), "Stage-1 signals vs MPR by lag, pilot"], L.corrNote, 4.4, 5.9, 0.95);
  s = content(sectionTitle, L.lagTitle, N.lag);
  await figure(s, CS("lab", "cross_stage_r2_by_lag.png"), 0.5, 1.4, 8.1, 5.4, "R² by lag, lab");
  pointCards(s, L.lagPoints, 8.8, 3.9, 1.45, 1.65, 0.2);
  s = content(sectionTitle, L.shapS1Title, N.shapS1);
  await figure(s, CS("lab", "cross_stage_shap.png"), 0.5, 1.4, 7.6, 5.4, "SHAP of stage-1 inputs on MPR, lab");
  pointCards(s, L.shapS1Points, 8.4, 4.3, 1.45, 1.65, 0.2);

  s = content(sectionTitle, L.tsDesignTitle, N.tsDesign);
  L.tsSteps.forEach(([head, body], i) => {
    const y = 1.45 + i * 1.12;
    const dark = i === 0;
    card(s, 0.6, y, 6.4, 0.98, "Design step " + (i + 1), dark ? C.text2 : C.background2);
    text(s, head, { x: 0.85, y, w: 1.7, h: 0.98, fontSize: 16, bold: true, valign: "middle", color: dark ? C.accent2 : C.accent1 });
    text(s, body, { x: 2.6, y, w: 4.25, h: 0.98, fontSize: 14, valign: "middle", color: dark ? C.background1 : C.text1 });
  });
  await figure(s, CT("development_mpr_acf.png"), 7.2, 1.4, 5.5, 3.6, "MPR autocorrelation");
  text(s, L.acfNote, { x: 7.2, y: 5.2, w: 5.5, h: 0.9, fontSize: 14, italic: true, color: C.text2 });

  s = content(sectionTitle, L.tsModelTitle, N.tsModel);
  [icons.equal, icons.line, icons.tree, icons.layers].forEach((img, i) => {
    const [head, body] = L.tsModels[i];
    const x = 0.6 + (i % 2) * 6.15, y = 1.45 + Math.floor(i / 2) * 2.7;
    card(s, x, y, 5.95, 2.5, "Model card " + (i + 1), i === 1 ? C.text2 : C.background2);
    circleIcon(s, img, x + 0.3, y + 0.3, 0.7, i === 1 ? C.accent2 : C.accent1, head);
    text(s, head, { x: x + 1.2, y: y + 0.3, w: 4.5, h: 0.7, fontSize: 19, bold: true, valign: "middle", color: i === 1 ? C.background1 : C.text2 });
    text(s, body, { x: x + 0.3, y: y + 1.1, w: 5.4, h: 1.3, fontSize: 14, color: i === 1 ? C.background1 : C.text1 });
  });

  s = content(sectionTitle, L.tsSelTitle, N.tsSel);
  {
    const rows = L.cfgs.map(([a, b, c], i) => [td(a, { bold: true, color: i < 3 ? HEX.accent5 : HEX.dk1 }), td(b), td(c)]);
    s.addTable([L.cfgHead.map((h) => th(h)), ...zebra(rows)], tableOpts(0.6, 1.4, 7.6, [2.6, 2.4, 2.6], 12, 0.5));
    card(s, 8.5, 1.4, 4.2, 4.15, "Selection procedure", C.text2);
    text(s, L.selSteps.map((t, k) => ({ text: t, options: { bullet: { type: "number" }, breakLine: k < L.selSteps.length - 1 } })),
      { x: 8.75, y: 1.6, w: 3.75, h: 3.8, fontSize: 14, color: C.background1, paraSpaceAfter: 12 });
  }

  s = content(sectionTitle, L.tsResTitle, N.tsRes);
  {
    const rows = FORECAST.map(([key, model, h, d, inputs, val, test, r2, skill], i) => {
      const s1 = i < 3, best = key === "stage2_hpr", sel = key === "persistence";
      const color = s1 ? HEX.accent5 : best ? HEX.accent1 : HEX.dk1;
      return [td(L.cfgLabel[key], { bold: true, color }), td(model, { align: "center" }), td(String(h), { align: "center" }), td(String(d), { align: "center" }),
        td(String(inputs), { align: "center" }), td(val, { align: "right", bold: sel }), td(test, { align: "right", bold: best, color }), td(r2, { align: "right", bold: best || s1, color }), td(skill, { align: "right", color })];
    });
    s.addTable([L.resHead.map((h) => th(h)), ...zebra(rows)], tableOpts(0.6, 1.35, 12.1, [2.9, 1.0, 0.6, 0.6, 1.1, 1.45, 1.45, 1.4, 1.6], 13, 0.4));
    text(s, L.resNote, { x: 0.6, y: 6.05, w: 12.1, h: 0.75, fontSize: 13, italic: true, color: C.accent6, valign: "middle" });
  }

  s = content(sectionTitle, L.coefTitle, N.coef);
  {
    const labels = COEF.map((c) => c[0]).reverse();
    const vals = COEF.map((c) => c[1]).reverse();
    const zeroBlank = lang === "vi" ? "#,##0.000;-#,##0.000;;" : "0.000;-0.000;;";
    s.addChart(pres.charts.BAR, [
      { name: L.coefSeries[0], labels, values: vals.map((v) => (v > 0 ? v : 0)) },
      { name: L.coefSeries[1], labels, values: vals.map((v) => (v < 0 ? v : 0)) },
    ], { ...chartBase(L.coefChart), x: 0.6, y: 1.45, w: 6.9, h: 5.2, barDir: "bar", barGrouping: "stacked", barGapWidthPct: 40,
         chartColors: [HEX.accent1, HEX.accent5], dataLabelPosition: "inEnd", dataLabelColor: HEX.lt1, catAxisLabelPos: "low",
         valAxisLabelFormatCode: fmt(lang, 2), dataLabelFormatCode: zeroBlank, showLegend: true, legendPos: "b",
         objectName: "Ridge coefficient chart", altText: L.coefChart });
  }
  pointCards(s, L.coefPoints, 7.85, 4.85, 1.45, 1.6, 0.2);

  await twoFigures(sectionTitle, L.benefitTitle, N.benefit,
    [CT("upstream_benefit_uncertainty.png"), "Upstream benefit with intervals"], [CT("delay_validation_mse.png"), "Validation MSE by upstream delay"], L.benefitNote, 4.45, 5.9, 0.95);
  await twoFigures(sectionTitle, L.timelineTitle, N.timeline,
    [CT("timeline_stage2_both.png"), "Forecast timeline, stage 2 with upstream inputs"], [CT("selected_forecast_timeline.png"), "Validation-selected forecast"], L.timelineNote, 4.45, 5.9, 0.95);

  // Is the link real, or a shared operating schedule?
  s = content(sectionTitle, L.simpTitle, N.simp);
  await figure(s, CS("lab", "period_relation.png"), 0.5, 1.3, 12.3, 4.5, "Stage-1 HPR and H2 content vs MPR by operating period, lab");
  noteBar(s, L.simpNote, 5.95, 0.9);
  s = content(sectionTitle, L.placeboTitle, N.placebo);
  await figure(s, CS("lab", "placebo_shift.png"), 0.5, 1.4, 7.9, 5.3, "Placebo shift test, lab");
  pointCards(s, L.placeboPoints, 8.6, 4.1, 1.45, 1.65, 0.2);
  s = content(sectionTitle, L.holdTitle, N.hold);
  await figure(s, CS("lab", "period_holdout.png"), 0.5, 1.3, 12.3, 4.5, "Leave-one-period-out MAE, lab");
  noteBar(s, L.holdNote, 5.95, 0.9);
  s = content(sectionTitle, L.withinTitle, N.within);
  await figure(s, CS("lab", "within_period_r2.png"), 0.5, 1.4, 7.9, 5.3, "Within-period R2 by lag, lab");
  pointCards(s, L.withinPoints, 8.6, 4.1, 1.45, 1.65, 0.2);
  s = content(sectionTitle, L.grangerTitle, N.granger);
  await figure(s, CS("lab", "granger_tests.png"), 0.5, 1.3, 12.3, 4.5, "Granger-type tests, lab");
  noteBar(s, L.grangerNote, 5.95, 0.9);
  s = content(sectionTitle, L.energyTitle, N.energy);
  await figure(s, CS("lab", "energy_by_period.png"), 0.5, 1.4, 7.9, 5.3, "Energy from both stages per operating period, lab");
  pointCards(s, L.energyPoints, 8.6, 4.1, 1.45, 1.65, 0.2);

  s = content(sectionTitle, L.relTitle, N.rel);
  await figure(s, SP("mpr_relationship.png"), 0.5, 1.35, 7.9, 5.4, "Relationship of every signal with MPR, lab");
  pointCards(s, L.relPoints, 8.6, 4.1, 1.45, 1.65, 0.2);
  s = content(sectionTitle, L.fcTitle, N.fc);
  await figure(s, SP("forecast_skill.png"), 0.5, 1.4, 7.9, 5.3, "Rolling-origin forecast skill by horizon, lab");
  pointCards(s, L.fcPoints, 8.6, 4.1, 1.45, 1.65, 0.2);
  await twoFigures(sectionTitle, L.eqTitle, N.eq,
    [SP("forecast_equation.png"), "Next-day MPR equation coefficients, lab"], [SP("forecast_timeline.png"), "Next-day MPR forecast with 80 % interval, lab"], L.eqNote, 4.3, 5.8, 1.05);

  s = pres.addSlide({ masterName: "Dark", sectionTitle });
  s.addText(L.q3AnsTitle, { placeholder: "title" });
  L.q3Ans.forEach(([head, body], i) => {
    const x = 0.6 + (i % 2) * 6.15, y = 1.5 + Math.floor(i / 2) * 2.65;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 5.95, h: 2.45, rectRadius: 0.08, fill: { color: "174B58" }, line: { color: "174B58" }, objectName: "Answer card " + (i + 1) });
    text(s, head, { x: x + 0.3, y: y + 0.25, w: 5.35, h: 0.5, fontSize: 19, bold: true, color: i === 3 ? C.accent2 : C.background2 });
    text(s, body, { x: x + 0.3, y: y + 0.8, w: 5.35, h: 1.55, fontSize: 14, color: C.background1 });
  });
  s.addNotes(N.q3Ans);

  // ---------------- Feature focus
  sectionTitle = sec(6);
  divider(6, L.sdDivider, N.dividers.sd);
  s = content(sectionTitle, L.softTitle, N.soft);
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 1.55, w: 4.9, h: 5.1, rectRadius: 0.08, fill: { color: C.text2 }, line: { color: C.text2 }, objectName: "Estimate stat card" });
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

  s = content(sectionTitle, L.prioTitle, N.prio);
  const pFill = [C.accent1, C.accent2, C.accent4, C.accent6];
  L.prio.forEach(([n, head, body, tag], i) => {
    const y = 1.5 + i * 1.3;
    const dark = i === 0;
    card(s, 0.6, y, 12.1, 1.15, "Focus row " + n, dark ? C.text2 : C.background2);
    s.addShape(pres.shapes.OVAL, { x: 0.85, y: y + 0.17, w: 0.8, h: 0.8, fill: { color: pFill[i] }, line: { color: pFill[i] }, objectName: "Focus badge " + n });
    text(s, n, { x: 0.85, y: y + 0.17, w: 0.8, h: 0.8, align: "center", valign: "middle", fontSize: 22, bold: true, color: C.background1 });
    text(s, head, { x: 1.95, y, w: 2.3, h: 1.15, fontSize: 18, bold: true, valign: "middle", color: dark ? C.background1 : C.text2 });
    text(s, body, { x: 4.3, y, w: 5.55, h: 1.15, fontSize: 14, valign: "middle", color: dark ? C.background1 : C.text1 });
    text(s, tag, { x: 9.95, y, w: 2.55, h: 1.15, fontSize: 13, italic: true, valign: "middle", align: "right", color: dark ? C.accent2 : C.accent6 });
  });

  s = content(sectionTitle, L.scaleTitle, N.scale);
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
  sectionTitle = sec(7);
  divider(7, L.pDivider, N.dividers.p);
  s = content(sectionTitle, L.contribTitle, N.contrib);
  [icons.rank, icons.brain, icons.arrows].forEach((img, i) => {
    const [head, sub, items] = L.contrib[i];
    const x = 0.6 + i * 4.1;
    card(s, x, 1.45, 3.85, 5.25, "Contribution " + (i + 1));
    circleIcon(s, img, x + 0.3, 1.7, 0.75, i === 2 ? C.accent2 : C.accent1, head);
    text(s, head, { x: x + 1.2, y: 1.7, w: 2.5, h: 0.75, fontSize: 19, bold: true, color: C.text2, valign: "middle" });
    text(s, sub, { x: x + 0.3, y: 2.6, w: 3.3, h: 0.7, fontSize: 15, italic: true, color: C.accent1, valign: "middle" });
    text(s, items.map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < items.length - 1 } })),
      { x: x + 0.3, y: 3.4, w: 3.3, h: 3.1, fontSize: 15, paraSpaceAfter: 10 });
  });

  s = content(sectionTitle, L.meetTitle, N.meet);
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
    [icons.rank, icons.brain, icons.arrows].forEach((img, i) => {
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
    text(s, k, { x: 1.6, y, w: 11.1, h: 0.9, fontSize: 17, valign: "middle", color: C.background1, bold: i === 4 });
  });
  s.addNotes(N.key);

  s = content(sectionTitle, L.nextTitle, N.next);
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
