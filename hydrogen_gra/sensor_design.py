"""Sensor and operating-range analysis for designing the next two-stage run.

Run: python -m hydrogen_gra.sensor_design [--data WORKBOOK]

First writes the monitoring dataset (sensor_dataset.*): every input and output
signal per day, its sensor, and whether a value was measured or interpolated.

Parts A-C use measured values only (no interpolation):
  A. Which lab assays could an online soft sensor replace?  (soft_sensor_*)
  B. Which values of each variable go with high Hydrogen / Methane production,
     and does that still hold inside one operating condition?  (good_range_*)
  C. What happened to production when the operators changed a setting?
     (operating_*)
  D. Which variables are most important (GRA + SHAP), and which physical
     sensor should be integrated first?  (feature_importance_*, sensor_priority)
     Part D alone fills lab-assay gaps by linear interpolation, the example
     paper's missing-value method; its measured-only ranking is kept too.
Results are hypotheses for designed experiments, not proven setpoints.
"""

import argparse
import hashlib
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import openpyxl
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .data import load_stage_groups, resolve_workbook, scale_key
from .coupled_data import raw_measurements
from . import sensor_importance as importance
from . import sensor_catalog as catalog
from .sensor_scales import LAB, PILOT, SCALES, ASSAYS, TARGET_COMPONENTS

# Validated categorical palette (light surface): stage 2 / MPR, stage 1 / HPR, third.
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
GREY, INK, GRID = "#8a8a8a", "#222222", "#e4e4e4"
TARGET_COLORS = {"HPR": ORANGE, "MPR": BLUE}
TARGET_NAMES = {
    "HPR": "Hydrogen production rate (stage 1)",
    "MPR": "Methane production rate (stage 2)",
}

# Per-scale columns, periods and signal roles live in sensor_scales.py.
STAGE1, STAGE2 = LAB.stage1, LAB.stage2  # lab scale (kept for callers/tests)
UNITS = {
    "removal": "%",
    "pH": "",
    "ORP": "mV",
    "content": "%",
    "Biogas": "L/d",
    "HPR": "L/L/d",
    "MPR": "L/L/d",
    "HRT": "h",
    "sugar": "g/L",
    "COD": "g/L",
    "Molasses": "%",
    "Antifoam": "ml/L",
    "Temperature": "°C",
    "VSS": "mg/L",
}

# Lab-scale defaults (functions take a `cfg` Scale; LAB when omitted).
PERIODS, SHORT, CHANGES = LAB.periods, LAB.short, LAB.changes
ONLINE, SETTINGS, RANGE_VARIABLES = LAB.online, LAB.setting_names, LAB.range_variables


def unit(name):
    for key, value in UNITS.items():
        if key in name:
            return value
    return ""


def _column(raw, header):
    headers = header if isinstance(header, tuple) else (header,)
    for column in raw.columns:
        if ": " in column and column.split(": ", 1)[1].strip() in headers:
            return column
    return None


def remarks(path, sheet_name):
    """(run, day, text) for every non-empty text cell below the header rows.
    The run counter rises when the cultivation day restarts (pilot restart)."""
    sheet = openpyxl.load_workbook(path, data_only=True)[sheet_name]
    found, run, previous = [], 0, None
    for row in range(3, sheet.max_row + 1):
        day = sheet.cell(row, 1).value
        if not isinstance(day, (int, float)):
            continue
        if previous is not None and day < previous:
            run += 1
        previous = day
        texts = [
            str(c.value).strip()
            for c in sheet[row]
            if isinstance(c.value, str) and c.value.strip() not in ("", "-")
        ]
        found.extend((run, float(day), text) for text in texts)
    return found


def stage_datasets(path, cfg=LAB, exclude_flagged=True):
    """Stage-1 and stage-2 worksheets of one scale."""
    stages = {}
    for data in load_stage_groups(path, exclude_flagged):
        if scale_key(data.sheet) == cfg.key:
            stages[data.stage] = data
    if set(stages) != {1, 2}:
        raise ValueError(f"{cfg.name}: workbook needs a stage-1 and a stage-2 sheet")
    return stages[1], stages[2]


def available_scales(path):
    """Scales whose two stage sheets are in the workbook (lab first)."""
    keys = {scale_key(d.sheet) for d in load_stage_groups(path)}
    return [cfg for key, cfg in SCALES.items() if key in keys]


def _run(raw, cfg):
    runs = sorted(raw.run_id.unique())
    if cfg.run == "only":
        if len(runs) != 1:
            raise ValueError(f"{cfg.name}: sensor-design analysis expects one reactor run")
        return runs[0]
    return runs[-1]  # the official run after a failed start


def daily_table(path, exclude_flagged=True, cfg=LAB):
    """One row per cultivation day with stage-1 and stage-2 measured values."""
    first, second = stage_datasets(path, cfg, exclude_flagged)
    raw1 = raw_measurements(path, first)
    raw2 = raw_measurements(path, second)
    raw1 = raw1[raw1.run_id.eq(_run(raw1, cfg))]
    raw2 = raw2[raw2.run_id.eq(_run(raw2, cfg))]
    table = pd.DataFrame({"day": raw1.cultivation_day.to_numpy()})
    sources = []
    for raw, mapping, data in [(raw1, cfg.stage1, first), (raw2, cfg.stage2, second)]:
        values = raw.set_index("cultivation_day")
        for name, header in mapping.items():
            column = _column(raw, header)
            if column is None:
                continue
            table[name] = values[column].reindex(table.day).to_numpy()
            sources.append(
                {"variable": name, "sheet": data.sheet, "source_column": column}
            )
        # Remark-flagged production: the day's metered gas values are unreliable.
        rows = [r["excel_row"] for r in data.frame.attrs.get("flagged_label_rows", [])]
        flagged = raw.loc[raw.excel_row.isin(rows), "cultivation_day"]
        if exclude_flagged and len(flagged):
            prefix = "S1" if data.stage == 1 else "S2"
            target = "HPR" if data.stage == 1 else "MPR"
            for column in [target, f"{prefix} Biogas rate"]:
                if column in table:
                    table.loc[table.day.isin(flagged), column] = np.nan
    for name, steps in cfg.settings.items():
        table[name] = 0.0
        for start, value in steps:
            table.loc[table.day >= start, name] = value
        texts = ", ".join(t for _, _, t, label in cfg.setting_evidence if name.lower() in label.lower())
        sources.append({"variable": name, "sheet": first.sheet, "source_column": f"Remarks ({texts})"})
    table["Period"] = ""
    for name, start, end, _ in cfg.periods:
        table.loc[table.day.between(start, end), "Period"] = name
    table.attrs["scale"] = cfg.key
    return table, pd.DataFrame(sources), (first.sheet, second.sheet)


def check_periods(path, sheets, cfg=LAB):
    """Confirm each period boundary and setting change is backed by its
    remark on that day (in the run that is analysed)."""
    notes = {1: remarks(path, sheets[0]), 2: remarks(path, sheets[1])}
    run = {k: (0 if cfg.run == "only" else max(r for r, _, _ in v)) for k, v in notes.items()}
    checks = []
    for name, start, _, evidence in cfg.periods:
        if evidence is None:
            continue
        stage, day, text = evidence
        hit = any(r == run[stage] and d == day and text in t for r, d, t in notes[stage])
        checks.append(
            {"period": name, "stage": stage, "day": day, "remark": text, "found": hit}
        )
    for stage, day, text, label in cfg.setting_evidence:
        hit = any(r == run[stage] and d == day and text in t for r, d, t in notes[stage])
        checks.append(
            {"period": label, "stage": stage, "day": day, "remark": text, "found": hit}
        )
    missing = [c for c in checks if not c["found"]]
    if missing:
        raise ValueError(f"Operating-period remarks not found: {missing}")
    return checks


def save(fig, folder, name):
    folder.mkdir(parents=True, exist_ok=True)
    fig.savefig(folder / f"{name}.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def style(ax):
    ax.grid(color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GREY)
    ax.tick_params(colors=INK, labelsize=9)


def block_indices(groups, rng, block=3):
    """Moving-block resample of positions, keeping blocks inside each group."""
    picked = []
    for positions in groups:
        n = len(positions)
        if n == 0:
            continue
        length = min(block, n)
        starts = np.arange(n - length + 1)
        drawn = []
        while len(drawn) < n:
            s = int(rng.choice(starts))
            drawn.extend(positions[s : s + length])
        picked.extend(drawn[:n])
    return np.asarray(picked)


# ---------------------------------------------------------------- A. soft sensor
def soft_sensor_model(name):
    regressor = {
        "Ridge": lambda: Ridge(alpha=3.0),
        "RF": lambda: RandomForestRegressor(
            n_estimators=200, max_depth=3, min_samples_leaf=3, random_state=42, n_jobs=1
        ),
    }[name]()
    return TransformedTargetRegressor(
        regressor=make_pipeline(
            SimpleImputer(strategy="median", keep_empty_features=True),
            StandardScaler(),
            regressor,
        ),
        transformer=StandardScaler(),
    )


def _score(actual, predicted):
    actual, predicted = np.asarray(actual, float), np.asarray(predicted, float)
    valid = np.isfinite(actual) & np.isfinite(predicted)
    actual, predicted = actual[valid], predicted[valid]
    sst = np.sum((actual - actual.mean()) ** 2)
    return {
        "MAE": float(np.mean(np.abs(actual - predicted))),
        "R2": float(1 - np.sum((actual - predicted) ** 2) / sst) if sst > 0 else np.nan,
        "n": int(len(actual)),
    }


def soft_sensor(table, split_day=None, inputs=None, cfg=LAB):
    """Estimate each lab assay from same-day online sensors and settings.

    Two tests, both against carrying the previous lab result forward:
      leave_one_period_out - calibrate on the other operating periods
      chronological        - calibrate on days <= split_day, test the later regime
    """
    split_day = cfg.split_day if split_day is None else split_day
    inputs = cfg.online + cfg.setting_names if inputs is None else inputs
    inputs = [c for c in inputs if c in table]
    records, predictions, drivers = [], [], []
    for assay in [a for a in ASSAYS if a in table]:
        days = table[table[assay].notna()].reset_index(drop=True)
        carry = days[assay].shift(1)
        outputs = {"carry_forward": carry.to_numpy()}
        for model in ("Ridge", "RF"):
            lopo = np.full(len(days), np.nan)
            for period in days.Period.unique():
                test = days.Period.eq(period).to_numpy()
                if test.all() or (~test).sum() < 10:
                    continue
                fit = soft_sensor_model(model).fit(days.loc[~test, inputs], days.loc[~test, assay])
                lopo[test] = fit.predict(days.loc[test, inputs])
            chrono = np.full(len(days), np.nan)
            train = days.day.le(split_day).to_numpy()
            fit = soft_sensor_model(model).fit(days.loc[train, inputs], days.loc[train, assay])
            chrono[~train] = fit.predict(days.loc[~train, inputs])
            outputs[f"{model}_leave_one_period_out"] = lopo
            outputs[f"{model}_chronological"] = chrono
        later = days.day.gt(split_day).to_numpy()
        has_carry = carry.notna().to_numpy()
        # Every method is scored on the same rows: those with a previous lab
        # result and a soft-sensor estimate (and, chronologically, after split_day).
        for test in ("leave_one_period_out", "chronological"):
            rows = has_carry & np.all(
                [np.isfinite(outputs[f"{m}_{test}"]) for m in ("Ridge", "RF")], axis=0
            )
            if test == "chronological":
                rows &= later
            for method, values in [
                ("Carry-forward", outputs["carry_forward"]),
                ("Ridge", outputs[f"Ridge_{test}"]),
                ("RF", outputs[f"RF_{test}"]),
            ]:
                records.append(
                    {
                        "assay": assay,
                        "test": test,
                        "method": method,
                        **_score(days[assay][rows], values[rows]),
                    }
                )
        frame = days[["day", "Period", assay]].rename(columns={assay: "measured"})
        frame.insert(0, "assay", assay)
        for method, values in outputs.items():
            frame[method] = values
        predictions.append(frame)
        # Which online signals carry the estimate: standardized Ridge weights, all days.
        fit = soft_sensor_model("Ridge").fit(days[inputs], days[assay])
        weights = fit.regressor_[-1].coef_
        for name, weight in zip(inputs, weights):
            drivers.append({"assay": assay, "input": name, "standardized_weight": float(weight)})
    scores = pd.DataFrame(records)
    base = scores[scores.method.eq("Carry-forward")].set_index(["assay", "test"]).MAE
    scores["MAE_vs_carry_forward"] = scores.MAE / scores.set_index(["assay", "test"]).index.map(base)
    drivers = pd.DataFrame(drivers)
    drivers["abs_weight"] = drivers.standardized_weight.abs()
    drivers = drivers.sort_values(["assay", "abs_weight"], ascending=[True, False])
    return scores, pd.concat(predictions, ignore_index=True), drivers.drop(columns="abs_weight")


def soft_sensor_plots(scores, predictions, folder, cfg=LAB):
    assays = [a for a in ASSAYS if a in set(predictions.assay)]
    scores = scores[scores.inputs.eq("online + settings")]
    best = (
        scores[scores.method.ne("Carry-forward")]
        .sort_values("MAE")
        .groupby(["assay", "test"], sort=False)
        .head(1)
    )
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
    for ax, test, title in zip(
        axes,
        ["leave_one_period_out", "chronological"],
        ["Unseen operating period", f"Days after {cfg.split_day} (later regime)"],
    ):
        subset = best[best.test.eq(test)].set_index("assay").reindex(assays)
        y = np.arange(len(assays))
        ratio = subset.MAE_vs_carry_forward.to_numpy()
        ax.barh(y, ratio, color=[BLUE if r < 1 else ORANGE for r in ratio], height=0.6)
        ax.axvline(1, color=INK, lw=1, ls="--")
        for yi, r, m in zip(y, ratio, subset.method):
            ax.text(r + 0.03, yi, f"{r:.2f} ({m})", va="center", fontsize=8, color=INK)
        ax.set_yticks(y)
        ax.set_yticklabels([catalog.label(a, cfg.online) for a in assays], fontsize=8)
        ax.invert_yaxis()
        ax.set_title(title, fontsize=10, color=INK)
        ax.set_xlabel("Error relative to last lab result (MAE ratio)")
        ax.set_xlim(0, max(2.0, np.nanmax(ratio) * 1.25))
        style(ax)
    fig.legend(
        handles=[
            Patch(color=BLUE, label="Better than last lab result (< 1)"),
            Patch(color=ORANGE, label="Worse than last lab result (≥ 1)"),
        ],
        loc="lower center",
        ncol=2,
        frameon=False,
        bbox_to_anchor=(0.5, -0.06),
    )
    fig.suptitle(
        f"{cfg.name} — soft sensor: can the online sensors replace the lab assays of the proposed analysers?\n"
        "Best of Ridge / Random Forest; dashed line = carry the previous lab result forward",
        fontsize=11,
        color=INK,
    )
    fig.tight_layout()
    save(fig, folder, "soft_sensor_performance")
    for assay in assays:
        rows = predictions[predictions.assay.eq(assay)]
        method = best[(best.assay == assay) & (best.test == "leave_one_period_out")].method.iloc[0]
        fig, ax = plt.subplots(figsize=(10, 4))
        shade_periods(ax, cfg)
        ax.plot(rows.day, rows.measured, "o-", color=INK, ms=4, lw=1, label=f"Lab assay (what the {catalog.sensor(assay)} would measure)")
        ax.plot(
            rows.day,
            rows[f"{method}_leave_one_period_out"],
            "s-",
            color=BLUE,
            ms=4,
            lw=1.5,
            label=f"Soft sensor from online sensors ({method}, period left out)",
        )
        ax.plot(
            rows.day,
            rows.carry_forward,
            ls="--",
            color=GREY,
            lw=1.2,
            label="Previous lab result",
        )
        ax.set(xlabel="Cultivation day", ylabel=f"{assay} ({unit(assay)})")
        ax.set_title(f"Soft-sensor estimate of {assay}  [sensor needed: {catalog.sensor(assay)}]\n"
                     "Inputs: online pH, ORP and gas sensors of both stages + settings", fontsize=10, color=INK)
        style(ax)
        ax.legend(fontsize=8, frameon=False, loc="best")
        save(fig, folder, "soft_sensor_" + slug(assay))


def slug(text):
    text = text.replace("₂", "2").replace("₄", "4")
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def shade_periods(ax, cfg=LAB):
    for i, (name, start, end, _) in enumerate(cfg.periods):
        if i % 2:
            ax.axvspan(start - 0.5, end + 0.5, color="#f2f2f2", lw=0)


# ---------------------------------------------------------------- B. good ranges
def _spearman(x, y):
    valid = np.isfinite(x) & np.isfinite(y)
    if valid.sum() < 6 or np.ptp(x[valid]) == 0 or np.ptp(y[valid]) == 0:
        return np.nan
    return float(pd.Series(x[valid]).corr(pd.Series(y[valid]), method="spearman"))


def good_ranges(table, repeats=1000, seed=42, cfg=LAB):
    """Per target and variable: range on high-production days and whether the
    association survives inside operating periods."""
    rng = np.random.default_rng(seed)
    rows = []
    settings = cfg.setting_names
    for target, variables in cfg.range_variables.items():
        for variable in [v for v in variables if v in table]:
            data = table[["day", "Period", target, variable]].dropna()
            if len(data) < 10 or data[variable].nunique() < 2:
                continue
            y = data[target].to_numpy()
            x = data[variable].to_numpy()
            high = y >= np.quantile(y, 0.75)
            # Within-period: remove each period's mean from both series.
            grouped = data.groupby("Period", sort=False)
            xw = (data[variable] - grouped[variable].transform("mean")).to_numpy()
            yw = (data[target] - grouped[target].transform("mean")).to_numpy()
            within_periods = grouped[variable].nunique().gt(1)
            overall = _spearman(x, y)
            within = _spearman(xw, yw) if data[variable].name not in settings else np.nan
            groups = [np.flatnonzero(data.Period.eq(p).to_numpy()) for p in data.Period.unique()]
            boot = []
            for _ in range(repeats):
                ids = block_indices(groups, rng)
                boot.append(_spearman(xw[ids], yw[ids]) if np.isfinite(within) else np.nan)
            lo, hi = (np.nanquantile(boot, [0.025, 0.975]) if np.isfinite(within) else (np.nan, np.nan))
            q1, q3 = np.quantile(x[high], [0.25, 0.75])
            # Top-quartile days in the evidence periods: are they all late days?
            late_share = float(np.mean(data.day.to_numpy()[high] > cfg.late_day))
            if variable in settings:
                grade = "Operating setting: see period comparison"
            elif variable in TARGET_COMPONENTS[target]:
                grade = "Part of the production calculation"
            elif np.isfinite(lo) and (lo > 0 or hi < 0) and np.sign(within) == np.sign(overall):
                grade = "Candidate: holds within periods"
            elif np.isfinite(lo) and (lo > 0 or hi < 0):
                grade = "Holds within periods; opposite to whole-run trend"
            elif abs(overall) >= 0.4:
                grade = "Trend only: not seen within periods"
            else:
                grade = "Weak"
            rows.append(
                {
                    "target": target,
                    "variable": variable,
                    "sensor": catalog.sensor(variable),
                    "sensor_status": catalog.status(variable, cfg.online),
                    "unit": unit(variable),
                    "observed_days": len(data),
                    "periods_with_variation": int(within_periods.sum()),
                    "high_production_threshold": float(np.quantile(y, 0.75)),
                    "high_days": int(high.sum()),
                    "late_day": cfg.late_day,
                    "high_days_after_late_day_share": late_share,
                    "range_all_days_min": float(x.min()),
                    "range_all_days_max": float(x.max()),
                    "high_production_range_q1": float(q1),
                    "high_production_range_q3": float(q3),
                    "median_high_days": float(np.median(x[high])),
                    "median_other_days": float(np.median(x[~high])),
                    "overall_spearman": overall,
                    "within_period_spearman": within,
                    "within_period_ci_lower": float(lo),
                    "within_period_ci_upper": float(hi),
                    "evidence": grade,
                }
            )
    return pd.DataFrame(rows)


def good_range_plots(table, ranges, folder, cfg=LAB):
    for target in cfg.range_variables:
        subset = ranges[ranges.target.eq(target)].reset_index(drop=True)
        # Association chart: overall vs within-period, with the within CI.
        order = subset.sort_values("within_period_spearman", na_position="first")
        fig, ax = plt.subplots(figsize=(9, 0.45 * len(order) + 1.6))
        y = np.arange(len(order))
        ax.axvline(0, color=INK, lw=0.8)
        ax.hlines(y, order.within_period_ci_lower, order.within_period_ci_upper, color=BLUE, lw=2)
        ax.plot(order.overall_spearman, y, "o", ms=8, mfc="white", mec=GREY, mew=1.6, label="All days (trend included)")
        ax.plot(order.within_period_spearman, y, "o", ms=8, color=BLUE, mec="white", mew=1.5, label="Within operating periods, 95 % interval")
        ax.set_yticks(y)
        ax.set_yticklabels([catalog.label(v, cfg.online) for v in order.variable], fontsize=8)
        ax.set_xlim(-1, 1)
        ax.set_xlabel(f"Spearman correlation with {target} (same day)")
        ax.set_title(
            f"{cfg.name} — which sensor signals move with {TARGET_NAMES[target]}?\n"
            "Hollow: whole run. Filled: after removing each operating period's average",
            fontsize=11,
            color=INK,
        )
        style(ax)
        ax.legend(fontsize=8, frameon=False, loc="lower right")
        save(fig, folder, f"good_range_association_{target}")
        # Range chart: every observed day, high-production days highlighted.
        variables = subset.variable.tolist()
        cols = 3
        rows_n = int(np.ceil(len(variables) / cols))
        fig, axes = plt.subplots(rows_n, cols, figsize=(12, 2.9 * rows_n))
        axes = np.atleast_1d(axes).ravel()
        for ax, record in zip(axes, subset.itertuples()):
            data = table[[target, record.variable]].dropna()
            high = data[target] >= record.high_production_threshold
            ax.axvspan(record.high_production_range_q1, record.high_production_range_q3, color=TARGET_COLORS[target], alpha=0.15, lw=0)
            ax.scatter(data.loc[~high, record.variable], data.loc[~high, target], s=18, color=GREY, alpha=0.7, lw=0)
            ax.scatter(data.loc[high, record.variable], data.loc[high, target], s=26, color=TARGET_COLORS[target], edgecolor="white", lw=0.6)
            ax.set_xlabel(catalog.label(record.variable, cfg.online, record.unit).replace("  [", "\n["), fontsize=8)
            ax.set_ylabel(f"{target} [{catalog.tag(target)}]", fontsize=8)
            ax.set_title(record.evidence, fontsize=8, color=INK)
            style(ax)
        for ax in axes[len(variables):]:
            ax.axis("off")
        fig.legend(
            handles=[
                Patch(color=TARGET_COLORS[target], label=f"Top 25 % {target} days"),
                Patch(color=GREY, label="Other days"),
                Patch(color=TARGET_COLORS[target], alpha=0.15, label="Middle half of top-25 % days"),
            ],
            loc="lower center",
            ncol=3,
            frameon=False,
            bbox_to_anchor=(0.5, -0.02),
        )
        fig.suptitle(
            f"{cfg.name} — sensor readings on high-production days: {TARGET_NAMES[target]}\n"
            "Shaded band is descriptive, not a verified optimum; panel title gives the evidence grade",
            fontsize=11,
            color=INK,
        )
        fig.tight_layout(rect=(0, 0.03, 1, 1))
        save(fig, folder, f"good_range_values_{target}")


# ---------------------------------------------------------- C. operating periods
def period_summary(table, repeats=1000, seed=42, cfg=LAB):
    rng = np.random.default_rng(seed)
    rows = []
    for name, start, end, _ in cfg.periods:
        days = table[table.day.between(start, end)]
        for target in ("HPR", "MPR"):
            values = days[target].dropna().to_numpy()
            if len(values) == 0:
                continue
            boot = [values[block_indices([np.arange(len(values))], rng)].mean() for _ in range(repeats)]
            lo, hi = np.quantile(boot, [0.025, 0.975])
            rows.append(
                {
                    "period": name,
                    "first_day": start,
                    "last_day": end,
                    "target": target,
                    "days": len(values),
                    "mean": float(values.mean()),
                    "ci_lower": float(lo),
                    "ci_upper": float(hi),
                    **{
                        column: float(days[variable].iloc[-1] if how == "last" else getattr(days[variable], how)())
                        for column, (variable, how) in cfg.period_columns.items()
                    },
                }
            )
    return pd.DataFrame(rows)


def change_effects(table, window=5, repeats=1000, seed=42, cfg=LAB):
    """Mean production in the `window` days after a change minus the days before."""
    rng = np.random.default_rng(seed)
    rows = []
    for name, day, targets in cfg.changes:
        for target in targets:
            before = table[table.day.between(day - window, day - 1)][target].dropna().to_numpy()
            after = table[table.day.between(day, day + window - 1)][target].dropna().to_numpy()
            if len(before) < 3 or len(after) < 3:
                continue
            boot = [
                after[block_indices([np.arange(len(after))], rng)].mean()
                - before[block_indices([np.arange(len(before))], rng)].mean()
                for _ in range(repeats)
            ]
            lo, hi = np.quantile(boot, [0.025, 0.975])
            rows.append(
                {
                    "change": name,
                    "day": day,
                    "target": target,
                    "window_days": window,
                    "mean_before": float(before.mean()),
                    "mean_after": float(after.mean()),
                    "difference": float(after.mean() - before.mean()),
                    "relative_change_percent": float(100 * (after.mean() / before.mean() - 1)),
                    "ci_lower": float(lo),
                    "ci_upper": float(hi),
                    "caution": "One change, one run; also confounded with time and any simultaneous change",
                }
            )
    return pd.DataFrame(rows)


def operating_plots(table, periods, changes, folder, cfg=LAB):
    fig, axes = plt.subplots(2, 1, figsize=(11, 6.5), sharex=True)
    for ax, target in zip(axes, ("HPR", "MPR")):
        shade_periods(ax, cfg)
        ax.plot(table.day, table[target], "o-", ms=3, lw=1.2, color=TARGET_COLORS[target])
        for record in periods[periods.target.eq(target)].itertuples():
            ax.hlines(record.mean, record.first_day - 0.5, record.last_day + 0.5, color=INK, lw=2)
        ax.set_ylabel(f"{target} (L/L/d)\n[{catalog.tag(target)}]")
        ax.set_title(TARGET_NAMES[target], fontsize=10, color=INK, loc="left", pad=30)
        style(ax)
        for name, start, end, _ in cfg.periods:
            ax.text((start + end) / 2, 1.01, cfg.short[name], transform=ax.get_xaxis_transform(), ha="center", va="bottom", fontsize=7.5, color=INK)
    axes[1].set_xlabel("Cultivation day")
    fig.suptitle(
        f"{cfg.name} — production through the operating periods recorded in the workbook remarks\n"
        f"Black bars = period mean; alternate periods shaded; {cfg.timeline_note}",
        fontsize=11,
        color=INK,
    )
    fig.tight_layout()
    save(fig, folder, "operating_periods_timeline")
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
    for ax, target in zip(axes, ("HPR", "MPR")):
        subset = changes[changes.target.eq(target)].iloc[::-1]
        y = np.arange(len(subset))
        ax.axvline(0, color=INK, lw=0.8)
        ax.hlines(y, subset.ci_lower, subset.ci_upper, color=TARGET_COLORS[target], lw=2.5)
        ax.plot(subset.difference, y, "o", ms=8, color=TARGET_COLORS[target], mec="white", mew=1.5)
        for yi, record in zip(y, subset.itertuples()):
            ax.text(record.ci_upper, yi, f"  {record.difference:+.2f}", fontsize=8, color=INK, va="center")
        ax.set_yticks(y)
        ax.set_yticklabels(subset.change)
        ax.set_xlabel(f"{target}: 5 days after minus 5 days before (L/L/d)")
        ax.margins(x=0.15)
        ax.set_title(TARGET_NAMES[target], fontsize=10, color=INK)
        style(ax)
    fig.suptitle(
        f"{cfg.name} — production change at each recorded operating change\n"
        "Dot = mean difference; bar = 95 % block-bootstrap interval",
        fontsize=11,
        color=INK,
    )
    fig.tight_layout()
    save(fig, folder, "operating_change_effects")


# ------------------------------------------------------- monitoring dataset
def lab_assay_columns(table):
    return [c for c in table.columns if c in ASSAYS or any(k in c for k in ("Inlet", "Outlet", "removal", "VSS"))]


def with_sensor(frame, column, after=None, online=None):
    """Insert sensor, location and online/lab status for the variable in `column`."""
    out = frame.copy()
    position = out.columns.get_loc(after) + 1 if after else len(out.columns)
    for offset, (name, values) in enumerate({
        "sensor": out[column].map(catalog.sensor),
        "sensor_location": out[column].map(catalog.location),
        "sensor_status": out[column].map(lambda v: catalog.status(v, ONLINE if online is None else online)),
    }.items()):
        if name in out:
            out = out.drop(columns=name)
        out.insert(min(position + offset, len(out.columns)), name, values)
    return out


def header(variable):
    """Column header of the monitoring dataset: name, unit and sensor."""
    u = unit(variable)
    return f"{variable}{f' ({u})' if u else ''} [{catalog.sensor(variable)}]"


def monitoring_dataset(table, sources, folder, cfg=LAB):
    """One file with every input and output signal per day, for monitoring.

    sensor_dataset.csv  - values as used in part D: lab assays filled by the
                          example paper's linear interpolation; production
                          (HPR, MPR) and online sensors never interpolated.
    sensor_dataset.xlsx - sheets: dataset (same), measured (no interpolation),
                          value_source (measured / interpolated / missing per
                          cell) and dictionary.
    sensor_dataset_dictionary.csv - one row per signal: sensor, location,
                          status, role (input/output for HPR, MPR), source.
    """
    assays = lab_assay_columns(table)
    signals = [c for c in table.columns if c not in ("day", "Period")]
    filled = importance.fill_like_paper(table, assays)
    measured = table.sort_values("day").reset_index(drop=True)
    source = pd.DataFrame("measured", index=measured.index, columns=signals)
    source[measured[signals].isna()] = "missing"
    source[measured[signals].isna() & filled[signals].notna()] = "interpolated"
    source.loc[:, [c for c in signals if c in cfg.setting_names]] = "setting"
    flagged = measured.HPR.isna()  # only the remark-flagged day lacks HPR

    def frame(values):
        out = values[["day", "Period"]].rename(columns={"day": "Cultivation day", "Period": "Operating period"})
        out["Lab assays measured today"] = measured[assays].notna().all(axis=1).to_numpy()
        out["HPR flagged (remark)"] = flagged.to_numpy()
        for name in signals:
            out[header(name)] = values[name].to_numpy()
        return out

    dataset, raw = frame(filled), frame(measured)
    labels = sources.set_index("variable").source_column.to_dict()
    sheets = sources.set_index("variable").sheet.to_dict()
    rows = []
    for name in signals:
        roles = [f"input for {t}" for t, v in cfg.range_variables.items() if name in v]
        if name in ("HPR", "MPR"):
            roles.insert(0, f"output ({TARGET_NAMES[name]})")
        rows.append({
            "variable": name,
            "column": header(name),
            "unit": unit(name),
            "sensor": catalog.sensor(name),
            "sensor_location": catalog.location(name),
            "sensor_status": catalog.status(name, cfg.online),
            "role": "; ".join(roles) or "recorded only",
            "measured_days": int(measured[name].notna().sum()),
            "interpolated_days": int(source[name].eq("interpolated").sum()),
            "missing_days": int(source[name].eq("missing").sum()),
            "source_sheet": sheets.get(name, ""),
            "source_column": labels.get(name, ""),
        })
    dictionary = pd.DataFrame(rows)
    source.columns = [header(c) for c in signals]
    source.insert(0, "Cultivation day", measured.day.to_numpy())
    dataset.to_csv(folder / "sensor_dataset.csv", index=False, encoding="utf-8-sig")
    dictionary.to_csv(folder / "sensor_dataset_dictionary.csv", index=False, encoding="utf-8-sig")
    with pd.ExcelWriter(folder / "sensor_dataset.xlsx", engine="openpyxl") as writer:
        for name, sheet in [("dataset", dataset), ("measured", raw), ("value_source", source), ("dictionary", dictionary)]:
            sheet.to_excel(writer, sheet_name=name, index=False)
            ws = writer.sheets[name]
            ws.freeze_panes = "C2" if name != "dictionary" else "B2"
            for cells in ws.columns:  # width from the header text
                ws.column_dimensions[cells[0].column_letter].width = min(max(10, 0.9 * len(str(cells[0].value))), 42)
    return dataset, dictionary


# --------------------------------------------------------------------- run
def run_scale(source, folder, cfg=LAB, exclude_flagged=True):
    """Parts 0 and A-D for one reactor scale, written to `folder`."""
    source, folder = Path(source), Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    online = set(cfg.online)
    table, sources, sheets = daily_table(source, exclude_flagged, cfg)
    checks = check_periods(source, sheets, cfg)
    print(f"[{cfg.name}] 0. monitoring dataset (sensor_dataset.csv / .xlsx)", flush=True)
    _, dictionary = monitoring_dataset(table, sources, folder, cfg)
    inventory = []
    for name in [c for c in table.columns if c not in ("day", "Period")]:
        kind = (
            "operating setting" if name in cfg.setting_names
            else "lab assay" if name in lab_assay_columns(table)
            else "online measurement"
        )
        inventory.append(
            {
                "variable": name,
                "sensor": catalog.sensor(name),
                "sensor_location": catalog.location(name),
                "unit": unit(name),
                "type": kind,
                "measured_days": int(table[name].notna().sum()),
                "of_days": len(table),
            }
        )
    inventory = pd.DataFrame(inventory)
    print(f"[{cfg.name}] A. soft sensor", flush=True)
    scores, predictions, drivers = soft_sensor(table, cfg=cfg)
    # Sensitivity: settings (molasses, HRT, antifoam) leave their training range
    # when a whole period is held out, so repeat with online measurements only.
    online_scores, _, _ = soft_sensor(table, inputs=cfg.online, cfg=cfg)
    scores = pd.concat(
        [scores.assign(inputs="online + settings"), online_scores.assign(inputs="online only")],
        ignore_index=True,
    )
    # Name the analyser each assay stands for, and the sensor behind each input.
    scores.insert(1, "sensor_to_replace", scores.assay.map(catalog.sensor))
    predictions.insert(1, "sensor_to_replace", predictions.assay.map(catalog.sensor))
    drivers.insert(1, "sensor_to_replace", drivers.assay.map(catalog.sensor))
    drivers.insert(3, "input_sensor", drivers.input.map(catalog.sensor))
    print(f"[{cfg.name}] B. good ranges", flush=True)
    ranges = good_ranges(table, cfg=cfg)
    print(f"[{cfg.name}] C. operating periods", flush=True)
    periods = period_summary(table, cfg=cfg)
    changes = change_effects(table, cfg=cfg)
    print(f"[{cfg.name}] D. feature importance and sensor priority", flush=True)
    rankings, shap_tables, importance_checks = [], [], {}
    for target in cfg.range_variables:
        variables = importance.candidates(target, cfg.range_variables, cfg.setting_names, TARGET_COMPONENTS)
        # A constant signal (pilot feed sugar, 20 g/L) carries no ranking information.
        variables = [v for v in variables if v in table and table[v].nunique() > 1]
        ranking, shap_frame, used, check = importance.feature_importance(table, target, variables, block_indices)
        rankings.append(ranking)
        shap_tables.append(shap_frame.assign(target=target))
        importance_checks[target] = {**check, "variables": variables}
        importance.importance_plot(ranking, check, ranges, target, TARGET_COLORS[target], folder, save, style, INK, GREY, online, cfg.name)
        importance.shap_beeswarm(shap_frame, used, target, folder, save, online, cfg.name)
    rankings = pd.concat(rankings, ignore_index=True)
    rankings = with_sensor(rankings, "variable", after="variable", online=cfg.online)
    priority = importance.sensor_priority(rankings, ranges, online)
    importance.priority_plot(priority, folder, save, style, INK, cfg.name)
    for name, frame in {
        "measurement_inventory": inventory,
        "daily_measurements": table,
        "soft_sensor_scores": scores,
        "soft_sensor_predictions": predictions,
        "soft_sensor_drivers": drivers,
        "good_ranges": ranges,
        "operating_periods": periods,
        "operating_change_effects": changes,
        "feature_importance": rankings,
        "feature_importance_shap_values": pd.concat(shap_tables, ignore_index=True),
        "sensor_priority": priority,
    }.items():
        frame.to_csv(folder / f"{name}.csv", index=False)
    soft_sensor_plots(scores, predictions, folder, cfg)
    good_range_plots(table, ranges, folder, cfg)
    operating_plots(table, periods, changes, folder, cfg)
    first, second = stage_datasets(source, cfg, exclude_flagged)
    provenance = {
        "scale": cfg.key,
        "scale_name": cfg.name,
        "working_volumes_L": {"stage 1": cfg.volumes_L[0], "stage 2": cfg.volumes_L[1],
                              "derivation": "production rate (L/d) / production rate (L/L/d), constant on every day"},
        "run_used": "the only run" if cfg.run == "only" else "the last (official) run after the failed start",
        "days": [float(table.day.min()), float(table.day.max())],
        "notes": cfg.notes,
        "header_corrections": {first.sheet: first.frame.attrs.get("header_corrections", []),
                               second.sheet: second.frame.attrs.get("header_corrections", [])},
        "source": str(source.resolve()),
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "sheets": list(sheets),
        "exclude_flagged_labels": exclude_flagged,
        "variables": sources.to_dict("records"),
        "operating_periods": [
            {"name": n, "first_day": s, "last_day": e} for n, s, e, _ in cfg.periods
        ],
        "period_remark_checks": checks,
        "monitoring_dataset": {
            "files": ["sensor_dataset.csv", "sensor_dataset.xlsx", "sensor_dataset_dictionary.csv"],
            "values": "lab assays filled by pandas linear interpolate() (example paper, section 2.1); "
                      "online sensors and production never interpolated; leading days before the first assay stay empty",
            "signals": len(dictionary),
        },
        "sensor_catalog": {v: catalog.sensor(v) for v in dictionary.variable},
        "soft_sensor": {
            "inputs": cfg.online + cfg.setting_names,
            "models": {"Ridge": "alpha 3", "RF": "200 trees, depth 3, leaf 3"},
            "chronological_split_day": cfg.split_day,
            "baseline": "previous real lab result carried forward",
        },
        "good_ranges": {
            "high_production": "top quartile of observed production",
            "within_period": "Spearman on values minus each operating period's mean",
            "interval": "95 % moving-block bootstrap, block 3, inside periods, 1000 repeats, seed 42",
        },
        "feature_importance": {
            "days": "all days with a measured target; inputs filled by pandas linear interpolate() "
                    "(default forward direction) as in the example paper, section 2.1; "
                    "days before the first lab assay and remark-flagged targets dropped",
            "missing_value_source": "Wang et al., Int. J. Hydrogen Energy 68 (2024) 388-397",
            "sensitivity": "rank_measured_only: same composite ranking on the measured-only days",
            "gra": "Deng, xi 0.5, min-max; variables with negative Spearman mirrored first",
            "gra_sensitivity": "paper-style min-max + mean division, not mirrored (gra_rank_paper_style)",
            "shap": f"TreeSHAP of RandomForest {importance.FOREST}",
            "composite": "mean of GRA grade / max and mean |SHAP| / max; rate = composite / sum",
            "stability": f"{importance.REPEATS} block-bootstrap resamples inside periods; top-{importance.TOP} share",
            "excluded": {"settings": cfg.setting_names, "constant": [v for v in table.columns if v not in ("day", "Period") and table[v].nunique() <= 1], "production_components": {k: sorted(v) for k, v in TARGET_COMPONENTS.items()},
                         "mirrors_of_components": {k: sorted(v) for k, v in importance.MIRRORS.items()}},
            "checks": importance_checks,
            "sensor_map": importance.SENSORS,
            "priority_rule": "1: lab-only sensor with a top-3 variable that holds within periods; "
                             "2: online sensor with the same; 3: top-3 but trend only; 4: other",
        },
    }
    (folder / "provenance.json").write_text(json.dumps(provenance, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"cfg": cfg, "table": table, "scores": scores, "ranges": ranges, "periods": periods,
            "changes": changes, "importance": rankings, "priority": priority,
            "checks": importance_checks}


def run(data=None, output="results/sensor_design", exclude_flagged=True):
    """Every scale in the workbook, then the lab-vs-pilot comparison."""
    source = resolve_workbook(data)
    folder = Path(output)
    results = {}
    for cfg in available_scales(source):
        results[cfg.key] = run_scale(source, folder / cfg.key, cfg, exclude_flagged)
    if {"lab_scale", "pilot_scale"} <= set(results):
        from .scale_comparison import compare_scales

        print("Lab vs pilot comparison", flush=True)
        compare_scales(results["lab_scale"], results["pilot_scale"], folder / "scale_comparison")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data")
    parser.add_argument("--output", default="results/sensor_design", help="One subfolder per scale plus scale_comparison/")
    parser.add_argument("--keep-flagged-labels", action="store_true")
    args = parser.parse_args()
    run(args.data, args.output, not args.keep_flagged_labels)


if __name__ == "__main__":
    main()
