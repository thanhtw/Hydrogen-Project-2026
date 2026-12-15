"""Individual figures for chronological coupled-reactor forecasting."""

from pathlib import Path
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .coupled_data import CONFIG_LABELS, SELECTED

COLORS = {
    "s1_hpr": "#E8B04B",
    "s1_features": "#B9772A",
    "s1_all": "#8A4F1D",
    "persistence": "#777777",
    "mpr_history": "#9B7AAA",
    "stage2": "#257F99",
    "stage2_hpr": "#39A47D",
    "stage2_process": "#D79B32",
    "stage2_both": "#C75C5C",
    SELECTED: "#2F4B9A",
}
STAGE_COLORS = {"Stage 1": "#D79B32", "Stage 2": "#257F99"}


def save(fig, folder, name):
    Path(folder).mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(Path(folder) / (name + ".png"), dpi=220, bbox_inches="tight")
    plt.close(fig)


def performance_plots(evaluation, folder):
    selected = evaluation.selected
    for metric in ["CV_MSE", "MSE", "R2"]:
        fig, ax = plt.subplots(figsize=(9, 5))
        values = selected[metric].to_numpy()
        bars = ax.bar(
            [CONFIG_LABELS[c] for c in selected.configuration],
            values,
            color=[COLORS[c] for c in selected.configuration],
        )
        ax.bar_label(bars, fmt="%.4f", padding=3, fontsize=8)
        ax.axhline(0, color="gray", lw=0.7)
        plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
        ax.set(
            title=(
                "Forward-validation MSE"
                if metric == "CV_MSE"
                else "Held-out " + ("R²" if metric == "R2" else "MSE")
            )
            + "\nMethane production rate",
            ylabel="R²" if metric == "R2" else "MSE",
        )
        ax.grid(axis="y", color="#DDDDDD", lw=0.6)
        ax.set_axisbelow(True)
        ax.margins(y=0.2)
        save(
            fig,
            folder,
            {
                "CV_MSE": "validation_mse_comparison",
                "MSE": "test_mse_comparison",
                "R2": "test_r2_comparison",
            }[metric],
        )
    fig, ax = plt.subplots(figsize=(11, 4.2))
    ax.axis("off")
    rows = [
        [
            CONFIG_LABELS[r.configuration],
            r.model,
            int(r.history_days),
            int(r.upstream_delay_days),
            int(r.input_count),
            f"{r.CV_MSE:.4f}",
            f"{r.MSE:.4f}",
            f"{r.R2:.3f}",
        ]
        for r in selected.itertuples()
    ]
    table = ax.table(
        cellText=rows,
        colLabels=[
            "Input set",
            "Model",
            "History",
            "Delay",
            "Inputs",
            "CV MSE",
            "Test MSE",
            "Test R²",
        ],
        loc="center",
        cellLoc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1, 1.65)
    for (r, _), cell in table.get_celld().items():
        cell.set_facecolor("#257F99" if r == 0 else ("#F1F5F9" if r % 2 else "white"))
        cell.set_edgecolor("white")
        if r == 0:
            cell.set_text_props(color="white", weight="bold")
    ax.set_title(
        "Chronological model and input-set comparison\nMethane production rate"
    )
    save(fig, folder, "selected_models_table")


def timeline_plots(evaluation, folder):
    data = evaluation.predictions.iloc[evaluation.split :]
    for configuration in [
        "stage2",
        "stage2_hpr",
        "stage2_process",
        "stage2_both",
        SELECTED,
    ]:
        if configuration not in set(evaluation.selected.configuration):
            continue
        row = evaluation.selected.set_index("configuration").loc[configuration]
        fig, ax = plt.subplots(figsize=(10, 4.7))
        for j, (_, run) in enumerate(data.groupby("run_id", sort=False)):
            ax.plot(
                run.target_day,
                run.target_MPR,
                "ko-",
                ms=3,
                lw=1,
                label="Measured" if j == 0 else None,
            )
            ax.plot(
                run.target_day,
                run[row.prediction_column],
                color=COLORS[configuration],
                marker="o",
                ms=3,
                label=CONFIG_LABELS[configuration] + " prediction" if j == 0 else None,
            )
            ax.plot(
                run.target_day,
                run.persistence,
                color="gray",
                ls="--",
                label="Persistence" if j == 0 else None,
            )
        ax.set(
            title="Held-out next-day Methane production rate\n"
            + CONFIG_LABELS[configuration]
            + " — "
            + row.model,
            xlabel="Target cultivation day",
            ylabel="Methane production rate",
        )
        ax.grid(color="#DDDDDD", lw=0.6)
        ax.legend(fontsize=9)
        save(fig, folder, "timeline_" + configuration)
    fig, ax = plt.subplots(figsize=(10, 4.7))
    winner = evaluation.overall
    for j, (_, run) in enumerate(data.groupby("run_id", sort=False)):
        ax.plot(
            run.target_day,
            run.target_MPR,
            "ko-",
            ms=3,
            lw=1,
            label="Measured" if j == 0 else None,
        )
        ax.plot(
            run.target_day,
            run[winner],
            "r-o",
            ms=3,
            lw=1,
            label="CV-selected prediction" if j == 0 else None,
        )
        ax.plot(
            run.target_day,
            run.persistence,
            color="gray",
            ls="--",
            label="Persistence" if j == 0 else None,
        )
    ax.set(
        title="Validation-selected next-day Methane prediction",
        xlabel="Target cultivation day",
        ylabel="Methane production rate",
    )
    ax.grid(color="#DDDDDD", lw=0.6)
    ax.legend()
    save(fig, folder, "selected_forecast_timeline")
    fig, ax = plt.subplots(figsize=(6.5, 5))
    actual = data.target_MPR.to_numpy()
    pred = data[winner].to_numpy()
    ax.scatter(actual, pred, s=30, color="#257F99")
    lo = min(actual.min(), pred.min())
    hi = max(actual.max(), pred.max())
    ax.plot([lo, hi], [lo, hi], "r--", label="Ideal y = x")
    ax.set(
        title="Chronological held-out prediction\nMethane production rate",
        xlabel="Measured",
        ylabel="Predicted",
    )
    ax.legend()
    ax.grid(color="#DDDDDD", lw=0.5)
    save(fig, folder, "selected_predicted_vs_measured")


def delay_plot(evaluation, folder):
    fig, ax = plt.subplots(figsize=(8.5, 5))
    for configuration in ["stage2_hpr", "stage2_process", "stage2_both", SELECTED]:
        subset = evaluation.candidates[
            evaluation.candidates.configuration.eq(configuration)
        ]
        best = subset.groupby("upstream_delay_days").CV_MSE.min()
        ax.plot(
            best.index,
            best.values,
            marker="o",
            color=COLORS[configuration],
            label=CONFIG_LABELS[configuration],
        )
    baseline = evaluation.selected.set_index("configuration").loc["stage2", "CV_MSE"]
    ax.axhline(baseline, ls="--", color=COLORS["stage2"], label="Stage 2 only")
    ax.set(
        title="Validation error versus upstream delay",
        xlabel="Delay relative to decision day",
        ylabel="Forward-validation MSE",
    )
    ax.grid(color="#DDDDDD", lw=0.6)
    ax.legend()
    save(fig, folder, "delay_validation_mse")


def correlation_plots(correlations, folder):
    for metric, name in [
        ("correlation", "lagged_correlation"),
        ("first_difference_correlation", "lagged_difference_correlation"),
    ]:
        table = correlations.pivot(
            index="upstream_variable", columns="delay_days", values=metric
        )
        fig, ax = plt.subplots(figsize=(9, max(4, len(table) * 0.35)))
        im = ax.imshow(table.to_numpy(), vmin=-1, vmax=1, cmap="RdBu_r", aspect="auto")
        ax.set_yticks(range(len(table)))
        ax.set_yticklabels(table.index, fontsize=9)
        ax.set_xticks(range(len(table.columns)))
        ax.set_xticklabels(table.columns)
        for i in range(len(table)):
            for j in range(len(table.columns)):
                value = table.iloc[i, j]
                if np.isfinite(value):
                    ax.text(j, i, f"{value:.2f}", ha="center", va="center", fontsize=8)
        ax.set(
            title="Development-only "
            + (
                "first-difference association"
                if metric.startswith("first")
                else "lagged association"
            )
            + "\nUpstream measurements versus next-day Methane production",
            xlabel="Upstream delay relative to decision day",
        )
        fig.colorbar(im, ax=ax, label="Correlation")
        save(fig, folder, name)


def acf_plot(table, folder, name, title):
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.stem(table.lag_days, table.autocorrelation)
    ax.axhline(0, color="gray", lw=0.7)
    ax.set(title=title, xlabel="Lag in days", ylabel="Autocorrelation")
    ax.set_xticks(table.lag_days)
    ax.grid(color="#DDDDDD", lw=0.5)
    save(fig, folder, name)


def benefit_plot(bootstrap, folder):
    fig, ax = plt.subplots(figsize=(9, 5))
    x = np.arange(len(bootstrap))
    v = bootstrap.MSE_benefit_vs_stage2.to_numpy()
    ax.errorbar(
        x,
        v,
        yerr=[
            np.maximum(0, v - bootstrap.bootstrap_lower),
            np.maximum(0, bootstrap.bootstrap_upper - v),
        ],
        fmt="o",
        color="#257F99",
        capsize=4,
    )
    ax.axhline(0, color="gray", ls="--")
    ax.set_xticks(x)
    ax.set_xticklabels([CONFIG_LABELS[c] for c in bootstrap.configuration], rotation=30, ha="right")
    # Symmetric log scale: the small gains (~0.01) stay visible next to the
    # large losses of the stage-1-only sets (~-0.8).
    ax.set_yscale("symlog", linthresh=0.01)
    ax.set(
        title="Paired held-out improvement over Stage 2 only\nExploratory moving-block bootstrap",
        ylabel="MSE benefit: positive is improvement",
    )
    ax.grid(axis="y", color="#DDDDDD", lw=0.6)
    save(fig, folder, "upstream_benefit_uncertainty")


def importance_plot(ranking, folder):
    """Importance rate (%) of every stage-1/stage-2 measurement, development only."""
    shown = ranking.iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, max(4, 0.42 * len(shown))))
    bars = ax.barh(
        shown.variable,
        shown.importance_rate_percent,
        color=[STAGE_COLORS[s] for s in shown.stage],
    )
    ax.bar_label(bars, fmt="%.1f%%", padding=3, fontsize=8)
    from matplotlib.patches import Patch

    ax.legend(
        handles=[Patch(color=c, label=s) for s, c in STAGE_COLORS.items()],
        loc="lower right",
    )
    ax.set(
        title="Importance rate for next-day Methane production\n"
        "Development days only; mean of level, change and forest scores",
        xlabel="Importance rate (%)",
    )
    ax.grid(axis="x", color="#DDDDDD", lw=0.6)
    ax.set_axisbelow(True)
    ax.margins(x=0.15)
    save(fig, folder, "feature_importance_rate")


def cross_stage_plots(table, folder, lag=0):
    """Stage-1 (rows) versus stage-2 (columns) correlation heatmaps."""
    subset = table[table.stage1_lag_days.eq(lag)]
    for metric, name, label in [
        ("correlation", "cross_stage_correlation", "level"),
        (
            "first_difference_correlation",
            "cross_stage_difference_correlation",
            "day-to-day change",
        ),
    ]:
        grid = subset.pivot(
            index="stage1_variable", columns="stage2_variable", values=metric
        )
        grid = grid.reindex(
            index=list(dict.fromkeys(subset.stage1_variable)),
            columns=list(dict.fromkeys(subset.stage2_variable)),
        )
        fig, ax = plt.subplots(
            figsize=(1.0 * len(grid.columns) + 3, 0.5 * len(grid) + 2.2)
        )
        im = ax.imshow(grid.to_numpy(), vmin=-1, vmax=1, cmap="RdBu_r", aspect="auto")
        ax.set_yticks(range(len(grid)))
        ax.set_yticklabels(grid.index, fontsize=9)
        ax.set_xticks(range(len(grid.columns)))
        ax.set_xticklabels(grid.columns, rotation=35, ha="right", fontsize=9)
        for i in range(len(grid)):
            for j in range(len(grid.columns)):
                value = grid.iloc[i, j]
                if np.isfinite(value):
                    ax.text(
                        j,
                        i,
                        f"{value:.2f}",
                        ha="center",
                        va="center",
                        fontsize=8,
                        color="white" if abs(value) > 0.6 else "black",
                    )
        ax.set(
            title=f"Stage 1 versus stage 2 {label} correlation (same day)\n"
            "Development days only",
            xlabel="Stage-2 measurement",
            ylabel="Stage-1 measurement",
        )
        fig.colorbar(im, ax=ax, label="Pearson r")
        save(fig, folder, name)


def top_k_plot(evaluation, folder):
    """Best forward-validation MSE for each number of selected measurements."""
    subset = evaluation.candidates[evaluation.candidates.configuration.eq(SELECTED)]
    if subset.empty:
        return
    reference = evaluation.selected.set_index("configuration")
    fig, ax = plt.subplots(figsize=(8.5, 5))
    for model, marker in zip(sorted(subset.model.unique()), "osD"):
        best = subset[subset.model.eq(model)].groupby("top_k").CV_MSE.min()
        ax.plot(best.index, best.values, marker=marker, label=model)
    for configuration, style in [("stage2", "--"), ("stage2_both", ":")]:
        ax.axhline(
            reference.loc[configuration, "CV_MSE"],
            ls=style,
            color=COLORS[configuration],
            label=CONFIG_LABELS[configuration] + " (all inputs)",
        )
    ax.axhline(
        reference.loc["persistence", "CV_MSE"],
        ls="-.",
        color=COLORS["persistence"],
        label="Persistence",
    )
    chosen = reference.loc[SELECTED]
    ax.scatter(
        [chosen.top_k], [chosen.CV_MSE], s=160, facecolors="none", edgecolors="red",
        lw=1.6, zorder=5, label="Selected",
    )
    ax.set(
        title="Validation error versus number of selected measurements\n"
        "Top-k ranked stage-1 + stage-2 measurements plus MPR history",
        xlabel="Number of selected measurements (k)",
        ylabel="Forward-validation MSE",
    )
    ax.set_xticks(sorted(subset.top_k.unique()))
    ax.grid(color="#DDDDDD", lw=0.6)
    ax.legend(fontsize=8)
    save(fig, folder, "selected_k_validation_mse")
