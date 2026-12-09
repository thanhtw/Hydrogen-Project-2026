"""Invariants for the sensor and operating-range analysis."""

import numpy as np
import pandas as pd
from hydrogen_gra import sensor_design as sd

PATH = "Data/Data.xlsx"


def table():
    return sd.daily_table(PATH)[0]


def test_daily_table_uses_measured_values_only():
    t = table()
    assert len(t) == 81 and t.day.is_unique
    # Lab assays are sparse; nothing is interpolated.
    assert t["S1 Outlet COD"].notna().sum() == 35
    assert t["S2 COD removal"].notna().sum() == 35
    # Remark-flagged day 58: stage-1 production and biogas are not trusted.
    assert np.isnan(t.loc[t.day.eq(58), "HPR"]).all()
    assert np.isnan(t.loc[t.day.eq(58), "S1 Biogas rate"]).all()
    assert (t.Period != "").all()


def test_periods_match_workbook_remarks():
    _, _, sheets = sd.daily_table(PATH)
    checks = sd.check_periods(PATH, sheets)
    assert checks and all(c["found"] for c in checks)


def test_soft_sensor_methods_share_rows():
    scores, predictions, _ = sd.soft_sensor(table())
    counts = scores.groupby(["assay", "test"]).n.nunique()
    assert (counts == 1).all()
    # Chronological estimates exist only after the split day.
    chrono = predictions.dropna(subset=["Ridge_chronological"])
    assert chrono.day.min() > 65


def test_within_period_association_ignores_period_level_shifts():
    t = table()
    shifted = t.copy()
    # Adding a constant per period to the variable must not change the
    # within-period association (it is removed with the period mean).
    offsets = {p: i * 10.0 for i, p in enumerate(t.Period.unique())}
    shifted["S1 ORP"] = t["S1 ORP"] + t.Period.map(offsets)
    a = sd.good_ranges(t, repeats=50)
    b = sd.good_ranges(shifted, repeats=50)
    row = lambda r: r[(r.target == "HPR") & (r.variable == "S1 ORP")].iloc[0]
    assert np.isclose(row(a).within_period_spearman, row(b).within_period_spearman)
    assert not np.isclose(row(a).overall_spearman, row(b).overall_spearman)
