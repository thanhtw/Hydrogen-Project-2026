"""Nested chronological selection for coupled next-day Methane production."""

from dataclasses import dataclass, field
from itertools import product
import math
import numpy as np
import pandas as pd
from sklearn.compose import TransformedTargetRegressor
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import TimeSeriesSplit
from xgboost import XGBRegressor
from .evaluation import score
from .coupled_data import CONFIGURATIONS, SELECTED
from .coupled_importance import rank_variables, selected_columns, candidate_variables

FORECAST_MODELS = ("Ridge", "RF", "XGBoost")


def forecast_model(name):
    regressor = {
        "Ridge": lambda: Ridge(alpha=10),
        "RF": lambda: RandomForestRegressor(
            n_estimators=80, max_depth=3, min_samples_leaf=3, random_state=42, n_jobs=1
        ),
        "XGBoost": lambda: XGBRegressor(
            n_estimators=60,
            max_depth=2,
            learning_rate=0.05,
            reg_lambda=5,
            objective="reg:squarederror",
            random_state=42,
            n_jobs=1,
        ),
    }[name]()
    return TransformedTargetRegressor(
        regressor=make_pipeline(
            SimpleImputer(strategy="median", keep_empty_features=True),
            StandardScaler(),
            regressor,
        ),
        transformer=StandardScaler(),
    )


@dataclass
class ForecastEvaluation:
    dataset: object
    split: int
    candidates: pd.DataFrame
    metrics: pd.DataFrame
    selected: pd.DataFrame
    predictions: pd.DataFrame
    fitted: dict
    feature_sets: dict
    overall: str
    folds: list
    ranking: pd.DataFrame | None = None
    fold_rankings: list = field(default_factory=list)


def metric_row(actual, predicted):
    return score(actual, predicted)


def evaluate_coupled(
    dataset,
    histories=(1, 2, 3),
    delays=(0, 1, 2, 3),
    test_fraction=0.2,
    cv_splits=3,
    gap=1,
    top_k=tuple(range(1, 9)),
):
    frame = dataset.frame
    target = frame.target_MPR
    split = len(frame) - max(5, math.ceil(len(frame) * test_fraction))
    if split < 24:
        raise ValueError("Need at least 24 development rows for temporal selection")
    if (
        max(histories) > dataset.preparation["max_history_days"]
        or max(delays) > dataset.preparation["max_upstream_delay_days"]
    ):
        raise ValueError(
            "Requested history/delay is outside the constructed causal table"
        )
    folds = list(TimeSeriesSplit(n_splits=cv_splits, gap=gap).split(frame.iloc[:split]))
    if min(len(train) for train, _ in folds) < 8:
        raise ValueError("Too few rows in the first training fold")
    # Importance ranking is recomputed inside every training fold, so selecting
    # the top-k measurements never sees validation targets; the final ranking
    # uses development rows only and never sees test targets.
    fold_rankings = [rank_variables(dataset, train) for train, _ in folds]
    final_ranking = rank_variables(dataset, np.arange(split))
    available = len(candidate_variables(dataset))

    def columns_for(configuration, history, delay, k, ranking):
        if configuration == SELECTED:
            variables = ranking.variable.head(int(k)).tolist()
            return selected_columns(dataset, variables, history, delay)
        return dataset.columns(configuration, history, delay)

    grid = []
    for configuration in CONFIGURATIONS:
        lag_options = delays if configuration.startswith(("stage2_", "s1_")) else (0,)
        for history in histories:
            for delay in lag_options:
                grid.append((configuration, history, delay, np.nan))
    for history, delay, k in product(histories, delays, top_k):
        if k <= available:
            grid.append((SELECTED, history, delay, k))
    records = []
    for configuration, history, delay, k in grid:
        for name in FORECAST_MODELS:
            actual = []
            predicted = []
            for (train, valid), ranking in zip(folds, fold_rankings):
                columns = columns_for(configuration, history, delay, k, ranking)
                estimator = forecast_model(name).fit(
                    frame.iloc[train][columns], target.iloc[train]
                )
                actual.extend(target.iloc[valid])
                predicted.extend(estimator.predict(frame.iloc[valid][columns]))
            metrics = metric_row(actual, predicted)
            records.append(
                {
                    "configuration": configuration,
                    "model": name,
                    "history_days": history,
                    "upstream_delay_days": delay,
                    "top_k": k,
                    "input_count": len(columns),
                    "CV_MSE": metrics["MSE"],
                    "CV_R2": metrics["R2"],
                    "validation_observations": len(actual),
                }
            )
    candidates = pd.DataFrame(records)
    prediction = frame[
        [
            "run_id",
            "decision_day",
            "target_day",
            "phase2_target_excel_row",
            "target_MPR",
            "current_MPR",
        ]
    ].copy()
    prediction["partition"] = np.where(
        np.arange(len(frame)) < split, "development", "test"
    )
    metrics = []
    fitted = {}
    feature_sets = {}
    chosen_ids = []
    for configuration in (*CONFIGURATIONS, SELECTED):
        for name in FORECAST_MODELS:
            subset = candidates[
                candidates.configuration.eq(configuration) & candidates.model.eq(name)
            ]
            best = subset.sort_values(
                ["CV_MSE", "input_count", "upstream_delay_days", "history_days"],
                kind="stable",
            ).iloc[0]
            columns = columns_for(
                configuration,
                int(best.history_days),
                int(best.upstream_delay_days),
                best.top_k,
                final_ranking,
            )
            estimator = forecast_model(name).fit(
                frame.iloc[:split][columns], target.iloc[:split]
            )
            key = configuration + "__" + name
            prediction[key] = estimator.predict(frame[columns])
            fitted[key] = estimator
            feature_sets[key] = columns
            test_score = metric_row(target.iloc[split:], prediction[key].iloc[split:])
            metrics.append(
                {
                    **best.to_dict(),
                    "prediction_column": key,
                    "selected_variables": "; ".join(
                        final_ranking.variable.head(int(best.top_k))
                    )
                    if configuration == SELECTED
                    else "",
                    **test_score,
                    "training_observations": split,
                    "test_observations": len(frame) - split,
                }
            )
        # This choice is made entirely by forward-validation error, not test error.
        choices = [row for row in metrics if row["configuration"] == configuration]
        chosen_ids.append(
            min(
                choices,
                key=lambda row: (row["CV_MSE"], row["input_count"], row["model"]),
            )["prediction_column"]
        )
    cv_actual = np.concatenate([target.iloc[valid] for _, valid in folds])
    cv_persistence = np.concatenate(
        [frame.current_MPR.iloc[valid] for _, valid in folds]
    )
    cv = metric_row(cv_actual, cv_persistence)
    prediction["persistence"] = frame.current_MPR
    persistence = {
        "configuration": "persistence",
        "model": "Persistence",
        "history_days": 1,
        "upstream_delay_days": 0,
        "input_count": 1,
        "CV_MSE": cv["MSE"],
        "CV_R2": cv["R2"],
        "prediction_column": "persistence",
        "validation_observations": len(cv_actual),
        "training_observations": split,
        "test_observations": len(frame) - split,
        **metric_row(target.iloc[split:], frame.current_MPR.iloc[split:]),
    }
    metrics.append(persistence)
    chosen_ids.insert(0, "persistence")
    metric_frame = pd.DataFrame(metrics)
    persistence_mse = persistence["MSE"]
    metric_frame["skill_vs_persistence"] = (
        1 - metric_frame.MSE / persistence_mse if persistence_mse > 0 else np.nan
    )
    selected = metric_frame.set_index("prediction_column").loc[chosen_ids].reset_index()
    overall = (
        selected.sort_values(["CV_MSE", "input_count", "configuration"], kind="stable")
        .iloc[0]
        .prediction_column
    )
    fold_rows = [
        {
            "fold": i + 1,
            "train_indices": train.tolist(),
            "validation_indices": valid.tolist(),
            "training_target_end_day": float(frame.target_day.iloc[train].max()),
            "validation_target_start_day": float(frame.target_day.iloc[valid].min()),
            "gap_rows": gap,
        }
        for i, (train, valid) in enumerate(folds)
    ]
    return ForecastEvaluation(
        dataset,
        split,
        candidates,
        metric_frame,
        selected,
        prediction,
        fitted,
        feature_sets,
        overall,
        fold_rows,
        final_ranking,
        fold_rankings,
    )


def paired_block_bootstrap(evaluation, repeats=1000, block_length=3):
    """Exploratory paired error differences; blocks never cross reactor runs."""
    test = evaluation.predictions.iloc[evaluation.split :]
    reference = evaluation.selected.set_index("configuration").loc[
        "stage2", "prediction_column"
    ]
    actual = test.target_MPR.to_numpy()
    reference_error = (actual - test[reference].to_numpy()) ** 2
    positions = np.arange(len(test))
    blocks = []
    for run in test.run_id.unique():
        pos = positions[test.run_id.to_numpy() == run]
        length = min(block_length, len(pos))
        blocks.extend([pos[i : i + length] for i in range(len(pos) - length + 1)])
    rng = np.random.default_rng(42)
    rows = []
    for selected in evaluation.selected.itertuples():
        errors = (actual - test[selected.prediction_column].to_numpy()) ** 2
        difference = reference_error - errors
        sampled = []
        for _ in range(repeats):
            ids = []
            while len(ids) < len(test):
                ids.extend(blocks[int(rng.integers(len(blocks)))])
            sampled.append(float(difference[np.asarray(ids[: len(test)])].mean()))
        lo, hi = np.quantile(sampled, [0.025, 0.975])
        rows.append(
            {
                "configuration": selected.configuration,
                "reference": "stage2",
                "MSE_benefit_vs_stage2": float(difference.mean()),
                "bootstrap_lower": float(lo),
                "bootstrap_upper": float(hi),
                "test_observations": len(test),
                "block_length": block_length,
                "bootstrap_repeats": repeats,
                "interpretation": "Positive benefit means lower error than stage2; exploratory short-series uncertainty, not causal evidence",
            }
        )
    return pd.DataFrame(rows)


def autocorrelation_table(frame, values, max_lag=7):
    values = np.asarray(values, dtype=float)
    centered = values - np.mean(values)
    denominator = float(np.sum(centered**2))
    mapping = {
        (r, d): i for i, (r, d) in enumerate(zip(frame.run_id, frame.target_day))
    }
    rows = []
    for lag in range(1, min(max_lag, len(values) - 1) + 1):
        pairs = [
            (i, mapping[(r, d - lag)])
            for i, (r, d) in enumerate(zip(frame.run_id, frame.target_day))
            if (r, d - lag) in mapping
        ]
        acf = (
            float(sum(centered[i] * centered[j] for i, j in pairs) / denominator)
            if denominator > 0
            else np.nan
        )
        rows.append(
            {"lag_days": lag, "autocorrelation": acf, "paired_observations": len(pairs)}
        )
    return pd.DataFrame(rows)


def upstream_associations(evaluation, max_delay=3):
    """Training-only level and first-difference associations; no causal claims."""
    data = evaluation.dataset
    frame = data.frame.iloc[: evaluation.split]
    rows = []
    previous_same = frame.groupby("run_id", sort=False).target_day.diff().eq(1)
    dy = frame.groupby("run_id", sort=False).target_MPR.diff().where(previous_same)
    for spec in data.dictionary.itertuples():
        if (
            spec.block not in ["upstream_hpr", "upstream_process"]
            or spec.offset > max_delay
            or " age" in spec.variable
        ):
            continue
        x = frame[spec.feature]
        y = frame.target_MPR
        dx = (
            frame.groupby("run_id", sort=False)[spec.feature]
            .diff()
            .where(previous_same)
        )

        def corr(a, b):
            valid = a.notna() & b.notna()
            av = a[valid]
            bv = b[valid]
            return (
                float(np.corrcoef(av, bv)[0, 1])
                if len(av) > 2 and np.ptp(av) > 0 and np.ptp(bv) > 0
                else np.nan,
                int(valid.sum()),
            )

        level, n = corr(x, y)
        difference, nd = corr(dx, dy)
        rows.append(
            {
                "upstream_variable": spec.variable,
                "delay_days": spec.offset,
                "correlation": level,
                "first_difference_correlation": difference,
                "observed_pairs": n,
                "difference_pairs": nd,
                "scope": "Development rows only; delays relative to decision day; descriptive association",
            }
        )
    return pd.DataFrame(rows)
