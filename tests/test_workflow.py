"""Check temporal boundaries, phase alignment and model-selection isolation."""

import unittest
from unittest.mock import patch
import numpy as np
import pandas as pd
from hydrogen_gra.evaluation import evaluate, lagged_frame, phase_link


class MeanModel:
    def fit(self, X, y):
        self.mean = float(np.mean(y))
        return self

    def predict(self, X):
        return np.full(len(X), self.mean)


class WorkflowTests(unittest.TestCase):
    def frame(self, n=40):
        return pd.DataFrame(
            {
                "excel_row": np.arange(n) + 3,
                "cultivation_day": np.arange(n),
                "run_id": 0,
                "x": np.sin(np.arange(n) / 3),
                "z": np.cos(np.arange(n) / 4),
                "label": np.arange(n) / 10 + np.sin(np.arange(n) / 5),
            }
        )

    def test_lags_do_not_cross_restart_or_missing_row(self):
        frame = self.frame(7)
        frame.loc[3:, "run_id"] = 1
        frame.loc[3:, "cultivation_day"] = np.arange(4)
        frame.loc[5:, "excel_row"] += 1
        lagged, features = lagged_frame(frame, ["x"], "label")
        self.assertEqual(lagged.excel_row.tolist(), [4, 5, 7, 10])
        self.assertEqual(features, ["previous: x", "previous: label"])
        self.assertEqual(lagged.iloc[2]["previous: label"], frame.iloc[3].label)

    def test_held_out_targets_do_not_change_selection(self):
        original = self.frame()
        changed = original.copy()
        changed.loc[32:, "label"] += 1000
        with patch("hydrogen_gra.evaluation.MODEL_NAMES", ("DT",)):
            first = evaluate(original, ["x", "z"], "label")
            second = evaluate(changed, ["x", "z"], "label")
        self.assertEqual(first.selected, second.selected)
        pd.testing.assert_frame_equal(first.curves, second.curves)
        pd.testing.assert_frame_equal(first.ranking, second.ranking)
        np.testing.assert_allclose(
            first.predictions[first.selected], second.predictions[second.selected]
        )
        self.assertNotEqual(first.metrics.MSE.iloc[0], second.metrics.MSE.iloc[0])

    def test_upstream_predictions_use_strictly_earlier_labels(self):
        first = self.frame(20)
        changed = first.copy()
        changed.loc[15:, "label"] += 100
        # Stage 2 has unrelated Excel row IDs: align by run/day, not row.
        second = first.copy()
        second.excel_row += 20
        with patch("hydrogen_gra.evaluation.model", side_effect=lambda _: MeanModel()):
            a = phase_link(first, second, ["x"], "label")
            b = phase_link(changed, second, ["x"], "label")
        np.testing.assert_allclose(
            a.loc[a.cultivation_day <= 15, "phase1_predicted_label"],
            b.loc[b.cultivation_day <= 15, "phase1_predicted_label"],
        )
        self.assertNotEqual(
            a.iloc[-1].phase1_predicted_label, b.iloc[-1].phase1_predicted_label
        )
        self.assertEqual(a.iloc[0].cultivation_day, 8)
        self.assertEqual(a.iloc[0].excel_row, 31)

    def test_mean_baseline_requires_no_features(self):
        with patch("hydrogen_gra.evaluation.MODEL_NAMES", ("DT",)):
            result = evaluate(self.frame(), ["x", "z"], "label")
        baseline = result.metrics.set_index("model").loc["Mean baseline"]
        self.assertEqual(baseline.k, 0)
        self.assertEqual(result.estimators["Mean baseline"]["features"], [])
        expected = self.frame().label.iloc[: result.split].mean()
        np.testing.assert_allclose(result.predictions["Mean baseline"], expected)

    def test_duplicate_phase_keys_rejected(self):
        frame = self.frame(15)
        frame.loc[1, "cultivation_day"] = 0
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            phase_link(frame, self.frame(15), ["x"], "label")


if __name__ == "__main__":
    unittest.main()
