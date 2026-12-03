"""Check the paper's extra GRA preprocessing and disclosed benchmark choices."""

import unittest
import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from hydrogen_gra.core import gra
from hydrogen_gra.paper import interpolate_features, paper_model, PaperPredictor
from hydrogen_gra.names import feature_name, label_name


class PaperMethodTests(unittest.TestCase):
    def test_mean_preprocessing_matches_hand_calculation(self):
        X = pd.DataFrame({"x": [1, 2, 3]})
        ranks, normalized, reference, coefficients = gra(
            X, [1, 2, 4], normalization="minmax_mean"
        )
        np.testing.assert_allclose(normalized.x, [0, 1, 2])
        np.testing.assert_allclose(reference, [0, 0.75, 2.25])
        np.testing.assert_allclose(coefficients.x, [1, 1 / 3, 1 / 3])
        self.assertAlmostEqual(ranks.grey_grade.iloc[0], 5 / 9)
        self.assertAlmostEqual(gra(X, [1, 2, 4])[0].grey_grade.iloc[0], 7 / 9)

    def test_zero_mean_signed_raw_features_are_well_defined(self):
        ranks, normalized, _, _ = gra(
            pd.DataFrame({"delta": [-1, 0, 1]}), [0, 1, 2], normalization="minmax_mean"
        )
        self.assertAlmostEqual(normalized["delta"].mean(), 1)
        self.assertAlmostEqual(ranks.grey_grade.iloc[0], 1)
        with self.assertRaises(ValueError):
            gra(pd.DataFrame({"x": [1, 2]}), [1, 3], normalization="unknown")

    def test_interpolation_preserves_labels_and_restarts(self):
        frame = pd.DataFrame(
            {
                "excel_row": range(3, 15),
                "run_id": [0] * 6 + [1] * 6,
                "x": [0, np.nan, 2, 3, 4, 5, 100, np.nan, 102, 103, 104, 105],
                "target": range(12),
            }
        )
        clean, audit = interpolate_features(frame, ["x"])
        np.testing.assert_allclose(
            clean.x, [0, 1, 2, 3, 4, 5, 100, 101, 102, 103, 104, 105]
        )
        pd.testing.assert_series_equal(clean.target, frame.target)
        self.assertEqual(audit["excluded_unresolved_excel_rows"], [])

    def test_knn_uses_paper_five_neighbor_average(self):
        estimator = paper_model("KNN")
        self.assertEqual(estimator.n_neighbors, 5)
        self.assertEqual(estimator.weights, "uniform")

    def test_saved_predictor_inverts_target_scaling(self):
        X = pd.DataFrame({"x": np.arange(10)})
        y = np.arange(10) * 3 + 10
        xs = MinMaxScaler().fit(X)
        ys = MinMaxScaler().fit(y.reshape(-1, 1))
        est = paper_model("KNN").fit(
            xs.transform(X), ys.transform(y.reshape(-1, 1)).ravel()
        )
        wrapped = PaperPredictor(xs, ys, est)
        np.testing.assert_allclose(
            wrapped.predict(X),
            ys.inverse_transform(est.predict(xs.transform(X)).reshape(-1, 1)).ravel(),
        )

    def test_display_names_do_not_change_scientific_identity(self):
        self.assertEqual(feature_name("D: H2 conetnt (%)"), "Hydrogen content (%)")
        self.assertEqual(feature_name("D: CH4 conetnt (%)"), "Methane content (%)")
        self.assertEqual(feature_name("AA: Total COD (%)"), "COD removal (%)")
        self.assertEqual(
            label_name("G: Hydrogen production rate (L/L/d)"),
            "Hydrogen production rate (L/L/day)",
        )


if __name__ == "__main__":
    unittest.main()
