"""Cross-stage correlation and importance ranking of stage-1/stage-2 measurements.

Everything here is computed only from the rows it is given, so callers can rank
inside a forward-validation training fold without seeing validation or test days.
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer

CANDIDATE_BLOCKS = ("stage2", "upstream_hpr", "upstream_process")
STAGE_OF_BLOCK = {
    "mpr": "Stage 2",
    "stage2": "Stage 2",
    "upstream_hpr": "Stage 1",
    "upstream_process": "Stage 1",
}
MIN_PAIRS = 8


def candidate_variables(dataset):
    """Measurements eligible for selection: every stage-1/stage-2 variable except
    assay ages (bookkeeping, not measurements) and MPR (always in the model)."""
    table = dataset.dictionary
    table = table[
        table.block.isin(CANDIDATE_BLOCKS) & ~table.variable.str.endswith(" age")
    ]
    return table.drop_duplicates("variable")[["variable", "block"]].reset_index(
        drop=True
    )


def scoring_offsets(dataset, block):
    """Lags searched when scoring a variable: the offsets the model may use."""
    history = dataset.preparation["max_history_days"]
    delay = dataset.preparation["max_upstream_delay_days"]
    return range(history if block in ("mpr", "stage2") else history + delay)


def _feature(variable, offset):
    return f"{variable} {'t' if offset == 0 else f't-{offset}'}"


def _consecutive(frame):
    return frame.groupby("run_id", sort=False).target_day.diff().eq(1)


def _change(frame, column, consecutive):
    return frame.groupby("run_id", sort=False)[column].diff().where(consecutive)


def _corr(a, b, method="pearson"):
    valid = a.notna() & b.notna()
    if valid.sum() < MIN_PAIRS or a[valid].nunique() < 2 or b[valid].nunique() < 2:
        return np.nan, int(valid.sum())
    return float(a[valid].corr(b[valid], method=method)), int(valid.sum())


def rank_variables(dataset, rows):
    """Importance of each candidate measurement for next-day MPR on `rows` only.

    Three components, each rescaled to 0-1 by its maximum, then averaged:
      level   - max over lags of |Spearman rho| between the variable and target
      change  - max over lags of |Pearson r| between day-to-day changes
      forest  - Random Forest impurity importance, summed over the variable's lags
    importance_rate (%) is the composite divided by its total.
    """
    frame = dataset.frame.iloc[rows]
    target = frame.target_MPR
    consecutive = _consecutive(frame)
    target_change = frame.groupby("run_id", sort=False).target_MPR.diff()
    target_change = target_change.where(consecutive)
    variables = candidate_variables(dataset)
    records = []
    all_columns = []
    owner = {}
    for spec in variables.itertuples():
        best_level = (np.nan, None, 0)
        best_change = (np.nan, None, 0)
        for offset in scoring_offsets(dataset, spec.block):
            column = _feature(spec.variable, offset)
            all_columns.append(column)
            owner[column] = spec.variable
            level, n = _corr(frame[column], target, "spearman")
            change, nd = _corr(
                _change(frame, column, consecutive), target_change
            )
            if np.isfinite(level) and (
                best_level[1] is None or abs(level) > abs(best_level[0])
            ):
                best_level = (level, offset, n)
            if np.isfinite(change) and (
                best_change[1] is None or abs(change) > abs(best_change[0])
            ):
                best_change = (change, offset, nd)
        records.append(
            {
                "variable": spec.variable,
                "stage": STAGE_OF_BLOCK[spec.block],
                "block": spec.block,
                "level_spearman": best_level[0],
                "level_best_lag_days": best_level[1],
                "level_pairs": best_level[2],
                "change_pearson": best_change[0],
                "change_best_lag_days": best_change[1],
                "change_pairs": best_change[2],
            }
        )
    ranking = pd.DataFrame(records)
    inputs = SimpleImputer(strategy="median", keep_empty_features=True).fit_transform(
        frame[all_columns]
    )
    forest = RandomForestRegressor(
        n_estimators=300, max_depth=4, min_samples_leaf=3, random_state=42, n_jobs=1
    ).fit(inputs, target)
    by_variable = pd.Series(forest.feature_importances_, index=all_columns).groupby(
        owner
    )
    ranking["forest_importance"] = ranking.variable.map(by_variable.sum())

    def rescale(values):
        values = values.abs().fillna(0.0)
        top = values.max()
        return values / top if top > 0 else values

    ranking["level_score"] = rescale(ranking.level_spearman)
    ranking["change_score"] = rescale(ranking.change_pearson)
    ranking["forest_score"] = rescale(ranking.forest_importance)
    ranking["composite_score"] = ranking[
        ["level_score", "change_score", "forest_score"]
    ].mean(axis=1)
    total = ranking.composite_score.sum()
    ranking["importance_rate_percent"] = (
        100 * ranking.composite_score / total if total > 0 else 0.0
    )
    ranking = ranking.sort_values(
        ["composite_score", "variable"], ascending=[False, True], kind="stable"
    ).reset_index(drop=True)
    ranking.insert(0, "rank", np.arange(1, len(ranking) + 1))
    ranking["rows_used"] = len(frame)
    ranking["first_target_day"] = float(frame.target_day.min())
    ranking["last_target_day"] = float(frame.target_day.max())
    return ranking


def selected_columns(dataset, variables, history, delay):
    """MPR history plus every lag of the chosen measurements, laid out like the
    fixed configurations: stage-2 lags start at t, stage-1 lags at t-delay."""
    chosen = set(variables)
    columns = []
    for row in dataset.dictionary.itertuples():
        if row.block == "mpr" or row.variable in chosen:
            start = delay if row.block.startswith("upstream") else 0
            if start <= row.offset < start + history:
                columns.append(row.feature)
    return columns


def cross_stage_correlation(dataset, rows, max_lag=3):
    """Development-only correlation between every stage-1 and stage-2 measurement.

    Stage-1 variables (incl. HPR) are taken `lag` days before the stage-2 day;
    stage-2 variables (incl. MPR) are taken on the decision day t.
    """
    frame = dataset.frame.iloc[rows]
    consecutive = _consecutive(frame)
    table = dataset.dictionary
    table = table[~table.variable.str.endswith(" age")].drop_duplicates("variable")
    upstream = table[table.block.str.startswith("upstream")].variable.tolist()
    downstream = table[table.block.isin(["mpr", "stage2"])].variable.tolist()
    records = []
    for s2 in downstream:
        y = frame[_feature(s2, 0)]
        dy = _change(frame, _feature(s2, 0), consecutive)
        for s1 in upstream:
            for lag in range(max_lag + 1):
                x = frame[_feature(s1, lag)]
                level, n = _corr(x, y)
                change, nd = _corr(_change(frame, _feature(s1, lag), consecutive), dy)
                records.append(
                    {
                        "stage1_variable": s1,
                        "stage2_variable": s2,
                        "stage1_lag_days": lag,
                        "correlation": level,
                        "first_difference_correlation": change,
                        "observed_pairs": n,
                        "difference_pairs": nd,
                        "scope": "Development rows only; Pearson r; descriptive, not causal",
                    }
                )
    return pd.DataFrame(records)
