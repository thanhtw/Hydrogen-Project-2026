"""Predict from a saved trusted model and a CSV with named feature columns."""

import argparse
from pathlib import Path
import joblib
import pandas as pd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path, default=Path("predictions.csv"))
    args = parser.parse_args()
    artifact = joblib.load(args.model)
    data = pd.read_csv(args.input)
    missing = set(artifact["features"]) - set(data.columns)
    if missing:
        parser.error(f"Missing feature columns: {sorted(missing)}")
    data["prediction"] = artifact["estimator"].predict(
        data[artifact["features"]].apply(pd.to_numeric, errors="coerce")
    )
    data.to_csv(args.output, index=False)


if __name__ == "__main__":
    main()
