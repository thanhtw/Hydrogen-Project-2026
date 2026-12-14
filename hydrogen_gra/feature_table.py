"""Describe and rank every input of the Combined set, one table per stage.

``combined_features.csv`` lists for each input: the workbook column and
header, a readable name, unit, kind (level or daily change), the sensor or
assay that delivers it, how many retained days were measured or filled by
interpolation, its distribution, and its ranking by three methods (GRA on the
training rows, mean |SHAP| of the Random Forest, Pearson r with production).
``gra_vs_shap.png`` shows the two importance rankings side by side.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import spearmanr

from .names import chart_feature_name, feature_name

# header (without Δ and stage-specific spelling) -> (meaning, unit, measurement)
_DESCRIPTIONS = {
    "H2 content": ("Hydrogen share of the biogas", "%", "Gas analyser (online)"),
    "CO2 content": ("Carbon dioxide share of the biogas", "%", "Gas analyser (online)"),
    "CH4 content": ("Methane share of the biogas", "%", "Gas analyser (online)"),
    "pH": ("Reactor pH", "–", "pH probe (online)"),
    "ORP": ("Oxidation–reduction potential of the broth", "mV", "ORP probe (online)"),
    "Total sugar removal": (
        "Sugar removed in the stage: 100 × (inlet − outlet) / inlet",
        "%", "Lab assay of inlet and outlet sugar (every ~2 days)",
    ),
    "Total COD": (
        "COD removed in the stage: 100 × (inlet − outlet) / inlet",
        "%", "Lab assay of inlet and outlet COD (every ~2 days)",
    ),
}


def _base(header):
    text = header.replace("conetnt", "content").replace("Δ", "")
    text = text.split(" (")[0].replace("_normalization", "").strip()
    if text.startswith("pH"):
        return "pH"
    return text


def describe(column):
    """Readable description of one workbook input column."""
    letter, header = column.split(": ", 1)
    delta = header.startswith("Δ")
    meaning, unit, source = _DESCRIPTIONS.get(_base(header), (header, "", ""))
    if delta:
        scale = " × 100" if "normalization" in header else ""
        meaning = f"Daily change of: {meaning[0].lower() + meaning[1:]} (today − yesterday{scale})"
        if _base(header) == "pH":
            unit = "pH units" + (" × 100" if scale else "")
    return {
        "column": letter,
        "workbook_header": header,
        "name": feature_name(column),
        "short_name": chart_feature_name(column),
        "kind": "Daily change (Δ)" if delta else "Level",
        "meaning": meaning,
        "unit": unit,
        "measurement": source,
    }


def feature_table(frame, observed, features, target, ranking, sensitivity, shap_values):
    """One row per Combined input; `frame` is the interpolated cohort and
    `observed` the same days as recorded."""
    shap_mean = pd.Series(np.abs(shap_values).mean(axis=0), index=features)
    shap_rank = shap_mean.rank(ascending=False, method="min").astype(int)
    rows = []
    for column in features:
        values = frame[column]
        row = describe(column)
        row.update({
            "measured_days": int(observed[column].notna().sum()),
            "interpolated_days": int(observed[column].isna().sum()),
            "mean": float(values.mean()),
            "sd": float(values.std()),
            "min": float(values.min()),
            "max": float(values.max()),
            "pearson_r_with_production": float(values.corr(frame[target])),
            "spearman_rho_with_production": float(spearmanr(values, frame[target]).statistic),
            "GRA_grade": float(ranking.loc[column, "grey_grade"]) if column in ranking.index else np.nan,
            "GRA_rank": int(ranking.loc[column, "rank"]) if column in ranking.index else np.nan,
            "GRA_minmax_rank": int(sensitivity.loc[column, "minmax_rank"]) if column in sensitivity.index else np.nan,
            "mean_abs_SHAP_L_per_L_per_day": float(shap_mean[column]),
            "SHAP_share_percent": float(100 * shap_mean[column] / shap_mean.sum()),
            "SHAP_rank": int(shap_rank[column]),
        })
        rows.append(row)
    return pd.DataFrame(rows).sort_values("SHAP_rank").reset_index(drop=True)


def gra_vs_shap_chart(table, path, title):
    """Two panels with the same input order (by SHAP): GRA grade and mean |SHAP|."""
    rows = table.sort_values("SHAP_rank", ascending=False)
    labels = rows.short_name.tolist()
    colors = ["#00b894" if k == "Level" else "#f47230" for k in rows.kind]
    fig, axes = plt.subplots(1, 2, figsize=(10, max(3.8, 0.42 * len(rows) + 1.2)), sharey=True)
    axes[0].barh(labels, rows.GRA_grade, color=colors, height=0.65)
    for i, (grade, rank) in enumerate(zip(rows.GRA_grade, rows.GRA_rank)):
        axes[0].text(grade + 0.01, i, f"{grade:.3f}  (#{rank})", va="center", fontsize=8)
    axes[0].set_xlim(0, 1.25)
    axes[0].set_xlabel("Grey relational grade (training rows)")
    axes[1].barh(labels, rows["mean_abs_SHAP_L_per_L_per_day"], color=colors, height=0.65)
    top = rows["mean_abs_SHAP_L_per_L_per_day"].max()
    for i, (v, share) in enumerate(zip(rows["mean_abs_SHAP_L_per_L_per_day"], rows.SHAP_share_percent)):
        axes[1].text(v + top * 0.02, i, f"{v:.3g}  ({share:.0f} %)", va="center", fontsize=8)
    axes[1].set_xlim(0, top * 1.45)
    axes[1].set_xlabel("Mean |SHAP| (L/L/d)")
    for ax in axes:
        ax.grid(axis="x", color="#DDDDDD", lw=0.6)
        ax.set_axisbelow(True)
    rho = spearmanr(table.GRA_rank, table.SHAP_rank).statistic
    fig.suptitle(f"{title}\nGRA vs SHAP ranking (Spearman ρ of ranks = {rho:.2f})", fontsize=10)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in ("#00b894", "#f47230")]
    fig.legend(handles, ["Level input", "Daily-change (Δ) input"], loc="lower center",
               ncol=2, frameon=False, fontsize=8)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(path, dpi=220)
    plt.close(fig)
    return float(rho)


def export_feature_table(frame, observed, features, target, ranking, sensitivity,
                         shap_values, folder, title):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    table = feature_table(frame, observed, features, target, ranking, sensitivity, shap_values)
    table.to_csv(folder / "combined_features.csv", index=False, encoding="utf-8-sig")
    rho = gra_vs_shap_chart(table, folder / "gra_vs_shap.png", title)
    return {"file": "combined_features.csv", "GRA_vs_SHAP_rank_spearman": rho}
