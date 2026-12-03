"""Fixed regression candidates; preprocessing is fitted on training rows only."""

from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.compose import TransformedTargetRegressor
from sklearn.svm import SVR
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.neighbors import KNeighborsRegressor
from xgboost import XGBRegressor

MODEL_NAMES = ("SVM", "DT", "RF", "XGBoost", "KNN")


def model(name):
    if name == "Mean baseline":
        return TrainingMeanRegressor()
    regressor = {
        "SVM": lambda: SVR(C=10, epsilon=0.1),
        "DT": lambda: DecisionTreeRegressor(
            max_depth=4, min_samples_leaf=2, random_state=42
        ),
        "RF": lambda: RandomForestRegressor(
            n_estimators=60, max_depth=5, min_samples_leaf=2, random_state=42, n_jobs=1
        ),
        "XGBoost": lambda: XGBRegressor(
            n_estimators=60,
            max_depth=2,
            learning_rate=0.05,
            objective="reg:squarederror",
            random_state=42,
            n_jobs=1,
        ),
        "KNN": lambda: KNeighborsRegressor(n_neighbors=3, weights="distance"),
    }[name]()
    return TransformedTargetRegressor(
        regressor=make_pipeline(
            SimpleImputer(strategy="median"), StandardScaler(), regressor
        ),
        transformer=StandardScaler(),
    )


class PersistenceRegressor:
    """One-observation-ahead baseline: repeat the last measured Label."""

    def fit(self, X, y=None):
        return self

    def predict(self, X):
        import numpy as np

        return np.asarray(X, dtype=float)[:, 0]


class TrainingMeanRegressor:
    """Feature-free baseline; zero experimental measurements are required."""

    def fit(self, X, y):
        import numpy as np

        self.mean_ = float(np.mean(y))
        return self

    def predict(self, X):
        import numpy as np

        return np.full(len(X), self.mean_)


def paper_regressor(name):
    """KNN k=5 is reported; other settings are transparent project choices."""
    return {
        "SVM": lambda: SVR(),
        "DT": lambda: DecisionTreeRegressor(random_state=42),
        "RF": lambda: RandomForestRegressor(
            n_estimators=100, random_state=42, n_jobs=1
        ),
        "XGBoost": lambda: XGBRegressor(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.3,
            objective="reg:squarederror",
            random_state=42,
            n_jobs=1,
        ),
        "KNN": lambda: KNeighborsRegressor(n_neighbors=5, weights="uniform"),
    }[name]()
