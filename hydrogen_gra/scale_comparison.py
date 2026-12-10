"""Lab scale vs pilot scale: what differs in design, operation, measured
values and in what the sensor-design analysis concludes.

Written by sensor_design.run() to results/sensor_design/scale_comparison/.
All comparisons are descriptive: one run per scale, different feeds and
durations, so a difference is not attributable to scale alone.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from . import sensor_catalog as catalog

# Validated pair (dataviz validator, light surface): CVD ΔE 27, normal ΔE 34.
LAB_COLOR, PILOT_COLOR = "#00b894", "#6a4ce2"
GREY, INK, GRID = "#8a8a8a", "#222222", "#e4e4e4"
# Signals compared in the charts (units are per reactor volume or %, so they
# are comparable across scales; L/d rates are not).
KEY_SIGNALS = [
    "HPR", "MPR", "S1 H₂ content", "S2 CH₄ content",
    "S1 pH", "S2 pH", "S1 ORP", "S2 ORP",
    "S1 Inlet COD", "S1 Outlet COD", "S1 COD removal", "S2 COD removal",
    "S1 Inlet sugar", "S1 Outlet sugar", "S1 Sugar removal", "S2 Sugar removal",
]
LINKS = [
    ("S1 Outlet COD", "S2 COD removal"),
    ("S1 Outlet sugar", "S2 Sugar removal"),
    ("HPR", "MPR"),
    ("S1 COD removal", "HPR"),
]
# Stage-2 inlet COD/sugar in the workbook equal stage-1 outlet values, so
# S2 removal = 100 (1 - S2 outlet / S1 outlet) contains the stage-1 value.
SHARED = {
    ("S1 Outlet COD", "S2 COD removal"): "y is computed from x (S2 inlet COD = S1 outlet COD)",
    ("S1 Outlet sugar", "S2 Sugar removal"): "y is computed from x (S2 inlet sugar = S1 outlet sugar)",
    ("S1 COD removal", "HPR"): None,
    ("HPR", "MPR"): None,
}


def _style(ax):
    ax.grid(color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GREY)
    ax.tick_params(colors=INK, labelsize=8)


def _save(fig, folder, name):
    fig.savefig(folder / f"{name}.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def _unit(variable):
    from .sensor_design import unit

    return unit(variable)


def signal_comparison(lab, pilot):
    """Per signal: availability and distribution at each scale."""
    signals = list(dict.fromkeys([*lab.columns, *pilot.columns]))
    rows = []
    for name in [s for s in signals if s not in ("day", "Period")]:
        row = {"variable": name, "unit": _unit(name), "sensor": catalog.sensor(name)}
        for key, table in (("lab", lab), ("pilot", pilot)):
            values = table[name].dropna() if name in table else pd.Series(dtype=float)
            row[f"{key}_days"] = int(len(values))
            for stat, value in [
                ("median", values.median()), ("q1", values.quantile(0.25)),
                ("q3", values.quantile(0.75)), ("min", values.min()), ("max", values.max()),
            ]:
                row[f"{key}_{stat}"] = float(value) if len(values) else np.nan
        # Same run age as the pilot (start-up phase of both runs).
        early = lab.loc[lab.day <= pilot.day.max(), name].dropna() if name in lab else pd.Series(dtype=float)
        row["lab_first_days_median"] = float(early.median()) if len(early) else np.nan
        row["lab_first_days_n"] = int(len(early))
        both = row["lab_days"] and row["pilot_days"]
        row["available"] = "both" if both else ("lab only" if row["lab_days"] else "pilot only")
        if both:
            p = pilot[name].dropna()
            row["pilot_median_minus_lab_median"] = row["pilot_median"] - row["lab_median"]
            row["pilot_median_minus_lab_first_days_median"] = row["pilot_median"] - row["lab_first_days_median"]
            row["pilot_share_inside_lab_range"] = float(p.between(row["lab_min"], row["lab_max"]).mean())
        rows.append(row)
    return pd.DataFrame(rows)


def design_table(lab_result, pilot_result):
    """Reactor and operation facts per scale, from the configurations and data."""
    rows = []
    for result in (lab_result, pilot_result):
        cfg, t = result["cfg"], result["table"]
        assay = t["S1 Outlet COD"].notna()
        rows.append({
            "scale": cfg.name,
            "stage-1 working volume (L)": cfg.volumes_L[0],
            "stage-2 working volume (L)": cfg.volumes_L[1],
            "stage-2 / stage-1 volume": cfg.volumes_L[1] / cfg.volumes_L[0],
            "analysed days": f"{int(t.day.min())}–{int(t.day.max())} ({len(t)} days)",
            "lab-assay days": int(assay.sum()),
            "median days between assays": float(np.median(np.diff(t.day[assay]))),
            "feed sugar (g/L)": f"{t['S1 Inlet sugar'].min():.1f}–{t['S1 Inlet sugar'].max():.1f}",
            "feed COD (g/L)": f"{t['S1 Inlet COD'].min():.1f}–{t['S1 Inlet COD'].max():.1f}",
            "settings changed": "; ".join(c[0] for c in cfg.changes),
            "operating periods": len(cfg.periods),
            "signals only at this scale": None,  # filled below
            "S1 temperature (°C)": f"{t['S1 Temperature'].mean():.1f}" if "S1 Temperature" in t else "not recorded",
            "VSS": "every assay day" if "S1 VSS" in t else "not recorded",
        })
    lab_t, pilot_t = lab_result["table"], pilot_result["table"]
    skip = {"day", "Period"}
    rows[0]["signals only at this scale"] = ", ".join(c for c in lab_t if c not in pilot_t and c not in skip)
    rows[1]["signals only at this scale"] = ", ".join(c for c in pilot_t if c not in lab_t and c not in skip)
    return pd.DataFrame(rows).set_index("scale").T.reset_index().rename(columns={"index": "item"})


def cross_stage_links(lab, pilot):
    rows = []
    for key, table in (("lab", lab), ("pilot", pilot)):
        for a, b in LINKS:
            data = table[["day", a, b]].dropna().sort_values("day")
            change = data[[a, b]].diff().dropna()  # between consecutive measured days
            rows.append({
                "scale": key, "x": a, "y": b, "n": len(data),
                "pearson_r": float(data[a].corr(data[b])) if len(data) > 2 else np.nan,
                "spearman_rho": float(data[a].corr(data[b], method="spearman")) if len(data) > 2 else np.nan,
                "change_pearson_r": float(change[a].corr(change[b])) if len(change) > 2 else np.nan,
                "shared_measurement": SHARED.get((a, b)) or "",
            })
    return pd.DataFrame(rows)


def importance_comparison(lab_rank, pilot_rank):
    """Rank of every signal ranked at both scales, per target."""
    cols = ["target", "variable", "rank", "importance_rate_percent", "gra_rank", "shap_rank"]
    merged = lab_rank[cols].merge(pilot_rank[cols], on=["target", "variable"], how="outer",
                                  suffixes=("_lab", "_pilot"))
    merged.insert(2, "sensor", merged.variable.map(catalog.sensor))
    out = []
    for target, part in merged.groupby("target", sort=False):
        both = part.dropna(subset=["rank_lab", "rank_pilot"]).copy()
        # Re-rank inside the shared signals so the two orders are comparable.
        part = part.copy()
        part["shared_rank_lab"] = both.rank_lab.rank().reindex(part.index)
        part["shared_rank_pilot"] = both.rank_pilot.rank().reindex(part.index)
        rho = both.rank_lab.corr(both.rank_pilot, method="spearman") if len(both) > 2 else np.nan
        part["shared_signals_rank_agreement_spearman"] = rho
        out.append(part)
    return pd.concat(out, ignore_index=True)


def association_comparison(lab_ranges, pilot_ranges):
    cols = ["target", "variable", "overall_spearman", "within_period_spearman",
            "within_period_ci_lower", "within_period_ci_upper", "evidence"]
    merged = lab_ranges[cols].merge(pilot_ranges[cols], on=["target", "variable"], how="inner",
                                    suffixes=("_lab", "_pilot"))
    holds = ("Candidate", "Holds within periods")

    def verdict(r):
        lab_ok = str(r.evidence_lab).startswith(holds)
        pilot_ok = str(r.evidence_pilot).startswith(holds)
        same = np.sign(r.within_period_spearman_lab) == np.sign(r.within_period_spearman_pilot)
        if lab_ok and pilot_ok:
            return "holds at both scales, same direction" if same else "holds at both scales, opposite direction"
        if lab_ok or pilot_ok:
            return "holds at lab scale only" if lab_ok else "holds at pilot scale only"
        return "holds at neither scale"

    merged["replication"] = merged.apply(verdict, axis=1)
    merged.insert(2, "sensor", merged.variable.map(catalog.sensor))
    return merged


def priority_comparison(lab_priority, pilot_priority):
    cols = ["sensor", "currently", "best_variable", "best_target", "best_rank", "priority"]
    return lab_priority[cols].merge(pilot_priority[cols], on="sensor", how="outer",
                                    suffixes=("_lab", "_pilot"))


def soft_sensor_comparison(lab_scores, pilot_scores):
    rows = []
    for key, scores in (("lab", lab_scores), ("pilot", pilot_scores)):
        s = scores[scores.inputs.eq("online + settings") & scores.method.ne("Carry-forward")]
        best = s.sort_values("MAE").groupby(["assay", "test"], sort=False).head(1)
        for r in best.itertuples():
            rows.append({"scale": key, "assay": r.assay, "test": r.test, "best_method": r.method,
                         "MAE_vs_carry_forward": r.MAE_vs_carry_forward, "n": r.n})
    out = pd.DataFrame(rows)
    wide = out.pivot_table(index=["assay", "test"], columns="scale",
                           values=["MAE_vs_carry_forward", "n", "best_method"], aggfunc="first")
    wide.columns = [f"{value}_{scale}" for value, scale in wide.columns]
    return wide.reset_index()


# ------------------------------------------------------------------ charts
def signals_plot(lab, pilot, folder):
    names = [s for s in KEY_SIGNALS if s in lab and s in pilot]
    cols = 4
    rows_n = int(np.ceil(len(names) / cols))
    fig, axes = plt.subplots(rows_n, cols, figsize=(12, 2.6 * rows_n))
    axes = np.atleast_1d(axes).ravel()
    rng = np.random.default_rng(0)
    for ax, name in zip(axes, names):
        data = [lab[name].dropna().to_numpy(), pilot[name].dropna().to_numpy()]
        box = ax.boxplot(data, widths=0.5, patch_artist=True, showfliers=False,
                         medianprops={"color": INK, "lw": 1.5}, whiskerprops={"color": GREY},
                         capprops={"color": GREY})
        for patch, color in zip(box["boxes"], (LAB_COLOR, PILOT_COLOR)):
            patch.set(facecolor=color, alpha=0.25, edgecolor=color)
        for i, (values, color) in enumerate(zip(data, (LAB_COLOR, PILOT_COLOR)), start=1):
            ax.scatter(i + rng.uniform(-0.12, 0.12, len(values)), values, s=9, color=color,
                       lw=0, alpha=0.8)
        u = _unit(name)
        ax.set_title(f"{name}{f' ({u})' if u else ''}\n[{catalog.tag(name)}]", fontsize=8, color=INK)
        ax.set_xticks([1, 2])
        ax.set_xticklabels([f"Lab\nn={len(data[0])}", f"Pilot\nn={len(data[1])}"], fontsize=7.5)
        _style(ax)
    for ax in axes[len(names):]:
        ax.axis("off")
    fig.legend(handles=[Line2D([], [], marker="o", ls="", color=LAB_COLOR, label="Lab scale (2 L + 2 L), days 0–80"),
                        Line2D([], [], marker="o", ls="", color=PILOT_COLOR, label="Pilot scale (60 L + 550 L), days 0–28")],
               loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.02), fontsize=9)
    fig.suptitle("Lab scale vs pilot scale: distribution of each sensor signal over the run\n"
                 "Box = middle half, line = median, dots = measured days (lab assays: measured days only)",
                 fontsize=11, color=INK)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    _save(fig, folder, "scale_signal_comparison")


def timeline_plot(lab, pilot, folder):
    fig, axes = plt.subplots(2, 1, figsize=(11, 6.2), sharex=True)
    for ax, target, title in zip(axes, ("HPR", "MPR"), ("Hydrogen production rate, stage 1", "Methane production rate, stage 2")):
        ax.plot(lab.day, lab[target], "-o", ms=3, lw=1.5, color=LAB_COLOR, label="Lab scale (2 L + 2 L)")
        ax.plot(pilot.day, pilot[target], "-s", ms=3, lw=1.5, color=PILOT_COLOR, label="Pilot scale (60 L + 550 L)")
        ax.set_ylabel(f"{target} (L/L/d)\n[{catalog.tag(target)}]", fontsize=9)
        ax.set_title(title, fontsize=10, color=INK, loc="left")
        _style(ax)
    axes[0].legend(fontsize=8, frameon=False, loc="upper right")
    axes[1].set_xlabel("Cultivation day (pilot: days since the official start)")
    fig.suptitle("Production per litre of reactor at each scale\n"
                 "Different feeds, durations and operating events: compare levels, not day-by-day values",
                 fontsize=11, color=INK)
    fig.tight_layout()
    _save(fig, folder, "scale_production_timeline")


def importance_plot(comparison, folder):
    targets = list(comparison.target.unique())
    fig, axes = plt.subplots(1, len(targets), figsize=(12, 5.2))
    for ax, target in zip(np.atleast_1d(axes), targets):
        part = comparison[comparison.target.eq(target)].dropna(subset=["shared_rank_lab", "shared_rank_pilot"])
        n = int(part.shared_rank_lab.max())
        for r in part.itertuples():
            ax.plot([0, 1], [r.shared_rank_lab, r.shared_rank_pilot], color=GREY, lw=1, zorder=1)
            ax.scatter([0], [r.shared_rank_lab], s=50, color=LAB_COLOR, edgecolor="white", lw=1.5, zorder=2)
            ax.scatter([1], [r.shared_rank_pilot], s=50, color=PILOT_COLOR, edgecolor="white", lw=1.5, zorder=2)
            ax.text(-0.06, r.shared_rank_lab, f"#{int(r.shared_rank_lab)}  {r.variable}  [{catalog.tag(r.variable)}]",
                    ha="right", va="center", fontsize=7.5, color=INK)
            ax.text(1.06, r.shared_rank_pilot, f"#{int(r.shared_rank_pilot)}  {r.variable}", ha="left",
                    va="center", fontsize=7.5, color=INK)
        rho = part.shared_signals_rank_agreement_spearman.iloc[0]
        ax.set_xlim(-1.6, 1.8)
        ax.set_ylim(n + 0.6, 0.4)
        ax.set_xticks([0, 1])
        ax.set_xticklabels(["Lab rank", "Pilot rank"], fontsize=9)
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
        ax.set_title(f"{target}: rank agreement ρ = {rho:+.2f} ({len(part)} shared signals)", fontsize=10, color=INK)
        _style(ax)
        ax.grid(False)
    fig.suptitle("Does the sensor-signal importance ranking (GRA + SHAP, part D) carry over from lab to pilot?\n"
                 "Ranks recomputed among the signals measured at both scales; 1 = most important",
                 fontsize=11, color=INK)
    fig.tight_layout()
    _save(fig, folder, "scale_importance_comparison")


def compare_scales(lab_result, pilot_result, folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    lab, pilot = lab_result["table"], pilot_result["table"]
    tables = {
        "scale_design": design_table(lab_result, pilot_result),
        "scale_signal_comparison": signal_comparison(lab, pilot),
        "scale_cross_stage_links": cross_stage_links(lab, pilot),
        "scale_importance_comparison": importance_comparison(lab_result["importance"], pilot_result["importance"]),
        "scale_association_comparison": association_comparison(lab_result["ranges"], pilot_result["ranges"]),
        "scale_sensor_priority": priority_comparison(lab_result["priority"], pilot_result["priority"]),
        "scale_soft_sensor_comparison": soft_sensor_comparison(lab_result["scores"], pilot_result["scores"]),
    }
    for name, table in tables.items():
        table.to_csv(folder / f"{name}.csv", index=False, encoding="utf-8-sig")
    signals_plot(lab, pilot, folder)
    timeline_plot(lab, pilot, folder)
    importance_plot(tables["scale_importance_comparison"], folder)
    return tables
