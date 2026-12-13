"""Read stage targets, the marked Feature / UseFeature groups and their de-duplicated union (Combined) from Excel."""

from dataclasses import dataclass
from pathlib import Path
import re
import numpy as np
import pandas as pd
import openpyxl

FEATURE_GROUPS = ("Feature", "UseFeature")  # groups marked in workbook row 1
# One candidate set = union of the marked groups without exact re-encodings
# (e.g. Residual COD = 100 - COD removal, ΔpH2_normalization = pH - reference).
COMBINED = "Combined"
ANALYSIS_GROUPS = (*FEATURE_GROUPS, COMBINED)
DUPLICATE_R = 0.999
# Data-v2 holds the lab-scale run (identical to Data.xlsx) and the pilot run.
DEFAULT_DATA = Path("Data/Data-v2.xlsx")
LEGACY_DATA = Path("Data/Data.xlsx")
# Scale prefix of a worksheet title -> folder key. Sheets without a prefix
# (Data.xlsx: "1st stage", "2nd stage") are the lab-scale run.
SCALES = {"lab scale": "lab_scale", "pilot scale": "pilot_scale"}


def _column_index(key):
    return openpyxl.utils.column_index_from_string(key.split(":", 1)[0])


def _derived(key):
    """Re-encoded forms to drop when they duplicate a direct measurement."""
    return key.split(": ", 1)[1].startswith(("Residual", "ΔpH2"))


def combined_group(frame, groups):
    """Union of the marked groups minus exact duplicates (|r| > DUPLICATE_R on
    rows where both are recorded). The direct measurement is kept (pH over
    ΔpH2, removal % over residual %). Returns (columns, dropped records)."""
    union = sorted({c for g in FEATURE_GROUPS for c in groups[g]}, key=_column_index)
    kept, dropped = [], []
    for column in sorted(union, key=lambda c: (_derived(c), _column_index(c))):
        twin = None
        for other in kept:
            pair = frame[[column, other]].dropna()
            if len(pair) >= 5 and pair[column].std() > 0 and pair[other].std() > 0:
                r = pair[column].corr(pair[other])
                if abs(r) > DUPLICATE_R:
                    twin = (other, r)
                    break
        if twin is None:
            kept.append(column)
        else:
            dropped.append({"dropped": column, "duplicate_of": twin[0], "r": float(twin[1])})
    return sorted(kept, key=_column_index), dropped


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


def load_stage_groups(path):
    """Use row-1 markers, row-2 names and original cultivation-time row order.

    Inputs belong only to the group marked in the workbook. Values are read as
    recorded; operator remarks are not used to change or drop any value.
    Missing cells stay missing here and are filled by the paper's
    preprocessing step (``preprocessing.fill_missing``).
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
        frame.attrs["header_corrections"] = corrections
        if frame[target].notna().sum() == 0:
            raise ValueError(f"{sheet.title}: no numeric production-rate target values")
        groups = {group: [keys[c] for c in marked[group]] for group in FEATURE_GROUPS}
        groups[COMBINED], duplicates = combined_group(frame, groups)
        frame.attrs["combined_duplicates"] = duplicates
        datasets.append(
            StageData(
                sheet.title,
                stage,
                frame,
                groups,
                target,
                str(sheet.cell(2, labels[0]).value),
            )
        )
    return datasets
