"""All-input model diagnostics: single scatters, R² bar and 3D production ribbons."""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Patch
from .evaluation import score
from .models import MODEL_NAMES
from .names import chart_target_name
from .sweep_plots import save


def prediction_summary(actual, predictions, test):
    """OLS lines describe test scatter; they never replace scored predictions."""
    measured = np.asarray(actual)[test]
    summaries = []
    for model in MODEL_NAMES:
        predicted = np.asarray(predictions[model])[test]
        metrics = score(measured, predicted)
        coefficients = (
            np.polyfit(measured, predicted, 1)
            if len(measured) > 1 and np.ptp(measured) > 0
            else [None, None]
        )
        summaries.append(
            {
                "model": model,
                **metrics,
                "fit_slope": None
                if coefficients[0] is None
                else float(coefficients[0]),
                "fit_intercept": None
                if coefficients[1] is None
                else float(coefficients[1]),
                "test_observations": len(test),
            }
        )
    return summaries


def prediction_scatter(actual, predictions, test, summary, target, folder):
    x = np.asarray(actual)[test]
    y = np.asarray(predictions)[test]
    fig, ax = plt.subplots(figsize=(6.8, 5.4))
    ax.scatter(x, y, s=25, color="#888888", alpha=0.8, label="Data points", zorder=3)
    if summary["fit_slope"] is not None:
        xx = np.linspace(x.min(), x.max(), 100)
        ax.plot(
            xx,
            summary["fit_slope"] * xx + summary["fit_intercept"],
            color="red",
            lw=1.4,
            label="Best linear fit",
        )
        equation = (
            f"Fit: y = {summary['fit_slope']:.3f}x {summary['fit_intercept']:+.3f}"
        )
    else:
        equation = "Fit undefined: constant measured production"
    r2 = f"{summary['R2']:.4f}" if np.isfinite(summary["R2"]) else "undefined"
    ax.text(
        0.97,
        0.06,
        f"R² = {r2}\nMSE = {summary['MSE']:.4f}\n{equation}",
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=10,
        bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.75},
    )
    ax.set(
        xlabel="Measured",
        ylabel="Predicted",
        title=f"{summary['model']}-test\n{chart_target_name(target)}",
    )
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    ax.grid(color="#DDDDDD", lw=0.5)
    ax.tick_params(direction="in")
    fig.text(
        0.08,
        -0.025,
        "All Combined inputs; random test observations. Scores use uncalibrated predictions; units L/L/d.",
        fontsize=8,
    )
    save(fig, folder, summary["model"] + "_predicted_vs_measured")


def r2_bar(summaries, target, folder):
    fig, ax = plt.subplots(figsize=(7.5, 5))
    values = [row["R2"] for row in summaries]
    finite = [v if np.isfinite(v) else 0 for v in values]
    bars = ax.bar(
        MODEL_NAMES,
        finite,
        color=["#C7D8A5", "#B9D9AD", "#A8D5BC", "#9ECDB2", "#B9E1BB"],
        edgecolor="#555555",
        lw=0.6,
    )
    for bar, value in zip(bars, values):
        text = f"{value:.4f}" if np.isfinite(value) else "undefined"
        ax.annotate(
            text,
            (bar.get_x() + bar.get_width() / 2, bar.get_height()),
            xytext=(0, 4 if bar.get_height() >= 0 else -14),
            textcoords="offset points",
            ha="center",
            fontsize=10,
        )
    ax.axhline(0, color="#555555", lw=0.7)
    ax.margins(y=0.18)
    ax.set(
        xlabel="Machine learning model",
        ylabel="R²",
        title=f"R² comparison\n{chart_target_name(target)}",
    )
    ax.grid(axis="y", color="#DDDDDD", lw=0.5)
    fig.text(
        0.08,
        -0.025,
        "All Combined inputs; identical random test observations. Negative R² values are retained.",
        fontsize=8,
    )
    save(fig, folder, "r2_model_comparison")


def production_3d(frame, target, predicted, model, folder):
    """One 3D chart per reactor run so restarted cultivation days never overlap."""
    outputs = []
    multiple = frame.run_id.nunique() > 1
    for run_id, run in frame.groupby("run_id", sort=False):
        indices = run.index.to_numpy()
        days = run.cultivation_day.to_numpy()
        actual = run[target].to_numpy()
        prediction = np.asarray(predicted)[indices]
        fig = plt.figure(figsize=(10, 6))
        ax = fig.add_subplot(111, projection="3d")
        vertices = [
            [(days[0], 0), *list(zip(days, values)), (days[-1], 0)]
            for values in [actual, prediction]
        ]
        ribbons = PolyCollection(
            vertices,
            facecolors=["blue", "red"],
            alpha=0.68,
            edgecolors=["blue", "red"],
            linewidths=0.5,
        )
        ax.add_collection3d(ribbons, zs=[0, 1], zdir="y")
        ax.set_xlim(days.min(), days.max() if np.ptp(days) > 0 else days.min() + 1)
        ax.set_ylim(-0.15, 1.15)
        ax.set_yticks([])
        fig.legend(
            handles=[
                Patch(color="blue", alpha=0.68, label="Experimental"),
                Patch(color="red", alpha=0.68, label="Predicted"),
            ],
            loc="upper left",
            bbox_to_anchor=(0.08, 0.79),
            frameon=False,
            fontsize=10,
        )
        low = min(0, float(actual.min()), float(prediction.min()))
        high = max(float(actual.max()), float(prediction.max()))
        ax.set_zlim(low, high + (high - low) * 0.08 if high > low else low + 1)
        ax.set_xlabel("Cultivation time, day", labelpad=8)
        ax.set_zlabel("")
        ax.text2D(
            1.16,
            0.52,
            chart_target_name(target),
            transform=ax.transAxes,
            rotation=90,
            va="center",
            ha="left",
            fontsize=10,
        )
        ax.set_title(
            f"Experimental and predicted production — {model}\n{chart_target_name(target)}",
            fontsize=14,
        )
        ax.view_init(elev=24, azim=-63)
        ax.set_box_aspect((1.8, 0.65, 1.1))
        fig.subplots_adjust(left=0.04, right=0.82, bottom=0.13, top=0.84)
        for axis in [ax.xaxis, ax.yaxis, ax.zaxis]:
            axis.pane.set_facecolor((0.96, 0.96, 0.96, 0.3))
        fig.text(
            0.07,
            0.025,
            "Full retained series: fitted training and random-test observations are both included. Production units L/L/d.",
            fontsize=8,
        )
        filename = "production_timeline_3d" + (
            f"_run_{int(run_id)+1}" if multiple else ""
        )
        save(fig, folder, filename, tight=False)
        outputs.append(filename + ".png")
    return outputs


def prediction_outputs(frame, target, predictions, train, test, feature_count, folder):
    """Export the five full-input models on a common, explicitly identified split."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    actual = frame[target].to_numpy()
    summaries = prediction_summary(actual, predictions, test)
    comparison = pd.DataFrame(summaries)
    comparison["feature_count"] = feature_count
    comparison.to_csv(
        folder / "all_feature_model_metrics.csv", index=False, encoding="utf-8-sig"
    )
    data = frame[["excel_row", "cultivation_day", "run_id"]].copy()
    data["partition"] = "not_scored"
    data.loc[data.index[train], "partition"] = "training"
    data.loc[data.index[test], "partition"] = "test"
    data["measured_production"] = actual
    for model in MODEL_NAMES:
        # Promote float32 predictions before CSV serialization to retain their
        # exact numeric values when the CSV is read back as float64.
        data[model] = np.asarray(predictions[model], dtype=np.float64)
    data.to_csv(
        folder / "predictions_all_features.csv", index=False, encoding="utf-8-sig"
    )
    with plt.rc_context(
        {"font.family": "DejaVu Serif", "font.size": 11, "axes.axisbelow": True}
    ):
        for summary in summaries:
            prediction_scatter(
                actual, predictions[summary["model"]], test, summary, target, folder
            )
        r2_bar(summaries, target, folder)
        best = min(summaries, key=lambda row: row["MSE"])["model"]
        timelines = production_3d(frame, target, predictions[best], best, folder)
    safe_summaries = [
        {
            key: (
                None if isinstance(value, float) and not np.isfinite(value) else value
            )
            for key, value in row.items()
        }
        for row in summaries
    ]
    return {
        "all_input_feature_count": feature_count,
        "test_observations": len(test),
        "scatter_scope": "Five all-input models on identical test observations; not each model best observed prefix",
        "fit_line": "OLS predicted versus measured on test points; descriptive only, never used to recalibrate scores",
        "all_input_metrics": safe_summaries,
        "timeline_model": best,
        "timeline_selection": "Descriptive lowest test MSE among the five all-input models; not independent model selection",
        "timeline_scope": "Full retained series includes fitted training and random-test observations; not a future forecast",
        "timeline_files": timelines,
        "CSV_files": ["all_feature_model_metrics.csv", "predictions_all_features.csv"],
    }
