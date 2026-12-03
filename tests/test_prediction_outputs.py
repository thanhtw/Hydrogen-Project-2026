"""Check CSV precision, uncalibrated scores and independent run timelines."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import numpy as np
import pandas as pd
from hydrogen_gra.models import MODEL_NAMES
from hydrogen_gra.prediction_outputs import prediction_summary, production_3d
from hydrogen_gra.sweep_exports import export_sweep_tables


class PredictionOutputTests(unittest.TestCase):
    def test_csv_matrices_match_full_precision_values(self):
        records = []
        for k in [1, 2]:
            for i, name in enumerate(MODEL_NAMES):
                records.append(
                    {
                        "model": name,
                        "k": k,
                        "R2": 0.123456789123 + i * 0.01 + k * 0.001,
                        "MSE": 0.987654321123 + i * 0.02 + k * 0.003,
                        "RMSE": 1.0,
                        "normalized_MSE": 0.1,
                        "ranked_input_keys": ["x", "z"][:k],
                        "ranked_input_names": ["x", "z"][:k],
                        "model_input_keys": ["x", "z"][:k],
                    }
                )
        with TemporaryDirectory() as folder:
            export_sweep_tables(records, ["x", "z"], folder)
            for metric in ["R2", "MSE"]:
                table = pd.read_csv(
                    Path(folder) / (metric.lower() + "_table.csv")
                ).set_index("Feature count")
                self.assertEqual(table.columns.tolist(), list(MODEL_NAMES))
                for record in records:
                    self.assertAlmostEqual(
                        table.loc[record["k"], record["model"]],
                        record[metric],
                        places=12,
                    )
            order = pd.read_csv(Path(folder) / "feature_order.csv")
            self.assertEqual(order.Feature.tolist(), ["x", "z"])
            self.assertEqual(
                len(pd.read_csv(Path(folder) / "feature_count_metrics.csv")), 10
            )

    def test_perfect_linear_scatter_does_not_replace_biased_prediction_r2(self):
        actual = np.arange(1, 7, dtype=float)
        predicted = 2 * actual + 3
        summaries = prediction_summary(
            actual, {m: predicted for m in MODEL_NAMES}, np.arange(6)
        )
        for row in summaries:
            self.assertLess(row["R2"], 0)
            self.assertAlmostEqual(row["MSE"], np.mean((actual - predicted) ** 2))
            self.assertAlmostEqual(row["fit_slope"], 2)
            self.assertAlmostEqual(row["fit_intercept"], 3)

    def test_restarts_create_separate_three_dimensional_figures(self):
        frame = pd.DataFrame(
            {
                "run_id": [0, 0, 1, 1],
                "cultivation_day": [0, 1, 0, 1],
                "production": [1.0, 2.0, 3.0, 4.0],
            }
        )
        with TemporaryDirectory() as folder:
            names = production_3d(
                frame, "production", np.array([1.1, 2.1, 3.1, 4.1]), "RF", folder
            )
            self.assertEqual(
                names,
                [
                    "production_timeline_3d_run_1.png",
                    "production_timeline_3d_run_2.png",
                ],
            )
            self.assertTrue(all((Path(folder) / name).is_file() for name in names))


if __name__ == "__main__":
    unittest.main()
