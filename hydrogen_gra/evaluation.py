"""Chronological, fold-local feature selection and honest final evaluation."""

from dataclasses import dataclass
import math
import numpy as np
import pandas as pd
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.model_selection import TimeSeriesSplit
from .core import gra
from .models import MODEL_NAMES, model, PersistenceRegressor


@dataclass
class Evaluation:
    frame: pd.DataFrame
    features: list
    label: str
    split: int
    ranking: pd.DataFrame
    fold_ranks: pd.DataFrame
    curves: pd.DataFrame
    metrics: pd.DataFrame
    estimators: dict
    predictions: pd.DataFrame
    selected: str


def score(actual, predicted):
    actual, predicted = np.asarray(actual), np.asarray(predicted)
    return {
        "MSE": float(mean_squared_error(actual, predicted)),
        "RMSE": float(np.sqrt(mean_squared_error(actual, predicted))),
        "MAE": float(mean_absolute_error(actual, predicted)),
        "R2": float(r2_score(actual, predicted))
        if len(actual) > 1 and np.ptp(actual)
        else np.nan,
    }


def evaluate(frame, features, label, test_fraction=0.2):
    """Choose candidate and GRA-prefix length by pooled forward-validation MSE.

    Final test labels are never used for feature or model selection. Each fold
    independently fits its GRA ranking, imputer and scalers on earlier rows.
    """
    split = len(frame) - max(3, math.ceil(len(frame) * test_fraction))
    if split < 12:
        raise ValueError("At least 12 development rows and 3 test rows are required")
    X, y = frame[features], frame[label]
    xd, yd = X.iloc[:split], y.iloc[:split]
    ranking = gra(xd, yd)[0]
    folds, fold_ranks = [], []
    for fold, (train, valid) in enumerate(TimeSeriesSplit(n_splits=3).split(xd), 1):
        ranks = gra(xd.iloc[train], yd.iloc[train])[0]
        folds.append((train, valid, ranks.index.tolist()))
        fold_ranks.append(ranks["rank"].rename(f"fold_{fold}"))
    max_k = min(len(order) for _, _, order in folds)
    curves, results, estimators = [], [], {}
    predictions = pd.DataFrame({"actual": y.to_numpy()})
    for name in (*MODEL_NAMES, "Mean baseline"):
        candidates = []
        for k in [0] if name == "Mean baseline" else range(1, max_k + 1):
            actual, predicted = [], []
            for train, valid, order in folds:
                columns = order[:k]
                fitted = model(name).fit(xd.iloc[train][columns], yd.iloc[train])
                actual.extend(yd.iloc[valid])
                predicted.extend(fitted.predict(xd.iloc[valid][columns]))
            row = {"model": name, "k": k, **score(actual, predicted)}
            curves.append(row)
            candidates.append(row)
        best = min(candidates, key=lambda row: (row["MSE"], row["k"]))
        columns = ranking.index[: best["k"]].tolist()
        fitted = model(name).fit(xd[columns], yd)
        predicted = fitted.predict(X[columns])
        estimators[name] = {"estimator": fitted, "features": columns, "label": label}
        predictions[name] = predicted
        results.append(
            {
                "model": name,
                "k": best["k"],
                "CV_MSE": best["MSE"],
                "CV_R2": best["R2"],
                **score(y.iloc[split:], predicted[split:]),
            }
        )
    previous_label = f"previous: {label}"
    if previous_label in features:
        name = "Persistence"
        fitted = PersistenceRegressor().fit(xd[[previous_label]], yd)
        predicted = fitted.predict(X[[previous_label]])
        cv_actual = np.concatenate([yd.iloc[valid].to_numpy() for _, valid, _ in folds])
        cv_pred = np.concatenate(
            [X.iloc[valid][previous_label].to_numpy() for _, valid, _ in folds]
        )
        baseline_score = score(cv_actual, cv_pred)
        predictions[name] = predicted
        estimators[name] = {
            "estimator": fitted,
            "features": [previous_label],
            "label": label,
        }
        results.append(
            {
                "model": name,
                "k": 1,
                "CV_MSE": baseline_score["MSE"],
                "CV_R2": baseline_score["R2"],
                **score(y.iloc[split:], predicted[split:]),
            }
        )
        curves.append({"model": name, "k": 1, **baseline_score})
    metrics = pd.DataFrame(results)
    selected = min(results, key=lambda row: (row["CV_MSE"], row["k"], row["model"]))[
        "model"
    ]
    return Evaluation(
        frame,
        features,
        label,
        split,
        ranking,
        pd.concat(fold_ranks, axis=1),
        pd.DataFrame(curves),
        metrics,
        estimators,
        predictions,
        selected,
    )


def lagged_frame(frame, features, label):
    """Predict the next recorded observation from the previous within-run row.

    Irregular sampling is retained. This is one observation ahead, not necessarily
    one day ahead. Missing labels/row gaps cannot be bridged as if consecutive.
    """
    out = frame[["excel_row", "cultivation_day", "run_id", label]].copy()
    lagged = frame.groupby("run_id", sort=False)[features + [label]].shift(1)
    lagged.columns = [f"previous: {c}" for c in lagged.columns]
    out = pd.concat([out, lagged], axis=1)
    out["previous_day"] = frame.groupby("run_id").cultivation_day.shift(1)
    continuous = frame.groupby("run_id").excel_row.diff().eq(1)
    out = out.loc[continuous].reset_index(drop=True)
    out.attrs = frame.attrs.copy()
    return out, lagged.columns.tolist()


def phase_link(first, second, first_features, first_label):
    """Causal prequential phase-1 estimates aligned by (run, cultivation day).

    A fixed RF uses only strictly earlier phase-1 observations. It is updated
    sequentially, including past test observations: this represents online
    operation with past phase-1 labels available, not a frozen multi-step forecast.
    No phase-2 labels enter these upstream estimates.
    """
    keys = ["run_id", "cultivation_day"]
    if first.duplicated(keys).any() or second.duplicated(keys).any():
        raise ValueError("Ambiguous phase alignment: duplicate run/day keys")
    upstream = first[keys].copy()
    upstream["phase1_predicted_label"] = np.nan
    for t in range(8, len(first)):
        est = model("RF").fit(
            first.iloc[:t][first_features], first.iloc[:t][first_label]
        )
        upstream.loc[t, "phase1_predicted_label"] = est.predict(
            first.iloc[[t]][first_features]
        )[0]
    aligned = second.merge(
        upstream, on=keys, how="left", validate="one_to_one", sort=False
    )
    aligned = aligned.dropna(subset=["phase1_predicted_label"]).reset_index(drop=True)
    aligned.attrs = second.attrs.copy()
    return aligned
