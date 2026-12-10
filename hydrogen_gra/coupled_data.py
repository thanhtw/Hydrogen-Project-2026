"""Causal daily features and exact run/day alignment for a two-stage forecast."""

from dataclasses import dataclass
import numpy as np
import pandas as pd
import openpyxl
from .data import load_stage_groups, scale_key, SCALES, corrected_header
from .names import chart_feature_name

CONFIGURATIONS = (
    "mpr_history",
    "stage2",
    "stage2_hpr",
    "stage2_process",
    "stage2_both",
)
# Top-k stage-1 + stage-2 measurements chosen by fold-local importance ranking.
SELECTED = "stage1_stage2_selected"
CONFIG_LABELS = {
    "persistence": "Persistence",
    "mpr_history": "MPR history",
    "stage2": "Stage 2",
    "stage2_hpr": "+ HPR",
    "stage2_process": "+ Process",
    "stage2_both": "+ Both",
    SELECTED: "Selected S1+S2",
}


@dataclass
class CoupledDataset:
    frame: pd.DataFrame
    dictionary: pd.DataFrame
    group: str
    pair: str
    source_sheets: tuple[str, str]
    preparation: dict
    future_frame: pd.DataFrame | None = None

    def columns(self, configuration, history, delay):
        blocks = ["mpr"]
        if configuration != "mpr_history":
            blocks.append("stage2")
        if configuration in ["stage2_hpr", "stage2_both"]:
            blocks.append("upstream_hpr")
        if configuration in ["stage2_process", "stage2_both"]:
            blocks.append("upstream_process")
        selected = []
        for row in self.dictionary.itertuples():
            if row.block not in blocks:
                continue
            start = delay if row.block.startswith("upstream") else 0
            if start <= row.offset < start + history:
                selected.append(row.feature)
        return selected


def stage_pairs(path, exclude_flagged=True):
    paired = {}
    for data in load_stage_groups(path, exclude_flagged):
        # Pair the two stages of one scale; a legacy workbook has one pair.
        prefixed = any(data.sheet.lower().startswith(p) for p in SCALES)
        key = scale_key(data.sheet) if prefixed else "two_stage"
        if data.stage in paired.setdefault(key, {}):
            raise ValueError("Ambiguous stage pair: " + key)
        paired[key][data.stage] = data
    for name, stages in paired.items():
        if set(stages) != {1, 2}:
            raise ValueError("Missing corresponding stage: " + name)
    return [(name, stages[1], stages[2]) for name, stages in paired.items()]


def raw_measurements(path, dataset):
    """Read unmarked physical variables too, without creating or interpolating rows."""
    sheet = openpyxl.load_workbook(path, data_only=True)[dataset.sheet]
    raw = dataset.frame[["excel_row", "cultivation_day", "run_id"]].copy()
    for cell in sheet[2]:
        if cell.value is None:
            continue
        key = f"{cell.column_letter}: {corrected_header(dataset.stage, cell.value)}"
        values = [sheet.cell(int(row), cell.column).value for row in raw.excel_row]
        raw[key] = pd.to_numeric(pd.Series(values), errors="coerce").to_numpy()
    return raw.replace([np.inf, -np.inf], np.nan)


def _find(raw, header):
    return next(
        (c for c in raw if ": " in c and c.split(": ", 1)[1].strip() == header), None
    )


def causal_measurements(path, dataset, group, stage):
    """Past-only assay carry-forward and within-run daily-difference reconstruction."""
    raw = raw_measurements(path, dataset)
    columns = dataset.groups[group].copy()
    extras = []
    if stage == 1:
        extras = [
            c
            for header in ["Out COD (g/L)", "Out total sugar (g/L)"]
            if (c := _find(raw, header)) is not None
        ]
    values = {}
    definitions = []
    consecutive = raw.groupby("run_id", sort=False).cultivation_day.diff().eq(1)
    for column in [*columns, *extras]:
        header = column.split(": ", 1)[1]
        series = raw[column].copy()
        method = "Measured value, within-run past-only carry-forward"
        # Delta pH2 is a same-day reference deviation, not a temporal difference.
        base = None
        if header.startswith("ΔH2"):
            base = next(
                (
                    c
                    for c in raw
                    if ": " in c
                    and c.split(": ", 1)[1] in ["H2 content (%)", "H2 conetnt (%)"]
                ),
                None,
            )
        elif header.startswith("ΔCH4"):
            base = next(
                (
                    c
                    for c in raw
                    if ": " in c
                    and c.split(": ", 1)[1] in ["CH4 content (%)", "CH4 conetnt (%)"]
                ),
                None,
            )
        elif header.startswith("ΔCO2"):
            base = next(
                (
                    c
                    for c in raw
                    if ": " in c
                    and c.split(": ", 1)[1] in ["CO2 content (%)", "CO2 conetnt (%)"]
                ),
                None,
            )
        elif header.startswith("ΔpH1"):
            base = _find(raw, "pH")
        elif header.startswith("ΔORP"):
            base = _find(raw, "ORP (mV)")
        if base is not None:
            series = raw.groupby("run_id", sort=False)[base].diff().where(consecutive)
            if "normalization" in header:
                series = series * 100
            method = "Difference of measured adjacent-day values within run; no forward-fill of daily changes"
        else:
            series = series.groupby(raw.run_id, sort=False).ffill()
        if column in extras:
            name = "Outlet COD" if "COD" in header else "Outlet sugar"
        else:
            name = chart_feature_name(column)
        feature = f"S{stage} {name}"
        values[feature] = series.to_numpy()
        definitions.append(
            {
                "variable": feature,
                "source_key": column,
                "source_sheet": dataset.sheet,
                "role": "outlet concentration" if column in extras else group,
                "preprocessing": method,
            }
        )
        if "COD" in header or "sugar" in header.lower():
            measured = raw.cultivation_day.where(raw[column].notna())
            last = measured.groupby(raw.run_id, sort=False).ffill()
            age = f"{feature} age"
            values[age] = (raw.cultivation_day - last).to_numpy()
            definitions.append(
                {
                    "variable": age,
                    "source_key": column,
                    "source_sheet": dataset.sheet,
                    "role": "measurement age in days",
                    "preprocessing": "Days since last actually observed within-run assay",
                }
            )
    prepared = pd.DataFrame(values)
    prepared.index = pd.MultiIndex.from_frame(raw[["run_id", "cultivation_day"]])
    if not prepared.index.is_unique:
        raise ValueError("Duplicate run/day measurement keys")
    label = dataset.frame.set_index(["run_id", "cultivation_day"])[dataset.target]
    return prepared, label, definitions, extras


def build_coupled(
    path, pair, first, second, group, max_history=3, max_delay=3, horizon=1
):
    if min(max_history, horizon) < 1 or max_delay < 0:
        raise ValueError("Invalid history, horizon or delay")
    upstream, hpr, up_def, extras = causal_measurements(path, first, group, 1)
    downstream, mpr, down_def, _ = causal_measurements(path, second, group, 2)
    up_rows = first.frame.set_index(["run_id", "cultivation_day"]).excel_row
    down_rows = second.frame.set_index(["run_id", "cultivation_day"]).excel_row
    available = set(upstream.index) & set(downstream.index)
    if not upstream.index.is_unique or not downstream.index.is_unique:
        raise ValueError("Ambiguous alignment")
    specs = []

    def add(block, variables, offsets, definitions):
        mapping = {d["variable"]: d for d in definitions}
        for offset in offsets:
            time = "t" if offset == 0 else f"t-{offset}"
            for variable in variables:
                specs.append(
                    {
                        "feature": f"{variable} {time}",
                        "block": block,
                        "variable": variable,
                        "offset": offset,
                        **{
                            k: v
                            for k, v in mapping[variable].items()
                            if k != "variable"
                        },
                    }
                )

    add(
        "mpr",
        ["MPR"],
        range(max_history),
        [
            {
                "variable": "MPR",
                "source_key": second.target,
                "source_sheet": second.sheet,
                "role": "past measured production",
                "preprocessing": "Observed Label only",
            }
        ],
    )
    add("stage2", downstream.columns, range(max_history), down_def)
    add(
        "upstream_hpr",
        ["HPR"],
        range(max_delay + max_history),
        [
            {
                "variable": "HPR",
                "source_key": first.target,
                "source_sheet": first.sheet,
                "role": "upstream measured production",
                "preprocessing": "Observed Label only",
            }
        ],
    )
    add("upstream_process", upstream.columns, range(max_delay + max_history), up_def)
    rows = []
    for current in second.frame.itertuples():
        run, day = current.run_id, current.cultivation_day
        future = (run, day + horizon)
        # Same eligible target dates for ALL configurations/history/delay choices.
        required = {(run, day - offset) for offset in range(max_delay + max_history)}
        if not required.issubset(available):
            continue
        row = {
            "run_id": run,
            "decision_day": day,
            "target_day": day + horizon,
            "phase1_excel_row": int(up_rows.loc[(run, day)]),
            "phase2_current_excel_row": int(down_rows.loc[(run, day)]),
            "phase2_target_excel_row": int(down_rows.loc[future])
            if future in down_rows.index
            else np.nan,
            "target_MPR": float(mpr.loc[future]) if future in mpr.index else np.nan,
            "current_MPR": float(mpr.loc[(run, day)]),
        }
        for spec in specs:
            key = (run, day - spec["offset"])
            block = spec["block"]
            variable = spec["variable"]
            if block == "mpr":
                value = mpr.loc[key]
            elif block == "upstream_hpr":
                value = hpr.loc[key]
            else:
                value = (upstream if block == "upstream_process" else downstream).loc[
                    key, variable
                ]
            row[spec["feature"]] = value
        rows.append(row)
    all_rows = pd.DataFrame(rows).reset_index(drop=True)
    # Persistence needs today's MPR; a flagged (unreliable) MPR target date is
    # neither a training/test row nor an unobserved future forecast.
    flagged_mpr = second.frame.set_index(["run_id", "cultivation_day"]).label_flagged
    target_flagged = [
        bool(flagged_mpr.get((r, d), False))
        for r, d in zip(all_rows.run_id, all_rows.target_day)
    ]
    dropped = all_rows.current_MPR.isna() | pd.Series(target_flagged)
    all_rows = all_rows.loc[~dropped].reset_index(drop=True)
    frame = all_rows.loc[all_rows.target_MPR.notna()].reset_index(drop=True)
    future_frame = all_rows.loc[all_rows.target_MPR.isna()].reset_index(drop=True)
    if len(frame) < 30:
        raise ValueError(
            "Too few matched daily forecast rows; shorten history/delay or collect more data"
        )
    return CoupledDataset(
        frame,
        pd.DataFrame(specs),
        group,
        pair,
        (first.sheet, second.sheet),
        {
            "horizon_days": horizon,
            "max_history_days": max_history,
            "max_upstream_delay_days": max_delay,
            "upstream_outlet_columns": extras,
            "target": "Methane production rate (L/L/d)",
            "availability_assumption": "Each recorded measurement/Label is available by the end of its cultivation day; assay turnaround metadata not supplied",
            "missing_values": "Past-only within-run forward fill for measurements; assay ages included; daily changes are not forward-filled; remaining missing inputs require training-only imputation",
            "alignment": "Exact run and cultivation day, never Excel row; all configurations share common eligible target dates",
            "daily_change_reconstruction": "Gas content, pH1 and ORP changes recomputed from observed adjacent days; no restart crossing; normalization retains x100",
            "physical_delay_warning": "Candidate lag is predictive alignment, not an established reactor residence time",
            "flagged_labels": {
                "stage1_HPR": first.frame.attrs.get("flagged_label_rows", []),
                "stage2_MPR": second.frame.attrs.get("flagged_label_rows", []),
                "policy": "Remark-flagged production values are treated as missing: as inputs they are imputed from training rows; as targets the date is dropped",
                "dropped_forecast_rows": int(dropped.sum()),
            },
        },
        future_frame,
    )
