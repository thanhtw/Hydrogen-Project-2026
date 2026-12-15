"""Fixed regression candidates; preprocessing is fitted on training rows only."""

from sklearn.svm import SVR
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.neighbors import KNeighborsRegressor
from xgboost import XGBRegressor

MODEL_NAMES = ("SVM", "DT", "RF", "XGBoost", "KNN")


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
