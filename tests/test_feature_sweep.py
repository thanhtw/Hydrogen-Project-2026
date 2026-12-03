"""Check ranked subsets, metric definitions and consistency with group RF."""

import unittest
from unittest.mock import patch
import numpy as np
import pandas as pd
from hydrogen_gra.feature_sweep import evaluate_prefixes
from hydrogen_gra.group_workflow import fit_group
from hydrogen_gra.core import gra


class FeatureSweepTests(unittest.TestCase):
    def setUp(self):
        x = np.arange(30, dtype=float)
        self.frame = pd.DataFrame(
            {
                "first": np.sin(x),
                "second": x,
                "production": x / 4 + np.cos(x),
                "excel_row": np.arange(30) + 3,
            }
        )
        self.features = ["first", "second"]
        self.ranking = pd.DataFrame(
            {"grey_grade": [0.9, 0.8]}, index=["second", "first"]
        )
        self.train = np.arange(24)
        self.test = np.arange(24, 30)

    def test_every_model_and_count_uses_the_correct_ranked_set(self):
        result = evaluate_prefixes(
            self.frame, self.features, self.ranking, "production", self.train, self.test
        )
        ordered, records = result.ordered_features, result.records
        self.assertEqual(ordered, ["second", "first"])
        self.assertEqual(len(records), 10)
        self.assertEqual(
            {r["model"] for r in records}, {"SVM", "DT", "RF", "XGBoost", "KNN"}
        )
        self.assertEqual(
            set(result.all_input_predictions), {"SVM", "DT", "RF", "XGBoost", "KNN"}
        )
        for prediction in result.all_input_predictions.values():
            self.assertEqual(prediction.shape, (len(self.frame),))
        for row in records:
            self.assertEqual(row["ranked_input_keys"], ordered[: row["k"]])
            self.assertEqual(len(row["model_input_keys"]), row["k"])
            self.assertNotIn("production", row["model_input_keys"])
            if row["k"] == 2:
                self.assertEqual(row["model_input_keys"], self.features)
            actual = self.frame.production.iloc[self.test].to_numpy()
            expected_r2 = 1 - row["MSE"] / np.mean((actual - actual.mean()) ** 2)
            self.assertAlmostEqual(row["R2"], expected_r2, places=6)
            span = np.ptp(self.frame.production.iloc[self.train])
            self.assertAlmostEqual(
                row["normalized_MSE"], row["MSE"] / span**2, places=8
            )

    def test_all_input_rf_matches_the_existing_shap_group_model(self):
        rank, _, _, diagnostic = fit_group(
            self.frame, self.features, "production", self.train, self.test
        )
        with patch("hydrogen_gra.feature_sweep.MODEL_NAMES", ("RF",)):
            result = evaluate_prefixes(
                self.frame, self.features, rank, "production", self.train, self.test
            )
        records = result.records
        final = next(r for r in records if r["k"] == 2)
        self.assertAlmostEqual(
            final["MSE"], diagnostic["random_test_diagnostics"]["MSE"], places=12
        )
        self.assertAlmostEqual(
            final["R2"], diagnostic["random_test_diagnostics"]["R2"], places=12
        )

    def test_unrankable_constant_still_appears_in_all_input_endpoint(self):
        frame = self.frame.copy()
        frame["constant"] = 1
        features = ["first", "constant"]
        ranking = gra(frame[features], frame.production)[0]
        with patch("hydrogen_gra.feature_sweep.MODEL_NAMES", ("DT",)):
            result = evaluate_prefixes(
                frame, features, ranking, "production", self.train, self.test
            )
        ordered, records = result.ordered_features, result.records
        self.assertEqual(ordered, ["first", "constant"])
        self.assertEqual([r["k"] for r in records], [1, 2])
        self.assertEqual(records[-1]["ranked_input_keys"], features)

    def test_overlapping_rows_or_foreign_features_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "overlap"):
            evaluate_prefixes(
                self.frame,
                self.features,
                self.ranking,
                "production",
                self.train,
                [0, 25],
            )
        ranking = self.ranking.rename(index={"first": "production"})
        with self.assertRaisesRegex(ValueError, "outside"):
            evaluate_prefixes(
                self.frame, self.features, ranking, "production", self.train, self.test
            )


if __name__ == "__main__":
    unittest.main()
