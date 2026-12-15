import numpy as np
import pandas as pd

from hydrogen_gra import cross_stage_tests as t


class Cfg:
    periods = [("A", 0, 19, None), ("B", 20, 39, None), ("C", 40, 59, None)]
    short = {"A": "A", "B": "B", "C": "C"}
    volumes_L = (2, 2)


def _simpson(seed=0):
    """Period means fall with x, but inside each period MPR rises with x."""
    rng = np.random.default_rng(seed)
    day = np.arange(60)
    level = np.repeat([10.0, 20.0, 30.0], 20)
    x = level + rng.normal(0, 2, 60)
    mpr = 2.0 - 0.05 * level + 0.03 * (x - level) + rng.normal(0, 0.01, 60)
    return pd.DataFrame({"run_id": 0, "cultivation_day": day, "S1 HPR": x, "MPR": mpr})


def test_decomposition_finds_sign_reversal_within_periods():
    table = _simpson()
    out = t.decomposition({0: table}, ["S1 HPR"], Cfg).iloc[0]
    assert out.whole_run_r < -0.8
    assert out.within_period_r > 0.8
    assert out.between_period_r < -0.99
    assert out.sign_reverses_within_periods
    assert out.MPR_variance_explained_by_period > 0.9


def test_holm_is_monotone_and_capped():
    adjusted = t._holm([0.01, 0.04, 0.03, 0.5])
    assert np.allclose(adjusted, [0.04, 0.09, 0.09, 0.5])


def test_granger_detects_a_lagged_driver_and_not_the_reverse():
    rng = np.random.default_rng(1)
    n = 120
    x = rng.normal(0, 1, n)
    y = np.zeros(n)
    for i in range(2, n):
        y[i] = 0.3 * y[i - 1] + 0.8 * x[i - 2] + rng.normal(0, 0.2)
    series = pd.DataFrame({"cultivation_day": np.arange(n), "S1 HPR": x, "MPR": y})

    class Long(Cfg):
        periods = [("A", 0, 59, None), ("B", 60, 119, None)]

    out = t.granger(series, Long, tests=(("S1 HPR", "MPR"), ("MPR", "S1 HPR")))
    forward = out[(out.direction == "S1 HPR → MPR") & ~out.period_adjusted].set_index("lead_days")
    assert forward.loc[2, "p_Holm"] < 1e-6 and forward.loc[2, "coefficient_per_unit"] > 0.5
    reverse = out[out.direction == "MPR → S1 HPR"]
    assert reverse.p_Holm.min() > 0.01


def test_energy_by_period_uses_lhv_and_volumes():
    daily = pd.DataFrame({"Period": ["A", "A", "B"], "HPR": [1.0, 1.0, 2.0], "MPR": [1.0, 1.0, 0.0]})
    out = t.energy_by_period(daily, Cfg).set_index("Period")
    assert np.isclose(out.loc["A", "total_energy_kJ_per_d"], 2 * 10.8 + 2 * 35.8)
    assert np.isclose(out.loc["B", "H2_share_of_energy_percent"], 100)
