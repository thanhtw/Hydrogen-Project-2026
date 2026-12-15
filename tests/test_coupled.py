"""Temporal invariants for the connected-reactor experiment."""

from copy import deepcopy
import numpy as np
import pandas as pd
from hydrogen_gra.coupled_data import stage_pairs, build_coupled, causal_measurements
from hydrogen_gra.coupled_evaluation import evaluate_coupled


def dataset():
    path = "Data/Data.xlsx"
    pair, first, second = stage_pairs(path)[0]
    return build_coupled(path, pair, first, second), first, second


def test_exact_alignment_and_future_separation():
    data, _, second = dataset()
    measured = second.frame.set_index("cultivation_day")[second.target]
    assert len(data.frame) == 75
    assert (data.frame.target_day == data.frame.decision_day + 1).all()
    np.testing.assert_allclose(
        data.frame.target_MPR, measured.loc[data.frame.target_day]
    )
    np.testing.assert_allclose(
        data.frame["MPR t"], measured.loc[data.frame.decision_day]
    )
    assert data.future_frame.target_day.tolist() == [81]
    assert data.future_frame.target_MPR.isna().all()
    assert all(data.dictionary.offset >= 0)


def test_daily_changes_are_not_carried_forward():
    _, first, _ = dataset()
    prepared, _, definitions, _ = causal_measurements(
        "Data/Data.xlsx", first, 1
    )
    assert np.isnan(prepared["S1 ΔORP"].iloc[0])
    definition = next(d for d in definitions if d["variable"] == "S1 ΔORP")
    assert "no forward-fill" in definition["preprocessing"]


def test_selection_ignores_heldout_targets(monkeypatch):
    import hydrogen_gra.coupled_evaluation as module

    monkeypatch.setattr(module, "FORECAST_MODELS", ("Ridge",))
    data, _, _ = dataset()
    a = evaluate_coupled(data, histories=(1,), delays=(0,))
    changed = deepcopy(data)
    changed.frame.loc[a.split :, "target_MPR"] += 100
    b = evaluate_coupled(changed, histories=(1,), delays=(0,))
    assert a.overall == b.overall
    pd.testing.assert_frame_equal(a.candidates, b.candidates)
    assert a.predictions.target_day.tolist() == b.predictions.target_day.tolist()
    for fold in a.folds:
        assert max(fold["train_indices"]) + 1 < min(fold["validation_indices"])
        assert max(fold["validation_indices"]) < a.split


def test_future_measurements_cannot_change_earlier_inputs(monkeypatch):
    import hydrogen_gra.coupled_data as module

    _, first, _ = dataset()
    original = module.raw_measurements
    before, _, _, _ = module.causal_measurements(
        "Data/Data.xlsx", first, 1
    )

    def modified(path, stage):
        raw = original(path, stage)
        future = raw.cultivation_day.gt(40)
        for column in raw:
            if ": " in column:
                raw.loc[future, column] = 99999
        return raw

    monkeypatch.setattr(module, "raw_measurements", modified)
    after, _, _, _ = module.causal_measurements(
        "Data/Data.xlsx", first, 1
    )
    pd.testing.assert_frame_equal(before.iloc[:41], after.iloc[:41])


def test_importance_ranking_uses_only_given_rows():
    from hydrogen_gra.coupled_importance import rank_variables, candidate_variables

    data, _, _ = dataset()
    rows = np.arange(40)
    before = rank_variables(data, rows)
    changed = deepcopy(data)
    changed.frame.loc[40:, "target_MPR"] += 100
    for column in changed.frame.columns:
        if column.startswith("S1 ") or column.startswith("S2 "):
            changed.frame.loc[40:, column] = 99999
    after = rank_variables(changed, rows)
    pd.testing.assert_frame_equal(before, after)
    assert len(before) == len(candidate_variables(data))
    assert abs(before.importance_rate_percent.sum() - 100) < 1e-9
    assert not before.variable.str.endswith(" age").any()


def test_selected_configuration_is_test_blind(monkeypatch):
    import hydrogen_gra.coupled_evaluation as module
    from hydrogen_gra.coupled_data import SELECTED

    monkeypatch.setattr(module, "FORECAST_MODELS", ("Ridge",))
    data, _, _ = dataset()
    a = evaluate_coupled(data, histories=(1,), delays=(0, 2), top_k=(1, 3))
    changed = deepcopy(data)
    changed.frame.loc[a.split :, "target_MPR"] += 100
    b = evaluate_coupled(changed, histories=(1,), delays=(0, 2), top_k=(1, 3))
    pd.testing.assert_frame_equal(a.ranking, b.ranking)
    row = a.selected.set_index("configuration").loc[SELECTED]
    columns = a.feature_sets[row.prediction_column]
    chosen = row.selected_variables.split("; ")
    assert len(chosen) == int(row.top_k)
    assert chosen == a.ranking.variable.head(int(row.top_k)).tolist()
    assert sum(c.startswith("MPR ") for c in columns) == 1


def test_stage1_only_sets_use_no_stage2_or_mpr_inputs():
    data, _, _ = dataset()
    for configuration in ("s1_hpr", "s1_features", "s1_all"):
        columns = data.columns(configuration, 2, 1)
        assert columns
        assert not any(c.startswith(("MPR", "S2 ")) for c in columns)
    assert all(c.startswith("HPR") for c in data.columns("s1_hpr", 2, 1))
    # delay 1, history 2: stage-1 values from t-1 and t-2
    assert {c.rsplit(" ", 1)[1] for c in data.columns("s1_hpr", 2, 1)} == {"t-1", "t-2"}


def test_cross_stage_alignment_uses_earlier_stage1_day():
    from hydrogen_gra.cross_stage import aligned
    from hydrogen_gra.data import load_stage_groups

    stages = [d for d in load_stage_groups("Data/Data-v2.xlsx") if d.sheet.startswith("Lab")]
    first = next(d for d in stages if d.stage == 1)
    second = next(d for d in stages if d.stage == 2)
    table, sets = aligned(first, second, 2)
    hpr = first.frame.set_index("cultivation_day")[first.target]
    mpr = second.frame.set_index("cultivation_day")[second.target]
    row = table.iloc[10]
    day = row.cultivation_day
    assert np.isclose(row["S1 HPR"], hpr.loc[day - 2])
    assert np.isclose(row["MPR"], mpr.loc[day])
    assert not any(c.startswith("S2") for c in sets["S1 features + HPR"])
