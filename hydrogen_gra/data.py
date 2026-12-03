"""Read stage targets and disjoint Feature / UseFeature groups from Excel."""

from dataclasses import dataclass
from pathlib import Path
import re
import numpy as np
import pandas as pd
import openpyxl

FEATURE_GROUPS = ("Feature", "UseFeature")
DEFAULT_DATA = Path("Data/V2-Data.xlsx")


@dataclass
class StageData:
    sheet: str
    stage: int
    frame: pd.DataFrame
    groups: dict[str, list[str]]
    target: str
    source_target: str


def resolve_workbook(requested=None):
    """Prefer V2; disclose an explicitly named updated Data.xlsx fallback."""
    if requested is not None:
        path = Path(requested)
        if not path.is_file():
            raise FileNotFoundError(f"Workbook not found: {path}")
        return path
    for path in (DEFAULT_DATA, Path("V2-Data.xlsx"), Path("Data/Data.xlsx")):
        if path.is_file():
            return path
    raise FileNotFoundError("Provide Data/V2-Data.xlsx or specify --data PATH")


def infer_stage(sheet):
    name = sheet.lower()
    if re.search(r"1st|stage\s*1", name):
        return 1
    if re.search(r"2nd|2sd|stage\s*2", name):
        return 2
    raise ValueError(f"{sheet}: expected a stage-1 or stage-2 worksheet name")


def load_stage_groups(path):
    """Use row-1 markers, row-2 names and original cultivation-time row order.

    Inputs belong only to the group marked in the workbook. UseFeature is not
    assumed to mean a union with Feature or to contain only daily differences.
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
            c: f"{openpyxl.utils.get_column_letter(c)}: {str(sheet.cell(2,c).value).strip()}"
            for c in columns
        }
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
            values.update(
                excel_row=row,
                cultivation_day=day,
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
        frame = frame.dropna(subset=[target]).reset_index(drop=True)
        if frame.empty:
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
