// Builds the project presentation in English and Vietnamese.
//   NODE_PATH=<folder with pptxgenjs, react-icons, react, react-dom, sharp> \
//   PPTX_SKILL=<pptx skill folder> node presentation/build_deck.js
// Numbers come from results/ (see ANALYSIS_REPORT.md); both decks share them.

const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const { applyTheme } = require(path.join(process.env.PPTX_SKILL, "scripts/apply_theme.js"));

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
// Fixed series colours: level / Feature = teal, delta / UseFeature = amber, both = navy.
const SERIES = [HEX.accent1, HEX.accent2, HEX.dk2];

async function icon(Component, color) {
  const svg = ReactDOMServer.renderToStaticMarkup(
    React.createElement(Component, { color: "#" + color, size: 256 })
  );
  const png = await sharp(Buffer.from(svg)).resize(256, 256).png().toBuffer();
  return "image/png;base64," + png.toString("base64");
}

// ------------------------------------------------------------------ text
const TEXT = {
  en: {
    file: "Hydrogen_Project_EN.pptx",
    footer: "Hydrogen and methane production analysis",
    title: "Hydrogen and methane production: feature analysis and sensor design",
    subtitle: "Two-stage anaerobic digestion (H₂ → CH₄) · lab scale 2 L + 2 L and pilot scale 60 L + 550 L",
    date: "December 2026",
    sections: ["Introduction", "Method", "Part 1 · Feature analysis", "Part 2 · Sensor design", "Part 3 · Next-day forecast", "Conclusion"],
    motivTitle: "Why this study",
    flow: ["Feed\n(molasses)", "Stage 1\nH₂ reactor", "Stage 2\nCH₄ reactor", "Effluent"],
    gas: ["H₂ (HPR)", "CH₄ (MPR)"],
    problems: [
      ["Slow, sparse lab assays", "COD and sugar were measured on only 35 of 81 lab days; the organic load between the stages is unknown on most days."],
      ["Many recorded variables", "Gas content, pH, ORP, assays and their daily changes: which of them actually explain production?"],
      ["Next run needs a plan", "A new sensor and operating values must be chosen before the run, so a later confirmation stays unbiased."],
    ],
    rqTitle: "Four research questions",
    rq: [
      ["Q1", "Which inputs explain hydrogen (HPR) and methane (MPR) production? Are the Feature and UseFeature groups both needed?"],
      ["Q2", "What do daily-change (Δ) values contribute compared with level values?"],
      ["Q3", "Which signals and operating values go with high production, and which sensor should be integrated first?"],
      ["Q4", "Does stage-1 information improve the next-day methane forecast?"],
    ],
    dataTitle: "Two runs, one workbook",
    scales: [
      ["Lab scale · 2 L + 2 L", [["81", "days"], ["35", "lab-assay days"], ["7", "operating periods"]]],
      ["Pilot scale · 60 L + 550 L", [["29", "days (official run)"], ["15", "lab-assay days"], ["3", "operating periods"]]],
    ],
    dataNote: "Missing cells are filled as in the example paper (Wang et al., 2024): linear interpolation within each run. Recorded values and operator remarks are used as they are.",
    methodTitle: "Analysis pipeline",
    steps: [
      ["Preprocessing", "Within-run linear interpolation of empty cells; 79 lab and 29 pilot days per stage"],
      ["Feature analysis", "GRA on training rows, SHAP, five models (SVM, DT, RF, XGBoost, KNN); repeated and time-ordered cross-validation"],
      ["Sensor design", "Soft-sensor test, within-period associations, operating-change effects, GRA + SHAP sensor priority"],
      ["Next-day forecast", "Stage 1 → stage 2 MPR on day t+1; forward validation, 15 untouched test days"],
    ],
    methodNote: "One command: python -m hydrogen_gra.pipeline · results, CSVs and charts in results/",
    p1Divider: "Which inputs explain production?",
    setTitle: "UseFeature repeats Feature's information",
    dupHead: "Exact re-encodings found (|r| > 0.999)",
    dups: [["ΔpH2_normalization", "= (pH − reference) × 100"], ["Sugar removal %", "= 100 − residual sugar %"], ["COD removal %", "= 100 − residual COD %"]],
    setFinding: "Decision: one Combined set (the union without duplicates). It scores like Feature and clearly beats UseFeature.",
    setChart: "Best cross-validated R² (10 × 5-fold), lab",
    setNames: ["Feature", "UseFeature", "Combined"],
    stageCats: ["Stage 1 · HPR", "Stage 2 · MPR"],
    deltaTitle: "Daily changes add no independent information",
    deltaChart: "Best cross-validated R², lab",
    deltaNames: ["Level", "Delta (Δ)", "Level + Delta"],
    deltaCats: ["S1 production", "S1 daily change", "S2 production"],
    deltaPoints: [
      ["Level explains level", "Level inputs give R² 0.74 (S1) and 0.80 (S2); adding Δ inputs gives no gain."],
      ["Δ alone ≈ 0", "Δ inputs predict production at R² ≈ 0 and get only 7–10 % of SHAP importance."],
      ["Only the formula part", "Δ inputs predict the daily HPR change (R² 0.33) only through ΔH₂ (r = 0.75), a factor of HPR itself."],
    ],
    deltaWhy: "A daily difference keeps two days of noise and loses the slowly changing reactor state that production follows.",
    shapTitle: "Which inputs matter most",
    shapS1: "Stage 1 · mean |SHAP| for HPR (L/L/d)",
    shapS2: "Stage 2 · mean |SHAP| for MPR (L/L/d)",
    shap1: ["H₂ content", "Sugar removal", "CO₂ content", "COD removal", "ΔORP"],
    shap2: ["ORP", "COD removal", "ΔORP", "H₂ content", "pH"],
    shapNote: "H₂ content is partly the production formula (HPR = gas flow × H₂ share). Deng GRA ignores sign and ranks ORP last, so GRA alone is not used for decisions.",
    p2Divider: "From important signals to the sensor to install",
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
    fcTitle: "Next-day MPR: only upstream HPR helps, slightly",
    fcChart: "Test MSE on 15 held-out days, (L/L/d)²",
    fcCats: ["Persistence", "MPR history", "Stage 2", "+ HPR", "+ Process", "+ Both", "Selected"],
    fcPoints: [
      ["+18 %", "lower error than persistence with upstream HPR (R² 0.12)"],
      ["×8", "error when stage-1 process signals are added: the test period is a new regime"],
    ],
    fcNote: "Validation still selects persistence (repeat today's MPR).",
    keyTitle: "Key findings",
    keys: [
      "Use one Combined input set: UseFeature only re-encodes Feature's pH, sugar and COD.",
      "Level values explain production; daily-change values add nothing beyond the H₂ formula.",
      "Online sensors cannot estimate the organic load passed between the stages.",
      "Integrate an online COD/sugar analyser between the stages first; log ORP and pH continuously.",
      "Stage-1 signals barely improve the next-day methane forecast; rankings differ between runs.",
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
    lims: ["One run per scale; each operating change made once", "35 / 15 real assay days; the rest interpolated", "29-day pilot run too short for forecasting"],
    notes: {
      title: "Project overview: which measurements explain hydrogen and methane production, and which sensor to add next.",
      motiv: "The plant is a two-stage process. The slow lab assays leave the organic load unknown on most days, so we need to know which signals matter before designing the next run.",
      rq: "Four questions structure the talk: inputs, delta vs level, sensor design, and the next-day forecast.",
      data: "Two runs of very different length. Missing cells are filled like the example paper; recorded values are not changed.",
      method: "One pipeline produces all results. Cross-validation was added because one random test split of 16 or 6 days is too noisy.",
      set: "UseFeature contains three exact re-encodings of Feature columns. Combined keeps each signal once and scores like Feature.",
      delta: "Daily changes do not explain production. The only exception is the H2 content change, which is part of the HPR formula.",
      shap: "Stage 1 is dominated by H2 content, then the organic-load signals. Stage 2 is dominated by ORP and COD removal.",
      soft: "No soft sensor beats reusing the last lab value. The associations that hold within operating periods are the ORP and feed signals.",
      op: "Best hydrogen at 60 percent molasses and pH about 6. Methane was highest when hydrogen collapsed: a trade-off between the stages.",
      prio: "Three independent views point to the organic load between the stages; that analyser is priority 1 at both scales.",
      scale: "Only the sensor location carries over between scales; detailed rankings do not.",
      fc: "Upstream HPR gives a small improvement; process signals fail because the test period is a new regime.",
      key: "Five take-away messages.",
      next: "Write the hypotheses down before the next run so the confirmation is unbiased.",
    },
  },
  vi: {
    file: "Hydrogen_Project_VI.pptx",
    footer: "Phân tích sản lượng hydro và metan",
    title: "Sản lượng hydro và metan: phân tích đặc trưng và thiết kế cảm biến",
    subtitle: "Phân hủy kỵ khí hai giai đoạn (H₂ → CH₄) · quy mô phòng thí nghiệm 2 L + 2 L và pilot 60 L + 550 L",
    date: "Tháng 12/2026",
    sections: ["Giới thiệu", "Phương pháp", "Phần 1 · Phân tích đặc trưng", "Phần 2 · Thiết kế cảm biến", "Phần 3 · Dự báo ngày hôm sau", "Kết luận"],
    motivTitle: "Vì sao cần nghiên cứu này",
    flow: ["Nguồn cấp\n(rỉ đường)", "Giai đoạn 1\nbể sinh H₂", "Giai đoạn 2\nbể sinh CH₄", "Nước thải"],
    gas: ["H₂ (HPR)", "CH₄ (MPR)"],
    problems: [
      ["Phân tích PTN chậm, thưa", "COD và đường chỉ được đo 35/81 ngày; phần lớn thời gian không biết tải hữu cơ giữa hai bể."],
      ["Nhiều biến được ghi nhận", "Hàm lượng khí, pH, ORP, các chỉ tiêu phân tích và thay đổi theo ngày: biến nào thực sự giải thích sản lượng?"],
      ["Lần chạy tới cần kế hoạch", "Cảm biến mới và giá trị vận hành phải được chọn trước khi chạy, để việc xác nhận sau đó khách quan."],
    ],
    rqTitle: "Bốn câu hỏi nghiên cứu",
    rq: [
      ["Q1", "Biến nào giải thích sản lượng hydro (HPR) và metan (MPR)? Có cần cả hai nhóm Feature và UseFeature không?"],
      ["Q2", "Giá trị thay đổi theo ngày (Δ) đóng góp gì so với giá trị mức?"],
      ["Q3", "Tín hiệu và giá trị vận hành nào đi cùng sản lượng cao, và cảm biến nào cần tích hợp trước?"],
      ["Q4", "Thông tin giai đoạn 1 có cải thiện dự báo metan ngày hôm sau không?"],
    ],
    dataTitle: "Hai lần chạy, một tệp dữ liệu",
    scales: [
      ["Phòng thí nghiệm · 2 L + 2 L", [["81", "ngày"], ["35", "ngày có phân tích"], ["7", "giai đoạn vận hành"]]],
      ["Pilot · 60 L + 550 L", [["29", "ngày (lần chạy chính thức)"], ["15", "ngày có phân tích"], ["3", "giai đoạn vận hành"]]],
    ],
    dataNote: "Ô trống được điền như bài báo mẫu (Wang và cộng sự, 2024): nội suy tuyến tính trong từng lần chạy. Giá trị đã ghi và ghi chú vận hành được dùng nguyên trạng.",
    methodTitle: "Quy trình phân tích",
    steps: [
      ["Tiền xử lý", "Nội suy tuyến tính ô trống trong từng lần chạy; 79 ngày PTN và 29 ngày pilot mỗi giai đoạn"],
      ["Phân tích đặc trưng", "GRA trên dòng huấn luyện, SHAP, năm mô hình (SVM, DT, RF, XGBoost, KNN); kiểm định chéo lặp lại và theo thời gian"],
      ["Thiết kế cảm biến", "Kiểm tra soft sensor, liên hệ trong từng giai đoạn, tác động thay đổi vận hành, ưu tiên cảm biến GRA + SHAP"],
      ["Dự báo ngày hôm sau", "Giai đoạn 1 → MPR giai đoạn 2 ngày t+1; kiểm định tiến, 15 ngày kiểm tra giữ nguyên"],
    ],
    methodNote: "Một lệnh: python -m hydrogen_gra.pipeline · kết quả, CSV và biểu đồ trong results/",
    p1Divider: "Biến nào giải thích sản lượng?",
    setTitle: "UseFeature lặp lại thông tin của Feature",
    dupHead: "Các cột mã hóa lại chính xác (|r| > 0,999)",
    dups: [["ΔpH2_normalization", "= (pH − tham chiếu) × 100"], ["Sugar removal %", "= 100 − residual sugar %"], ["COD removal %", "= 100 − residual COD %"]],
    setFinding: "Quyết định: dùng một tập Combined (hợp của hai nhóm, bỏ cột trùng). Điểm tương đương Feature và rõ ràng tốt hơn UseFeature.",
    setChart: "CV R² tốt nhất (10 × 5-fold), PTN",
    setNames: ["Feature", "UseFeature", "Combined"],
    stageCats: ["Giai đoạn 1 · HPR", "Giai đoạn 2 · MPR"],
    deltaTitle: "Giá trị Δ không thêm thông tin độc lập",
    deltaChart: "CV R² tốt nhất, PTN",
    deltaNames: ["Mức (Level)", "Thay đổi (Δ)", "Mức + Δ"],
    deltaCats: ["S1 sản lượng", "S1 thay đổi theo ngày", "S2 sản lượng"],
    deltaPoints: [
      ["Mức giải thích mức", "Biến mức cho R² 0,74 (S1) và 0,80 (S2); thêm biến Δ không tăng điểm."],
      ["Δ một mình ≈ 0", "Biến Δ dự đoán sản lượng với R² ≈ 0 và chỉ chiếm 7–10 % mức độ quan trọng SHAP."],
      ["Chỉ phần thuộc công thức", "Biến Δ dự đoán thay đổi HPR theo ngày (R² 0,33) chỉ nhờ ΔH₂ (r = 0,75), một thừa số của chính HPR."],
    ],
    deltaWhy: "Hiệu số theo ngày giữ nhiễu của hai ngày và mất trạng thái thay đổi chậm của bể, vốn là thứ sản lượng đi theo.",
    shapTitle: "Biến nào quan trọng nhất",
    shapS1: "Giai đoạn 1 · |SHAP| trung bình cho HPR (L/L/d)",
    shapS2: "Giai đoạn 2 · |SHAP| trung bình cho MPR (L/L/d)",
    shap1: ["Hàm lượng H₂", "Sugar removal", "Hàm lượng CO₂", "COD removal", "ΔORP"],
    shap2: ["ORP", "COD removal", "ΔORP", "Hàm lượng H₂", "pH"],
    shapNote: "Hàm lượng H₂ một phần là công thức sản lượng (HPR = lưu lượng khí × tỷ lệ H₂). GRA Deng không phân biệt dấu và xếp ORP cuối, nên không dùng riêng GRA để ra quyết định.",
    p2Divider: "Từ tín hiệu quan trọng đến cảm biến cần lắp đặt",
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
    fcTitle: "MPR ngày hôm sau: HPR giúp một chút",
    fcChart: "MSE kiểm tra trên 15 ngày giữ lại, (L/L/d)²",
    fcCats: ["Persistence", "Lịch sử MPR", "Giai đoạn 2", "+ HPR", "+ Quá trình", "+ Cả hai", "Chọn lọc"],
    fcPoints: [
      ["+18 %", "sai số thấp hơn persistence khi thêm HPR thượng nguồn (R² 0,12)"],
      ["×8", "sai số khi thêm tín hiệu quá trình giai đoạn 1: giai đoạn kiểm tra là chế độ vận hành mới"],
    ],
    fcNote: "Kiểm định vẫn chọn persistence (lặp lại MPR hôm nay).",
    keyTitle: "Phát hiện chính",
    keys: [
      "Dùng một tập Combined: UseFeature chỉ mã hóa lại pH, đường và COD của Feature.",
      "Giá trị mức giải thích sản lượng; giá trị thay đổi theo ngày không thêm gì ngoài công thức H₂.",
      "Cảm biến online không ước lượng được tải hữu cơ chuyển giữa hai bể.",
      "Tích hợp trước thiết bị phân tích COD/đường online giữa hai bể; ghi ORP và pH liên tục.",
      "Tín hiệu giai đoạn 1 hầu như không cải thiện dự báo metan ngày hôm sau; xếp hạng khác nhau giữa các lần chạy.",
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
    lims: ["Mỗi quy mô một lần chạy; mỗi thay đổi vận hành một lần", "35 / 15 ngày phân tích thật; phần còn lại nội suy", "Lần chạy pilot 29 ngày quá ngắn để dự báo"],
    notes: {
      title: "Tổng quan dự án: phép đo nào giải thích sản lượng hydro và metan, và nên thêm cảm biến nào tiếp theo.",
      motiv: "Hệ thống gồm hai giai đoạn. Phân tích PTN chậm khiến phần lớn thời gian không biết tải hữu cơ, nên cần biết tín hiệu nào quan trọng trước khi thiết kế lần chạy tới.",
      rq: "Bốn câu hỏi định hướng bài trình bày: biến đầu vào, Δ so với mức, thiết kế cảm biến và dự báo ngày hôm sau.",
      data: "Hai lần chạy có độ dài rất khác nhau. Ô trống được điền như bài báo mẫu; giá trị đã ghi không bị thay đổi.",
      method: "Một quy trình tạo toàn bộ kết quả. Kiểm định chéo được thêm vì một phép chia ngẫu nhiên 16 hoặc 6 ngày quá nhiễu.",
      set: "UseFeature chứa ba cột mã hóa lại chính xác các cột của Feature. Combined giữ mỗi tín hiệu một lần và cho điểm như Feature.",
      delta: "Thay đổi theo ngày không giải thích sản lượng. Ngoại lệ duy nhất là thay đổi hàm lượng H2, vốn thuộc công thức HPR.",
      shap: "Giai đoạn 1 bị chi phối bởi hàm lượng H2, sau đó là tín hiệu tải hữu cơ. Giai đoạn 2 bị chi phối bởi ORP và COD removal.",
      soft: "Không soft sensor nào tốt hơn việc dùng lại giá trị PTN gần nhất. Các liên hệ đứng vững trong giai đoạn là ORP và tín hiệu nguồn cấp.",
      op: "Hydro tốt nhất ở 60 phần trăm rỉ đường và pH khoảng 6. Metan cao nhất khi hydro sụp đổ: một sự đánh đổi giữa hai giai đoạn.",
      prio: "Ba góc nhìn độc lập cùng chỉ tới tải hữu cơ giữa hai bể; thiết bị phân tích đó là ưu tiên 1 ở cả hai quy mô.",
      scale: "Chỉ vị trí cảm biến lặp lại giữa hai quy mô; các xếp hạng chi tiết thì không.",
      fc: "HPR thượng nguồn cải thiện một chút; tín hiệu quá trình thất bại vì giai đoạn kiểm tra là chế độ vận hành mới.",
      key: "Năm thông điệp chính.",
      next: "Ghi lại giả thuyết trước lần chạy tới để việc xác nhận khách quan.",
    },
  },
};

// Decimal commas in Vietnamese chart labels.
const fmt = (lang, digits) => (lang === "vi" ? `#,##0.${"0".repeat(digits)}` : `0.${"0".repeat(digits)}`);

// ------------------------------------------------------------------ deck
async function build(lang) {
  const L = TEXT[lang];
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5 in
  pres.title = L.title;
  pres.author = "Hydrogen project";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = pres.SchemeColor;
  const W = 13.333;

  const footer = (dark) => [
    { text: { text: L.footer, options: { x: 0.6, y: 7.0, w: 8, h: 0.3, fontSize: 10, color: dark ? C.background2 : C.accent6, isTextBox: true } } },
  ];
  const slideNum = (dark) => ({ x: 12.1, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: dark ? C.background2 : C.accent6, align: "right" });

  pres.defineSlideMaster({
    title: "Title", background: { color: C.text2 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.0, w: 11.7, h: 1.9, fontSize: 40, bold: true, color: C.background1, valign: "bottom", fontFace: THEME.headFontFace }, text: "" } },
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
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.85, fontSize: 32, bold: true, color: C.text2, valign: "middle", fontFace: THEME.headFontFace }, text: "" } },
      ...footer(false),
    ],
    slideNumber: slideNum(false),
  });
  pres.defineSlideMaster({
    title: "Dark", background: { color: C.text2 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.85, fontSize: 32, bold: true, color: C.background1, valign: "middle", fontFace: THEME.headFontFace }, text: "" } },
      ...footer(true),
    ],
    slideNumber: slideNum(true),
  });

  const icons = {
    flask: await icon(fa.FaFlask, "FFFFFF"),
    list: await icon(fa.FaListUl, "FFFFFF"),
    calendar: await icon(fa.FaCalendarCheck, "FFFFFF"),
    filter: await icon(fa.FaFilter, "FFFFFF"),
    chart: await icon(fa.FaChartBar, "FFFFFF"),
    sensor: await icon(fa.FaSatelliteDish, "FFFFFF"),
    forecast: await icon(fa.FaChartLine, "FFFFFF"),
    check: await icon(fa.FaCheck, "FFFFFF"),
    times: await icon(fa.FaTimes, "FFFFFF"),
    lab: await icon(fa.FaVial, "FFFFFF"),
    industry: await icon(fa.FaIndustry, "FFFFFF"),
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
  const S = L.sections;
  const sec = (i) => { pres.addSection({ title: S[i] }); return S[i]; };

  // 1 Title
  let sectionTitle = sec(0);
  let s = pres.addSlide({ masterName: "Title", sectionTitle });
  s.addText(L.title, { placeholder: "title" });
  s.addText(`${L.subtitle}\n${L.date}`, { placeholder: "body" });
  s.addNotes(L.notes.title);

  // 2 Motivation
  s = pres.addSlide({ masterName: "Content", sectionTitle });
  s.addText(L.motivTitle, { placeholder: "title" });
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
  const pIcons = [icons.flask, icons.list, icons.calendar];
  L.problems.forEach(([head, body], i) => {
    const x = 0.6 + i * 4.1;
    card(s, x, 3.45, 3.85, 3.2, "Problem card " + (i + 1));
    circleIcon(s, pIcons[i], x + 0.3, 3.7, 0.7, C.accent1, "Problem " + (i + 1));
    text(s, head, { x: x + 0.3, y: 4.55, w: 3.3, h: 0.75, fontSize: 18, bold: true, color: C.text2, valign: "bottom" });
    text(s, body, { x: x + 0.3, y: 5.4, w: 3.3, h: 1.2, fontSize: 14 });
  });
  s.addNotes(L.notes.motiv);

  // 3 Research questions
  s = pres.addSlide({ masterName: "Content", sectionTitle });
  s.addText(L.rqTitle, { placeholder: "title" });
  L.rq.forEach(([q, body], i) => {
    const x = 0.6 + (i % 2) * 6.15, y = 1.6 + Math.floor(i / 2) * 2.6;
    card(s, x, y, 5.95, 2.35, "Question card " + q);
    s.addShape(pres.shapes.OVAL, { x: x + 0.3, y: y + 0.3, w: 0.85, h: 0.85, fill: { color: i === 3 ? C.accent2 : C.accent1 }, line: { color: i === 3 ? C.accent2 : C.accent1 }, objectName: q + " badge" });
    text(s, q, { x: x + 0.3, y: y + 0.3, w: 0.85, h: 0.85, align: "center", valign: "middle", fontSize: 20, bold: true, color: C.background1 });
    text(s, body, { x: x + 1.45, y: y + 0.3, w: 4.2, h: 1.8, fontSize: 17, valign: "middle", color: C.text2 });
  });
  s.addNotes(L.notes.rq);

  // 4 Data
  s = pres.addSlide({ masterName: "Content", sectionTitle });
  s.addText(L.dataTitle, { placeholder: "title" });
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
  s.addNotes(L.notes.data);

  // 5 Method
  sectionTitle = sec(1);
  s = pres.addSlide({ masterName: "Content", sectionTitle });
  s.addText(L.methodTitle, { placeholder: "title" });
  const mIcons = [icons.filter, icons.chart, icons.sensor, icons.forecast];
  L.steps.forEach(([head, body], i) => {
    const x = 0.6 + i * 3.1;
    card(s, x, 1.6, 2.85, 4.45, "Step card " + (i + 1));
    circleIcon(s, mIcons[i], x + 0.3, 1.85, 0.8, i === 3 ? C.accent2 : C.accent1, head);
    text(s, String(i + 1), { x: x + 2.0, y: 1.85, w: 0.6, h: 0.8, fontSize: 36, bold: true, color: C.accent4, align: "right", fontFace: THEME.headFontFace });
    text(s, head, { x: x + 0.3, y: 2.85, w: 2.3, h: 0.8, fontSize: 18, bold: true, color: C.text2, valign: "bottom" });
    text(s, body, { x: x + 0.3, y: 3.8, w: 2.3, h: 2.15, fontSize: 14 });
    if (i < 3) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + 2.88, y: 3.6, w: 0.2, h: 0.3, fill: { color: C.accent4 }, line: { color: C.accent4 }, objectName: "Step arrow " + (i + 1) });
  });
  text(s, L.methodNote, { x: 0.6, y: 6.3, w: 12.1, h: 0.4, fontSize: 13, italic: true, color: C.accent6 });
  s.addNotes(L.notes.method);

  // 6 Part 1 divider
  sectionTitle = sec(2);
  s = pres.addSlide({ masterName: "Section", sectionTitle });
  s.addText(S[2], { placeholder: "title" });
  s.addText(L.p1Divider, { placeholder: "body" });

  // 7 Feature vs UseFeature vs Combined
  s = pres.addSlide({ masterName: "Content", sectionTitle });
  s.addText(L.setTitle, { placeholder: "title" });
  text(s, L.dupHead, { x: 0.6, y: 1.5, w: 5.4, h: 0.45, fontSize: 17, bold: true, color: C.text2 });
  L.dups.forEach(([a, b], i) => {
    const y = 2.1 + i * 1.0;
    card(s, 0.6, y, 5.4, 0.85, "Duplicate " + (i + 1));
    text(s, a, { x: 0.85, y, w: 2.4, h: 0.85, fontSize: 15, bold: true, color: C.accent1, valign: "middle" });
    text(s, b, { x: 3.25, y, w: 2.65, h: 0.85, fontSize: 15, valign: "middle" });
  });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 5.25, w: 5.4, h: 1.4, rectRadius: 0.08, fill: { color: C.text2 }, line: { color: C.text2 }, objectName: "Decision callout" });
  text(s, L.setFinding, { x: 0.85, y: 5.25, w: 4.95, h: 1.4, fontSize: 15, bold: true, color: C.background1, valign: "middle" });
  s.addChart(pres.charts.BAR, [
    { name: L.setNames[0], labels: L.stageCats, values: [0.73, 0.80] },
    { name: L.setNames[1], labels: L.stageCats, values: [0.61, 0.74] },
    { name: L.setNames[2], labels: L.stageCats, values: [0.69, 0.79] },
  ], { ...chartBase(L.setChart), x: 6.4, y: 1.45, w: 6.3, h: 5.2, barDir: "col", barGapWidthPct: 60, chartColors: SERIES,
       valAxisMinVal: 0, valAxisMaxVal: 1, valAxisLabelFormatCode: fmt(lang, 1), dataLabelFormatCode: fmt(lang, 2),
       showLegend: true, legendPos: "b", objectName: "Input set chart", altText: L.setChart });
  s.addNotes(L.notes.set);

  // 8 Level vs delta
  s = pres.addSlide({ masterName: "Content", sectionTitle });
  s.addText(L.deltaTitle, { placeholder: "title" });
  s.addChart(pres.charts.BAR, [
    { name: L.deltaNames[0], labels: L.deltaCats, values: [0.74, -0.06, 0.80] },
    { name: L.deltaNames[1], labels: L.deltaCats, values: [-0.05, 0.33, 0.03] },
    { name: L.deltaNames[2], labels: L.deltaCats, values: [0.70, 0.28, 0.79] },
  ], { ...chartBase(L.deltaChart), x: 0.6, y: 1.45, w: 6.6, h: 5.2, barDir: "col", barGapWidthPct: 60, chartColors: SERIES,
       valAxisMinVal: -0.2, valAxisMaxVal: 1, valAxisLabelFormatCode: fmt(lang, 1), dataLabelFormatCode: fmt(lang, 2),
       showLegend: true, legendPos: "b", objectName: "Level vs delta chart", altText: L.deltaChart });
  L.deltaPoints.forEach(([head, body], i) => {
    const y = 1.5 + i * 1.5;
    card(s, 7.55, y, 5.15, 1.3, "Delta finding " + (i + 1));
    text(s, head, { x: 7.8, y: y + 0.15, w: 4.7, h: 0.4, fontSize: 17, bold: true, color: i === 2 ? C.accent2 : C.accent1 });
    text(s, body, { x: 7.8, y: y + 0.55, w: 4.7, h: 0.7, fontSize: 14 });
  });
  text(s, L.deltaWhy, { x: 7.55, y: 6.0, w: 5.15, h: 0.7, fontSize: 13, italic: true, color: C.accent6 });
  s.addNotes(L.notes.delta);

  // 9 SHAP
  s = pres.addSlide({ masterName: "Content", sectionTitle });
  s.addText(L.shapTitle, { placeholder: "title" });
  const hbar = (labels, values, title, x, color, digits) => s.addChart(pres.charts.BAR, [{ name: title, labels: [...labels].reverse(), values: [...values].reverse() }],
    { ...chartBase(title), x, y: 1.45, w: 6.0, h: 4.3, barDir: "bar", barGapWidthPct: 45, chartColors: [color],
      valAxisMinVal: 0, valAxisLabelFormatCode: fmt(lang, digits), dataLabelFormatCode: fmt(lang, digits), showLegend: false,
      objectName: title, altText: title });
  hbar(L.shap1, [1.82, 0.62, 0.24, 0.15, 0.06], L.shapS1, 0.6, HEX.accent1, 2);
  hbar(L.shap2, [0.224, 0.085, 0.020, 0.009, 0.007], L.shapS2, 6.7, HEX.dk2, 3);
  card(s, 0.6, 5.95, 12.1, 0.8, "SHAP note");
  text(s, L.shapNote, { x: 0.85, y: 5.95, w: 11.6, h: 0.8, fontSize: 14, valign: "middle", color: C.text2 });
  s.addNotes(L.notes.shap);

  // 10 Part 2 divider
  sectionTitle = sec(3);
  s = pres.addSlide({ masterName: "Section", sectionTitle });
  s.addText(S[3], { placeholder: "title" });
  s.addText(L.p2Divider, { placeholder: "body" });

  // 11 Soft sensor + good ranges
  s = pres.addSlide({ masterName: "Content", sectionTitle });
  s.addText(L.softTitle, { placeholder: "title" });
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
  s.addNotes(L.notes.soft);

  // 12 Operating changes
  s = pres.addSlide({ masterName: "Content", sectionTitle });
  s.addText(L.opTitle, { placeholder: "title" });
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
  s.addNotes(L.notes.op);

  // 13 Sensor priority
  s = pres.addSlide({ masterName: "Content", sectionTitle });
  s.addText(L.prioTitle, { placeholder: "title" });
  const pFill = [C.accent1, C.accent2, C.accent4, C.accent6];
  L.prio.forEach(([n, head, body, tag], i) => {
    const y = 1.5 + i * 1.3;
    card(s, 0.6, y, 12.1, 1.15, "Priority row " + n, i === 0 ? C.text2 : C.background2);
    s.addShape(pres.shapes.OVAL, { x: 0.85, y: y + 0.17, w: 0.8, h: 0.8, fill: { color: pFill[i] }, line: { color: pFill[i] }, objectName: "Priority badge " + n });
    text(s, n, { x: 0.85, y: y + 0.17, w: 0.8, h: 0.8, align: "center", valign: "middle", fontSize: 22, bold: true, color: C.background1 });
    const dark = i === 0;
    text(s, head, { x: 1.95, y, w: 2.3, h: 1.15, fontSize: 18, bold: true, valign: "middle", color: dark ? C.background1 : C.text2 });
    text(s, body, { x: 4.3, y, w: 5.55, h: 1.15, fontSize: 14, valign: "middle", color: dark ? C.background1 : C.text1 });
    text(s, tag, { x: 9.95, y, w: 2.55, h: 1.15, fontSize: 13, italic: true, valign: "middle", align: "right", color: dark ? C.accent2 : C.accent6 });
  });
  s.addNotes(L.notes.prio);

  // 14 Lab vs pilot
  s = pres.addSlide({ masterName: "Content", sectionTitle });
  s.addText(L.scaleTitle, { placeholder: "title" });
  [[L.carry, L.carryItems, icons.check, C.accent1], [L.noCarry, L.noCarryItems, icons.times, C.accent5]].forEach(([head, items, img, color], i) => {
    const x = 0.6 + i * 6.15;
    card(s, x, 1.55, 5.95, 3.6, head);
    circleIcon(s, img, x + 0.3, 1.8, 0.7, color, head);
    text(s, head, { x: x + 1.2, y: 1.8, w: 4.4, h: 0.7, fontSize: 20, bold: true, color: C.text2, valign: "middle" });
    text(s, items.map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < items.length - 1 } })),
      { x: x + 0.35, y: 2.75, w: 5.3, h: 2.2, fontSize: 16, paraSpaceAfter: 10 });
  });
  text(s, L.scaleNote, { x: 0.6, y: 5.45, w: 12.1, h: 0.8, fontSize: 15, italic: true, color: C.text2, valign: "middle" });
  s.addNotes(L.notes.scale);

  // 15 Forecast
  sectionTitle = sec(4);
  s = pres.addSlide({ masterName: "Content", sectionTitle });
  s.addText(L.fcTitle, { placeholder: "title" });
  s.addChart(pres.charts.BAR, [{ name: L.fcChart, labels: L.fcCats, values: [0.0181, 0.0164, 0.0247, 0.0148, 0.1520, 0.1596, 0.0167] }],
    { ...chartBase(L.fcChart), x: 0.6, y: 1.45, w: 7.6, h: 5.2, barDir: "col", barGapWidthPct: 40,
      chartColors: [HEX.accent4, HEX.accent4, HEX.accent4, HEX.accent1, HEX.accent5, HEX.accent5, HEX.accent4],
      valAxisMinVal: 0, valAxisLabelFormatCode: fmt(lang, 2), dataLabelFormatCode: fmt(lang, 3), catAxisLabelFontSize: 10,
      showLegend: false, objectName: "Forecast error chart", altText: L.fcChart });
  L.fcPoints.forEach(([stat, label], i) => {
    const y = 1.5 + i * 2.15;
    card(s, 8.55, y, 4.15, 1.95, "Forecast stat " + (i + 1), i === 0 ? C.background2 : C.background2);
    text(s, stat, { x: 8.8, y: y + 0.15, w: 3.7, h: 0.85, fontSize: 40, bold: true, color: i === 0 ? C.accent1 : C.accent5, fontFace: THEME.headFontFace });
    text(s, label, { x: 8.8, y: y + 1.0, w: 3.7, h: 0.9, fontSize: 14 });
  });
  text(s, L.fcNote, { x: 8.55, y: 5.95, w: 4.15, h: 0.7, fontSize: 14, italic: true, color: C.accent6 });
  s.addNotes(L.notes.fc);

  // 16 Key findings
  sectionTitle = sec(5);
  s = pres.addSlide({ masterName: "Dark", sectionTitle });
  s.addText(L.keyTitle, { placeholder: "title" });
  L.keys.forEach((k, i) => {
    const y = 1.5 + i * 1.03;
    s.addShape(pres.shapes.OVAL, { x: 0.6, y: y + 0.1, w: 0.7, h: 0.7, fill: { color: i === 3 ? C.accent2 : C.accent1 }, line: { color: i === 3 ? C.accent2 : C.accent1 }, objectName: "Finding badge " + (i + 1) });
    text(s, String(i + 1), { x: 0.6, y: y + 0.1, w: 0.7, h: 0.7, align: "center", valign: "middle", fontSize: 20, bold: true, color: C.background1 });
    text(s, k, { x: 1.6, y, w: 11.1, h: 0.9, fontSize: 18, valign: "middle", color: C.background1, bold: i === 3 });
  });
  s.addNotes(L.notes.key);

  // 17 Next steps
  s = pres.addSlide({ masterName: "Content", sectionTitle });
  s.addText(L.nextTitle, { placeholder: "title" });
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
  s.addNotes(L.notes.next);

  const out = path.join(__dirname, L.file);
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("written", out);
}

(async () => {
  for (const lang of ["en", "vi"]) await build(lang);
})();
