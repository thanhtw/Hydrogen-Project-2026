"""Validate exact workbook groups, matched cohorts and SHAP reconstruction."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import numpy as np
import openpyxl
import pandas as pd
from hydrogen_gra.data import load_stage_groups, resolve_workbook, INPUT_MARKERS
from hydrogen_gra.group_workflow import prepare_stage, fit_group


class GroupAnalysisTests(unittest.TestCase):
    def create_workbook(self, path):
        workbook = openpyxl.Workbook()
        workbook.remove(workbook.active)
        for stage in [1, 2]:
            sheet = workbook.create_sheet("1st stage" if stage == 1 else "2sd stage")
            sheet.append(
                [None, "Feature", "UseFeature", "UseFeature", "Label", "Weekly data"]
            )
            sheet.append(
                [
                    "Cultivation time (d)",
                    "pH",
                    "ΔpH1",
                    "Total COD (%)",
                    "Wrong source description",
                    "VSS",
                ]
            )
            for day in range(20):
                sheet.append(
                    [
                        day,
                        6 + day * 0.01,
                        None if day == 0 else 0.01,
                        day * 3,
                        day * 0.4 + np.sin(day),
                        100,
                    ]
                )
        workbook.save(path)

    def test_markers_define_combined_inputs_and_explicit_targets(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "Data.xlsx"
            self.create_workbook(path)
            stages = load_stage_groups(path)
        self.assertEqual(len(stages), 2)
        for data in stages:
            self.assertEqual(data.marked, ["B: pH", "C: ΔpH1", "D: Total COD (%)"])
            # pH and COD are exactly collinear in this synthetic sheet (r = 1),
            # so Combined keeps one of them.
            self.assertEqual(data.features, ["B: pH", "C: ΔpH1"])
            self.assertEqual(data.groups, {"Combined": data.features})
            self.assertNotIn("F: VSS", data.frame)
            self.assertNotIn(data.target, data.features)
            self.assertIn("Hydrogen" if data.stage == 1 else "Methane", data.target)
            self.assertEqual(data.source_target, "Wrong source description")

    def test_groups_share_cohort_and_train_test_membership(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "Data.xlsx"
            self.create_workbook(path)
            data = load_stage_groups(path)[0]
        frame, observed, train, test, audit = prepare_stage(data)
        self.assertEqual(len(frame), 19)
        self.assertEqual(audit["excluded_unresolved_excel_rows"], [3])
        self.assertEqual(frame.excel_row.tolist(), observed.excel_row.tolist())
        self.assertFalse(
            frame[data.features].isna().any().any()
        )
        self.assertEqual(set(train) & set(test), set())
        self.assertEqual(set(train) | set(test), set(range(len(frame))))

    def test_group_model_uses_only_its_marked_inputs_and_shap_adds_up(self):
        x = np.arange(30, dtype=float)
        frame = pd.DataFrame({"one": x, "two": np.sin(x), "target": x / 3 + np.cos(x)})
        train = np.arange(24)
        test = np.arange(24, 30)
        rank, values, estimator, diagnostic = fit_group(
            frame, ["two"], "target", train, test
        )
        self.assertEqual(rank.index.tolist(), ["two"])
        self.assertEqual(values.shape, (30, 1))
        predicted = estimator.predict(frame[["two"]])
        np.testing.assert_allclose(
            diagnostic["base_value_L_per_L_per_day"] + values.sum(axis=1),
            predicted,
            atol=1e-6,
        )
        self.assertLess(diagnostic["maximum_SHAP_reconstruction_error"], 1e-6)

    def test_real_workbook_inputs_match_actual_header_markers(self):
        path = resolve_workbook()
        workbook = openpyxl.load_workbook(path, data_only=True)
        stages = load_stage_groups(path)
        self.assertEqual({data.stage for data in stages}, {1, 2})
        for data in stages:
            sheet = workbook[data.sheet]
            expected = [
                c.column_letter
                for c in sheet[1]
                if str(c.value).strip().casefold() in INPUT_MARKERS
            ]
            self.assertEqual([f.split(":")[0] for f in data.marked], expected)
            self.assertTrue(set(data.features) <= set(data.marked))

    def test_remarks_do_not_change_values_and_missing_cells_are_interpolated(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "Data.xlsx"
            self.create_workbook(path)
            raw = load_stage_groups(path)[0].frame.set_index("cultivation_day")
            workbook = openpyxl.load_workbook(path)
            for sheet in workbook:
                sheet.cell(2, 7, "備註")
                sheet.cell(12, 7, "排氣管線未接，數據缺失")  # remark only: ignored
                sheet.cell(15, 5).value = None  # day 12 Label genuinely missing
            workbook.save(path)
            data = load_stage_groups(path)[0]
        frame = data.frame.set_index("cultivation_day")
        # The remark changes nothing; the recorded value is used.
        self.assertEqual(frame.loc[9, data.target], raw.loc[9, data.target])
        self.assertTrue(np.isnan(frame.loc[12, data.target]))
        prepared, _, _, _, audit = prepare_stage(data)
        filled = prepared.set_index("cultivation_day")[data.target]
        expected = (raw.loc[11, data.target] + raw.loc[13, data.target]) / 2
        self.assertAlmostEqual(filled.loc[12], expected)
        self.assertEqual(len(prepared), 19)
        self.assertEqual(audit["missing_before"][data.target], 1)

    def test_label_gap_at_run_edge_is_not_extrapolated(self):
        from hydrogen_gra.preprocessing import fill_missing
        frame = pd.DataFrame({"run_id": [0, 0, 0, 1, 1], "x": [1.0] * 5,
                              "y": [1.0, np.nan, 3.0, np.nan, 5.0]})
        out = fill_missing(frame, ["x"], "y")
        self.assertEqual(out.y.tolist()[:3], [1.0, 2.0, 3.0])
        self.assertTrue(np.isnan(out.y[3]))  # first day of run 1: never joined across runs
        self.assertEqual(out.y[4], 5.0)

    def test_combined_set_drops_exact_re_encodings(self):
        from hydrogen_gra.data import combined_group
        x = np.arange(12, dtype=float)
        frame = pd.DataFrame({
            "A: pH": 6 + np.sin(x) / 10,
            "B: Residual COD (%)": 100 - 3 * x,
            "C: ΔpH2_normalization": (np.sin(x) / 10 - 0.1) * 100,
            "D: Total COD (%)": 3 * x,
            "E: ΔORP": np.cos(x),
        })
        kept, dropped = combined_group(frame, list(frame.columns))
        self.assertEqual(kept, ["A: pH", "D: Total COD (%)", "E: ΔORP"])
        self.assertEqual({d["dropped"] for d in dropped},
                         {"B: Residual COD (%)", "C: ΔpH2_normalization"})

    def test_workbook_combined_set_and_cross_validation(self):
        from hydrogen_gra.cross_validation import cross_validate
        data = load_stage_groups(resolve_workbook("Data/Data-v2.xlsx"))[0]
        combined = data.features
        self.assertIn("K: pH", combined)
        self.assertFalse(any(": Residual" in c for c in combined))
        self.assertEqual(len(combined), 9)
        frame = prepare_stage(data)[0]
        table = cross_validate(frame, combined[:2], data.target)
        self.assertEqual(len(table), 5)
        self.assertTrue(table.CV_R2_mean.between(-10, 1).all())

    def test_feature_descriptions(self):
        from hydrogen_gra.feature_table import describe
        d = describe("M: ΔpH1_normalization")
        self.assertEqual(d["kind"], "Daily change (Δ)")
        self.assertIn("× 100", d["meaning"])
        d = describe("AA: Total COD (%)")
        self.assertEqual((d["kind"], d["unit"]), ("Level", "%"))
        self.assertIn("Lab assay", d["measurement"])
        self.assertIn("Gas analyser", describe("D: H2 conetnt (%)")["measurement"])

    def test_daily_change_stays_within_runs_and_consecutive_days(self):
        from hydrogen_gra.delta_contribution import daily_change, is_delta, own_gas
        frame = pd.DataFrame({"run_id": [0, 0, 0, 1, 1], "cultivation_day": [0, 1, 3, 0, 1],
                              "y": [1.0, 3.0, 4.0, 9.0, 8.0]})
        change = daily_change(frame, "y")
        self.assertTrue(np.isnan(change[0]) and np.isnan(change[2]) and np.isnan(change[3]))
        self.assertEqual([change[1], change[4]], [2.0, -1.0])
        self.assertTrue(is_delta("E: ΔH2 conetnt (%)") and not is_delta("K: pH"))
        self.assertTrue(own_gas("E: ΔH2 conetnt (%)", 1) and not own_gas("E: ΔH2 conetnt (%)", 2))

    def test_gra_sensitivity_exposes_single_spike_flattening(self):
        from hydrogen_gra.core import gra_sensitivity

        x = np.arange(40, dtype=float)
        y = x + 3 * np.sin(x)
        spike = np.full(40, 0.9)
        spike[3] = 2.6
        X = pd.DataFrame({"trend": x, "inverse": -x, "spike": spike})
        table, diagnostics = gra_sensitivity(X, y)
        self.assertGreater(diagnostics["minmax_mean"]["delta_max_to_median"], 20)
        self.assertLess(diagnostics["minmax"]["delta_max_to_median"], 20)
        self.assertLess(table.loc["inverse", "pearson_r"], -0.9)
        self.assertEqual(
            set(table.columns),
            {
                "minmax_mean_rank",
                "minmax_mean_grey_grade",
                "minmax_rank",
                "minmax_grey_grade",
                "pearson_r",
                "rank_change",
            },
        )

    def test_explicit_missing_source_is_not_silently_replaced(self):
        with self.assertRaises(FileNotFoundError):
            resolve_workbook("/nonexistent/definitely_missing_workbook.xlsx")


if __name__ == "__main__":
    unittest.main()
