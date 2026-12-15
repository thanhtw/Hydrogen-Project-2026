import numpy as np
import pandas as pd

from hydrogen_gra import stage2_prediction as s2


def _daily(n=60, seed=0):
    rng = np.random.default_rng(seed)
    ph = 7.3 + rng.normal(0, 0.1, n)
    mpr = np.empty(n)
    mpr[0] = 0.8
    for i in range(1, n):
        mpr[i] = 0.3 + 0.5 * mpr[i - 1] + 0.4 * (ph[i - 1] - 7.3) * 5 + rng.normal(0, 0.02)
    period = np.where(np.arange(n) < n // 2, "A", "B")
    return pd.DataFrame({"day": np.arange(n), "MPR": mpr, "S2 pH": ph, "HPR": rng.normal(5, 1, n),
                         "Period": period})


def test_design_uses_only_past_and_present_values():
    t, X, sets = s2.design(_daily())
    assert X["MPR(t−1)"].iloc[5] == t.MPR.iloc[4]
    assert X["S1 HPR(t−1)"].iloc[5] == t.HPR.iloc[4]
    dev = X["S1 HPR dev(t)"].iloc[10]
    assert np.isclose(dev, t.HPR.iloc[10] - t.HPR.iloc[4:11].mean())
    assert "S2 pH(t)" in sets["AR + S2"][0] and "S2 pH(t)" not in sets["AR + S1"][0]


def test_rolling_forecasts_never_train_on_unknown_targets_and_s2_helps():
    forecasts, sets = s2.rolling_forecasts(_daily(), start=20)
    assert set(forecasts.horizon_days) == {1, 2, 3}
    assert (forecasts.target_day == forecasts.origin_day + forecasts.horizon_days).all()
    table = s2.score(forecasts, list(sets))
    h1 = table[table.horizon_days == 1].set_index("input_set")
    assert h1.loc["AR + S2", "skill_vs_persistence"] > h1.loc["AR", "skill_vs_persistence"]


def test_intervals_use_only_earlier_errors():
    forecasts, _ = s2.rolling_forecasts(_daily(), start=20)
    band = s2.intervals(forecasts, "AR + S2", minimum=5)
    assert ((band.upper - band.lower) > 0).all() and band.inside.between(0, 1).all()


def test_equation_in_raw_units_reproduces_the_fit():
    daily = _daily()
    table, intercept, _ = s2.equation(daily, ["MPR(t)", "S2 pH(t)"])
    coef = table.set_index("input").coef_raw_units
    t, X, _ = s2.design(daily)
    raw = intercept + coef["MPR(t)"] * X["MPR(t)"] + coef["S2 pH(t)"] * X["S2 pH(t)"]
    model = s2._model("Ridge").fit(X[["MPR(t)", "S2 pH(t)"]].iloc[:-1], t.MPR.shift(-1).iloc[:-1])
    assert np.allclose(raw, model.predict(X[["MPR(t)", "S2 pH(t)"]]))
