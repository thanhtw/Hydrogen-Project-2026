import unittest
from pathlib import Path
import numpy as np
import pandas as pd
from hydrogen_gra.core import gra, load_datasets


class AnalysisTests(unittest.TestCase):
    def test_hand_computed_grades(self):
        x = pd.DataFrame({"identical": [0, 1, 2], "opposite": [2, 1, 0]})
        ranks, _, _, coeff = gra(x, [0, 1, 2])
        self.assertEqual(ranks.index[0], "identical")
        self.assertAlmostEqual(ranks.loc["identical", "grey_grade"], 1)
        self.assertAlmostEqual(ranks.loc["opposite", "grey_grade"], 5 / 9)
        np.testing.assert_allclose(coeff.opposite, [1 / 3, 1, 1 / 3])

    def test_missing_and_constant_features(self):
        x = pd.DataFrame(
            {"varying": [0, np.nan, 2], "constant": [1, 1, 1], "empty": [np.nan] * 3}
        )
        ranks, _, _, _ = gra(x, [0, 1, 2])
        self.assertEqual(list(ranks.index), ["varying"])
        self.assertAlmostEqual(ranks.grey_grade.iloc[0], 1)

    def test_invalid_inputs(self):
        for xi in [0, -1, 1.1]:
            with self.assertRaises(ValueError):
                gra(pd.DataFrame({"x": [0, 1]}), [0, 1], xi)
        with self.assertRaises(ValueError):
            gra(pd.DataFrame({"x": [0, 1]}), [1, 1])

    def test_workbook_schema(self):
        datasets = load_datasets(Path("Data/Data.xlsx"))
        self.assertEqual(len(datasets), 4)
        for title, (frame, features, label) in datasets.items():
            expected = {
                "Lab scale (2L)_1st stage": 12,
                "Lab scale (2L)_2nd stage": 13,
                "Pilot scale_1st stage": 11,
                "Pilot scale_2nd stage": 11,
            }
            self.assertEqual(len(features), expected[title])
            self.assertNotIn(label, features)
            self.assertTrue(frame.excel_row.is_monotonic_increasing)
            self.assertFalse(frame[label].isna().any())
        self.assertIn("Hydrogen", datasets["Pilot scale_1st stage"][2])
        pilot = datasets["Pilot scale_1st stage"][0]
        self.assertIn(
            "Methane", pilot.attrs["target_metadata"]["original_workbook_label"]
        )
        for name, (_, _, label) in datasets.items():
            self.assertIn("Hydrogen" if "1st stage" in name else "Methane", label)


if __name__ == "__main__":
    unittest.main()
