"""Five-regressor comparison for every GRA-ranked feature prefix, by stage/group."""

import argparse
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
from importlib.metadata import version
import numpy as np
from sklearn.compose import TransformedTargetRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import MinMaxScaler
from .core import gra
from .data import FEATURE_GROUPS, resolve_workbook
from .data import load_stage_groups
from .evaluation import score
from .models import MODEL_NAMES, paper_regressor
from .names import chart_feature_name, chart_target_name
from .preprocessing import prepare_group_cohort
from .sweep_plots import sweep_figures
from .prediction_outputs import prediction_outputs
from .sweep_exports import export_sweep_tables


@dataclass
class SweepResult:
    ordered_features: list[str]
    records: list[dict]
    all_input_predictions: dict[str, np.ndarray]


def evaluate_prefixes(frame, features, ranking, target, train, test):
    """Evaluate 1..all marked inputs on identical test observations.

    GRA defines the sets tried. Within each set, original workbook column order
    is retained, so the all-input RF matches the existing group's SHAP model.
    Constant/unrankable inputs are appended after ranked variables to include
    all marked measurements without assigning them fabricated GRA grades.
    """
    if set(train) & set(test):
        raise ValueError("Training and test observations must not overlap")
    if not set(ranking.index).issubset(features):
        raise ValueError("Ranking contains an input outside the marked group")
    ordered = ranking.index.tolist() + [f for f in features if f not in ranking.index]
    records = []
    all_input_predictions = {}
    for k in range(1, len(ordered) + 1):
        chosen = ordered[:k]
        columns = [f for f in features if f in chosen]
        for name in MODEL_NAMES:
            estimator = TransformedTargetRegressor(
                regressor=make_pipeline(MinMaxScaler(), paper_regressor(name)),
                transformer=MinMaxScaler(),
            )
            estimator.fit(frame.iloc[train][columns], frame.iloc[train][target])
            prediction = estimator.predict(frame.iloc[test][columns])
            metric = score(frame.iloc[test][target], prediction)
            normalized_mse = (
                metric["MSE"] * float(estimator.transformer_.scale_[0]) ** 2
            )
            if k == len(ordered):
                all_input_predictions[name] = estimator.predict(frame[columns])
            records.append(
                {
                    "model": name,
                    "k": k,
                    "ranked_input_keys": chosen.copy(),
                    "ranked_input_names": [chart_feature_name(f) for f in chosen],
                    "model_input_keys": columns,
                    "R2": metric["R2"] if np.isfinite(metric["R2"]) else None,
                    "MSE": metric["MSE"],
                    "RMSE": metric["RMSE"],
                    "normalized_MSE": normalized_mse,
                }
            )
    return SweepResult(ordered, records, all_input_predictions)


def run_sweep(
    frame, features, ranking, target, train, test, folder, internal, context=None
):
    """Export individual comparison figures, CSV tables and reproducibility data."""
    result = evaluate_prefixes(frame, features, ranking, target, train, test)
    ordered, records = result.ordered_features, result.records
    sweep_figures(records, folder, target)
    exports = export_sweep_tables(records, ordered, folder)
    prediction_metadata = prediction_outputs(
        frame, target, result.all_input_predictions, train, test, len(ordered), folder
    )

    metadata = {
        "target": chart_target_name(target),
        "target_key": target,
        "method": "Five regression models, GRA-ranked prefixes from 1 through all marked inputs",
        "GRA_scope": "Full common retained stage cohort, min-max then mean preprocessing",
        "ranked_feature_names": [chart_feature_name(f) for f in ordered],
        "ranked_feature_keys": ordered,
        "unranked_inputs_appended": [f for f in features if f not in ranking.index],
        "training_excel_rows": frame.iloc[train].excel_row.astype(int).tolist(),
        "test_excel_rows": frame.iloc[test].excel_row.astype(int).tolist(),
        "split": "Same seeded random 80/20 cohort as group SHAP; identical for every model, prefix and group",
        "metric_definition": "R² = 1 - SSE/SST on actual test predictions; MSE = mean squared test prediction error",
        "MSE_units": "L/L/d squared, after inverse target scaling",
        "normalized_MSE_definition": "Physical MSE multiplied by the training-fitted target min-max scale squared",
        "scaling": "Feature and target MinMaxScalers fitted separately on training rows for each candidate",
        "selection_warning": "Bold entries are descriptive best prefixes on the reused test set, not independently validated choices",
        "future_prediction_warning": "Full-series interpolation and GRA precede random split; this is a retrospective paper-style comparison, not leakage-free forecasting",
        "model_settings_source": "Paper KNN uses 5 neighbors; remaining explicit project settings are not a recovered author configuration",
        "model_parameters": {
            name: paper_regressor(name).get_params() for name in MODEL_NAMES
        },
        "versions": {
            name: version(name) for name in ["scikit-learn", "xgboost", "numpy"]
        },
        "results": records,
        "CSV_tables": exports,
        "prediction_figures": prediction_metadata,
    }
    if context:
        metadata.update(context)
    internal = Path(internal)
    internal.mkdir(parents=True, exist_ok=True)
    (internal / "machine_learning.json").write_text(
        json.dumps(metadata, indent=2, default=str)
    )
    return metadata


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path)
    parser.add_argument("--output", type=Path, default=Path("results/feature_groups"))
    parser.add_argument("--artifacts", type=Path, default=Path(".analysis/feature_groups"))
    parser.add_argument(
        "--keep-flagged-labels",
        action="store_true",
        help="Keep production values whose remark declares missing data (excluded by default)",
    )
    args = parser.parse_args()
    try:
        source = resolve_workbook(args.data)
    except FileNotFoundError as error:
        parser.error(str(error))
    print(f"Workbook actually read: {source.resolve()}", flush=True)
    for dataset in load_stage_groups(source, not args.keep_flagged_labels):
        frame, _, train, test, _ = prepare_group_cohort(dataset)
        slug = dataset.sheet.lower().replace(" ", "_").replace("(", "").replace(")", "")
        for group in FEATURE_GROUPS:
            features = dataset.groups[group]
            ranking = gra(
                frame[features], frame[dataset.target], normalization="minmax_mean"
            )[0]
            internal = args.artifacts / slug / group
            metadata = run_sweep(
                frame,
                features,
                ranking,
                dataset.target,
                train,
                test,
                args.output / slug / group,
                internal,
            )
            metadata.update(
                source_workbook=str(source.resolve()),
                source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                sheet=dataset.sheet,
                group=group,
            )
            (internal / "machine_learning.json").write_text(
                json.dumps(metadata, indent=2, default=str)
            )
            print(
                f"{dataset.sheet} | {group}: five models × {len(features)} prefix lengths; tables/CSVs, curves, model scatters and 3D timeline written.",
                flush=True,
            )


if __name__ == "__main__":
    main()
