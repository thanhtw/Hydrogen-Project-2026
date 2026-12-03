"""Validate exact workbook groups, matched cohorts and SHAP reconstruction."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import numpy as np
import openpyxl
import pandas as pd
from hydrogen_gra.data import load_stage_groups, resolve_workbook, FEATURE_GROUPS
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

    def test_markers_define_disjoint_groups_and_explicit_targets(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "Data.xlsx"
            self.create_workbook(path)
            stages = load_stage_groups(path)
        self.assertEqual(len(stages), 2)
        for data in stages:
            self.assertEqual(data.groups["Feature"], ["B: pH"])
            self.assertEqual(data.groups["UseFeature"], ["C: ΔpH1", "D: Total COD (%)"])
            self.assertNotIn("F: VSS", data.frame)
            self.assertNotIn(
                data.target, data.groups["Feature"] + data.groups["UseFeature"]
            )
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
            frame[data.groups["Feature"] + data.groups["UseFeature"]].isna().any().any()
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

    def test_real_workbook_groups_match_actual_header_markers(self):
        path = resolve_workbook()
        workbook = openpyxl.load_workbook(path, data_only=True)
        stages = load_stage_groups(path)
        self.assertEqual({data.stage for data in stages}, {1, 2})
        for data in stages:
            sheet = workbook[data.sheet]
            for group in FEATURE_GROUPS:
                expected = [
                    c.column_letter
                    for c in sheet[1]
                    if str(c.value).strip().casefold() == group.casefold()
                ]
                self.assertEqual(
                    [f.split(":")[0] for f in data.groups[group]], expected
                )
            self.assertFalse(
                set(data.groups["Feature"]) & set(data.groups["UseFeature"])
            )

    def test_remark_flagged_label_is_excluded_but_inputs_are_kept(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "Data.xlsx"
            self.create_workbook(path)
            workbook = openpyxl.load_workbook(path)
            for sheet in workbook:
                sheet.cell(2, 7, "備註")
                sheet.cell(12, 7, "排氣管線未接，數據缺失")  # day 9
                sheet.cell(14, 7, "pH改5.5")  # process note, not a data flag
            workbook.save(path)
            data = load_stage_groups(path)[0]
            kept = load_stage_groups(path, exclude_flagged=False)[0]
        flagged = data.frame.set_index("cultivation_day")
        self.assertTrue(flagged.loc[9, "label_flagged"])
        self.assertFalse(flagged.loc[11, "label_flagged"])
        self.assertTrue(np.isnan(flagged.loc[9, data.target]))
        self.assertFalse(flagged.loc[9, data.groups["Feature"]].isna().any())
        self.assertEqual(data.frame.attrs["flagged_label_rows"][0]["excel_row"], 12)
        frame, _, train, test, audit = prepare_stage(data)
        self.assertNotIn(12, frame.excel_row.tolist())
        self.assertEqual(audit["excluded_flagged_label_excel_rows"], [12])
        self.assertEqual(len(frame), 18)
        self.assertFalse(frame[data.target].isna().any())
        self.assertEqual(len(prepare_stage(kept)[0]), 19)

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
