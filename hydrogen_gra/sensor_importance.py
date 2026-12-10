"""Part D of the sensor-design step: GRA and SHAP feature importance, rolled up
into a priority list of physical sensors.

Missing values follow the example paper (Wang et al., IJHE 68 (2024) 388-397,
section 2.1): pandas linear interpolate() fills the gaps in each input series.
The lab assays (COD/sugar, every ~2 days) are interpolated along the single
reactor run with pandas' default forward direction; the production target is
never interpolated, and days still missing an input (before the first assay)
or the target (flagged day 58) are dropped. The ranking on the measured-only
days is kept as a sensitivity column (rank_measured_only).

- GRA: Deng grey relational grade (xi 0.5, min-max). Deng GRA is sign-blind,
  so a variable whose Spearman correlation with production is negative is
  mirrored (x -> -x) first; the grade then measures similarity in the
  direction the variable actually moves. The paper-style grade (min-max +
  mean division, not mirrored) is exported as a sensitivity column.
- SHAP: TreeSHAP of a small Random Forest fitted on those days, in L/L/d.
  The forest's leave-one-period-out R² is reported, because SHAP only
  explains the fitted model.
- Composite: each score divided by its maximum, then averaged; importance
  rate % = composite / sum (same definition as the coupled step).
- Stability: 200 moving-block bootstrap resamples inside operating periods;
  how often each variable is in the top 3 of each method.

Sensor priority combines importance with two facts from parts A and B:
whether the variable is already measured online, and whether its association
holds inside operating periods (not just along the run's trend).
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from sklearn.ensemble import RandomForestRegressor

from .core import gra
from . import sensor_catalog as catalog

TOP = 3
REPEATS = 200
FOREST = {"n_estimators": 300, "max_depth": 3, "min_samples_leaf": 3, "random_state": 42, "n_jobs": 1}
# H₂ + CO₂ ≈ 88 % of stage-1 gas, so CO₂ content mirrors H₂ content, which is
# itself part of the HPR calculation (HPR = gas flow × H₂ content).
MIRRORS = {"HPR": {"S1 CO₂ content"}, "MPR": set()}
HOLDS = ("Candidate: holds within periods", "Holds within periods; opposite to whole-run trend")

SENSORS = catalog.SENSORS
SENSOR_LOCATION = catalog.SENSOR_LOCATION


def candidates(target, range_variables, settings, components):
    """Measured variables that could come from a sensor (no settings, no
    variables that are part of the production calculation)."""
    return [
        v for v in range_variables[target]
        if v not in settings and v not in components[target]
        and v not in MIRRORS[target] and v in SENSORS
    ]


def _spearman_sign(x, y):
    rho = pd.Series(x).corr(pd.Series(y), method="spearman")
    return -1.0 if rho < 0 else 1.0, float(rho)


def _shap_values(X, y):
    import shap

    forest = RandomForestRegressor(**FOREST).fit(X, y)
    explainer = shap.TreeExplainer(forest, feature_perturbation="tree_path_dependent")
    values = np.asarray(explainer.shap_values(X.to_numpy()))
    base = float(np.asarray(explainer.expected_value).item())
    np.testing.assert_allclose(base + values.sum(axis=1), forest.predict(X), atol=1e-6)
    return values, base


def _scores(X, y, signs):
    aligned = X * signs
    grades = gra(aligned, y, normalization="minmax")[0].grey_grade.reindex(X.columns)
    values, _ = _shap_values(X, y)
    shap_mean = pd.Series(np.abs(values).mean(axis=0), index=X.columns)
    return grades, shap_mean


def _rank(series):
    return series.rank(ascending=False, method="min").astype(int)


def period_holdout_r2(X, y, periods):
    """Leave-one-operating-period-out R² of the SHAP forest."""
    predicted = np.full(len(y), np.nan)
    for period in periods.unique():
        test = periods.eq(period).to_numpy()
        if test.all():
            continue
        forest = RandomForestRegressor(**FOREST).fit(X[~test], y[~test])
        predicted[test] = forest.predict(X[test])
    valid = np.isfinite(predicted)
    residual = np.sum((y[valid] - predicted[valid]) ** 2)
    total = np.sum((y[valid] - y[valid].mean()) ** 2)
    return float(1 - residual / total)


def fill_like_paper(frame, columns):
    """The example paper's missing-value step: pandas linear interpolate()
    with its default forward direction (leading gaps stay missing)."""
    out = frame.sort_values("day").reset_index(drop=True)
    out[columns] = out[columns].interpolate(method="linear")
    return out


def interpolate_inputs(table, target, variables):
    """Paper method: pandas linear interpolation of the inputs (not the target).

    Returns the usable days and a per-row flag telling whether any input on
    that day was interpolated rather than measured."""
    frame = table[["day", "Period", target, *variables]].sort_values("day").reset_index(drop=True)
    measured = frame[variables].notna().all(axis=1)
    frame = fill_like_paper(frame, variables)
    keep = frame[[target, *variables]].notna().all(axis=1)
    data = frame.loc[keep].reset_index(drop=True)
    data["interpolated"] = ~measured[keep].to_numpy()
    return data


def _composite_rank(X, y, signs):
    grades, shap_mean = _scores(X, y, signs)
    composite = (grades / grades.max() + shap_mean / shap_mean.max()) / 2
    return _rank(composite)


def feature_importance(table, target, variables, block_indices, seed=42):
    """GRA + SHAP ranking of `variables` for `target`; returns (ranking, shap
    values frame, diagnostics)."""
    data = interpolate_inputs(table, target, variables)
    X, y = data[variables].astype(float), data[target].to_numpy(float)
    signs, rhos = {}, {}
    for v in variables:
        signs[v], rhos[v] = _spearman_sign(X[v], y)
    signs = pd.Series(signs)
    grades, shap_mean = _scores(X, y, signs)
    paper = gra(X, y, normalization="minmax_mean")[0]
    composite = (grades / grades.max() + shap_mean / shap_mean.max()) / 2
    # Bootstrap stability of each method's top-3.
    rng = np.random.default_rng(seed)
    groups = [np.flatnonzero(data.Period.eq(p).to_numpy()) for p in data.Period.unique()]
    gra_top = pd.Series(0.0, index=variables)
    shap_top = pd.Series(0.0, index=variables)
    for _ in range(REPEATS):
        ids = block_indices(groups, rng)
        Xb, yb = X.iloc[ids].reset_index(drop=True), y[ids]
        if np.ptp(yb) == 0:
            continue
        usable = Xb.columns[Xb.nunique() > 1]
        gb = gra(Xb[usable] * signs[usable], yb, normalization="minmax")[0]
        gra_top[gb.index[:TOP]] += 1
        forest = RandomForestRegressor(**{**FOREST, "n_estimators": 100}).fit(Xb, yb)
        import shap

        sb = np.abs(np.asarray(shap.TreeExplainer(forest).shap_values(Xb.to_numpy()))).mean(axis=0)
        shap_top[pd.Series(sb, index=variables).nlargest(TOP).index] += 1
    values, base = _shap_values(X, y)
    # Sensitivity: same ranking on the measured-only days (no interpolation).
    real = data.loc[~data.interpolated]
    measured_rank = _composite_rank(real[variables].astype(float), real[target].to_numpy(float), signs)
    ranking = pd.DataFrame(
        {
            "target": target,
            "variable": variables,
            "spearman_with_target": [rhos[v] for v in variables],
            "gra_grade_sign_aligned": grades.to_numpy(),
            "gra_rank": _rank(grades).to_numpy(),
            "gra_rank_paper_style": paper["rank"].reindex(variables).to_numpy(),
            "mean_abs_shap_L_per_L_per_day": shap_mean.to_numpy(),
            "shap_rank": _rank(shap_mean).to_numpy(),
            "composite_score": composite.to_numpy(),
            "gra_top3_share": (gra_top / REPEATS).to_numpy(),
            "shap_top3_share": (shap_top / REPEATS).to_numpy(),
            "rank_measured_only": measured_rank.reindex(variables).to_numpy(),
        }
    )
    ranking["importance_rate_percent"] = 100 * ranking.composite_score / ranking.composite_score.sum()
    ranking = ranking.sort_values("composite_score", ascending=False, kind="stable")
    ranking.insert(1, "rank", range(1, len(ranking) + 1))
    shap_frame = pd.DataFrame(values, columns=variables)
    shap_frame.insert(0, "day", data.day.to_numpy())
    shap_frame.insert(1, "interpolated", data.interpolated.to_numpy())
    shap_frame.insert(2, "base_value", base)
    agreement = float(pd.Series(ranking.gra_rank.to_numpy()).corr(pd.Series(ranking.shap_rank.to_numpy()), method="spearman"))
    diagnostics = {
        "days": int(len(data)),
        "measured_days": int((~data.interpolated).sum()),
        "interpolated_days": int(data.interpolated.sum()),
        "first_day": int(data.day.min()),
        "last_day": int(data.day.max()),
        "measured_only_rank_agreement_spearman": float(
            pd.Series(ranking["rank"].to_numpy()).corr(pd.Series(ranking.rank_measured_only.to_numpy()), method="spearman")
        ),
        "gra_shap_rank_agreement_spearman": agreement,
        "forest_in_sample_r2": float(1 - np.sum((y - RandomForestRegressor(**FOREST).fit(X, y).predict(X)) ** 2) / np.sum((y - y.mean()) ** 2)),
        "forest_leave_one_period_out_r2": period_holdout_r2(X, y, data.Period),
    }
    return ranking.reset_index(drop=True), shap_frame, data, diagnostics


def sensor_priority(rankings, ranges, online):
    """Roll variables up to physical sensors and assign a priority group."""
    rows = []
    merged = rankings.merge(ranges[["target", "variable", "evidence"]], on=["target", "variable"], how="left")
    for sensor in dict.fromkeys(s for v in SENSORS.values() for s in v):
        own = merged[merged.variable.map(lambda v: sensor in SENSORS.get(v, []))]
        if own.empty:
            continue
        best = own.sort_values("composite_score", ascending=False).iloc[0]
        holds = own[own.evidence.isin(HOLDS)]
        is_online = all(v in online for v in own.variable)
        top = own[own["rank"] <= TOP]
        confirmed = top[top.evidence.isin(HOLDS)]  # important AND holds within periods
        if not is_online and len(confirmed):
            group = "1. Integrate first: new online sensor"
        elif is_online and len(confirmed):
            group = "2. Already online: log continuously, use as indicator"
        elif len(top):
            group = "3. Important but trend-driven: verify before relying on it"
        else:
            group = "4. Lower priority"
        rows.append(
            {
                "sensor": sensor,
                "location": SENSOR_LOCATION[sensor],
                "currently": "online" if is_online else "lab assay only",
                "variables": ", ".join(dict.fromkeys(own.variable)),
                "best_variable": best.variable,
                "best_target": best.target,
                "best_rank": int(best["rank"]),
                "best_importance_rate_percent": float(best.importance_rate_percent),
                "sum_importance_rate_percent_HPR": float(own[own.target.eq("HPR")].drop_duplicates("variable").importance_rate_percent.sum()),
                "sum_importance_rate_percent_MPR": float(own[own.target.eq("MPR")].drop_duplicates("variable").importance_rate_percent.sum()),
                "top3_variables": ", ".join(f"{r.variable} ({r.target} #{r.rank})" for r in top.itertuples()),
                "holds_within_periods": ", ".join(f"{r.variable} ({r.target})" for r in holds.itertuples()),
                "priority": group,
            }
        )
    out = pd.DataFrame(rows)
    out["_key"] = out.priority.str[0].astype(int)
    out = out.sort_values(["_key", "best_rank", "best_importance_rate_percent"], ascending=[True, True, False])
    return out.drop(columns="_key").reset_index(drop=True)


# ------------------------------------------------------------------ figures
def importance_plot(ranking, diagnostics, ranges, target, color, folder, save, style, ink, grey, online=None, scale=""):
    """Side-by-side GRA grade and mean |SHAP|, ordered by composite rank."""
    order = ranking.iloc[::-1].reset_index(drop=True)
    evidence = ranges[ranges.target.eq(target)].set_index("variable").evidence
    labels = []
    for r in order.itertuples():
        mark = " ✓" if evidence.get(r.variable) in HOLDS else ""
        labels.append(f"#{r.rank}  {catalog.label(r.variable, online)}{mark}")
    y = np.arange(len(order))
    fig, axes = plt.subplots(1, 3, figsize=(14.5, 0.45 * len(order) + 2.4), sharey=True,
                             gridspec_kw={"width_ratios": [1, 1, 0.8]})
    panels = [
        (order.gra_grade_sign_aligned, "GRA grade (sign-aligned)", "{:.3f}", order.gra_rank),
        (order.mean_abs_shap_L_per_L_per_day, "Mean |SHAP| (L/L/d)", "{:.3f}", order.shap_rank),
        (order.importance_rate_percent, "Importance rate (%)", "{:.1f} %", None),
    ]
    for ax, (values, title, fmt, ranks) in zip(axes, panels):
        ax.barh(y, values, color=color, height=0.62, edgecolor="white", lw=2)
        for i, v in enumerate(values):
            text = fmt.format(v) + (f"  (#{ranks.iloc[i]})" if ranks is not None else "")
            ax.text(v, i, " " + text, va="center", fontsize=8, color=ink)
        ax.set_xlim(0, values.max() * 1.45)
        ax.set_title(title, fontsize=10, color=ink)
        style(ax)
        ax.grid(axis="y", visible=False)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(labels)
    fig.suptitle(
        f"{scale + ' — ' if scale else ''}sensor-signal importance for {target}: GRA and SHAP on {diagnostics['days']} days "
        f"({diagnostics['measured_days']} measured, {diagnostics['interpolated_days']} with interpolated lab assays)\n"
        f"GRA–SHAP rank agreement ρ = {diagnostics['gra_shap_rank_agreement_spearman']:+.2f}; "
        f"SHAP forest R² on a held-out operating period = {diagnostics['forest_leave_one_period_out_r2']:+.2f}. "
        "✓ = association holds within operating periods (part B); [ ] = sensor that delivers the signal",
        fontsize=10, color=ink,
    )
    fig.tight_layout()
    save(fig, folder, f"feature_importance_{target}")


def shap_beeswarm(shap_frame, data, target, folder, save, online=None, scale=""):
    import shap

    variables = [c for c in shap_frame.columns if c not in ("day", "interpolated", "base_value")]
    plt.figure()
    shap.summary_plot(
        shap_frame[variables].to_numpy(), data[variables].to_numpy(),
        feature_names=[catalog.label(v, online) for v in variables], max_display=len(variables), show=False,
        plot_size=(11, 0.42 * len(variables) + 1.8), cmap=shap.plots.colors.red_blue,
        alpha=0.85, rng=42,
    )
    fig = plt.gcf()
    plt.gca().set_title(f"{scale + ' — ' if scale else ''}SHAP: how each sensor signal moves the {target} estimate (L/L/d)\n"
                        "One dot per day (lab assays linearly interpolated, as in the example paper); colour is the variable's value", fontsize=10)
    plt.gca().set_xlabel(f"SHAP value (L/L/d of {target})")
    save(fig, folder, f"shap_beeswarm_{target}")


PRIORITY_COLORS = {"1": "#00b894", "2": "#257de0", "3": "#9a9a9a", "4": "#d0d0d0"}


def priority_plot(priority, folder, save, style, ink, scale=""):
    order = priority.iloc[::-1].reset_index(drop=True)
    y = np.arange(len(order))
    hpr, mpr = order.sum_importance_rate_percent_HPR, order.sum_importance_rate_percent_MPR
    fig, ax = plt.subplots(figsize=(11, 0.55 * len(order) + 2))
    colors = [PRIORITY_COLORS[p[0]] for p in order.priority]
    ax.barh(y, hpr + mpr, color=colors, height=0.62, edgecolor="white", lw=2)
    for i, r in order.iterrows():
        ax.text(hpr[i] + mpr[i], i, f"  {r.currently}; best: {r.best_variable} ({r.best_target} #{r.best_rank})",
                va="center", fontsize=8, color=ink)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{s}\n({loc})" for s, loc in zip(order.sensor, order.location)], fontsize=8)
    ax.set_xlim(0, (hpr + mpr).max() * 1.9)
    ax.set_xlabel("Importance rate covered by the sensor's variables (%, HPR + MPR lists)")
    ax.set_title(f"{scale + ': ' if scale else ''}which sensor to integrate first?\n"
                 "Priority = GRA/SHAP top-3 rank AND association that holds within operating periods",
                 fontsize=11, color=ink)
    style(ax)
    ax.grid(axis="y", visible=False)
    labels = {"1": "1. Integrate first: new online sensor", "2": "2. Already online: use as indicator",
              "3": "3. Important but trend-driven", "4": "4. Lower priority"}
    ax.legend(handles=[Patch(color=PRIORITY_COLORS[k], label=v) for k, v in labels.items()],
              loc="lower right", fontsize=8, frameon=False)
    fig.tight_layout()
    save(fig, folder, "sensor_priority")
