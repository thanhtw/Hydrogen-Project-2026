"""Run: python -m hydrogen_gra.coupled [--data WORKBOOK]."""

import argparse
import hashlib
import json
from pathlib import Path
import joblib
from .data import resolve_workbook
from .coupled_data import stage_pairs, build_coupled
from .coupled_evaluation import (
    evaluate_coupled,
    paired_block_bootstrap,
    upstream_associations,
    autocorrelation_table,
    forecast_model,
)
from .coupled_plots import (
    performance_plots,
    timeline_plots,
    delay_plot,
    correlation_plots,
    acf_plot,
    benefit_plot,
)
from .coupled_explain import explain_coupled


def run(
    data=None,
    output="results/coupled_timeseries",
    artifacts=".analysis/coupled_timeseries",
    exclude_flagged=True,
):
    source = resolve_workbook(data)
    summaries = []
    for pair, first, second in stage_pairs(source, exclude_flagged):
        for group in ["Feature", "UseFeature"]:
            folder = Path(output) / pair / group
            folder.mkdir(parents=True, exist_ok=True)
            internal = Path(artifacts) / pair / group
            internal.mkdir(parents=True, exist_ok=True)
            dataset = build_coupled(source, pair, first, second, group)
            print(
                f"{pair}/{group}: {len(dataset.frame)} matched forecasts; selecting by forward validation",
                flush=True,
            )
            result = evaluate_coupled(dataset)
            benefit = paired_block_bootstrap(result)
            associations = upstream_associations(result)
            dev = dataset.frame.iloc[: result.split]
            test = result.predictions.iloc[result.split :]
            acf = autocorrelation_table(dev, dev.target_MPR)
            residual = autocorrelation_table(
                test, test.target_MPR - test[result.overall]
            )
            tables = {
                "model_candidates": result.candidates,
                "model_test_metrics": result.metrics,
                "selected_models": result.selected,
                "predictions": result.predictions,
                "upstream_benefit": benefit,
                "upstream_lag_associations": associations,
                "development_mpr_acf": acf,
                "test_residual_acf": residual,
                "feature_dictionary": dataset.dictionary,
                "forecast_design": dataset.frame,
            }
            for name, table in tables.items():
                table.to_csv(folder / (name + ".csv"), index=False)
            performance_plots(result, folder)
            timeline_plots(result, folder)
            delay_plot(result, folder)
            correlation_plots(associations, folder)
            benefit_plot(benefit, folder)
            acf_plot(
                acf,
                folder,
                "development_mpr_acf",
                "Development Methane-production autocorrelation",
            )
            acf_plot(
                residual,
                folder,
                "test_residual_acf",
                "Held-out forecast-residual autocorrelation",
            )
            explained = explain_coupled(result, folder)
            chosen = result.selected.set_index("prediction_column").loc[result.overall]
            future = dataset.future_frame.copy()
            future = future[future.target_day.gt(dataset.frame.target_day.max())].copy()
            if not future.empty:
                if result.overall == "persistence":
                    future["predicted_MPR"] = future.current_MPR
                else:
                    columns = result.feature_sets[result.overall]
                    deployment = forecast_model(chosen.model).fit(
                        dataset.frame[columns], dataset.frame.target_MPR
                    )
                    future["predicted_MPR"] = deployment.predict(future[columns])
                    joblib.dump(
                        {"model": deployment, "columns": columns},
                        internal / "deployment_model.joblib",
                    )
                future["selected_model"] = result.overall
                future["status"] = "Unobserved next-day forecast; not evaluated"
                future[
                    [
                        "run_id",
                        "decision_day",
                        "target_day",
                        "predicted_MPR",
                        "selected_model",
                        "status",
                    ]
                ].to_csv(folder / "next_day_prediction.csv", index=False)
            joblib.dump(
                {"models": result.fitted, "columns": result.feature_sets},
                internal / "evaluation_models.joblib",
            )
            metadata = {
                "source": str(source.resolve()),
                "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                "group": group,
                "preparation": dataset.preparation,
                "split_index": result.split,
                "development_target_days": [
                    float(dev.target_day.min()),
                    float(dev.target_day.max()),
                ],
                "test_target_days": [
                    float(test.target_day.min()),
                    float(test.target_day.max()),
                ],
                "overall_selected_by_CV": result.overall,
                "explained_coupled_model": explained,
                "folds": result.folds,
            }
            (folder / "provenance.json").write_text(
                json.dumps(metadata, indent=2), encoding="utf-8"
            )
            summaries.append(
                {
                    "group": group,
                    "selected": result.overall,
                    "rows": len(dataset.frame),
                    "split": result.split,
                    "scores": result.selected.to_dict("records"),
                }
            )
            print(
                result.selected[
                    ["configuration", "model", "CV_MSE", "MSE", "R2"]
                ].to_string(index=False),
                flush=True,
            )
    return summaries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data")
    parser.add_argument("--output", default="results/coupled_timeseries")
    parser.add_argument("--artifacts", default=".analysis/coupled_timeseries")
    parser.add_argument(
        "--keep-flagged-labels",
        action="store_true",
        help="Keep production values whose remark declares missing data (excluded by default)",
    )
    args = parser.parse_args()
    run(args.data, args.output, args.artifacts, not args.keep_flagged_labels)


if __name__ == "__main__":
    main()
