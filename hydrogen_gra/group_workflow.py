"""Feature analysis per stage on the Combined input set: feature table,
GRA, SHAP, cross-validation, level-vs-Δ check and model sweeps, one chart per file."""

import argparse
import hashlib
import json
from pathlib import Path
from importlib.metadata import version
import joblib
import numpy as np

try:
    import shap
except ModuleNotFoundError as error:
    if error.name != "shap":
        raise
    import sys

    raise SystemExit(
        "SHAP is missing from the Python environment running this command.\n"
        f"Python: {sys.executable}\n"
        "Install project dependencies from the project directory:\n"
        f'  "{sys.executable}" -m pip install -e .'
    ) from None
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import MinMaxScaler
from .data import COMBINED, load_stage_groups, resolve_workbook, dataset_slug, scale_key
from .core import gra, gra_sensitivity
from .preprocessing import prepare_group_cohort as prepare_stage
from .evaluation import score
from .names import feature_name, dataset_name, chart_feature_name
from .group_plots import ranking_chart, shap_chart, variable_chart, target_name
from .feature_sweep import run_sweep
from .cross_validation import export_cross_validation
from .feature_table import export_feature_table
from .delta_contribution import export_delta_contribution


def fit_group(frame, features, target, train, test):
    """GRA on the training rows only (it orders the prefixes the test rows
    score) and RF SHAP of the all-input model."""
    ranking = gra(
        frame.iloc[train][features], frame.iloc[train][target], normalization="minmax_mean"
    )[0]
    estimator = TransformedTargetRegressor(
        regressor=make_pipeline(
            MinMaxScaler(),
            RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=1),
        ),
        transformer=MinMaxScaler(),
    )
    estimator.fit(frame.iloc[train][features], frame.iloc[train][target])
    pipeline = estimator.regressor_
    transformed = pipeline.steps[0][1].transform(frame[features])
    explainer = shap.TreeExplainer(
        pipeline.steps[1][1], feature_perturbation="tree_path_dependent"
    )
    normalized_values = np.asarray(explainer.shap_values(transformed))
    scale = float(estimator.transformer_.scale_[0])
    values = normalized_values / scale
    expected = float(np.asarray(explainer.expected_value).item())
    base = (expected - float(estimator.transformer_.min_[0])) / scale
    predictions = estimator.predict(frame[features])
    error = float(np.max(np.abs(base + values.sum(axis=1) - predictions)))
    np.testing.assert_allclose(base + values.sum(axis=1), predictions, atol=1e-6)
    return (
        ranking,
        values,
        estimator,
        {
            "base_value_L_per_L_per_day": base,
            "maximum_SHAP_reconstruction_error": error,
            "random_test_diagnostics": score(
                frame[target].iloc[test], predictions[test]
            ),
            "mean_absolute_SHAP": {
                feature_name(f): float(v)
                for f, v in zip(features, np.abs(values).mean(axis=0))
            },
        },
    )


def export_gra_sensitivity(frame, features, target, folder, train):
    """Write both GRA normalizations side by side (training rows)."""
    rows = frame.iloc[train]
    table, diagnostics = gra_sensitivity(rows[features], rows[target])
    named = table.rename(index=chart_feature_name)
    named.index.name = "Input"
    Path(folder).mkdir(parents=True, exist_ok=True)
    named.to_csv(Path(folder) / "gra_sensitivity.csv", encoding="utf-8-sig")
    return table, diagnostics


def run_groups(data, output, artifacts, shade=True):
    """Export only requested PNGs; store machine provenance separately."""
    datasets = load_stage_groups(data)
    source_hash = hashlib.sha256(Path(data).read_bytes()).hexdigest()
    for dataset in datasets:
        frame, observed, train, test, missing = prepare_stage(dataset)
        slug = dataset_slug(dataset.sheet)
        features = dataset.features
        validation = export_cross_validation(
            frame, features, dataset.target, Path(output) / slug,
            dataset_name(dataset.sheet) + " | five models, all Combined inputs",
        )
        validation["delta_contribution"] = export_delta_contribution(
            frame, dataset.groups[COMBINED], dataset.target, dataset.stage,
            Path(output) / slug, dataset_name(dataset.sheet) + " | level vs daily-change inputs",
        )
        for group in (COMBINED,):
            folder = Path(output) / slug / group
            internal = Path(artifacts) / slug / group
            internal.mkdir(parents=True, exist_ok=True)
            title = dataset_name(dataset.sheet) + " | " + group
            ranking, values, model, diagnostics = fit_group(
                frame, features, dataset.target, train, test
            )
            excluded = [f for f in features if f not in ranking.index]
            sensitivity_table, sensitivity = export_gra_sensitivity(
                frame, features, dataset.target, folder, train
            )
            feature_summary = export_feature_table(
                frame, observed, features, dataset.target, ranking,
                sensitivity_table, values, folder, title,
            )
            ranking_chart(ranking, folder, title, dataset.target, excluded)
            shap_chart(
                values,
                frame[features].to_numpy(),
                features,
                folder,
                title,
                dataset.target,
            )
            plots = {}
            for feature in features:
                plots[feature] = variable_chart(
                    observed, feature, dataset.target, folder, title, shade
                )
            run_sweep(
                frame,
                features,
                ranking,
                dataset.target,
                train,
                test,
                folder,
                internal,
                context={
                    "source_workbook": str(Path(data).resolve()),
                    "source_sha256": source_hash,
                    "sheet": dataset.sheet,
                    "group": group,
                },
            )
            metadata = {
                "source_workbook": str(Path(data).resolve()),
                "source_sha256": source_hash,
                "sheet": dataset.sheet,
                "scale": scale_key(dataset.sheet),
                "stage": dataset.stage,
                "header_corrections": dataset.frame.attrs.get("header_corrections", []),
                "group": group,
                "target": target_name(dataset.target),
                "target_key": dataset.target,
                "target_units": "L/L/d",
                "original_workbook_target": dataset.source_target,
                "input_features": [feature_name(f) for f in features],
                "input_plot_names": [chart_feature_name(f) for f in features],
                "input_keys": features,
                "excluded_GRA_features": excluded,
                "GRA": [
                    {
                        "feature": feature_name(f),
                        "source_key": f,
                        "rank": int(ranking.loc[f, "rank"]),
                        "grade": float(ranking.loc[f, "grey_grade"]),
                    }
                    for f in ranking.index
                ],
                "GRA_method": "Min-max followed by per-sequence mean division; xi=0.5; global difference extrema within this group",
                "GRA_scope": "Training rows only (orders the prefixes that the test rows score)",
                "marked_input_columns": [feature_name(f) for f in dataset.marked],
                "combined_duplicates_dropped": dataset.frame.attrs.get("combined_duplicates", []),
                "cross_validation": validation,
                "feature_table": feature_summary,
                "GRA_sensitivity": {
                    "file": "gra_sensitivity.csv",
                    "ranking_used_for_prefixes": "minmax_mean",
                    **sensitivity,
                },
                "preprocessing": missing,
                "shared_cohort_excel_rows": frame.excel_row.astype(int).tolist(),
                "training_excel_rows": frame.iloc[train].excel_row.astype(int).tolist(),
                "test_excel_rows": frame.iloc[test].excel_row.astype(int).tolist(),
                "SHAP_model": "RandomForestRegressor, 100 trees, seed 42, all Combined inputs",
                "SHAP_scope": "All common retained observations; model fitted on shared random 80% training rows",
                "SHAP_units": "L/L/d; inverse target scaling applied and reconstruction verified",
                "model_scaling_scope": "MinMaxScaler fitted on random training rows only",
                "interpolation_scope": "Full within-run series before split; retrospective descriptive study, not leakage-free forecasting",
                "scatter_scope": "Observed feature/production pairs in the common retained cohort; no imputed scatter points",
                "scatter_figures": plots,
                "machine_learning": {
                    "artifact": "machine_learning.json",
                    "prefix_count": len(features),
                    "models": ["SVM", "DT", "RF", "XGBoost", "KNN"],
                },
                **diagnostics,
                "versions": {
                    p: version(p) for p in ["numpy", "pandas", "scikit-learn", "shap"]
                },
                "paper_adaptations": "Project variables/targets; run-aware common cohort; train-only model scalers; explicit RF choice because paper SHAP model unspecified",
            }
            (internal / "analysis.json").write_text(
                json.dumps(metadata, indent=2, default=float)
            )
            joblib.dump(
                {
                    "estimator": model,
                    "features": features,
                    "label": dataset.target,
                    "sheet": dataset.sheet,
                    "feature_group": group,
                    "mode": "group_descriptive",
                },
                internal / "random_forest.joblib",
            )
            print(
                f"{dataset.sheet} | {group}: {len(features)} inputs, "
                f"{len(frame)}/{len(dataset.frame)} common rows, "
                f"{len(features)+13} individual charts plus CSV exports; target {target_name(dataset.target)}; "
                f"GRA min-max-only rank agreement ρ={sensitivity['spearman_rank_agreement']:.2f}",
                flush=True,
            )
    return datasets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data", type=Path, help="Workbook; Data/Data-v2.xlsx when omitted"
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("results/feature_groups"),
        help="Individual PNG charts and CSV tables",
    )
    parser.add_argument(
        "--artifacts",
        type=Path,
        default=Path(".analysis/feature_groups"),
        help="Internal model/provenance files",
    )
    parser.add_argument(
        "--no-shading",
        action="store_true",
        help="Omit descriptive green bands from observed scatter plots",
    )
    args = parser.parse_args()
    try:
        data = resolve_workbook(args.data)
    except FileNotFoundError as error:
        parser.error(str(error))
    print(f"Workbook actually read: {data.resolve()}", flush=True)
    run_groups(
        data,
        args.output,
        args.artifacts,
        not args.no_shading,
    )


if __name__ == "__main__":
    main()
