"""Invariants for the feature-focus and operating-range analysis."""

import numpy as np
import pandas as pd
from hydrogen_gra import feature_focus as ff

PATH = "Data/Data.xlsx"


def table():
    return ff.daily_table(PATH)[0]


def test_daily_table_uses_measured_values_only():
    t = table()
    assert len(t) == 81 and t.day.is_unique
    # Lab assays are sparse; the daily table itself is not interpolated.
    assert t["S1 Outlet COD"].notna().sum() == 35
    assert t["S2 COD removal"].notna().sum() == 35
    # Production is used as recorded (day 58 remark does not change it).
    assert np.isclose(t.set_index("day").HPR[58], 9.0126725)
    assert (t.Period != "").all()


def test_periods_match_workbook_remarks():
    _, _, sheets = ff.daily_table(PATH)
    checks = ff.check_periods(PATH, sheets)
    assert checks and all(c["found"] for c in checks)


def test_assay_estimate_methods_share_rows():
    scores, predictions, _ = ff.assay_estimate(table())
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
    a = ff.good_ranges(t, repeats=50)
    b = ff.good_ranges(shifted, repeats=50)
    def row(r):
        return r[(r.target == "HPR") & (r.variable == "S1 ORP")].iloc[0]

    assert np.isclose(row(a).within_period_spearman, row(b).within_period_spearman)
    assert not np.isclose(row(a).overall_spearman, row(b).overall_spearman)


def test_gra_is_sign_aligned_and_excludes_production_components():
    from hydrogen_gra import focus_importance as fi

    variables = fi.candidates("HPR", ff.RANGE_VARIABLES, ff.SETTINGS, ff.TARGET_COMPONENTS)
    assert "S1 H₂ content" not in variables and "S1 CO₂ content" not in variables
    assert "Molasses" not in variables
    # A perfectly negative variable must get the top GRA grade once mirrored.
    rng = np.random.default_rng(0)
    y = rng.normal(size=30).cumsum()
    t = pd.DataFrame({"day": range(30), "Period": ["a"] * 15 + ["b"] * 15, "HPR": y,
                      "neg": -y, "noise": rng.normal(size=30)})
    fi.REPEATS, old = 5, fi.REPEATS
    try:
        ranking, shap_frame, _, check = fi.feature_importance(t, "HPR", ["neg", "noise"], ff.block_indices)
    finally:
        fi.REPEATS = old
    assert ranking.iloc[0].variable == "neg" and ranking.iloc[0].gra_rank == 1
    assert abs(ranking.importance_rate_percent.sum() - 100) < 1e-9
    assert check["days"] == 30 and len(shap_frame) == 30


def test_focus_list_needs_rank_and_within_period_evidence():
    from hydrogen_gra import focus_importance as fi

    rankings = pd.DataFrame({
        "target": ["HPR"] * 3, "variable": ["S1 ORP", "S1 Inlet COD", "S1 pH"],
        "rank": [1, 2, 3], "composite_score": [1.0, 0.9, 0.8],
        "importance_rate_percent": [40.0, 33.0, 27.0],
    })
    ranges = pd.DataFrame({
        "target": ["HPR"] * 3, "variable": ["S1 ORP", "S1 Inlet COD", "S1 pH"],
        "evidence": [fi.HOLDS[0], fi.HOLDS[0], "Trend only: not seen within periods"],
    })
    f = fi.focus_list(rankings, ranges, set(ff.ONLINE)).set_index("variable").focus
    assert f["S1 Inlet COD"].startswith("1.")   # important, laboratory only
    assert f["S1 ORP"].startswith("2.")         # important, recorded daily
    assert f["S1 pH"].startswith("3.")          # top-3 but trend only


def test_feature_importance_interpolates_inputs_like_the_paper():
    from hydrogen_gra import focus_importance as fi

    rng = np.random.default_rng(1)
    y = rng.normal(size=30).cumsum()
    assay = pd.Series(-y)
    assay[assay.index % 2 == 0] = np.nan  # lab assay every second day
    assay[29] = -y[29]
    t = pd.DataFrame({"day": range(30), "Period": ["a"] * 15 + ["b"] * 15, "HPR": y,
                      "assay": assay, "noise": rng.normal(size=30)})
    t.loc[10, "HPR"] = np.nan  # a missing target is never interpolated
    data = fi.interpolate_inputs(t, "HPR", ["assay", "noise"])
    assert data.day.min() == 1 and 10 not in data.day.tolist()  # leading gap and missing target dropped
    row = data.set_index("day").loc[2]
    assert np.isclose(row.assay, (-y[1] - y[3]) / 2) and row.interpolated
    fi.REPEATS, old = 5, fi.REPEATS
    try:
        ranking, shap_frame, _, check = fi.feature_importance(t, "HPR", ["assay", "noise"], ff.block_indices)
    finally:
        fi.REPEATS = old
    assert check["days"] == 28 and check["measured_days"] + check["interpolated_days"] == 28
    assert "rank_measured_only" in ranking and shap_frame.interpolated.sum() == check["interpolated_days"]


def test_monitoring_dataset_names_sources_and_never_fills_production(tmp_path):
    from pathlib import Path
    from hydrogen_gra import measurement_sources as ms

    t, columns_used, _ = ff.daily_table(PATH)
    dataset, dictionary = ff.monitoring_dataset(t, columns_used, Path(tmp_path))
    assert {"monitoring_dataset.csv", "monitoring_dataset.xlsx", "monitoring_dataset_dictionary.csv"} <= {p.name for p in tmp_path.iterdir()}
    # Every column names where its value comes from.
    signals = [c for c in t.columns if c not in ("day", "Period")]
    assert all(ms.source(v) != "not recorded" for v in signals)
    assert all(f"[{ms.source(v)}]" in ff.header(v) for v in signals)
    d = dictionary.set_index("variable")
    # Lab assays are filled from day 2 on; production is never interpolated.
    assert (d.loc[ff.lab_assay_columns(t), "missing_days"] == 2).all()
    assert d.loc["HPR", "interpolated_days"] == 0 and d.loc["HPR", "missing_days"] == 0
    assert dataset[ff.header("HPR")].isna().sum() == 0


# ------------------------------------------------------------ Data-v2: pilot scale
V2 = "Data/Data-v2.xlsx"


def test_v2_lab_sheets_match_original_workbook():
    a, _, _ = ff.daily_table(PATH)
    b, _, _ = ff.daily_table(V2, cfg=ff.LAB)
    pd.testing.assert_frame_equal(a, b, check_like=True)


def test_pilot_uses_official_run_and_corrected_headers():
    from hydrogen_gra.data import load_stage_groups

    first = next(d for d in load_stage_groups(V2) if d.sheet == "Pilot scale_1st stage")
    # Stage-1 gas columns are hydrogen (template reused 'CH4' headers).
    assert any("H2 conetnt" in k for k in first.features)
    assert not any("CH4" in k for k in first.marked)
    assert first.frame.attrs["header_corrections"]
    t, _, sheets = ff.daily_table(V2, cfg=ff.PILOT)
    # The failed 5-day start (run 0) is dropped; days 0-28 of the official run remain.
    assert len(t) == 29 and t.day.min() == 0 and t.day.max() == 28 and t.day.is_unique
    assert t["S1 Outlet COD"].notna().sum() == 15
    assert set(t.Antifoam) == {0.0, 0.25, 0.05}
    checks = ff.check_periods(V2, sheets, ff.PILOT)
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
    assert [c.key for c in ff.available_scales(V2)] == ["lab_scale", "pilot_scale"]
