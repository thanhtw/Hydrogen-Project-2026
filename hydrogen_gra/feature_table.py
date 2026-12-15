"""Describe, rank and measure the effect of every feature, one table per stage.

``feature_table.csv`` lists for each feature: the workbook column and
header, a readable name, unit, kind (level or daily change), the sensor or
assay that delivers it, how many retained days were measured or filled by
interpolation, its distribution, its ranking by three methods (GRA on the
training rows, mean |SHAP| of the Random Forest, Pearson r with production)
and its effect on production: the mean SHAP value on days in the feature's
top quartile minus that in its bottom quartile (L/L/d).
``gra_vs_shap.png`` shows the two rankings side by side and
``shap_dependence.png`` the shape of the effect of the top four features.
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


def _effect(values, shap_column):
    """Mean SHAP in the feature's top quartile minus its bottom quartile."""
    values = np.asarray(values, float)
    low, high = np.quantile(values, [0.25, 0.75])
    top, bottom = shap_column[values >= high], shap_column[values <= low]
    if len(top) == 0 or len(bottom) == 0:
        return float("nan")
    return float(top.mean() - bottom.mean())


def dependence_chart(frame, features, shap_values, table, path, title, target_label):
    """SHAP value against feature value for the four most important features."""
    top = table.sort_values("SHAP_rank").head(4)
    fig, axes = plt.subplots(1, len(top), figsize=(3.3 * len(top), 3.4), squeeze=False)
    for ax, row in zip(axes[0], top.itertuples()):
        column = next(c for c in features if c.split(": ", 1)[0] == row.column)
        x = frame[column].to_numpy(float)
        y = shap_values[:, features.index(column)]
        ax.scatter(x, y, s=14, color="#257de0", alpha=0.75, edgecolor="none")
        if np.ptp(x) > 0 and len(x) > 5:
            order = np.argsort(x)
            window = max(5, len(x) // 8)
            smooth = pd.Series(y[order]).rolling(window, center=True, min_periods=3).mean()
            ax.plot(x[order], smooth, color="#C8553D", lw=2)
        ax.axhline(0, color="#777777", lw=0.8)
        ax.set_xlabel(f"{row.short_name} ({row.unit})" if row.unit not in ("", "–") else row.short_name)
        ax.set_title(f"{row.short_name}: {row.effect_low_to_high_quartile_L_per_L_per_day:+.3g} L/L/d", fontsize=9)
        ax.grid(color="#DDDDDD", lw=0.6)
        ax.set_axisbelow(True)
    axes[0][0].set_ylabel(f"SHAP value on {target_label} (L/L/d)")
    fig.suptitle(f"{title}: effect of the four most important features\n"
                 "(title value = mean SHAP in top quartile − bottom quartile; red = running mean)", fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)


def feature_table(frame, observed, features, target, ranking, sensitivity, shap_values):
    """One row per feature; `frame` is the interpolated cohort and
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
            "effect_low_to_high_quartile_L_per_L_per_day": _effect(values, shap_values[:, features.index(column)]),
            "direction": "raises production" if _effect(values, shap_values[:, features.index(column)]) > 0 else "lowers production",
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
    table.to_csv(folder / "feature_table.csv", index=False, encoding="utf-8-sig")
    rho = gra_vs_shap_chart(table, folder / "gra_vs_shap.png", title)
    label = "HPR" if "Hydrogen" in target else "MPR"
    dependence_chart(frame, features, shap_values, table, folder / "shap_dependence.png", title, label)
    return {"file": "feature_table.csv", "GRA_vs_SHAP_rank_spearman": rho}
