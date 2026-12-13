"""What do daily-change (Δ) inputs add compared with level inputs?

The Combined set is split into
- Level inputs: values as measured that day (gas content, pH, ORP, removal %);
- Delta inputs: day-to-day changes (ΔH2, ΔCO2, ΔCH4, ΔpH1, ΔORP).
(ΔpH2 is pH minus a fixed reference, i.e. a level; it is already dropped
from Combined as a duplicate of pH.)

Each input set (Level, Delta, Level + Delta) is scored for two targets:
- production level on the same day (what the feature analysis predicts);
- daily change in production (today minus yesterday, consecutive days of
  one run), the quantity a change input describes.
A second variant leaves out the produced gas's own content and its change
(H2 for stage 1, CH4 for stage 2), because production = gas flow x content.

Scores: best and mean R² of the five models under repeated 5-fold CV and
time-ordered 5-fold CV; Delta share of mean |SHAP| in a Level + Delta Random
Forest; and each input's Pearson r with both targets.
"""

from pathlib import Path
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

from .models import MODEL_NAMES, paper_regressor
from .names import chart_feature_name

REPEATS = 5
FOLDS = 5
SETS = ("Level", "Delta", "Level + Delta")
SET_COLORS = {"Level": "#257de0", "Delta": "#f47230", "Level + Delta": "#00b894"}
TARGETS = ("Production level", "Daily change in production")


def is_delta(column):
    return column.split(": ", 1)[1].startswith("Δ")


def own_gas(column, stage):
    header = column.split(": ", 1)[1].replace("Δ", "")
    return header.startswith("H2" if stage == 1 else "CH4")


def daily_change(frame, target):
    """Today minus yesterday within a run; NaN where the days are not consecutive."""
    consecutive = frame.run_id.eq(frame.run_id.shift()) & frame.cultivation_day.diff().eq(1)
    return frame[target].diff().where(consecutive)


def _estimator(name):
    return TransformedTargetRegressor(
        regressor=make_pipeline(MinMaxScaler(), paper_regressor(name)),
        transformer=MinMaxScaler(),
    )


def _scores(X, y):
    rows = []
    for name in MODEL_NAMES:
        shuffled = [
            r2_score(y, cross_val_predict(
                _estimator(name), X, y,
                cv=KFold(FOLDS, shuffle=True, random_state=r), n_jobs=-1))
            for r in range(REPEATS)
        ]
        ordered = r2_score(y, cross_val_predict(_estimator(name), X, y, cv=KFold(FOLDS)))
        rows.append((name, float(np.mean(shuffled)), float(ordered)))
    return rows


def _delta_shap_share(X, y, delta_mask):
    model = RandomForestRegressor(n_estimators=200, random_state=42, n_jobs=-1)
    model.fit(X, y)
    values = np.abs(shap.TreeExplainer(model).shap_values(X)).mean(axis=0)
    return float(values[delta_mask].sum() / values.sum())


def analyse(frame, columns, target, stage):
    change = daily_change(frame, target)
    targets = {TARGETS[0]: frame[target], TARGETS[1]: change}
    variants = {
        "All Combined inputs": columns,
        "Without own gas content": [c for c in columns if not own_gas(c, stage)],
    }
    score_rows, share_rows = [], []
    for variant, cols in variants.items():
        level = [c for c in cols if not is_delta(c)]
        delta = [c for c in cols if is_delta(c)]
        sets = {"Level": level, "Delta": delta, "Level + Delta": level + delta}
        for target_name, y in targets.items():
            keep = y.notna().to_numpy()
            yv = y.to_numpy(float)[keep]
            for set_name, set_cols in sets.items():
                if not set_cols:
                    continue
                X = frame.loc[keep, set_cols].to_numpy(float)
                for model, cv, ordered in _scores(X, yv):
                    score_rows.append({
                        "variant": variant, "target": target_name, "input_set": set_name,
                        "inputs": len(set_cols), "rows": int(keep.sum()), "model": model,
                        "CV_R2_mean": cv, "time_ordered_CV_R2": ordered,
                        "input_names": "; ".join(chart_feature_name(c) for c in set_cols),
                    })
            if level and delta:
                X = frame.loc[keep, level + delta].to_numpy(float)
                mask = np.array([False] * len(level) + [True] * len(delta))
                share_rows.append({
                    "variant": variant, "target": target_name,
                    "delta_share_of_mean_abs_SHAP": _delta_shap_share(X, yv, mask),
                    "delta_inputs": len(delta), "level_inputs": len(level),
                })
    correlations = pd.DataFrame([
        {
            "input": chart_feature_name(c), "type": "Delta" if is_delta(c) else "Level",
            "own_gas_content": own_gas(c, stage),
            "r_with_production": frame[c].corr(frame[target]),
            "r_with_daily_change": frame[c].corr(change),
        }
        for c in columns
    ])
    return pd.DataFrame(score_rows), pd.DataFrame(share_rows), correlations


def summary(scores):
    """Best and mean of the five models per variant × target × set."""
    grouped = scores.groupby(["variant", "target", "input_set"], sort=False)
    out = grouped.agg(
        inputs=("inputs", "first"), rows=("rows", "first"),
        best_CV_R2=("CV_R2_mean", "max"), mean_CV_R2=("CV_R2_mean", "mean"),
        best_time_ordered_CV_R2=("time_ordered_CV_R2", "max"),
    ).reset_index()
    best = scores.loc[scores.groupby(["variant", "target", "input_set"], sort=False).CV_R2_mean.idxmax()]
    out["best_model"] = best.model.to_numpy()
    return out


def chart(table, path, title):
    variants = list(dict.fromkeys(table.variant))
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.2), sharey=True)
    width = 0.26
    for ax, target in zip(axes, TARGETS):
        part = table[table.target == target]
        x = np.arange(len(variants))
        for i, set_name in enumerate(SETS):
            values = [
                part[(part.variant == v) & (part.input_set == set_name)].best_CV_R2.max()
                for v in variants
            ]
            values = [max(v, -0.2) if np.isfinite(v) else np.nan for v in values]
            ax.bar(x + (i - 1) * width, values, width * 0.92, color=SET_COLORS[set_name], label=set_name)
        ax.axhline(0, color="#777777", lw=0.8)
        ax.set_xticks(x, [v.replace("Without own gas content", "Without own\ngas content")
                          .replace("All Combined inputs", "All Combined\ninputs") for v in variants])
        ax.set_title(target, fontsize=10)
        ax.grid(axis="y", color="#DDDDDD", lw=0.6)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("Best cross-validated R² of 5 models\n(values below −0.2 clipped)")
    axes[0].legend(frameon=False, fontsize=8, loc="upper right")
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def export_delta_contribution(frame, columns, target, stage, folder, title):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    scores, shares, correlations = analyse(frame, columns, target, stage)
    table = summary(scores)
    table = table.merge(shares, on=["variant", "target"], how="left")
    table.to_csv(folder / "delta_contribution.csv", index=False, encoding="utf-8-sig")
    scores.to_csv(folder / "delta_contribution_models.csv", index=False, encoding="utf-8-sig")
    correlations.to_csv(folder / "delta_correlation.csv", index=False, encoding="utf-8-sig")
    chart(table, folder / "delta_contribution.png", title)
    return {
        "files": ["delta_contribution.csv", "delta_contribution_models.csv", "delta_correlation.csv"],
        "method": f"{REPEATS} x {FOLDS}-fold shuffled and time-ordered {FOLDS}-fold CV; targets: production and its daily change",
    }
