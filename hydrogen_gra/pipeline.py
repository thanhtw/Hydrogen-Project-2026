"""Run every project result in one command: feature analysis, stage 1 → stage 2, time series, stage-2 prediction, top-feature forecasts, sensor design.

    python -m hydrogen_gra.pipeline

Outputs (defaults):
    results/feature_analysis/     scale × stage: feature table, GRA, SHAP, effects, CV, model sweeps
    results/cross_stage/          per scale: can stage-1 features and HPR predict stage-2 MPR?
    results/coupled_timeseries/   next-day Methane forecasting with upstream inputs
    results/stage2_prediction/    per scale: what MPR relates to; rolling 1–3-day MPR forecasts, intervals, equation
    results/ranked_forecast/      scale × stage: HPR and MPR 1–2 days ahead from the top-ranked features; which day matters
    results/sensor_design/        per scale: monitoring dataset, soft sensors, good ranges,
                                  operating changes, sensor priority; lab-vs-pilot comparison
    results/run_manifest.json     source hash, settings, versions, timings, file counts
Internal models/provenance go to .analysis/feature_groups/ and .analysis/coupled_timeseries/.
"""

import argparse
import hashlib
import json
import time
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

from .data import resolve_workbook

STEPS = ("feature_analysis", "cross_stage", "coupled", "stage2_prediction", "ranked_forecast", "sensor_design")


def count_files(folder):
    folder = Path(folder)
    return {
        "png": len(list(folder.rglob("*.png"))),
        "csv": len(list(folder.rglob("*.csv"))),
        "xlsx": len(list(folder.rglob("*.xlsx"))),
    }


def run_pipeline(
    data=None,
    results=Path("results"),
    artifacts=Path(".analysis"),
    steps=STEPS,
    shade=True,
):
    source = resolve_workbook(data)
    results, artifacts = Path(results), Path(artifacts)
    print(f"Workbook actually read: {source.resolve()}", flush=True)
    manifest = {
        "started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_workbook": str(source.resolve()),
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "missing_values": "Workbook values as recorded; missing cells filled by within-run linear interpolation (example paper)",
        "steps": {},
        "versions": {
            p: version(p)
            for p in ["numpy", "pandas", "scikit-learn", "xgboost", "shap"]
        },
    }
    if "feature_analysis" in steps:
        from .group_workflow import run_groups

        print(
            "\n=== [1/6] Feature analysis -> results/feature_analysis ===",
            flush=True,
        )
        start = time.perf_counter()
        output = results / "feature_analysis"
        run_groups(source, output, artifacts / "feature_analysis", shade)
        manifest["steps"]["feature_analysis"] = {
            "output": str(output),
            "seconds": round(time.perf_counter() - start, 1),
            **count_files(output),
        }
    if "cross_stage" in steps:
        from .cross_stage import run as run_cross_stage

        print(
            "\n=== [2/6] Stage 1 -> stage 2 prediction -> results/cross_stage ===",
            flush=True,
        )
        start = time.perf_counter()
        output = results / "cross_stage"
        run_cross_stage(source, output, artifacts / "cross_stage")
        manifest["steps"]["cross_stage"] = {
            "output": str(output),
            "seconds": round(time.perf_counter() - start, 1),
            **count_files(output),
        }
    if "coupled" in steps:
        from .coupled import run as run_coupled

        print(
            "\n=== [3/6] Next-day time-series forecast -> results/coupled_timeseries ===",
            flush=True,
        )
        start = time.perf_counter()
        output = results / "coupled_timeseries"
        summaries = run_coupled(
            source, output, artifacts / "coupled_timeseries"
        )
        manifest["steps"]["coupled"] = {
            "output": str(output),
            "seconds": round(time.perf_counter() - start, 1),
            "overall_selected_by_validation": {
                s["pair"]: s["selected"] or s.get("status") for s in summaries
            },
            **count_files(output),
        }
    if "stage2_prediction" in steps:
        from .stage2_prediction import run as run_stage2

        print(
            "\n=== [4/6] Stage-2 relationship and rolling forecasts -> results/stage2_prediction ===",
            flush=True,
        )
        start = time.perf_counter()
        output = results / "stage2_prediction"
        summaries = run_stage2(source, output, artifacts / "stage2_prediction")
        manifest["steps"]["stage2_prediction"] = {
            "output": str(output),
            "seconds": round(time.perf_counter() - start, 1),
            "recommended_set": {k: v["recommended_set"] for k, v in summaries.items()},
            **count_files(output),
        }
    if "ranked_forecast" in steps:
        from .ranked_forecast import run as run_ranked

        print(
            "\n=== [5/6] HPR and MPR 1–2 days ahead from the top-ranked features -> results/ranked_forecast ===",
            flush=True,
        )
        start = time.perf_counter()
        output = results / "ranked_forecast"
        summaries = run_ranked(source, output, artifacts / "ranked_forecast", results / "feature_analysis")
        manifest["steps"]["ranked_forecast"] = {
            "output": str(output),
            "seconds": round(time.perf_counter() - start, 1),
            "strongest_day": {k: {h: v[h]["best_single_day"] for h in ("H1", "H2")} for k, v in summaries.items()},
            **count_files(output),
        }
    if "sensor_design" in steps:
        from .sensor_design import run as run_sensor_design

        print(
            "\n=== [6/6] Sensor and operating-range design -> results/sensor_design ===",
            flush=True,
        )
        start = time.perf_counter()
        output = results / "sensor_design"
        run_sensor_design(source, output)
        manifest["steps"]["sensor_design"] = {
            "output": str(output),
            "seconds": round(time.perf_counter() - start, 1),
            **count_files(output),
        }
    manifest["finished_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    results.mkdir(parents=True, exist_ok=True)
    (results / "run_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print("\n=== Done ===", flush=True)
    for name, step in manifest["steps"].items():
        print(
            f"{name}: {step['png']} PNG, {step['csv']} CSV"
            + (f", {step['xlsx']} XLSX" if step.get("xlsx") else "")
            + f" in {step['output']} "
            f"({step['seconds']} s)",
            flush=True,
        )
    print(f"Manifest: {results / 'run_manifest.json'}", flush=True)
    return manifest


def main():
    parser = argparse.ArgumentParser(
        description="Run all project results (feature analysis, stage 1 -> stage 2, time series, stage-2 prediction, top-feature forecasts, sensor design)."
    )
    parser.add_argument(
        "--data", type=Path, help="Workbook; Data/Data-v2.xlsx when omitted"
    )
    parser.add_argument(
        "--results", type=Path, default=Path("results"), help="Root results folder"
    )
    parser.add_argument(
        "--artifacts",
        type=Path,
        default=Path(".analysis"),
        help="Root folder for internal models/provenance",
    )
    parser.add_argument(
        "--only",
        choices=STEPS,
        nargs="+",
        default=list(STEPS),
        help="Run only the named step(s); default runs all six",
    )
    parser.add_argument(
        "--no-shading",
        action="store_true",
        help="Omit descriptive green bands from the feature scatter plots",
    )
    args = parser.parse_args()
    try:
        resolve_workbook(args.data)
    except FileNotFoundError as error:
        parser.error(str(error))
    run_pipeline(
        args.data,
        args.results,
        args.artifacts,
        args.only,
        not args.no_shading,
    )


if __name__ == "__main__":
    main()
