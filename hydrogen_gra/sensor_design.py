"""Sensor and operating-range analysis for designing the next two-stage run.

Run: python -m hydrogen_gra.sensor_design [--data WORKBOOK]

Three questions, all from measured values only (no interpolation):
  A. Which lab assays could an online soft sensor replace?  (soft_sensor_*)
  B. Which values of each variable go with high Hydrogen / Methane production,
     and does that still hold inside one operating condition?  (good_range_*)
  C. What happened to production when the operators changed a setting?
     (operating_*)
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

from .data import load_stage_groups, resolve_workbook
from .coupled_data import raw_measurements

# Validated categorical palette (light surface): stage 2 / MPR, stage 1 / HPR, third.
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
GREY, INK, GRID = "#8a8a8a", "#222222", "#e4e4e4"
TARGET_COLORS = {"HPR": ORANGE, "MPR": BLUE}
TARGET_NAMES = {
    "HPR": "Hydrogen production rate (stage 1)",
    "MPR": "Methane production rate (stage 2)",
}

# Source columns by header text, so column letters may move.
STAGE1 = {
    "S1 pH": "pH",
    "S1 ORP": "ORP (mV)",
    "S1 H₂ content": ("H2 conetnt (%)", "H2 content (%)"),
    "S1 CO₂ content": ("CO2 conetnt (%)", "CO2 content (%)"),
    "S1 Biogas rate": "biogas production rate (L/d)",
    "HPR": "Hydrogen production rate (L/L/d)",
    "S1 Inlet sugar": "In total sugar (g/L)",
    "S1 Outlet sugar": "Out total sugar (g/L)",
    "S1 Sugar removal": "Total sugar removal (%)",
    "S1 Inlet COD": "In COD (g/L)",
    "S1 Outlet COD": "Out COD (g/L)",
    "S1 COD removal": "Total COD (%)",
}
STAGE2 = {
    "S2 pH": "pH",
    "S2 ORP": "ORP (mV)",
    "S2 CH₄ content": ("CH4 content (%)", "CH4 conetnt (%)"),
    "S2 H₂ content": ("H2 content (%)", "H2 conetnt (%)"),
    "S2 CO₂ content": ("CO2 content (%)", "CO2 conetnt (%)"),
    "S2 N₂ content": "Nitrogen concentration (%)",
    "S2 Biogas rate": "biogas production rate (L/d)",
    "MPR": "Methane production rate (L/L/d)",
    "S2 HRT": "HRT(hr)",
    "S2 Outlet sugar": "Out total sugar (g/L)",
    "S2 Sugar removal": "Total sugar removal (%)",
    "S2 Outlet COD": "Out COD (g/L)",
    "S2 COD removal": "Total COD (%)",
}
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
}

# Operating periods from the workbook remarks (stage-1 cultivation days).
# Verified against the remark text at run time; see check_periods().
SHORT = {
    "Start-up, 0 % molasses": "0 %",
    "S2 HRT 144 h": "HRT\n144 h",
    "20 % molasses": "20 %",
    "40 % molasses": "40 %",
    "60 % molasses, S1 pH ≈ 6": "60 %\npH 6",
    "Feed-line fault": "fault",
    "60 % molasses, S1 pH 5.5": "60 %\npH 5.5",
}
PERIODS = [
    ("Start-up, 0 % molasses", 0, 12, None),
    ("S2 HRT 144 h", 13, 19, (2, 13, "減緩HRT")),
    ("20 % molasses", 20, 36, (2, 20, "恢復HRT")),
    ("40 % molasses", 37, 50, (1, 37, "40%糖蜜")),
    ("60 % molasses, S1 pH ≈ 6", 51, 65, (1, 51, "60%糖蜜")),
    ("Feed-line fault", 66, 68, (1, 67, "更換進料管線")),
    ("60 % molasses, S1 pH 5.5", 69, 80, (1, 69, "pH改5.5")),
]
MOLASSES = [(0, 0), (15, 20), (37, 40), (51, 60)]  # (first stage-1 day, % molasses)
CHANGES = [
    ("S2 HRT 60 → 144 h", 13, ["MPR"]),
    ("S2 HRT 144 → 64 h", 20, ["MPR"]),
    ("Molasses 20 → 40 %", 37, ["HPR", "MPR"]),
    ("Molasses 40 → 60 %", 51, ["HPR", "MPR"]),
    ("Feed-line fault", 66, ["HPR", "MPR"]),
    ("S1 pH 6 → 5.5", 69, ["HPR", "MPR"]),
]

ONLINE = [
    "S1 pH",
    "S1 ORP",
    "S1 H₂ content",
    "S1 CO₂ content",
    "S1 Biogas rate",
    "HPR",
    "S2 pH",
    "S2 ORP",
    "S2 CH₄ content",
    "S2 H₂ content",
    "S2 CO₂ content",
    "S2 N₂ content",
    "S2 Biogas rate",
    "MPR",
]
SETTINGS = ["Molasses", "S2 HRT"]
ASSAYS = [
    "S1 Outlet sugar",
    "S1 Sugar removal",
    "S1 Outlet COD",
    "S1 COD removal",
    "S2 Outlet COD",
    "S2 COD removal",
]
RANGE_VARIABLES = {
    "HPR": [
        "S1 pH",
        "S1 ORP",
        "S1 H₂ content",
        "S1 CO₂ content",
        "S1 Sugar removal",
        "S1 COD removal",
        "S1 Outlet sugar",
        "S1 Outlet COD",
        "S1 Inlet sugar",
        "S1 Inlet COD",
        "Molasses",
    ],
    "MPR": [
        "S2 pH",
        "S2 ORP",
        "S2 CH₄ content",
        "S2 CO₂ content",
        "S2 COD removal",
        "S2 Sugar removal",
        "S2 Outlet COD",
        "S2 HRT",
        "S1 Outlet COD",
        "S1 Outlet sugar",
        "S1 pH",
        "HPR",
        "Molasses",
    ],
}
# Production is computed from the biogas meter and gas content, so these are
# components of the target rather than independent explanations of it.
TARGET_COMPONENTS = {"HPR": {"S1 H₂ content"}, "MPR": {"S2 CH₄ content"}}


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
    """(day, text) for every non-empty text cell below the header rows."""
    sheet = openpyxl.load_workbook(path, data_only=True)[sheet_name]
    found = []
    for row in range(3, sheet.max_row + 1):
        texts = [
            str(c.value).strip()
            for c in sheet[row]
            if isinstance(c.value, str) and c.value.strip() not in ("", "-")
        ]
        day = sheet.cell(row, 1).value
        if texts and isinstance(day, (int, float)):
            found.extend((float(day), text) for text in texts)
    return found


def daily_table(path, exclude_flagged=True):
    """One row per cultivation day with stage-1 and stage-2 measured values."""
    stages = {d.stage: d for d in load_stage_groups(path, exclude_flagged)}
    first, second = stages[1], stages[2]
    raw1 = raw_measurements(path, first)
    raw2 = raw_measurements(path, second)
    if raw1.run_id.nunique() != 1 or raw2.run_id.nunique() != 1:
        raise ValueError("Sensor-design analysis expects one reactor run")
    table = pd.DataFrame({"day": raw1.cultivation_day.to_numpy()})
    sources = []
    for raw, mapping, data in [(raw1, STAGE1, first), (raw2, STAGE2, second)]:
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
        flagged = [
            r["cultivation_day"] for r in data.frame.attrs.get("flagged_label_rows", [])
        ]
        if exclude_flagged and flagged:
            prefix = "S1" if data.stage == 1 else "S2"
            target = "HPR" if data.stage == 1 else "MPR"
            for column in [target, f"{prefix} Biogas rate"]:
                if column in table:
                    table.loc[table.day.isin(flagged), column] = np.nan
    table["Molasses"] = 0.0
    for start, share in MOLASSES:
        table.loc[table.day >= start, "Molasses"] = share
    table["Period"] = ""
    for name, start, end, _ in PERIODS:
        table.loc[table.day.between(start, end), "Period"] = name
    sources.append(
        {
            "variable": "Molasses",
            "sheet": first.sheet,
            "source_column": "Remarks (20%/40%/60%糖蜜)",
        }
    )
    return table, pd.DataFrame(sources), (first.sheet, second.sheet)


def check_periods(path, sheets):
    """Confirm each period boundary is backed by its remark on that day."""
    notes = {1: remarks(path, sheets[0]), 2: remarks(path, sheets[1])}
    checks = []
    for name, start, _, evidence in PERIODS:
        if evidence is None:
            continue
        stage, day, text = evidence
        hit = any(d == day and text in t for d, t in notes[stage])
        checks.append(
            {"period": name, "stage": stage, "day": day, "remark": text, "found": hit}
        )
    for start, share in MOLASSES[1:]:
        hit = any(d == start and f"{share}%糖蜜" in t for d, t in notes[1])
        checks.append(
            {
                "period": f"{share} % molasses",
                "stage": 1,
                "day": start,
                "remark": f"{share}%糖蜜",
                "found": hit,
            }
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


def soft_sensor(table, split_day=65, inputs=None):
    """Estimate each lab assay from same-day online sensors and settings.

    Two tests, both against carrying the previous lab result forward:
      leave_one_period_out - calibrate on the other operating periods
      chronological        - calibrate on days <= split_day, test the later regime
    """
    inputs = ONLINE + SETTINGS if inputs is None else inputs
    records, predictions, drivers = [], [], []
    for assay in ASSAYS:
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


def soft_sensor_plots(scores, predictions, folder):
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
        ["Unseen operating period", "Days after 65 (new regime)"],
    ):
        subset = best[best.test.eq(test)].set_index("assay").reindex(ASSAYS)
        y = np.arange(len(ASSAYS))
        ratio = subset.MAE_vs_carry_forward.to_numpy()
        ax.barh(y, ratio, color=[BLUE if r < 1 else ORANGE for r in ratio], height=0.6)
        ax.axvline(1, color=INK, lw=1, ls="--")
        for yi, r, m in zip(y, ratio, subset.method):
            ax.text(r + 0.03, yi, f"{r:.2f} ({m})", va="center", fontsize=8, color=INK)
        ax.set_yticks(y)
        ax.set_yticklabels(ASSAYS)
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
        "Soft sensor: estimating lab assays from online sensors\n"
        "Best of Ridge / Random Forest; dashed line = carry the previous lab result forward",
        fontsize=11,
        color=INK,
    )
    fig.tight_layout()
    save(fig, folder, "soft_sensor_performance")
    for assay in ASSAYS:
        rows = predictions[predictions.assay.eq(assay)]
        method = best[(best.assay == assay) & (best.test == "leave_one_period_out")].method.iloc[0]
        fig, ax = plt.subplots(figsize=(10, 4))
        shade_periods(ax)
        ax.plot(rows.day, rows.measured, "o-", color=INK, ms=4, lw=1, label="Lab assay")
        ax.plot(
            rows.day,
            rows[f"{method}_leave_one_period_out"],
            "s-",
            color=BLUE,
            ms=4,
            lw=1.5,
            label=f"Soft sensor ({method}, period left out)",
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
        ax.set_title(f"Soft-sensor estimate of {assay}", fontsize=11, color=INK)
        style(ax)
        ax.legend(fontsize=8, frameon=False, loc="best")
        save(fig, folder, "soft_sensor_" + slug(assay))


def slug(text):
    text = text.replace("₂", "2").replace("₄", "4")
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def shade_periods(ax):
    for i, (name, start, end, _) in enumerate(PERIODS):
        if i % 2:
            ax.axvspan(start - 0.5, end + 0.5, color="#f2f2f2", lw=0)


# ---------------------------------------------------------------- B. good ranges
def _spearman(x, y):
    valid = np.isfinite(x) & np.isfinite(y)
    if valid.sum() < 6 or np.ptp(x[valid]) == 0 or np.ptp(y[valid]) == 0:
        return np.nan
    return float(pd.Series(x[valid]).corr(pd.Series(y[valid]), method="spearman"))


def good_ranges(table, repeats=1000, seed=42):
    """Per target and variable: range on high-production days and whether the
    association survives inside operating periods."""
    rng = np.random.default_rng(seed)
    rows = []
    for target, variables in RANGE_VARIABLES.items():
        for variable in variables:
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
            within = _spearman(xw, yw) if data[variable].name not in SETTINGS else np.nan
            groups = [np.flatnonzero(data.Period.eq(p).to_numpy()) for p in data.Period.unique()]
            boot = []
            for _ in range(repeats):
                ids = block_indices(groups, rng)
                boot.append(_spearman(xw[ids], yw[ids]) if np.isfinite(within) else np.nan)
            lo, hi = (np.nanquantile(boot, [0.025, 0.975]) if np.isfinite(within) else (np.nan, np.nan))
            q1, q3 = np.quantile(x[high], [0.25, 0.75])
            # Top-quartile days in the evidence periods: are they all late days?
            late_share = float(np.mean(data.day.to_numpy()[high] > 50))
            if variable in SETTINGS:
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
                    "unit": unit(variable),
                    "observed_days": len(data),
                    "periods_with_variation": int(within_periods.sum()),
                    "high_production_threshold": float(np.quantile(y, 0.75)),
                    "high_days": int(high.sum()),
                    "high_days_after_day_50_share": late_share,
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


def good_range_plots(table, ranges, folder):
    for target in RANGE_VARIABLES:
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
        ax.set_yticklabels(order.variable)
        ax.set_xlim(-1, 1)
        ax.set_xlabel(f"Spearman correlation with {target} (same day)")
        ax.set_title(
            f"Which variables move with {TARGET_NAMES[target]}?\n"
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
            name = record.variable + (f" ({record.unit})" if record.unit else "")
            ax.set_xlabel(name, fontsize=9)
            ax.set_ylabel(target, fontsize=9)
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
            f"Observed values on high-production days: {TARGET_NAMES[target]}\n"
            "Shaded band is descriptive, not a verified optimum; panel title gives the evidence grade",
            fontsize=11,
            color=INK,
        )
        fig.tight_layout(rect=(0, 0.03, 1, 1))
        save(fig, folder, f"good_range_values_{target}")


# ---------------------------------------------------------- C. operating periods
def period_summary(table, repeats=1000, seed=42):
    rng = np.random.default_rng(seed)
    rows = []
    for name, start, end, _ in PERIODS:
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
                    "molasses_percent": float(days.Molasses.iloc[-1]),
                    "S1_pH_mean": float(days["S1 pH"].mean()),
                    "S2_HRT_h": float(days["S2 HRT"].median()),
                }
            )
    return pd.DataFrame(rows)


def change_effects(table, window=5, repeats=1000, seed=42):
    """Mean production in the `window` days after a change minus the days before."""
    rng = np.random.default_rng(seed)
    rows = []
    for name, day, targets in CHANGES:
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


def operating_plots(table, periods, changes, folder):
    fig, axes = plt.subplots(2, 1, figsize=(11, 6.5), sharex=True)
    for ax, target in zip(axes, ("HPR", "MPR")):
        shade_periods(ax)
        ax.plot(table.day, table[target], "o-", ms=3, lw=1.2, color=TARGET_COLORS[target])
        for record in periods[periods.target.eq(target)].itertuples():
            ax.hlines(record.mean, record.first_day - 0.5, record.last_day + 0.5, color=INK, lw=2)
        ax.set_ylabel(f"{target} (L/L/d)")
        ax.set_title(TARGET_NAMES[target], fontsize=10, color=INK, loc="left", pad=30)
        style(ax)
        for name, start, end, _ in PERIODS:
            ax.text((start + end) / 2, 1.01, SHORT[name], transform=ax.get_xaxis_transform(), ha="center", va="bottom", fontsize=7.5, color=INK)
    axes[1].set_xlabel("Cultivation day")
    fig.suptitle(
        "Production through the operating periods recorded in the workbook remarks\n"
        "Black bars = period mean; alternate periods shaded; labels = operating condition (molasses % in feed)",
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
        "Production change at each recorded operating change\n"
        "Dot = mean difference; bar = 95 % block-bootstrap interval",
        fontsize=11,
        color=INK,
    )
    fig.tight_layout()
    save(fig, folder, "operating_change_effects")


# --------------------------------------------------------------------- run
def run(data=None, output="results/sensor_design", exclude_flagged=True):
    source = resolve_workbook(data)
    folder = Path(output)
    folder.mkdir(parents=True, exist_ok=True)
    table, sources, sheets = daily_table(source, exclude_flagged)
    checks = check_periods(source, sheets)
    inventory = []
    for name in [c for c in table.columns if c not in ("day", "Period")]:
        kind = (
            "operating setting" if name in SETTINGS
            else "lab assay" if name in ASSAYS or "Inlet" in name or "Outlet" in name
            else "online measurement"
        )
        inventory.append(
            {
                "variable": name,
                "unit": unit(name),
                "type": kind,
                "measured_days": int(table[name].notna().sum()),
                "of_days": len(table),
            }
        )
    inventory = pd.DataFrame(inventory)
    print("A. soft sensor", flush=True)
    scores, predictions, drivers = soft_sensor(table)
    # Sensitivity: settings (molasses, HRT) leave their training range when a
    # whole period is held out, so repeat with online measurements only.
    online_scores, _, _ = soft_sensor(table, inputs=ONLINE)
    scores = pd.concat(
        [scores.assign(inputs="online + settings"), online_scores.assign(inputs="online only")],
        ignore_index=True,
    )
    print("B. good ranges", flush=True)
    ranges = good_ranges(table)
    print("C. operating periods", flush=True)
    periods = period_summary(table)
    changes = change_effects(table)
    for name, frame in {
        "measurement_inventory": inventory,
        "daily_measurements": table,
        "soft_sensor_scores": scores,
        "soft_sensor_predictions": predictions,
        "soft_sensor_drivers": drivers,
        "good_ranges": ranges,
        "operating_periods": periods,
        "operating_change_effects": changes,
    }.items():
        frame.to_csv(folder / f"{name}.csv", index=False)
    soft_sensor_plots(scores, predictions, folder)
    good_range_plots(table, ranges, folder)
    operating_plots(table, periods, changes, folder)
    provenance = {
        "source": str(source.resolve()),
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "sheets": list(sheets),
        "exclude_flagged_labels": exclude_flagged,
        "variables": sources.to_dict("records"),
        "operating_periods": [
            {"name": n, "first_day": s, "last_day": e} for n, s, e, _ in PERIODS
        ],
        "period_remark_checks": checks,
        "soft_sensor": {
            "inputs": ONLINE + SETTINGS,
            "models": {"Ridge": "alpha 3", "RF": "200 trees, depth 3, leaf 3"},
            "chronological_split_day": 65,
            "baseline": "previous real lab result carried forward",
        },
        "good_ranges": {
            "high_production": "top quartile of observed production",
            "within_period": "Spearman on values minus each operating period's mean",
            "interval": "95 % moving-block bootstrap, block 3, inside periods, 1000 repeats, seed 42",
        },
    }
    (folder / "provenance.json").write_text(json.dumps(provenance, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"scores": scores, "ranges": ranges, "periods": periods, "changes": changes}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data")
    parser.add_argument("--output", default="results/sensor_design")
    parser.add_argument("--keep-flagged-labels", action="store_true")
    args = parser.parse_args()
    run(args.data, args.output, not args.keep_flagged_labels)


if __name__ == "__main__":
    main()
