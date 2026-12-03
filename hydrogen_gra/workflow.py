"""Run the experimental prediction, feature-priority and phase-link analyses."""

import argparse
import json
from pathlib import Path
import joblib
from .core import load_datasets
from .names import label_name, dataset_name, feature_name
from .evaluation import evaluate, lagged_frame, phase_link
from .figures import evaluation_plots, importance_plots, scenario_comparison


def slug(title):
    return title.lower().replace(" ", "_").replace("(", "").replace(")", "")


def store(result, title, mode, artifacts):
    folder = artifacts / slug(title) / mode
    folder.mkdir(parents=True, exist_ok=True)
    selected = result.estimators[result.selected]
    selected.update(
        sheet=title,
        mode=mode,
        model_name=result.selected,
        development_rows=result.split,
        feature_bounds={
            f: [
                float(result.frame[f].iloc[: result.split].min()),
                float(result.frame[f].iloc[: result.split].max()),
            ]
            for f in selected["features"]
        },
    )
    joblib.dump(selected, folder / "selected_model.joblib")
    # Save feasible, jointly observed development settings for target matching.
    observed = result.frame.iloc[: result.split]
    candidates = observed[result.features].copy()
    candidates["predicted_label"] = (
        result.predictions[result.selected].iloc[: result.split].to_numpy()
    )
    candidates["observed_label"] = observed[result.label].to_numpy()
    candidates["excel_row"] = observed.excel_row.to_numpy()
    joblib.dump(candidates, folder / "observed_candidate_profiles.joblib")
    report = {
        "dataset": title,
        "mode": mode,
        "label": result.label,
        "selection": "Pooled forward-validation MSE; held-out labels not used for selection",
        "selected_model": result.selected,
        "selected_features": selected["features"],
        "selected_feature_names": [feature_name(f) for f in selected["features"]],
        "label_name": label_name(result.label),
        "protocol": "chronological_extension",
        "development_rows": result.split,
        "test_rows": len(result.frame) - result.split,
        "metrics": result.metrics.to_dict(orient="records"),
        "feature_count_curves": result.curves.to_dict(orient="records"),
        "target_definition": result.frame.attrs.get("target_metadata", {}),
    }
    return folder, report


def write_metadata(folder, report):
    # JSON is an internal machine artifact, not a user report/export.
    (folder / "evaluation.json").write_text(json.dumps(report, indent=2, default=float))


def run(data, output, artifacts, test_fraction=0.2, explanations=True):
    datasets = load_datasets(data)
    for title, (frame, features, label) in datasets.items():
        for mode in ["current_observation", "one_observation_ahead"]:
            working, columns = (
                (frame, features)
                if mode == "current_observation"
                else lagged_frame(frame, features, label)
            )
            result = evaluate(working, columns, label, test_fraction)
            images = output / slug(title) / mode
            evaluation_plots(
                result,
                images,
                dataset_name(title)
                + " | "
                + label_name(label)
                + " | "
                + mode.replace("_", " "),
            )
            folder, report = store(result, title, mode, artifacts)
            if mode == "current_observation" and explanations:
                report["importance"] = importance_plots(
                    result, images, dataset_name(title)
                )
            if mode == "one_observation_ahead":
                report["forecast_horizon"] = (
                    "Next recorded observation within run; actual day gap can vary"
                )
                report["evaluation_protocol"] = (
                    "Frozen development-trained predictor; last observed features and Label supplied at each test step"
                )
            write_metadata(folder, report)
            selected_row = result.metrics.set_index("model").loc[result.selected]
            print(
                f"{title} | {mode}: {result.selected}, k={selected_row.k:g}, "
                f"test MSE={selected_row.MSE:.4f}, R2={selected_row.R2:.4f}",
                flush=True,
            )
    # Separate lab/pilot phase links. Same acquisition run and day, not Excel row.
    for title, (second, features, label) in datasets.items():
        if "2nd stage" not in title:
            continue
        first_title = title.replace("2nd stage", "1st stage")
        first, first_features, first_label = datasets[first_title]
        aligned = phase_link(first, second, first_features, first_label)
        mode = "phase_link"
        results = {}
        for name, columns in [
            ("Phase 2 only", features),
            ("Phase 2 + predicted phase 1", features + ["phase1_predicted_label"]),
        ]:
            result = evaluate(aligned, columns, label, test_fraction)
            results[name] = result
            submode = "without_phase1" if name == "Phase 2 only" else "with_phase1"
            images = output / slug(title) / mode / submode
            evaluation_plots(
                result,
                images,
                dataset_name(title) + " | " + label_name(label) + " | " + name,
                full=False,
            )
            folder, report = store(result, title, mode + "/" + submode, artifacts)
            report["alignment"] = (
                "Provisional same run and cultivation day; no physical transfer delay established"
            )
            report["upstream_protocol"] = (
                "Fixed RF with all phase-1 features; prequential refit on strictly earlier phase-1 rows; earlier test labels become available online"
            )
            report["input_availability"] = (
                "Current phase-1 and phase-2 features and past phase-1 Labels must be available"
            )
            write_metadata(folder, report)
            row = result.metrics.set_index("model").loc[result.selected]
            print(
                f"{title} | {name}: {result.selected}, test MSE={row.MSE:.4f}",
                flush=True,
            )
        assert results["Phase 2 only"].frame.excel_row.equals(
            results["Phase 2 + predicted phase 1"].frame.excel_row
        )
        assert (
            results["Phase 2 only"].split
            == results["Phase 2 + predicted phase 1"].split
        )
        scenario_comparison(results, output / slug(title) / mode, title)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("Data/Data.xlsx"))
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("results/images"),
        help="Individual PNG charts only",
    )
    parser.add_argument(
        "--artifacts",
        type=Path,
        default=Path(".analysis"),
        help="Internal saved models and evaluation metadata",
    )
    parser.add_argument("--test-fraction", type=float, default=0.2)
    parser.add_argument("--skip-explanations", action="store_true")
    parser.add_argument(
        "--protocol",
        choices=["paper", "chronological", "both"],
        default="both",
        help="Paper-method retrospective benchmark and/or chronological extension",
    )
    args = parser.parse_args()
    if not 0.1 <= args.test_fraction <= 0.4:
        parser.error("--test-fraction must be between 0.1 and 0.4")
    if args.protocol in ["paper", "both"]:
        from .paper import run_paper

        run_paper(args.data, args.output, args.artifacts, not args.skip_explanations)
    if args.protocol in ["chronological", "both"]:
        run(
            args.data,
            args.output,
            args.artifacts,
            args.test_fraction,
            not args.skip_explanations,
        )
