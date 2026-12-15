import numpy as np
import pandas as pd

from hydrogen_gra import ranked_forecast as rf


def _table(n=70, seed=1):
    """Output driven by feature A two days earlier; B is noise."""
    rng = np.random.default_rng(seed)
    a = rng.normal(0, 1, n)
    y = np.empty(n)
    y[:2] = 5
    for i in range(2, n):
        y[i] = 5 + 0.8 * a[i - 2] + rng.normal(0, 0.1)
    return pd.DataFrame({"day": np.arange(n), "A": a, "B": rng.normal(0, 1, n), "y": y})


def test_design_lags_are_past_values_only():
    table = _table()
    X, sets, ablations, day = rf.design(table, ["A", "B"])
    assert X["A(t−2)"].iloc[10] == table.A.iloc[8]
    assert X["output(t−1)"].iloc[10] == table.y.iloc[9]
    assert set(sets["AR + day t−1"]) == {"output(t)", "output(t−1)", "output(t−2)", "A(t−1)", "B(t−1)"}
    assert "A(t−3)" not in ablations["Full − day t−3"]


def test_forecast_finds_the_day_that_drives_the_output():
    table = _table()
    X, sets, ablations, _ = rf.design(table, ["A", "B"])
    forecasts = rf.rolling_forecasts(table, X, {**sets, **ablations}, start=25)
    assert (forecasts.target_day == forecasts.origin_day + forecasts.horizon_days).all()
    skill = rf.score(forecasts, [*sets, *ablations])
    h1 = skill[skill.horizon_days == 1].set_index("input_set").skill_vs_persistence
    # y(t + 1) depends on A(t − 1): that day must beat the others
    assert h1["AR + day t−1"] == max(h1[f"AR + day {rf.day_label(k)}"] for k in rf.LAGS)
    abl = rf.ablation(skill, "AR + days t…t−3")
    one = abl[abl.horizon_days == 1].set_index("removed").skill_loss
    assert one.idxmax() == "day t−1"


def test_lagged_correlation_peaks_at_the_true_gap():
    table = _table()
    period = pd.Series("P", index=table.index)
    corr = rf.lagged_correlation(table, ["A", "B"], period)
    a = corr[corr.input == "A"].set_index("gap_days").within_period_r
    assert a.idxmax() == 2 and a[2] > 0.9
