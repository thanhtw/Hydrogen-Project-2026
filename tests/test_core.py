import unittest
import numpy as np
import pandas as pd
from hydrogen_gra.core import gra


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


if __name__ == "__main__":
    unittest.main()
