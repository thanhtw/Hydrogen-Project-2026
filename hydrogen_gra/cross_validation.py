"""Cross-validated scores of the five models on the Combined input set.

One random 80/20 split of 79 (lab) or 29 (pilot) days is too noisy to judge
the models, so each model is also scored with all Combined inputs by

- repeated 5-fold cross-validation (10 shuffles): mean and SD of R² and MSE;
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

from .models import MODEL_NAMES, paper_regressor

REPEATS = 10
FOLDS = 5
# Categorical slots 1-2: shuffled CV, time-ordered CV.
COLORS = ("#257de0", "#f47230")


def _estimator(name):
    return TransformedTargetRegressor(
        regressor=make_pipeline(MinMaxScaler(), paper_regressor(name)),
        transformer=MinMaxScaler(),
    )


def cross_validate(frame, features, target):
    """One row per model (frame is in cultivation order)."""
    X = frame[features].to_numpy(float)
    y = frame[target].to_numpy(float)
    rows = []
    for name in MODEL_NAMES:
        r2, mse = [], []
        for repeat in range(REPEATS):
            cv = KFold(FOLDS, shuffle=True, random_state=repeat)
            p = cross_val_predict(_estimator(name), X, y, cv=cv)
            r2.append(r2_score(y, p))
            mse.append(mean_squared_error(y, p))
        blocked = cross_val_predict(_estimator(name), X, y, cv=KFold(FOLDS))
        rows.append({
            "model": name,
            "inputs": len(features),
            "CV_R2_mean": float(np.mean(r2)),
            "CV_R2_sd": float(np.std(r2)),
            "CV_MSE_mean": float(np.mean(mse)),
            "CV_MSE_sd": float(np.std(mse)),
            "time_ordered_CV_R2": float(r2_score(y, blocked)),
            "time_ordered_CV_MSE": float(mean_squared_error(y, blocked)),
        })
    return pd.DataFrame(rows)


def cross_validation_chart(table, path, title):
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    width = 0.38
    x = np.arange(len(table))
    ax.bar(x - width / 2, table.CV_R2_mean, width * 0.92, yerr=table.CV_R2_sd,
           capsize=2, color=COLORS[0], label="Shuffled 10 × 5-fold CV (mean ± SD)",
           error_kw={"elinewidth": 0.8, "ecolor": "#555555"})
    ax.bar(x + width / 2, table.time_ordered_CV_R2, width * 0.92, color=COLORS[1],
           label="Time-ordered 5-fold CV")
    ax.axhline(0, color="#777777", lw=0.8)
    ax.set_xticks(x, table.model)
    low = min(-0.2, float(np.nanmin(table[["CV_R2_mean", "time_ordered_CV_R2"]].to_numpy())) - 0.1)
    ax.set_ylim(max(low, -1.5), 1)
    ax.set_ylabel("Cross-validated R², all Combined inputs")
    ax.set_title(title, fontsize=10)
    ax.grid(axis="y", color="#DDDDDD", lw=0.6)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8, ncol=2, loc="upper center",
              bbox_to_anchor=(0.5, -0.1))
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def export_cross_validation(frame, features, target, folder, title):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    table = cross_validate(frame, features, target)
    table.to_csv(folder / "cross_validation.csv", index=False, encoding="utf-8-sig")
    cross_validation_chart(table, folder / "cross_validation.png", title)
    best = table.loc[table.CV_R2_mean.idxmax()]
    return {
        "file": "cross_validation.csv",
        "method": f"{REPEATS} x {FOLDS}-fold shuffled CV and time-ordered {FOLDS}-fold CV; scalers inside folds",
        "best_model": best.model,
        "best_CV_R2": float(best.CV_R2_mean),
    }
