"""Deng grey relational analysis."""

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer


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
