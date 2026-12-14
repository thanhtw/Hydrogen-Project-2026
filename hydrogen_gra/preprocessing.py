"""Example-paper missing-value step and the shared stage cohort.

Wang et al. (IJHE 2024, §2.1) fill data lost to manual recording or machine
failures with pandas linear ``interpolate()``. This module is the single place
where the feature-analysis step does that, for every missing cell alike: inputs
and the production Label. Values present in the workbook are never changed.
"""

import numpy as np
from sklearn.model_selection import train_test_split


def fill_missing(frame, columns, label=None):
    """pandas linear interpolation within each run (runs are never joined).

    Inputs use pandas' default forward direction, so a gap before the first
    measurement of a run (e.g. lab assays before day 2) stays missing. A
    missing Label is filled only between two measured Labels
    (``limit_area="inside"``); a Label is never extrapolated.
    """
    out = frame.copy()
    for _, index in out.groupby("run_id", sort=False).groups.items():
        out.loc[index, columns] = out.loc[index, columns].interpolate(method="linear")
        if label is not None:
            out.loc[index, label] = out.loc[index, label].interpolate(
                method="linear", limit_area="inside"
            )
    return out


def interpolate_features(frame, features, label=None):
    """Fill missing values, then drop rows that are still incomplete."""
    columns = [*features, *([label] if label else [])]
    before = frame[columns].isna().sum()
    out = fill_missing(frame, features, label)
    unresolved = out[columns].isna().any(axis=1)
    excluded = out.loc[unresolved, "excel_row"].astype(int).tolist()
    out = out.loc[~unresolved].reset_index(drop=True)
    if len(out) < 10:
        raise ValueError("Too few rows remain after paper-method interpolation")
    return out, {
        "missing_before": {k: int(v) for k, v in before.items()},
        "excluded_unresolved_excel_rows": excluded,
        "retained_rows": len(out),
        "source_rows": len(frame),
        "missing_value_method": "pandas linear interpolate() within each run (example paper §2.1); inputs forward direction, Label only between measured days",
        "run_boundary_adaptation": "Interpolate within runs; never join a pilot restart",
        "edge_policy": "Rows still missing after interpolation (leading days before the first assay of a run) are excluded",
    }


def prepare_group_cohort(dataset, groups=None):
    """Retained observations (after interpolation) and the seeded 80/20 split."""
    groups = groups or dataset.groups
    columns = list(dict.fromkeys(c for features in groups.values() for c in features))
    prepared, audit = interpolate_features(dataset.frame, columns, dataset.target)
    observed = (
        dataset.frame.set_index("excel_row").loc[prepared.excel_row].reset_index()
    )
    train, test = train_test_split(
        np.arange(len(prepared)), test_size=0.2, random_state=42
    )
    return prepared, observed, train, test, audit
