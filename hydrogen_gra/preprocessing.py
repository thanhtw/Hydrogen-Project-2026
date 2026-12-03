"""Shared within-run linear interpolation for descriptive paper-style analysis."""


def interpolate_features(frame, features):
    """pandas linear interpolation within each run, never inventing Labels.

    Default forward direction matches pandas interpolate(): leading gaps and
    wholly missing run-level assays remain missing. Exclude unresolved rows;
    neither use an unreported backward fill nor switch to median imputation.
    """
    out = frame.copy()
    before = out[features].isna().sum().to_dict()
    for _, inds in out.groupby("run_id", sort=False).groups.items():
        out.loc[inds, features] = out.loc[inds, features].interpolate(method="linear")
    unresolved = out[features].isna().any(axis=1)
    excluded = out.loc[unresolved, "excel_row"].astype(int).tolist()
    out = out.loc[~unresolved].reset_index(drop=True)
    if len(out) < 10:
        raise ValueError("Too few rows remain after paper-method interpolation")
    return out, {
        "missing_before": before,
        "excluded_unresolved_excel_rows": excluded,
        "retained_rows": len(out),
        "source_rows": len(frame),
        "run_boundary_adaptation": "Interpolate within runs; never join a pilot restart",
        "edge_policy": "pandas default forward direction; exclude unresolved leading/all-missing rows",
    }


def prepare_group_cohort(dataset):
    """Same retained observations and seeded split for both feature groups."""
    import numpy as np
    from sklearn.model_selection import train_test_split

    columns = [
        column
        for group in ("Feature", "UseFeature")
        for column in dataset.groups[group]
    ]
    prepared, audit = interpolate_features(dataset.frame, columns)
    # Flagged rows inform feature interpolation but never act as a Label.
    unlabeled = prepared[dataset.target].isna()
    audit["excluded_flagged_label_excel_rows"] = (
        prepared.loc[unlabeled, "excel_row"].astype(int).tolist()
    )
    audit["flagged_label_rows"] = dataset.frame.attrs.get("flagged_label_rows", [])
    prepared = prepared.loc[~unlabeled].reset_index(drop=True)
    audit["retained_rows"] = len(prepared)
    observed = (
        dataset.frame.set_index("excel_row").loc[prepared.excel_row].reset_index()
    )
    train, test = train_test_split(
        np.arange(len(prepared)), test_size=0.2, random_state=42
    )
    return prepared, observed, train, test, audit
