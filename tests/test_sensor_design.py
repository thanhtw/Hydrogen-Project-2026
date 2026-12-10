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
    # Lab assays are sparse; the daily table itself is not interpolated.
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
    def row(r):
        return r[(r.target == "HPR") & (r.variable == "S1 ORP")].iloc[0]

    assert np.isclose(row(a).within_period_spearman, row(b).within_period_spearman)
    assert not np.isclose(row(a).overall_spearman, row(b).overall_spearman)


def test_gra_is_sign_aligned_and_excludes_production_components():
    from hydrogen_gra import sensor_importance as si

    variables = si.candidates("HPR", sd.RANGE_VARIABLES, sd.SETTINGS, sd.TARGET_COMPONENTS)
    assert "S1 H₂ content" not in variables and "S1 CO₂ content" not in variables
    assert "Molasses" not in variables
    # A perfectly negative variable must get the top GRA grade once mirrored.
    rng = np.random.default_rng(0)
    y = rng.normal(size=30).cumsum()
    t = pd.DataFrame({"day": range(30), "Period": ["a"] * 15 + ["b"] * 15, "HPR": y,
                      "neg": -y, "noise": rng.normal(size=30)})
    si.REPEATS, old = 5, si.REPEATS
    try:
        ranking, shap_frame, _, check = si.feature_importance(t, "HPR", ["neg", "noise"], sd.block_indices)
    finally:
        si.REPEATS = old
    assert ranking.iloc[0].variable == "neg" and ranking.iloc[0].gra_rank == 1
    assert abs(ranking.importance_rate_percent.sum() - 100) < 1e-9
    assert check["days"] == 30 and len(shap_frame) == 30


def test_sensor_priority_needs_rank_and_within_period_evidence():
    from hydrogen_gra import sensor_importance as si

    rankings = pd.DataFrame({
        "target": ["HPR"] * 3, "variable": ["S1 ORP", "S1 Inlet COD", "S1 pH"],
        "rank": [1, 2, 3], "composite_score": [1.0, 0.9, 0.8],
        "importance_rate_percent": [40.0, 33.0, 27.0],
    })
    ranges = pd.DataFrame({
        "target": ["HPR"] * 3, "variable": ["S1 ORP", "S1 Inlet COD", "S1 pH"],
        "evidence": [si.HOLDS[0], si.HOLDS[0], "Trend only: not seen within periods"],
    })
    p = si.sensor_priority(rankings, ranges, set(sd.ONLINE)).set_index("sensor").priority
    assert p["Feed COD/sugar analyser"].startswith("1.")
    assert p["S1 ORP probe"].startswith("2.")
    assert p["S1 pH probe"].startswith("3.")


def test_feature_importance_interpolates_inputs_like_the_paper():
    from hydrogen_gra import sensor_importance as si

    rng = np.random.default_rng(1)
    y = rng.normal(size=30).cumsum()
    assay = pd.Series(-y)
    assay[assay.index % 2 == 0] = np.nan  # lab assay every second day
    assay[29] = -y[29]
    t = pd.DataFrame({"day": range(30), "Period": ["a"] * 15 + ["b"] * 15, "HPR": y,
                      "assay": assay, "noise": rng.normal(size=30)})
    t.loc[10, "HPR"] = np.nan  # a missing target is never interpolated
    data = si.interpolate_inputs(t, "HPR", ["assay", "noise"])
    assert data.day.min() == 1 and 10 not in data.day.tolist()  # leading gap and missing target dropped
    row = data.set_index("day").loc[2]
    assert np.isclose(row.assay, (-y[1] - y[3]) / 2) and row.interpolated
    si.REPEATS, old = 5, si.REPEATS
    try:
        ranking, shap_frame, _, check = si.feature_importance(t, "HPR", ["assay", "noise"], sd.block_indices)
    finally:
        si.REPEATS = old
    assert check["days"] == 28 and check["measured_days"] + check["interpolated_days"] == 28
    assert "rank_measured_only" in ranking and shap_frame.interpolated.sum() == check["interpolated_days"]


def test_monitoring_dataset_names_sensors_and_never_fills_production(tmp_path):
    from pathlib import Path
    from hydrogen_gra import sensor_catalog as catalog

    t, sources, _ = sd.daily_table(PATH)
    dataset, dictionary = sd.monitoring_dataset(t, sources, Path(tmp_path))
    assert {"sensor_dataset.csv", "sensor_dataset.xlsx", "sensor_dataset_dictionary.csv"} <= {p.name for p in tmp_path.iterdir()}
    # Every signal column carries its sensor; every variable has a catalogue entry.
    signals = [c for c in t.columns if c not in ("day", "Period")]
    assert all(catalog.sensor(v) != "no sensor" for v in signals)
    assert all(f"[{catalog.sensor(v)}]" in sd.header(v) for v in signals)
    d = dictionary.set_index("variable")
    # Lab assays are filled from day 2 on; production is never interpolated.
    assert (d.loc[sd.lab_assay_columns(t), "missing_days"] == 2).all()
    assert d.loc["HPR", "interpolated_days"] == 0 and d.loc["HPR", "missing_days"] == 1
    assert dataset[sd.header("HPR")].isna().sum() == 1
    assert dataset["HPR flagged (remark)"].sum() == 1


# ------------------------------------------------------------ Data-v2: pilot scale
V2 = "Data/Data-v2.xlsx"


def test_v2_lab_sheets_match_original_workbook():
    a, _, _ = sd.daily_table(PATH)
    b, _, _ = sd.daily_table(V2, cfg=sd.LAB)
    pd.testing.assert_frame_equal(a, b, check_like=True)


def test_pilot_uses_official_run_and_corrected_headers():
    from hydrogen_gra.data import load_stage_groups

    first = next(d for d in load_stage_groups(V2) if d.sheet == "Pilot scale_1st stage")
    # Stage-1 gas columns are hydrogen (template reused 'CH4' headers).
    assert any("H2 conetnt" in k for k in first.groups["Feature"])
    assert not any("CH4" in k for k in first.groups["Feature"] + first.groups["UseFeature"])
    assert first.frame.attrs["header_corrections"]
    t, _, sheets = sd.daily_table(V2, cfg=sd.PILOT)
    # The failed 5-day start (run 0) is dropped; days 0-28 of the official run remain.
    assert len(t) == 29 and t.day.min() == 0 and t.day.max() == 28 and t.day.is_unique
    assert t["S1 Outlet COD"].notna().sum() == 15
    assert set(t.Antifoam) == {0.0, 0.25, 0.05}
    checks = sd.check_periods(V2, sheets, sd.PILOT)
    assert checks and all(c["found"] for c in checks)


def test_stage2_removal_contains_stage1_outlet():
    from hydrogen_gra.data import load_stage_groups
    from hydrogen_gra.coupled_data import raw_measurements

    for scale in ("Lab scale (2L)", "Pilot scale"):
        ds = {d.sheet: d for d in load_stage_groups(V2)}
        a = raw_measurements(V2, ds[f"{scale}_1st stage"])
        b = raw_measurements(V2, ds[f"{scale}_2nd stage"])
        col = lambda raw, h: next(c for c in raw if c.endswith(": " + h))
        m = pd.DataFrame({"run": a.run_id, "day": a.cultivation_day, "s1": a[col(a, "Out COD (g/L)")].to_numpy()}).merge(
            pd.DataFrame({"run": b.run_id, "day": b.cultivation_day, "s2in": b[col(b, "In COD (g/L)")].to_numpy()}),
            on=["run", "day"]).dropna()
        assert np.allclose(m.s1, m.s2in)


def test_scale_keys_and_folders():
    from hydrogen_gra.data import dataset_slug, scale_key

    assert dataset_slug("Pilot scale_2nd stage") == "pilot_scale/2nd_stage"
    assert dataset_slug("Lab scale (2L)_1st stage") == "lab_scale/1st_stage"
    assert dataset_slug("1st stage") == "1st_stage" and scale_key("1st stage") == "lab_scale"
    assert [c.key for c in sd.available_scales(V2)] == ["lab_scale", "pilot_scale"]
