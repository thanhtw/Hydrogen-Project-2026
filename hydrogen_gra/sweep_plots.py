"""Paper-style metric tables and single-chart feature-count curves."""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .models import MODEL_NAMES
from .names import chart_target_name

COLORS = {
    "SVM": "blue",
    "DT": "orange",
    "RF": "green",
    "XGBoost": "purple",
    "KNN": "red",
}
MARKERS = {"SVM": "s", "DT": "^", "RF": "v", "XGBoost": "o", "KNN": "D"}


def save(fig, folder, name, tight=True):
    Path(folder).mkdir(parents=True, exist_ok=True)
    if tight:
        fig.tight_layout()
    fig.savefig(Path(folder) / (name + ".png"), dpi=250, bbox_inches="tight")
    plt.close(fig)


def metric_table(records, metric, folder, target):
    rows = pd.DataFrame(records)
    matrix = rows.pivot(index="k", columns="model", values=metric).reindex(
        columns=MODEL_NAMES
    )
    fig, ax = plt.subplots(figsize=(10, max(3.5, 1.7 + len(matrix) * 0.36)))
    ax.axis("off")
    label = "R²" if metric == "R2" else "MSE"
    data = [
        [int(k)] + [f"{v:.4f}" if pd.notna(v) else "—" for v in row]
        for k, row in matrix.iterrows()
    ]
    table = ax.table(
        cellText=data,
        colLabels=["Feature count", *MODEL_NAMES],
        cellLoc="center",
        loc="center",
        colWidths=[0.23] + [0.154] * 5,
    )
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1, 1.6)
    for (r, c), cell in table.get_celld().items():
        cell.set_facecolor("white")
        cell.set_edgecolor("black")
        cell.set_linewidth(0.7)
        cell.visible_edges = "TB" if r == 0 else ("B" if r == len(matrix) else "")
        if r == 0:
            cell.set_text_props(weight="bold")
    for j, name in enumerate(MODEL_NAMES, 1):
        best = matrix[name].max() if metric == "R2" else matrix[name].min()
        if pd.notna(best):
            for i, value in enumerate(matrix[name], 1):
                if pd.notna(value) and np.isclose(value, best, rtol=1e-10, atol=1e-12):
                    table[i, j].set_text_props(weight="bold")
    ax.set_title(
        f"{label} comparison\n{chart_target_name(target)}", fontsize=15, pad=12
    )
    unit = (
        "R² is dimensionless."
        if metric == "R2"
        else "MSE uses squared production-rate units: L/L/d squared."
    )
    fig.text(
        0.07,
        -0.025,
        "Bold: best observed prefix per model on the fixed random test set. " + unit,
        fontsize=8,
    )
    save(fig, folder, metric.lower() + "_table")


def metric_curve(records, metric, folder, target):
    rows = pd.DataFrame(records)
    fig, ax = plt.subplots(figsize=(8, 5))
    label = "R²" if metric == "R2" else "MSE"
    for name in MODEL_NAMES:
        part = rows[rows.model.eq(name)].sort_values("k")
        ax.plot(
            part.k,
            part[metric],
            color=COLORS[name],
            marker=MARKERS[name],
            ms=6,
            label=name,
        )
    ax.set(
        xlabel="Feature number",
        ylabel=label,
        title=f"{label} vs feature number\n{chart_target_name(target)}",
    )
    ax.set_xticks(sorted(rows.k.unique()))
    ax.grid(color="#DDDDDD", linewidth=0.6)
    ax.legend(frameon=False)
    fig.text(
        0.07,
        -0.03,
        "Same random test observations for all prefixes; comparison is descriptive, not future-time validation.",
        fontsize=8,
    )
    save(fig, folder, metric.lower() + "_vs_feature_count")


def sweep_figures(records, folder, target):
    with plt.rc_context(
        {"font.family": "DejaVu Serif", "font.size": 11, "axes.axisbelow": True}
    ):
        for metric in ["R2", "MSE"]:
            metric_table(records, metric, folder, target)
            metric_curve(records, metric, folder, target)
