"""One chart per image: GRA, SHAP and observed scatter plots of the Combined inputs."""

from pathlib import Path
import textwrap
import re
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import shap
from .names import feature_name, chart_feature_name, chart_target_name

plt.rcParams.update(
    {
        "font.family": "DejaVu Serif",
        "font.size": 11,
        "axes.edgecolor": "#777777",
        "axes.linewidth": 0.8,
        "grid.color": "#DDDDDD",
        "grid.linewidth": 0.6,
        "axes.axisbelow": True,
    }
)


def save_figure(fig, folder, name):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(folder / (name + ".png"), dpi=250, bbox_inches="tight")
    plt.close(fig)


def target_name(key):
    return chart_target_name(key)


def ranking_chart(ranking, folder, title, target, excluded):
    rows = ranking.iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, max(4.5, len(ranking) * 0.47)))
    colors = plt.colormaps["tab20"](np.linspace(0, 0.95, len(rows)))[::-1]
    ax.barh(
        [textwrap.fill(chart_feature_name(name), 32) for name in rows.index],
        rows.grey_grade,
        color=colors,
        height=0.65,
    )
    for i, value in enumerate(rows.grey_grade):
        ax.text(value + 0.012, i, f"{value:.3f}", va="center", fontsize=10)
    ax.set(
        xlim=(0, 1.08),
        xlabel="Grey relational grade",
        title=f"Grey relation ranking\n{target_name(target)}",
    )
    ax.grid(axis="x", alpha=0.6)
    fig.text(
        0.06,
        -0.035,
        "Min–max then per-sequence mean preprocessing; descriptive full-series analysis.",
        fontsize=9,
    )
    if excluded:
        fig.text(
            0.06,
            -0.075,
            "Constant/unrankable: "
            + ", ".join(chart_feature_name(f) for f in excluded),
            fontsize=8,
        )
    save_figure(fig, folder, "gra_ranking")


def shap_chart(values, data, features, folder, title, target):
    plt.figure()
    shap.summary_plot(
        values,
        data,
        feature_names=[textwrap.fill(chart_feature_name(f), 32) for f in features],
        max_display=len(features),
        show=False,
        plot_size=(11, max(4.7, len(features) * 0.47)),
        cmap=shap.plots.colors.red_blue,
        alpha=0.85,
        rng=42,
    )
    fig = plt.gcf()
    ax = plt.gca()
    ax.set_title(f"Shapley analysis\n{target_name(target)}")
    ax.set_xlabel("SHAP value")
    fig.text(
        0.05,
        -0.045,
        "Explains all retained observations; RF fitted on the seeded 80% training subset (Combined inputs).",
        fontsize=8,
    )
    save_figure(fig, folder, "shap_beeswarm")


def variable_chart(raw, feature, target, folder, title, shade=True):
    """Plot measured pairs only; never present interpolated assays as measurements."""
    pairs = raw[[feature, target]].dropna()
    x = pairs[feature].to_numpy()
    y = pairs[target].to_numpy()
    fig, ax = plt.subplots(figsize=(6.7, 5.2))
    ax.scatter(x, y, s=16, marker="s", color="black", alpha=0.85, zorder=3)
    fit = None
    if len(x) >= 3 and np.ptp(x) > 0:
        fit = np.polyfit(x, y, 1)
        xx = np.linspace(x.min(), x.max(), 100)
        ax.plot(
            xx, np.polyval(fit, xx), color="red", lw=1.5, label="Descriptive linear fit"
        )
    band = None
    if shade and len(pairs) >= 8:
        high = pairs.loc[pairs[target] >= pairs[target].quantile(0.75), feature]
        if len(high) >= 4:
            lo, hi = high.quantile([0.25, 0.75]).to_numpy()
            if hi > lo:
                ax.axvspan(lo, hi, color="#83B98E", alpha=0.55, zorder=0)
                band = [float(lo), float(hi)]
    ax.set(
        xlabel=chart_feature_name(feature),
        ylabel=target_name(target),
        title=f"{target_name(target)} versus\n{chart_feature_name(feature)}",
    )
    ax.text(
        0.97,
        0.97,
        f"n = {len(pairs)}",
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontsize=9,
    )
    ax.tick_params(direction="in")
    ax.grid(False)
    if band is not None:
        fig.text(
            0.06,
            -0.025,
            "Green: middle 50% of feature values among top-quartile measured production.\nDescriptive association, not an optimum or causal operating recommendation.",
            fontsize=8,
        )
    filename = (
        "variable_"
        + feature.split(":")[0]
        + "_"
        + re.sub(r"[^a-z0-9]+", "_", feature_name(feature).lower()).strip("_")
    )
    save_figure(fig, folder, filename)
    return {
        "filename": filename + ".png",
        "observed_pairs": len(pairs),
        "linear_fit": None if fit is None else fit.tolist(),
        "green_band": band,
        "green_band_rule": "Feature IQR among top-quartile observed production; not an optimized range",
    }
