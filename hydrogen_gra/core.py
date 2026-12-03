"""Workbook parsing and Deng grey relational analysis."""

import numpy as np
import pandas as pd
import openpyxl
from sklearn.impute import SimpleImputer


def load_datasets(path):
    """Use explicit Feature/Label markers; preserve worksheet acquisition order."""
    workbook = openpyxl.load_workbook(path, data_only=True)
    datasets = {}
    for sheet in workbook:
        features = [c.column for c in sheet[1] if str(c.value).strip() == "Feature"]
        labels = [c.column for c in sheet[1] if str(c.value).strip() == "Label"]
        if len(labels) != 1:
            raise ValueError(f"{sheet.title}: expected exactly one Label marker")
        columns = features + labels
        names = {
            c: f"{openpyxl.utils.get_column_letter(c)}: {sheet.cell(2,c).value}"
            for c in columns
        }
        original_label = names[labels[0]]
        # Experiment-owner clarification: stage 1 is HPR, stage 2 is MPR.
        # Correct the target description, not the recorded values or sensor names.
        stage = (
            1
            if "1st stage" in sheet.title
            else 2
            if "2nd stage" in sheet.title
            else None
        )
        if stage is not None:
            gas = "Hydrogen" if stage == 1 else "Methane"
            names[labels[0]] = (
                f"{openpyxl.utils.get_column_letter(labels[0])}: {gas} production rate (L/L/d)"
            )
        rows = []
        for r in range(3, sheet.max_row + 1):
            # Startup rows with no cultivation day are excluded, not interpolated.
            if not isinstance(sheet.cell(r, 1).value, (int, float)):
                continue
            row = {names[c]: sheet.cell(r, c).value for c in columns}
            row.update(excel_row=r, cultivation_day=sheet.cell(r, 1).value)
            rows.append(row)
        frame = pd.DataFrame(rows)
        for name in names.values():
            frame[name] = pd.to_numeric(frame[name], errors="coerce")
        frame["run_id"] = frame.cultivation_day.diff().lt(0).cumsum().astype(int)
        frame = frame.replace([np.inf, -np.inf], np.nan).dropna(
            subset=[names[labels[0]]]
        )
        frame.attrs["target_metadata"] = {
            "original_workbook_label": original_label,
            "analysis_label": names[labels[0]],
            "stage_target": "HPR" if stage == 1 else "MPR" if stage == 2 else None,
            "definition_source": "Experiment-owner clarification: stage 1 HPR; stage 2 MPR",
        }
        datasets[sheet.title] = (
            frame.reset_index(drop=True),
            [names[c] for c in features],
            names[labels[0]],
        )
    return datasets


def gra(X, y, xi=0.5, normalization="minmax"):
    """Normalize sequences, then average Deng grey coefficients.

    ``minmax_mean`` follows paper sections 2.1 then 2.2.2: min-max scaling
    followed by division of each sequence by its own mean. ``minmax``
    retains the original chronological extension as an explicit alternative.

    Constant and wholly missing predictors are excluded. Medians are fitted only
    on X supplied by the caller (a training fold during model selection).
    """
    if not 0 < xi <= 1:
        raise ValueError("xi must be in (0, 1]")
    y = np.asarray(y, dtype=float)
    if len(y) != len(X) or not np.isfinite(y).all() or np.ptp(y) == 0:
        raise ValueError("GRA needs aligned, finite, nonconstant labels")
    usable = X.columns[X.nunique(dropna=True) > 1].tolist()
    if not usable:
        raise ValueError("No varying observed features available")
    filled = pd.DataFrame(
        SimpleImputer(strategy="median").fit_transform(X[usable]),
        columns=usable,
        index=X.index,
    )
    normalized = (filled - filled.min()) / (filled.max() - filled.min())
    reference = (y - y.min()) / np.ptp(y)
    if normalization == "minmax_mean":
        normalized = normalized / normalized.mean()
        reference = reference / reference.mean()
    elif normalization != "minmax":
        raise ValueError("normalization must be minmax or minmax_mean")
    delta = np.abs(normalized.to_numpy() - reference[:, None])
    lo, hi = delta.min(), delta.max()
    coefficients = (
        np.ones_like(delta) if hi == 0 else (lo + xi * hi) / (delta + xi * hi)
    )
    coefficients = pd.DataFrame(coefficients, columns=usable, index=X.index)
    ranks = (
        coefficients.mean()
        .sort_values(ascending=False, kind="stable")
        .rename("grey_grade")
        .to_frame()
    )
    ranks.insert(0, "rank", range(1, len(ranks) + 1))
    return ranks, normalized, pd.Series(reference, index=X.index), coefficients


def gra_sensitivity(X, y, xi=0.5):
    """Compare the reported min-max+mean GRA with plain min-max GRA.

    Per-sequence mean division inflates a nearly constant sequence with one
    spike (min-max mean near 0). That spike can dominate the global Δmax, so
    every coefficient approaches 1 and grades stop discriminating. The ratio
    Δmax / median Δ exposes this. Deng GRA is also sign-blind: a strong
    negative association scores as dissimilar, so Pearson r is listed too.
    """
    from scipy.stats import spearmanr

    table, diagnostics = [], {}
    for method in ("minmax_mean", "minmax"):
        ranks, normalized, reference, _ = gra(X, y, xi, normalization=method)
        delta = np.abs(normalized.to_numpy() - reference.to_numpy()[:, None])
        median = float(np.median(delta))
        diagnostics[method] = {
            "delta_max": float(delta.max()),
            "delta_median": median,
            "delta_max_to_median": float(delta.max() / median) if median else np.inf,
            "grade_range": float(np.ptp(ranks.grey_grade)),
        }
        table.append(ranks.add_prefix(f"{method}_"))
    out = pd.concat(table, axis=1)
    out["pearson_r"] = [
        float(np.corrcoef(X[f].astype(float), np.asarray(y, float))[0, 1])
        for f in out.index
    ]
    out["rank_change"] = out.minmax_rank - out.minmax_mean_rank
    diagnostics["spearman_rank_agreement"] = (
        float(spearmanr(out.minmax_mean_rank, out.minmax_rank)[0])
        if len(out) > 2
        else np.nan
    )
    return out, diagnostics
