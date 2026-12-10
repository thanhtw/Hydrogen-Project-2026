"""Read stage targets and disjoint Feature / UseFeature groups from Excel."""

from dataclasses import dataclass
from pathlib import Path
import re
import numpy as np
import pandas as pd
import openpyxl

FEATURE_GROUPS = ("Feature", "UseFeature")
# Data-v2 holds the lab-scale run (identical to Data.xlsx) and the pilot run.
DEFAULT_DATA = Path("Data/Data-v2.xlsx")
LEGACY_DATA = Path("Data/Data.xlsx")
# Scale prefix of a worksheet title -> folder key. Sheets without a prefix
# (Data.xlsx: "1st stage", "2nd stage") are the lab-scale run.
SCALES = {"lab scale": "lab_scale", "pilot scale": "pilot_scale"}
# Operator remarks that declare the day's recorded production unreliable.
# 數據缺失 = "data missing" (e.g. 1st stage day 58: exhaust line disconnected,
# the production value was typed in by hand rather than metered).
MISSING_LABEL_MARKERS = ("數據缺失", "缺失", "missing data", "data missing")


@dataclass
class StageData:
    sheet: str
    stage: int
    frame: pd.DataFrame
    groups: dict[str, list[str]]
    target: str
    source_target: str


def resolve_workbook(requested=None):
    """Use an explicit workbook path, otherwise Data/Data-v2.xlsx (Data/Data.xlsx
    as a fallback)."""
    if requested is not None:
        path = Path(requested)
        if not path.is_file():
            raise FileNotFoundError(f"Workbook not found: {path}")
        return path
    for path in (DEFAULT_DATA, LEGACY_DATA):
        if path.is_file():
            return path
    raise FileNotFoundError(f"Provide {DEFAULT_DATA} or specify --data PATH")


def scale_key(sheet):
    """'lab_scale' / 'pilot_scale' from the worksheet title; unprefixed = lab."""
    name = sheet.lower()
    for prefix, key in SCALES.items():
        if name.startswith(prefix):
            return key
    return "lab_scale"


def dataset_slug(sheet):
    """Results folder of a worksheet, e.g. 'pilot_scale/1st_stage'."""
    stage = "1st_stage" if infer_stage(sheet) == 1 else "2nd_stage"
    if not any(sheet.lower().startswith(p) for p in SCALES):
        return stage  # legacy single-scale workbook
    return f"{scale_key(sheet)}/{stage}"


def corrected_header(stage, text):
    """Stage 1 is the hydrogen reactor (experiment-owner clarification). The
    pilot stage-1 sheet reuses the stage-2 template, so its gas columns read
    'CH4 conetnt' / 'Methane production rate' although they hold the H2 share
    and hydrogen production (H2 + CO2 gas of an acidogenic reactor at pH ~6).
    Rename those headers; values are untouched."""
    text = str(text).strip()
    if stage == 1:
        text = text.replace("CH4", "H2").replace("Methane", "Hydrogen")
    return text


def infer_stage(sheet):
    name = sheet.lower()
    if re.search(r"1st|stage\s*1", name):
        return 1
    if re.search(r"2nd|2sd|stage\s*2", name):
        return 2
    raise ValueError(f"{sheet}: expected a stage-1 or stage-2 worksheet name")


def remark_flags(sheet, row, ignored_columns):
    """Return (note text, label unreliable?) from unmarked text cells of a row."""
    notes = [
        str(cell.value).strip()
        for cell in sheet[row]
        if cell.column not in ignored_columns
        and isinstance(cell.value, str)
        and cell.value.strip() not in ("", "-")
    ]
    text = "; ".join(notes)
    flagged = any(marker in text.casefold() for marker in MISSING_LABEL_MARKERS)
    return text, flagged


def load_stage_groups(path, exclude_flagged=True):
    """Use row-1 markers, row-2 names and original cultivation-time row order.

    Inputs belong only to the group marked in the workbook. UseFeature is not
    assumed to mean a union with Feature or to contain only daily differences.

    Rows whose operator remark declares missing data keep their row and
    measured inputs, but their production Label is set to missing when
    ``exclude_flagged`` is true. ``label_flagged`` / ``remark`` record this.
    """
    workbook = openpyxl.load_workbook(path, data_only=True)
    datasets = []
    marker_names = {group.casefold(): group for group in FEATURE_GROUPS}
    for sheet in workbook:
        stage = infer_stage(sheet.title)
        marked = {group: [] for group in FEATURE_GROUPS}
        labels = []
        for cell in sheet[1]:
            marker = str(cell.value).strip().casefold()
            if marker in marker_names:
                marked[marker_names[marker]].append(cell.column)
            elif marker == "label":
                labels.append(cell.column)
        if len(labels) != 1 or any(not columns for columns in marked.values()):
            raise ValueError(
                f"{sheet.title}: need one Label and nonempty Feature and UseFeature groups"
            )
        columns = sorted({c for group in marked.values() for c in group})
        keys = {
            c: f"{openpyxl.utils.get_column_letter(c)}: {corrected_header(stage, sheet.cell(2, c).value)}"
            for c in columns
        }
        corrections = [
            {"column": openpyxl.utils.get_column_letter(c.column), "workbook": str(c.value).strip(),
             "analysis": corrected_header(stage, c.value)}
            for c in sheet[2]
            if c.value is not None and corrected_header(stage, c.value) != str(c.value).strip()
        ]
        gas = "Hydrogen" if stage == 1 else "Methane"
        target = f"{openpyxl.utils.get_column_letter(labels[0])}: {gas} production rate (L/L/d)"
        time_columns = [
            c.column
            for row in (sheet[1], sheet[2])
            for c in row
            if "cultivation" in str(c.value).lower()
        ]
        time_column = time_columns[0] if time_columns else 1
        rows = []
        for row in range(3, sheet.max_row + 1):
            day = sheet.cell(row, time_column).value
            if not isinstance(day, (int, float)) or not np.isfinite(day):
                continue
            values = {keys[c]: sheet.cell(row, c).value for c in columns}
            remark, flagged = remark_flags(
                sheet, row, {*columns, labels[0], time_column}
            )
            values.update(
                excel_row=row,
                cultivation_day=day,
                remark=remark,
                label_flagged=flagged,
                **{target: sheet.cell(row, labels[0]).value},
            )
            rows.append(values)
        frame = pd.DataFrame(rows)
        if frame.empty:
            raise ValueError(f"{sheet.title}: no rows with numeric cultivation time")
        for key in [*keys.values(), target]:
            frame[key] = pd.to_numeric(frame[key], errors="coerce")
        frame = frame.replace([np.inf, -np.inf], np.nan)
        frame["run_id"] = frame.cultivation_day.diff().lt(0).cumsum().astype(int)
        # Unflagged rows without a numeric Label are dropped as before; flagged
        # rows stay (Label missing) so their measured inputs remain usable.
        frame = frame.loc[
            frame[target].notna() | frame.label_flagged
        ].reset_index(drop=True)
        if exclude_flagged:
            frame.loc[frame.label_flagged, target] = np.nan
        frame.attrs["header_corrections"] = corrections
        frame.attrs["flagged_label_rows"] = [
            {
                "excel_row": int(r.excel_row),
                "cultivation_day": float(r.cultivation_day),
                "remark": r.remark,
                "excluded": bool(exclude_flagged),
            }
            for r in frame.loc[frame.label_flagged].itertuples()
        ]
        if frame[target].notna().sum() == 0:
            raise ValueError(f"{sheet.title}: no numeric production-rate target values")
        datasets.append(
            StageData(
                sheet.title,
                stage,
                frame,
                {group: [keys[c] for c in marked[group]] for group in FEATURE_GROUPS},
                target,
                str(sheet.cell(2, labels[0]).value),
            )
        )
    return datasets
