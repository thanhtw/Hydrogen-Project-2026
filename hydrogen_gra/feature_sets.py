"""Feature vs UseFeature vs Combined: is a separate input group needed?

One random 80/20 split of 79 (lab) or 29 (pilot) days is too noisy to decide
between input sets, so each set is scored with every model by

- repeated 5-fold cross-validation (10 shuffles): mean and SD of R²;
- time-ordered 5-fold cross-validation (contiguous blocks of days, no
  shuffle): a stricter check, because an interpolated assay day can no
  longer be predicted from its own neighbours in the training folds.

Scalers are fitted inside each training fold.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.compose import TransformedTargetRegressor
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import KFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import MinMaxScaler

from .data import ANALYSIS_GROUPS
from .models import MODEL_NAMES, paper_regressor

REPEATS = 10
FOLDS = 5
# Categorical slots 1-3 (blue, orange, aqua), fixed per set.
SET_COLORS = {"Feature": "#257de0", "UseFeature": "#f47230", "Combined": "#00b894"}


def _estimator(name):
    return TransformedTargetRegressor(
        regressor=make_pipeline(MinMaxScaler(), paper_regressor(name)),
        transformer=MinMaxScaler(),
    )


def compare_sets(frame, groups, target):
    """One row per input set × model (frame is in cultivation order)."""
    y = frame[target].to_numpy(float)
    rows = []
    for group in ANALYSIS_GROUPS:
        X = frame[groups[group]].to_numpy(float)
        for name in MODEL_NAMES:
            r2, mse = [], []
            for repeat in range(REPEATS):
                cv = KFold(FOLDS, shuffle=True, random_state=repeat)
                p = cross_val_predict(_estimator(name), X, y, cv=cv)
                r2.append(r2_score(y, p))
                mse.append(mean_squared_error(y, p))
            blocked = cross_val_predict(_estimator(name), X, y, cv=KFold(FOLDS))
            rows.append({
                "input_set": group,
                "inputs": len(groups[group]),
                "model": name,
                "CV_R2_mean": float(np.mean(r2)),
                "CV_R2_sd": float(np.std(r2)),
                "CV_MSE_mean": float(np.mean(mse)),
                "time_ordered_CV_R2": float(r2_score(y, blocked)),
                "input_names": "; ".join(c.split(": ", 1)[1] for c in groups[group]),
            })
    return pd.DataFrame(rows)


def comparison_chart(table, path, title):
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    width = 0.26
    x = np.arange(len(MODEL_NAMES))
    for i, group in enumerate(ANALYSIS_GROUPS):
        part = table[table.input_set == group].set_index("model").loc[list(MODEL_NAMES)]
        ax.bar(
            x + (i - 1) * width, part.CV_R2_mean, width * 0.92,
            yerr=part.CV_R2_sd, capsize=2, color=SET_COLORS[group],
            label=f"{group} ({int(part.inputs.iloc[0])} inputs)",
            error_kw={"elinewidth": 0.8, "ecolor": "#555555"},
        )
    ax.axhline(0, color="#777777", lw=0.8)
    ax.set_xticks(x, MODEL_NAMES)
    ax.set_ylabel("Cross-validated R² (mean ± SD, 10 × 5-fold)")
    ax.set_title(title, fontsize=10)
    ax.grid(axis="y", color="#DDDDDD", lw=0.6)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8, ncol=3, loc="upper center",
              bbox_to_anchor=(0.5, -0.1))
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def export_comparison(frame, groups, target, folder, title):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    table = compare_sets(frame, groups, target)
    table.to_csv(folder / "feature_set_comparison.csv", index=False, encoding="utf-8-sig")
    comparison_chart(table, folder / "feature_set_comparison.png", title)
    best = table.groupby("input_set").CV_R2_mean.max()
    return {
        "file": "feature_set_comparison.csv",
        "method": f"{REPEATS} x {FOLDS}-fold shuffled CV and time-ordered {FOLDS}-fold CV; scalers inside folds",
        "best_CV_R2_by_set": best.to_dict(),
    }
