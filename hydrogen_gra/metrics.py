"""Regression scores shared by every step."""

import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def score(actual, predicted):
    """MSE, RMSE, MAE and R² of one set of predictions."""
    actual, predicted = np.asarray(actual), np.asarray(predicted)
    return {
        "MSE": float(mean_squared_error(actual, predicted)),
        "RMSE": float(np.sqrt(mean_squared_error(actual, predicted))),
        "MAE": float(mean_absolute_error(actual, predicted)),
        "R2": float(r2_score(actual, predicted))
        if len(actual) > 1 and np.ptp(actual)
        else np.nan,
    }
