"""Single-chart image exports for model selection and experimental priorities."""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import shap
from .models import MODEL_NAMES, model
from .names import feature_name, label_name

COLORS = dict(zip(MODEL_NAMES, ["blue", "orange", "green", "purple", "red"]))
MARKERS = dict(zip(MODEL_NAMES, ["s", "^", "v", "o", "D"]))
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.axisbelow": True,
        "axes.edgecolor": "#BBBBBB",
        "grid.color": "#DDDDDD",
        "grid.linewidth": 0.7,
    }
)


def save(fig, folder, name):
    Path(folder).mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(Path(folder) / f"{name}.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def curve_plot(result, folder, title):
    for metric, ylabel in [
        ("MSE", "Forward validation MSE (L/L/d)²"),
        ("R2", "Forward validation R²"),
    ]:
        fig, ax = plt.subplots(figsize=(8, 5))
        for name in MODEL_NAMES:
            rows = result.curves[result.curves.model.eq(name)]
            best = rows.loc[rows.MSE.idxmin()]
            ax.plot(
                rows.k,
                rows[metric],
                color=COLORS[name],
                marker=MARKERS[name],
                label=f"{name} (best k={int(best.k)})",
            )
            ax.scatter(
                [best.k],
                [best[metric]],
                marker="*",
                s=140,
                color=COLORS[name],
                zorder=4,
            )
        baseline = result.curves[result.curves.model.eq("Mean baseline")].iloc[0]
        ax.axhline(
            baseline[metric], color="gray", linestyle="--", label="Mean baseline"
        )
        persistence = result.curves[result.curves.model.eq("Persistence")]
        if len(persistence):
            ax.axhline(
                persistence.iloc[0][metric],
                color="black",
                linestyle=":",
                label="Persistence",
            )
        ax.set(
            title=f"{metric} vs Feature Number\n{title}",
            xlabel="Number of top GRA features",
            ylabel=ylabel,
        )
        ax.grid()
        ax.legend()
        save(fig, folder, f"{metric.lower()}_vs_feature_count")


def evaluation_plots(result, folder, title, full=True):
    curve_plot(result, folder, title)
    for metric in ["MSE", "R2"]:
        fig, ax = plt.subplots(figsize=(8, 5))
        rows = result.metrics
        bars = ax.bar(
            rows.model, rows[metric], color=[COLORS.get(m, "gray") for m in rows.model]
        )
        ax.bar_label(bars, fmt="%.3f", padding=3, fontsize=9)
        ax.axhline(0, color="gray", linewidth=0.7)
        ax.margins(y=0.2)
        ax.grid(axis="y")
        ax.tick_params(axis="x", labelrotation=20)
        ax.set(
            title=f"Held-out {metric} | CV selects {result.selected}\n{title}",
            ylabel=f"{metric} (L/L/d)²" if metric == "MSE" else "R²",
        )
        save(fig, folder, f"test_{metric.lower()}_by_model")
    fig, ax = plt.subplots(figsize=(10, 3.5))
    ax.axis("off")
    entries = [
        [r.model, int(r.k), f"{r.CV_MSE:.4f}", f"{r.MSE:.4f}", f"{r.R2:.4f}"]
        for r in result.metrics.itertuples()
    ]
    table = ax.table(
        cellText=entries,
        colLabels=["Model", "Selected feature count", "CV MSE", "Test MSE", "Test R²"],
        loc="center",
        cellLoc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 1.55)
    for (row, _), cell in table.get_celld().items():
        cell.set_edgecolor("white")
        cell.set_facecolor(
            "#028090" if row == 0 else ("#F1F5F9" if row % 2 else "white")
        )
        if row == 0:
            cell.set_text_props(color="white", weight="bold")
    ax.set_title(f"Validation selects {result.selected}\n{title}", fontsize=12)
    save(fig, folder, "model_and_feature_selection")
    split = result.split
    actual = result.predictions.actual.to_numpy()
    predicted = result.predictions[result.selected].to_numpy()
    for scope, start in (
        [("held_out", split), ("full", 0)] if full else [("held_out", split)]
    ):
        fig, ax = plt.subplots(figsize=(11, 4.5))
        days = result.frame.cultivation_day.to_numpy()
        runs = result.frame.run_id.to_numpy()
        # Acquisition order avoids overlaying distinct pilot runs with repeated days.
        x = np.arange(len(actual))
        inds = np.arange(start, len(actual))
        segments = np.split(inds, np.flatnonzero(np.diff(runs[inds]) != 0) + 1)
        for j, seg in enumerate(segments):
            ax.plot(
                x[seg],
                actual[seg],
                color="blue",
                linewidth=1,
                label="Experimental" if j == 0 else None,
            )
            ax.fill_between(x[seg], actual[seg], 0, color="blue", alpha=0.28)
            ax.plot(
                x[seg],
                predicted[seg],
                color="red",
                linewidth=1.2,
                label=f"Predicted ({result.selected})" if j == 0 else None,
            )
        ticks = inds[np.linspace(0, len(inds) - 1, min(9, len(inds))).astype(int)]
        ax.set_xticks(ticks)
        ax.set_xticklabels([f"R{runs[t]+1}:d{days[t]:g}" for t in ticks])
        if scope == "full":
            ax.axvline(split, color="gray", linestyle="--", label="Held-out starts")
        ax.set(
            title=f"Predicted {label_name(result.label)}\n{title}",
            xlabel="Acquisition order (tick labels: run / cultivation day)",
            ylabel=label_name(result.label),
        )
        ax.legend()
        ax.grid()
        if scope == "full":
            fig.text(
                0.1,
                -0.035,
                "Before split: fitted development predictions. After split: held-out predictions.",
                fontsize=9,
            )
        save(fig, folder, f"production_timeline_{scope}")
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.scatter(actual[split:], predicted[split:], color="#70A7CF", s=30)
    lo = min(actual[split:].min(), predicted[split:].min())
    hi = max(actual[split:].max(), predicted[split:].max())
    ax.plot([lo, hi], [lo, hi], "r--", label="Ideal y = x")
    ax.set(
        title=f"{result.selected} | held-out observations\n{title}",
        xlabel="Experimental " + label_name(result.label),
        ylabel="Predicted " + label_name(result.label),
    )
    ax.legend()
    ax.grid()
    save(fig, folder, "predicted_vs_experimental")


def importance_plots(result, folder, title):
    rank = result.ranking
    fig, ax = plt.subplots(figsize=(9, max(5, len(rank) * 0.4)))
    rows = rank.iloc[::-1]
    ax.barh(
        [feature_name(f) for f in rows.index],
        rows.grey_grade,
        color=plt.cm.Greens(np.linspace(0.4, 0.9, len(rows))),
    )
    for i, value in enumerate(rows.grey_grade):
        ax.text(value + 0.01, i, f"{value:.3f}", va="center", fontsize=9)
    ax.set(
        xlim=(0, 1.05),
        xlabel="Grey relation degree (ξ = 0.5)",
        title=f"GRA ranking for {label_name(result.label)} — development data\n{title}",
    )
    ax.grid(axis="x")
    save(fig, folder, "gra_ranking")
    fig, ax = plt.subplots(figsize=(9, max(5, len(rank) * 0.35)))
    stability = result.fold_ranks.reindex(rank.index)
    for col in stability:
        ax.scatter(stability[col], np.arange(len(stability)), label=col, s=30)
    ax.set_yticks(np.arange(len(stability)))
    ax.set_yticklabels([feature_name(f) for f in stability.index])
    ax.invert_yaxis()
    ax.set(
        xlabel="GRA rank (1 = highest; missing = unavailable in fold)",
        title=f"GRA rank stability: {label_name(result.label)}\n{title}",
    )
    ax.grid(axis="x")
    ax.legend()
    save(fig, folder, "gra_rank_stability")
    # All-feature RF is an explanatory comparator, not the recommended predictor.
    X = result.frame[result.features].iloc[: result.split]
    y = result.frame[result.label].iloc[: result.split]
    rf = model("RF").fit(X, y)
    pipe = rf.regressor_
    filled = pipe.steps[0][1].transform(X)
    scaled = pipe.steps[1][1].transform(filled)
    values = (
        shap.TreeExplainer(pipe.steps[2][1]).shap_values(scaled)
        * rf.transformer_.scale_[0]
    )
    mean = float(rf.transformer_.mean_[0])
    explainer = shap.TreeExplainer(pipe.steps[2][1])
    base = (
        float(np.asarray(explainer.expected_value).item()) * rf.transformer_.scale_[0]
        + mean
    )
    np.testing.assert_allclose(base + values.sum(axis=1), rf.predict(X), atol=1e-6)
    beeswarm(
        values,
        filled,
        result.features,
        folder,
        "shap_all_feature_rf",
        f"Random Forest: {label_name(result.label)} — development explanations\n{title}",
    )
    mean_abs = np.abs(values).mean(axis=0)
    order = np.argsort(mean_abs)
    fig, ax = plt.subplots(figsize=(9, max(5, len(order) * 0.4)))
    ax.barh(
        [feature_name(f) for f in np.array(result.features)[order]],
        mean_abs[order],
        color="#028090",
    )
    ax.set(
        xlabel="Mean |SHAP value| (L/L/d)",
        title=f"Feature priorities for {label_name(result.label)} — Random Forest\n{title}",
    )
    ax.grid(axis="x")
    save(fig, folder, "shap_feature_importance")
    chosen = result.estimators[result.selected]
    names = chosen["features"]

    # Explain the full deployed pipeline, including imputation and inverse target scale.
    def predict(data):
        return chosen["estimator"].predict(pd.DataFrame(data, columns=names))

    if not names:
        return {
            "all_feature_RF_mean_abs_SHAP": dict(
                zip(result.features, mean_abs.tolist())
            ),
            "selected_model_has_no_feature_contributions": True,
        }
    background = X[names]
    masker = shap.maskers.Independent(background, max_samples=len(background))
    explain = shap.Explainer(predict, masker, algorithm="permutation", seed=42)
    data = result.frame[names].iloc[result.split :]
    explanation = explain(data, max_evals=(2 * len(names) + 1) * 5)
    np.testing.assert_allclose(
        explanation.base_values + explanation.values.sum(axis=1),
        predict(data),
        atol=1e-6,
    )
    beeswarm(
        explanation.values,
        data.to_numpy(),
        names,
        folder,
        "shap_selected_model_test",
        f"{result.selected}: {label_name(result.label)} — held-out explanations\n{title}",
    )
    return {
        "all_feature_RF_mean_abs_SHAP": dict(zip(result.features, mean_abs.tolist())),
        "all_feature_RF_is_explanatory_comparator": True,
    }


def beeswarm(values, data, features, folder, filename, title):
    plt.figure()
    shap.summary_plot(
        values,
        data,
        feature_names=[feature_name(f) for f in features],
        max_display=len(features),
        show=False,
        plot_size=(10, max(5, len(features) * 0.4)),
        cmap="RdBu_r",
        alpha=0.8,
        rng=42,
    )
    fig = plt.gcf()
    ax = plt.gca()
    ax.set_title(title)
    ax.set_xlabel("SHAP value (impact on prediction, L/L/d)")
    save(fig, folder, filename)


def scenario_comparison(results, folder, title):
    """Paired phase-2 baselines and linked inputs share exactly the same rows."""
    fig, ax = plt.subplots(figsize=(12, 5))
    names, mse = [], []
    for name, result in results.items():
        row = result.metrics.set_index("model").loc[result.selected]
        names.append(
            (
                "Methane production rate\nStage-2 measurements only"
                if name == "Phase 2 only"
                else "Methane production rate\nStage-2 measurements + predicted\nHydrogen production rate"
            )
            + f"\n{result.selected}"
        )
        mse.append(row.MSE)
    bars = ax.bar(names, mse, color=["#028090", "#00A896"])
    ax.bar_label(bars, fmt="%.4f", padding=3)
    ax.margins(y=0.2)
    ax.grid(axis="y")
    ax.set(
        title=f"Phase-1 → Phase-2 Input Comparison\n{title}",
        ylabel="Held-out MSE (L/L/d)²",
    )
    save(fig, folder, "phase_link_comparison")
