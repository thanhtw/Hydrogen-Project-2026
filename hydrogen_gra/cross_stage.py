"""Can stage-1 features and stage-1 output (HPR) predict stage-2 output (MPR)?

For each scale, stage-1 values of day t − lag (lag 0–3 days, same run) are
aligned with stage-2 MPR of day t. The five paper models are scored by
repeated shuffled 5-fold CV and by time-ordered 5-fold CV for these input sets:

- S1 HPR            stage-1 output only
- S1 features       stage-1 features only
- S1 features + HPR stage-1 features and output
- S2 features       stage-2 features of day t (reference: the stage's own state)
- S2 + S1           stage-2 features plus stage-1 features and HPR

Every set is scored on the same aligned days of a lag, so the sets compare
fairly. A Random Forest with S1 features + HPR (lag 0) is explained by SHAP,
and each stage-1 signal's Pearson r with MPR is listed for every lag.
cross_stage_tests.py then checks whether the link survives the shared
operating periods (placebo, period hold-out, within-period, Granger-type
tests, energy per period).
Missing cells are filled by the project's preprocessing step first.
"""

from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import shap
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score
from sklearn.model_selection import KFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import MinMaxScaler

from .data import load_stage_groups, scale_key
from .models import MODEL_NAMES, paper_regressor
from .names import chart_feature_name
from .preprocessing import prepare_group_cohort
from .cross_stage_tests import run_tests
from .sensor_design import daily_table
from .sensor_scales import SCALES

LAGS = (0, 1, 2, 3)
REPEATS = 5
FOLDS = 5
SETS = ("S1 HPR", "S1 features", "S1 features + HPR", "S2 features", "S2 + S1")
SET_COLORS = {
    "S1 HPR": "#E8B04B", "S1 features": "#B9772A", "S1 features + HPR": "#8A4F1D",
    "S2 features": "#257F99", "S2 + S1": "#2F4B9A",
}


def _estimator(name):
    return TransformedTargetRegressor(
        regressor=make_pipeline(MinMaxScaler(), paper_regressor(name)),
        transformer=MinMaxScaler(),
    )


def _stage_table(dataset, prefix):
    frame = prepare_group_cohort(dataset)[0]
    names = {c: f"{prefix} {chart_feature_name(c)}" for c in dataset.features}
    table = frame[["run_id", "cultivation_day", *dataset.features, dataset.target]].rename(columns=names)
    return table, list(names.values()), dataset.target


def aligned(first, second, lag):
    """Stage-1 row of day t − lag next to the stage-2 row of day t (same run)."""
    s1, s1_cols, hpr = _stage_table(first, "S1")
    s2, s2_cols, mpr = _stage_table(second, "S2")
    s1 = s1.rename(columns={hpr: "S1 HPR"})
    s2 = s2.rename(columns={mpr: "MPR"})
    s1 = s1.assign(cultivation_day=s1.cultivation_day + lag)
    table = s2.merge(s1, on=["run_id", "cultivation_day"], how="inner")
    table = table.sort_values(["run_id", "cultivation_day"]).reset_index(drop=True)
    sets = {
        "S1 HPR": ["S1 HPR"],
        "S1 features": s1_cols,
        "S1 features + HPR": [*s1_cols, "S1 HPR"],
        "S2 features": s2_cols,
        "S2 + S1": [*s2_cols, *s1_cols, "S1 HPR"],
    }
    return table, sets


def score_sets(table, sets):
    y = table["MPR"].to_numpy(float)
    rows = []
    for name, columns in sets.items():
        X = table[columns].to_numpy(float)
        for model in MODEL_NAMES:
            r2 = [
                r2_score(y, cross_val_predict(_estimator(model), X, y,
                                              cv=KFold(FOLDS, shuffle=True, random_state=r)))
                for r in range(REPEATS)
            ]
            ordered = cross_val_predict(_estimator(model), X, y, cv=KFold(FOLDS))
            rows.append({
                "input_set": name, "inputs": len(columns), "model": model,
                "CV_R2_mean": float(np.mean(r2)), "CV_R2_sd": float(np.std(r2)),
                "time_ordered_CV_R2": float(r2_score(y, ordered)), "days": len(y),
            })
    return rows


def shap_table(table, columns):
    """RF (100 trees) on all aligned days; mean |SHAP| and low→high effect."""
    model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=1)
    X = table[columns]
    model.fit(X, table["MPR"])
    values = np.asarray(shap.TreeExplainer(model).shap_values(X))
    rows = []
    for i, c in enumerate(columns):
        low = X[c] <= X[c].quantile(0.25)
        high = X[c] >= X[c].quantile(0.75)
        rows.append({
            "input": c,
            "mean_abs_SHAP_L_per_L_per_day": float(np.abs(values[:, i]).mean()),
            "effect_low_to_high_quartile": float(values[high.to_numpy(), i].mean() - values[low.to_numpy(), i].mean()),
            "pearson_r_with_MPR": float(table[c].corr(table["MPR"])),
        })
    out = pd.DataFrame(rows).sort_values("mean_abs_SHAP_L_per_L_per_day", ascending=False)
    out["SHAP_share_percent"] = 100 * out.mean_abs_SHAP_L_per_L_per_day / out.mean_abs_SHAP_L_per_L_per_day.sum()
    return out.reset_index(drop=True), values, X


def lag_chart(scores, path, title):
    best = scores.groupby(["input_set", "lag"]).agg(
        shuffled=("CV_R2_mean", "max"), ordered=("time_ordered_CV_R2", "max")).reset_index()
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2), sharey=True)
    for ax, column, label in [(axes[0], "shuffled", f"Shuffled {REPEATS} × {FOLDS}-fold CV"),
                              (axes[1], "ordered", f"Time-ordered {FOLDS}-fold CV")]:
        for name in SETS:
            part = best[best.input_set == name].sort_values("lag")
            ax.plot(part.lag, part[column], marker="o", lw=2, color=SET_COLORS[name], label=name)
        ax.axhline(0, color="#777777", lw=0.8)
        ax.set_xticks(LAGS, [f"{d}" for d in LAGS])
        ax.set_xlabel("Stage-1 lag (days before the stage-2 day)")
        ax.set_title(label, fontsize=10)
        ax.grid(color="#DDDDDD", lw=0.6)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("Best R² of five models (MPR)")
    low = float(np.nanmin(best[["shuffled", "ordered"]].to_numpy()))
    axes[0].set_ylim(max(-1.5, min(-0.2, low - 0.1)), 1)
    fig.suptitle(title, fontsize=11)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=5, frameon=False, fontsize=8)
    fig.tight_layout(rect=(0, 0.07, 1, 0.95))
    fig.savefig(path, dpi=220)
    plt.close(fig)


def shap_chart(values, X, path, title):
    plt.figure()
    shap.summary_plot(values, X, show=False, plot_size=(9, max(3.5, 0.45 * X.shape[1] + 1)),
                      cmap=shap.plots.colors.red_blue, rng=42)
    ax = plt.gca()
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("SHAP value (effect on predicted MPR, L/L/d)")
    plt.gcf().tight_layout()
    plt.savefig(path, dpi=220, bbox_inches="tight")
    plt.close()


def correlation_chart(table, path, title):
    pivot = table.pivot(index="input", columns="lag", values="pearson_r")
    pivot = pivot.reindex(pivot.abs().max(axis=1).sort_values(ascending=False).index)
    fig, ax = plt.subplots(figsize=(6.5, 0.38 * len(pivot) + 1.4))
    image = ax.imshow(pivot.to_numpy(), cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
    ax.set_xticks(range(len(pivot.columns)), [f"lag {d}" for d in pivot.columns])
    ax.set_yticks(range(len(pivot)), pivot.index)
    for i in range(pivot.shape[0]):
        for j in range(pivot.shape[1]):
            v = pivot.iat[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=8,
                    color="white" if abs(v) > 0.6 else "black")
    fig.colorbar(image, ax=ax, label="Pearson r with MPR")
    ax.set_title(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)


def run(source, output, artifacts):
    datasets = load_stage_groups(source)
    summaries = {}
    for scale in sorted({scale_key(d.sheet) for d in datasets}):
        first = next(d for d in datasets if scale_key(d.sheet) == scale and d.stage == 1)
        second = next(d for d in datasets if scale_key(d.sheet) == scale and d.stage == 2)
        folder = Path(output) / scale
        folder.mkdir(parents=True, exist_ok=True)
        label = "Lab scale" if scale == "lab_scale" else "Pilot scale"
        rows, correlations = [], []
        for lag in LAGS:
            table, sets = aligned(first, second, lag)
            for row in score_sets(table, sets):
                rows.append({"lag_days": lag, **row})
            for c in sets["S1 features + HPR"]:
                correlations.append({"input": c, "lag": lag, "pearson_r": float(table[c].corr(table["MPR"])),
                                     "days": len(table)})
            print(f"{label}: lag {lag}, {len(table)} aligned days scored", flush=True)
        scores = pd.DataFrame(rows)
        scores.to_csv(folder / "cross_stage_scores.csv", index=False, encoding="utf-8-sig")
        lag_chart(scores.rename(columns={"lag_days": "lag"}), folder / "cross_stage_r2_by_lag.png",
                  f"{label}: predicting stage-2 MPR from stage-1 features and HPR")
        corr = pd.DataFrame(correlations)
        corr.to_csv(folder / "cross_stage_correlation.csv", index=False, encoding="utf-8-sig")
        correlation_chart(corr, folder / "cross_stage_correlation.png",
                          f"{label}: stage-1 signal of day t − lag vs MPR of day t")
        table, sets = aligned(first, second, 0)
        importance, values, X = shap_table(table, sets["S1 features + HPR"])
        importance.to_csv(folder / "cross_stage_shap_importance.csv", index=False, encoding="utf-8-sig")
        shap_chart(values, X, folder / "cross_stage_shap.png",
                   f"{label}: stage-1 features and HPR → same-day MPR (RF, SHAP)")
        best = scores.loc[scores.groupby(["input_set", "lag_days"]).CV_R2_mean.idxmax()]
        cfg = SCALES[scale]
        daily = daily_table(source, cfg)[0]
        tests = run_tests(aligned, first, second, cfg, daily, folder, label)
        print(f"{label}: period, placebo, hold-out, within-period, Granger and energy tests written", flush=True)
        summaries[scale] = {
            "link_tests": tests,
            "aligned_days_lag0": len(table),
            "best_CV_R2_by_set_and_lag": {
                f"{r.input_set} | lag {r.lag_days}": round(float(r.CV_R2_mean), 3) for r in best.itertuples()
            },
        }
    Path(artifacts).mkdir(parents=True, exist_ok=True)
    (Path(artifacts) / "cross_stage.json").write_text(json.dumps(summaries, indent=2, ensure_ascii=False))
    return summaries
