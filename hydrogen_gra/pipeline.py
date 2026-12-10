"""Run every project result in one command: feature groups, coupled time series, sensor design.

    python -m hydrogen_gra.pipeline

Outputs (defaults):
    results/feature_groups/       scale × stage × Feature/UseFeature GRA, SHAP, model sweeps
    results/coupled_timeseries/   next-day Methane forecasting with upstream inputs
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

STEPS = ("feature_groups", "coupled", "sensor_design")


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
    exclude_flagged=True,
    shade=True,
):
    source = resolve_workbook(data)
    results, artifacts = Path(results), Path(artifacts)
    print(f"Workbook actually read: {source.resolve()}", flush=True)
    manifest = {
        "started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_workbook": str(source.resolve()),
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "exclude_flagged_labels": exclude_flagged,
        "steps": {},
        "versions": {
            p: version(p)
            for p in ["numpy", "pandas", "scikit-learn", "xgboost", "shap"]
        },
    }
    if "feature_groups" in steps:
        from .group_workflow import run_groups

        print(
            "\n=== [1/3] Feature-group analysis -> results/feature_groups ===",
            flush=True,
        )
        start = time.perf_counter()
        output = results / "feature_groups"
        run_groups(source, output, artifacts / "feature_groups", shade, exclude_flagged)
        manifest["steps"]["feature_groups"] = {
            "output": str(output),
            "seconds": round(time.perf_counter() - start, 1),
            **count_files(output),
        }
    if "coupled" in steps:
        from .coupled import run as run_coupled

        print(
            "\n=== [2/3] Coupled time series -> results/coupled_timeseries ===",
            flush=True,
        )
        start = time.perf_counter()
        output = results / "coupled_timeseries"
        summaries = run_coupled(
            source, output, artifacts / "coupled_timeseries", exclude_flagged
        )
        manifest["steps"]["coupled"] = {
            "output": str(output),
            "seconds": round(time.perf_counter() - start, 1),
            "overall_selected_by_validation": {
                f'{s["pair"]}/{s["group"]}': s["selected"] or s.get("status") for s in summaries
            },
            **count_files(output),
        }
    if "sensor_design" in steps:
        from .sensor_design import run as run_sensor_design

        print(
            "\n=== [3/3] Sensor and operating-range design -> results/sensor_design ===",
            flush=True,
        )
        start = time.perf_counter()
        output = results / "sensor_design"
        run_sensor_design(source, output, exclude_flagged)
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
        description="Run all project results (feature-group analysis and coupled time series)."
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
        help="Run only the named step(s); default runs all three",
    )
    parser.add_argument(
        "--keep-flagged-labels",
        action="store_true",
        help="Keep production values whose remark declares missing data (excluded by default)",
    )
    parser.add_argument(
        "--no-shading",
        action="store_true",
        help="Omit descriptive green bands from feature-group variable scatter plots",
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
        not args.keep_flagged_labels,
        not args.no_shading,
    )


if __name__ == "__main__":
    main()
