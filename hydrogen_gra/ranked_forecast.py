"""Forecast each stage's output 1 and 2 days ahead from its top-ranked features,
and find which past day carries the signal.

For every scale and stage (stage 1 → HPR, stage 2 → MPR):

1. Inputs       the TOP highest-ranked features of that stage by mean |SHAP|
                (feature_table.csv of the feature-analysis step, the Q1
                ranking) on day t, t−1, t−2 and t−3, and
                the stage's own output on day t, t−1, t−2 (the AR terms).
                The days come from the project's preprocessing step
                (preprocessing.interpolate_features, the same missing-value
                handling as every other step); this module fills nothing.
2. Lagged r     r between each input on day t − k and the output on day t + H
                (gap = H + k = 1…5 days), over the whole run and within
                operating periods (period means removed; pairs in one period).
3. Forecasts    rolling origin: at the end of each day t from day START on,
                every model is refitted on the days whose target is known and
                forecasts the output on day t + H, H = 1, 2. Each model
                predicts the change output(t + H) − output(t) and adds it to
                today's output, so Ridge (α = 10, standardised inputs) shrinks
                towards 'output stays the same' (persistence), not towards the
                run mean, and a positive skill is what the inputs add to it. Skill = 1 − MSE / MSE(persistence), with a
                95 % moving-block bootstrap interval (3-day blocks).
                Input sets:
                  Persistence            output(t + H) = output(t)
                  AR                     own output t, t−1, t−2
                  Features t…t−3         top features, four days, no AR
                  AR + day t, AR + day t−1, AR + day t−2, AR + day t−3
                                         one day of the top features at a time
                  AR + days t…t−1, t…t−2, t…t−3
                                         a growing window
4. Ablation     from the full set (AR + days t…t−3), drop one day of the top
                features, or the AR terms, and record the change in skill.
5. Weights      the full set refitted on all days: standardised Ridge
                coefficient of each feature on each day.
6. Check        the same forecasts with the GRA top features
                (ranking_comparison.csv).
"""

from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .data import load_stage_groups, scale_key
from .names import chart_feature_name
from .preprocessing import interpolate_features
from .sensor_scales import SCALES

TOP = 5
LAGS = (0, 1, 2, 3)
AR_LAGS = (0, 1, 2)
HORIZONS = (1, 2)
START = {"lab_scale": 30, "pilot_scale": 12}
BLOCK = 3
BOOTSTRAP = 1000
ALPHA = 10.0
OUTPUT = {1: "HPR", 2: "MPR"}
STAGE_FOLDER = {1: "1st_stage", 2: "2nd_stage"}


def day_label(k):
    return "t" if k == 0 else f"t−{k}"


def ranked_features(dataset, ranking_folder, top=TOP, method="SHAP"):
    """Top-ranked feature columns of a stage from the feature-analysis step:
    SHAP (mean |SHAP|, feature_table.csv; the ranking that answers Q1) or GRA
    (feature_order.csv, the order of the example paper's prefix sweep)."""
    folder = Path(ranking_folder)
    if method == "SHAP":
        table = pd.read_csv(folder / "feature_table.csv", encoding="utf-8-sig")
        table = table.sort_values("mean_abs_SHAP_L_per_L_per_day", ascending=False)
        letters = {c.split(":", 1)[0]: c for c in dataset.features}
        columns = [letters[c] for c in table["column"] if c in letters]
    else:
        order = pd.read_csv(folder / "feature_order.csv", encoding="utf-8-sig")
        columns = [c for c in order["Source column"] if c in dataset.features]
    if not columns:
        raise ValueError(f"No ranked features of {dataset.sheet} found in {ranking_folder}")
    return columns[:top]


def stage_table(dataset, columns):
    """The longest run of a stage after the project's preprocessing step."""
    frame = dataset.frame
    run = frame.run_id.value_counts().idxmax()
    frame = frame[frame.run_id.eq(run)].sort_values("cultivation_day")
    filled = interpolate_features(frame, columns, dataset.target)[0]
    if not filled.cultivation_day.diff().dropna().eq(1).all():
        raise ValueError(f"{dataset.sheet}: preprocessed days are not consecutive")
    out = filled[["cultivation_day", *columns, dataset.target]].reset_index(drop=True)
    return out.rename(columns={dataset.target: "y", "cultivation_day": "day",
                               **{c: chart_feature_name(c) for c in columns}})


def assign_periods(days, cfg):
    period = pd.Series("", index=days.index)
    for name, start, end, _ in cfg.periods:
        period[days.between(start, end)] = name
    return period


def design(table, names):
    """Columns known at the end of day t: features on t…t−3, output on t…t−2."""
    X = pd.DataFrame(index=table.index)
    for k in AR_LAGS:
        X[f"output({day_label(k)})"] = table.y.shift(k)
    for k in LAGS:
        for n in names:
            X[f"{n}({day_label(k)})"] = table[n].shift(k)
    ar = [f"output({day_label(k)})" for k in AR_LAGS]
    day = {k: [f"{n}({day_label(k)})" for n in names] for k in LAGS}
    every = [c for k in LAGS for c in day[k]]
    sets = {"AR": ar, "Features t…t−3": every}
    for k in LAGS:
        sets[f"AR + day {day_label(k)}"] = ar + day[k]
    for k in LAGS[1:]:
        sets[f"AR + days t…{day_label(k)}"] = ar + [c for j in LAGS[: k + 1] for c in day[j]]
    full = sets[f"AR + days t…{day_label(LAGS[-1])}"]
    ablations = {f"Full − day {day_label(k)}": [c for c in full if c not in day[k]] for k in LAGS}
    ablations["Full − own output"] = every
    return X, sets, ablations, day


def _model():
    return make_pipeline(StandardScaler(), Ridge(alpha=ALPHA))


def lagged_correlation(table, names, period):
    """r(input on day t − k, output on day t + H) by gap H + k, whole run and
    within periods (pairs inside one period, period means removed)."""
    rows = []
    signals = {**{n: table[n] for n in names}, "Own output": table.y}
    for gap in range(1, LAGS[-1] + HORIZONS[-1] + 1):
        target = table.y.shift(-gap)
        same = period.eq(period.shift(-gap))
        for name, x in signals.items():
            frame = pd.DataFrame({"x": x, "y": target, "P": period})[same].dropna()
            if len(frame) < 8 or frame.x.std() == 0:
                continue
            xd = frame.x - frame.groupby("P").x.transform("mean")
            yd = frame.y - frame.groupby("P").y.transform("mean")
            rows.append({"input": name, "gap_days": gap, "pairs": len(frame),
                         "whole_run_r": float(frame.x.corr(frame.y)),
                         "within_period_r": float(xd.corr(yd)) if xd.std() > 0 else np.nan})
    return pd.DataFrame(rows)


def rolling_forecasts(table, X, sets, start):
    rows = []
    for horizon in HORIZONS:
        y = table.y.shift(-horizon)
        change = y - table.y
        for origin in range(start, len(table) - horizon):
            known = np.arange(0, origin - horizon + 1)
            row = {"horizon_days": horizon, "origin_day": int(table.day[origin]),
                   "target_day": int(table.day[origin + horizon]),
                   "measured": float(y[origin]), "Persistence": float(table.y[origin])}
            for name, columns in sets.items():
                train = X.loc[known, columns].join(change[known].rename("y")).dropna()
                model = _model().fit(train[columns], train.y)
                x = X.loc[[origin], columns]
                row[name] = float(table.y[origin] + model.predict(x)[0])
            rows.append(row)
    return pd.DataFrame(rows).dropna(subset=["measured"])


def _blocks(n, rng):
    starts = rng.integers(0, max(1, n - BLOCK + 1), size=int(np.ceil(n / BLOCK)))
    return np.concatenate([np.arange(s, min(s + BLOCK, n)) for s in starts])[:n]


def score(forecasts, names, seed=0):
    rng = np.random.default_rng(seed)
    rows = []
    for horizon, part in forecasts.groupby("horizon_days"):
        y = part.measured.to_numpy()
        base = (part.Persistence.to_numpy() - y) ** 2
        draws = [_blocks(len(y), rng) for _ in range(BOOTSTRAP)]
        for name in ["Persistence", *names]:
            err = (part[name].to_numpy() - y) ** 2
            boot = np.array([1 - err[i].mean() / base[i].mean() for i in draws])
            rows.append({
                "horizon_days": int(horizon), "input_set": name, "forecasts": len(y),
                "MSE": float(err.mean()), "MAE": float(np.abs(part[name] - part.measured).mean()),
                "R2": float(1 - err.sum() / ((y - y.mean()) ** 2).sum()),
                "skill_vs_persistence": float(1 - err.mean() / base.mean()),
                "skill_CI_low": float(np.quantile(boot, 0.025)),
                "skill_CI_high": float(np.quantile(boot, 0.975)),
            })
    return pd.DataFrame(rows)


def ablation(skill, full):
    """Loss of skill when one block is removed from the full set."""
    rows = []
    for horizon, part in skill.groupby("horizon_days"):
        mse = part.set_index("input_set").MSE
        base = part.set_index("input_set").skill_vs_persistence
        for name in mse.index:
            if name.startswith("Full − "):
                rows.append({"horizon_days": int(horizon), "removed": name.removeprefix("Full − "),
                             "skill_full": float(base[full]), "skill_without": float(base[name]),
                             "skill_loss": float(base[full] - base[name]),
                             "MSE_increase_percent": float(100 * (mse[name] / mse[full] - 1))})
    return pd.DataFrame(rows)


def weights(table, X, columns, names, horizon):
    frame = X[columns].join((table.y.shift(-horizon) - table.y).rename("y")).dropna()
    ridge = _model().fit(frame[columns], frame.y)[-1]
    rows = []
    for c, w in zip(columns, ridge.coef_):
        feature, day = c[:-1].rsplit("(", 1)
        rows.append({"horizon_days": horizon, "input": "Own output" if feature == "output" else feature,
                     "day": day, "coef_per_SD": float(w)})
    return pd.DataFrame(rows)


def strongest_day(skill, corr, abl):
    """One row per horizon: best single day, its skill, and the day whose
    removal hurts most."""
    rows = []
    for horizon in HORIZONS:
        s = skill[skill.horizon_days == horizon].set_index("input_set").skill_vs_persistence
        single = {day_label(k): float(s[f"AR + day {day_label(k)}"]) for k in LAGS}
        a = abl[(abl.horizon_days == horizon) & abl.removed.str.startswith("day")]
        within = corr[corr.input != "Own output"].copy()
        within["day"] = [day_label(g - horizon) if g >= horizon else None for g in within.gap_days]
        within = within.dropna(subset=["day"])
        mean_r = within.assign(a=within.within_period_r.abs()).groupby("day").a.mean()
        rows.append({
            "horizon_days": horizon,
            "skill_AR": float(s["AR"]),
            **{f"skill_AR_plus_day_{k}": v for k, v in single.items()},
            "best_single_day": max(single, key=single.get),
            "most_needed_day": a.loc[a.skill_loss.idxmax(), "removed"].removeprefix("day ") if len(a) else "",
            "largest_mean_abs_within_r_day": mean_r.idxmax() if len(mean_r) else "",
            "best_set": s.drop("Persistence").idxmax(),
            "best_skill": float(s.drop("Persistence").max()),
        })
    return pd.DataFrame(rows)


# charts ---------------------------------------------------------------------

def _tick(name, output):
    if name == "AR":
        return f"Own {output}\nonly"
    if name.startswith("Features"):
        return "Features\nt…t−3,\nno own"
    return name.replace("AR + days ", f"+ days\n").replace("AR + day ", "+ day\n")


def correlation_chart(corr, path, title):
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 0.42 * corr.input.nunique() + 2.0), sharey=True)
    order = [*dict.fromkeys(corr.input[corr.input != "Own output"]), "Own output"]
    for ax, column, label in [(axes[0], "whole_run_r", "Whole run"),
                              (axes[1], "within_period_r", "Within operating periods")]:
        grid = corr.pivot(index="input", columns="gap_days", values=column).reindex(order)
        ax.imshow(grid.to_numpy(float), cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
        for (i, j), v in np.ndenumerate(grid.to_numpy(float)):
            if np.isfinite(v):
                ax.text(j, i, f"{v:+.2f}", ha="center", va="center", fontsize=8,
                        color="white" if abs(v) > 0.55 else "black")
        ax.set_xticks(range(grid.shape[1]), [f"{g}" for g in grid.columns])
        ax.set_yticks(range(len(order)), order, fontsize=8.5)
        ax.set_xlabel("Days between the input day and the output day")
        ax.set_title(label, fontsize=10)
    fig.suptitle(title, fontsize=10.5)
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)


def day_chart(skill, abl, path, title, output):
    fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.2))
    colors = {1: "#257F99", 2: "#E8B04B"}
    width = 0.38
    singles = ["AR", *[f"AR + day {day_label(k)}" for k in LAGS]]
    windows = ["AR", "AR + day t", *[f"AR + days t…{day_label(k)}" for k in LAGS[1:]], "Features t…t−3"]
    for ax, names, label in [(axes[0], singles, "One day of the top features (with own output)"),
                             (axes[1], windows, "A growing window of days")]:
        for i, h in enumerate(HORIZONS):
            part = skill[skill.horizon_days == h].set_index("input_set").reindex(names)
            x = np.arange(len(names)) + (i - 0.5) * width
            ax.bar(x, 100 * part.skill_vs_persistence, width, color=colors[h], label=f"{h} day{'s' if h > 1 else ''} ahead")
            ax.errorbar(x, 100 * part.skill_vs_persistence,
                        yerr=[100 * (part.skill_vs_persistence - part.skill_CI_low),
                              100 * (part.skill_CI_high - part.skill_vs_persistence)],
                        fmt="none", ecolor="#444444", lw=0.8, capsize=2)
        ax.set_xticks(np.arange(len(names)), [_tick(n, output) for n in names], fontsize=8)
        ax.axhline(0, color="black", lw=0.9, ls="--")
        ax.set_title(label, fontsize=9.5)
        ax.grid(axis="y", color="#DDDDDD", lw=0.6)
    axes[0].set_ylabel("Skill vs 'output stays the same' (%)")
    axes[0].legend(fontsize=8, frameon=False)
    removed = [f"day {day_label(k)}" for k in LAGS] + ["own output"]
    for i, h in enumerate(HORIZONS):
        part = abl[abl.horizon_days == h].set_index("removed").reindex(removed)
        y = np.arange(len(removed)) + (i - 0.5) * width
        axes[2].barh(y, part.MSE_increase_percent, width, color=colors[h])
    axes[2].set_yticks(np.arange(len(removed)), [f"Remove {r}" for r in removed], fontsize=8.5)
    axes[2].invert_yaxis()
    axes[2].axvline(0, color="black", lw=0.9)
    axes[2].set_xlabel("Forecast error (MSE) change, %")
    axes[2].set_title("Remove one day from the full model\n(> 0: that day was needed)", fontsize=9.5)
    axes[2].grid(axis="x", color="#DDDDDD", lw=0.6)
    for ax in axes[:2]:
        low = float(np.nanmin(ax.get_ylim()))
        ax.set_ylim(max(low, -150), None)
    fig.suptitle(title, fontsize=10.5)
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)


def weight_chart(table, path, title):
    horizons = sorted(table.horizon_days.unique())
    order = [*dict.fromkeys(table.input[table.input != "Own output"]), "Own output"]
    days = [day_label(k) for k in LAGS]
    fig, axes = plt.subplots(1, len(horizons), figsize=(5.2 * len(horizons), 0.42 * len(order) + 1.9), sharey=True)
    axes = np.atleast_1d(axes)
    span = float(table.coef_per_SD.abs().max())
    for ax, h in zip(axes, horizons):
        grid = table[table.horizon_days == h].pivot(index="input", columns="day", values="coef_per_SD")
        grid = grid.reindex(index=order, columns=days)
        ax.imshow(grid.to_numpy(float), cmap="RdBu_r", vmin=-span, vmax=span, aspect="auto")
        for (i, j), v in np.ndenumerate(grid.to_numpy(float)):
            if np.isfinite(v):
                ax.text(j, i, f"{v:+.3f}", ha="center", va="center", fontsize=7.5,
                        color="white" if abs(v) > 0.6 * span else "black")
        ax.set_xticks(range(len(days)), [f"day {d}" for d in days], fontsize=8.5)
        ax.set_yticks(range(len(order)), order, fontsize=8.5)
        ax.set_title(f"Forecast {h} day{'s' if h > 1 else ''} ahead", fontsize=9.5)
    fig.suptitle(title, fontsize=10.5)
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)


def timeline_chart(forecasts, best, path, title, output):
    fig, axes = plt.subplots(len(HORIZONS), 1, figsize=(10, 3.0 * len(HORIZONS)), sharex=True)
    for ax, h in zip(axes, HORIZONS):
        part = forecasts[forecasts.horizon_days == h].sort_values("target_day")
        ax.plot(part.target_day, part.measured, color="black", lw=1.8, marker="o", ms=3, label=f"Measured {output}")
        ax.plot(part.target_day, part.Persistence, color="#7A7A7A", lw=1.2, ls="--", label="Output stays the same")
        ax.plot(part.target_day, part["AR"], color="#B07AA1", lw=1.2, label=f"Own {output} only")
        ax.plot(part.target_day, part[best[h]], color="#257F99", lw=2, label=best[h])
        ax.set_ylabel(f"{output} (L/L/d)")
        ax.set_title(f"{h} day{'s' if h > 1 else ''} ahead", fontsize=9.5)
        ax.grid(color="#DDDDDD", lw=0.6)
        ax.legend(fontsize=7.5, frameon=False, loc="best", ncol=2)
    axes[-1].set_xlabel("Target day")
    fig.suptitle(title, fontsize=10.5)
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)


def summary_chart(summary, path):
    """Skill of each single day, every scale/stage/horizon on one figure."""
    groups = summary.groupby(["scale", "stage"], sort=False)
    fig, axes = plt.subplots(1, len(groups), figsize=(3.3 * len(groups), 3.8), sharey=True)
    axes = np.atleast_1d(axes)
    colors = {1: "#257F99", 2: "#E8B04B"}
    days = [day_label(k) for k in LAGS]
    for ax, ((scale, stage), part) in zip(axes, groups):
        for _, r in part.iterrows():
            values = [100 * r[f"skill_AR_plus_day_{d}"] for d in days]
            ax.plot(range(len(days)), values, marker="o", color=colors[r.horizon_days], lw=2,
                    label=f"{r.horizon_days} day{'s' if r.horizon_days > 1 else ''} ahead")
            ax.axhline(100 * r.skill_AR, color=colors[r.horizon_days], lw=0.9, ls=":")
        ax.axhline(0, color="black", lw=0.9, ls="--")
        ax.set_xticks(range(len(days)), [f"day {d}" for d in days], fontsize=8)
        ax.set_title(f"{scale.replace('_', ' ').capitalize()}, {OUTPUT[stage]}", fontsize=9.5)
        ax.grid(color="#DDDDDD", lw=0.6)
    axes[0].set_ylabel("Skill vs 'output stays the same' (%)\n(dotted: own output only)")
    axes[0].legend(fontsize=7.5, frameon=False)
    low = float(np.nanmin([ax.get_ylim()[0] for ax in axes]))
    axes[0].set_ylim(max(low, -100), None)
    if low < -100:
        fig.text(0.99, 0.01, "Values below −100 % are cut off.", ha="right", fontsize=7.5, color="#555555")
    fig.suptitle("Which day of the top-ranked features helps the forecast most?", fontsize=10.5)
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)


# ---------------------------------------------------------------------------

def analyse(dataset, ranking_folder, cfg, folder, label, method="SHAP"):
    columns = ranked_features(dataset, ranking_folder, method=method)
    names = [chart_feature_name(c) for c in columns]
    table = stage_table(dataset, columns)
    period = assign_periods(table.day, cfg)
    X, sets, ablations, _ = design(table, names)
    corr = lagged_correlation(table, names, period)
    forecasts = rolling_forecasts(table, X, {**sets, **ablations}, START[cfg.key])
    skill = score(forecasts, [*sets, *ablations])
    full = f"AR + days t…{day_label(LAGS[-1])}"
    abl = ablation(skill, full)
    if folder is None:
        return skill, [chart_feature_name(c) for c in columns]
    output = OUTPUT[dataset.stage]
    folder.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"rank": range(1, len(names) + 1), "feature": names, "source_column": columns}).to_csv(
        folder / "top_features.csv", index=False, encoding="utf-8-sig")
    corr.to_csv(folder / "lagged_correlation.csv", index=False, encoding="utf-8-sig")
    correlation_chart(corr, folder / "lagged_correlation.png",
                      f"{label}: top-{len(names)} features on day t − k vs {output} on day t + H (gap = H + k)")
    forecasts.to_csv(folder / "rolling_forecasts.csv", index=False, encoding="utf-8-sig")
    skill.to_csv(folder / "forecast_skill.csv", index=False, encoding="utf-8-sig")
    abl.to_csv(folder / "lag_ablation.csv", index=False, encoding="utf-8-sig")
    n = " / ".join(str(int(v)) for v in forecasts.groupby("horizon_days").size())
    day_chart(skill, abl, folder / "day_importance.png",
              f"{label}: which day of the top-{len(names)} features helps forecast {output} ({n} rolling forecasts at 1 / 2 days)",
              output)
    w = pd.concat([weights(table, X, sets[full], names, h) for h in HORIZONS])
    w.to_csv(folder / "day_weights.csv", index=False, encoding="utf-8-sig")
    weight_chart(w, folder / "day_weights.png",
                 f"{label}: Ridge weight of each feature on each day (L/L/d change of {output} per 1 SD)")
    strong = strongest_day(skill, corr, abl)
    best = dict(zip(strong.horizon_days, strong.best_set))
    best = {h: (b if b != "Persistence" else "AR") for h, b in best.items()}
    timeline_chart(forecasts, best, folder / "forecast_timeline.png",
                   f"{label}: rolling forecasts of {output}, refitted every day on the days already known", output)
    strong.to_csv(folder / "strongest_day.csv", index=False, encoding="utf-8-sig")
    return names, strong, skill


def run(source, output, artifacts, ranking=Path("results/feature_analysis")):
    datasets = load_stage_groups(source)
    rows, summaries, compare = [], {}, []
    for dataset in sorted(datasets, key=lambda d: (scale_key(d.sheet), d.stage)):
        scale = scale_key(dataset.sheet)
        cfg = SCALES[scale]
        label = f"{'Lab' if scale == 'lab_scale' else 'Pilot'} scale, stage {dataset.stage}"
        folder = Path(output) / scale / STAGE_FOLDER[dataset.stage]
        ranking_folder = Path(ranking) / scale / STAGE_FOLDER[dataset.stage]
        names, strong, skill = analyse(dataset, ranking_folder, cfg, folder, label)
        gra, gra_names = analyse(dataset, ranking_folder, cfg, None, label, method="GRA")
        for h in HORIZONS:
            for name in ("AR", *[f"AR + day {day_label(k)}" for k in LAGS], "AR + days t…t−1", "AR + days t…t−3"):
                pick = lambda s: float(s[(s.horizon_days == h) & (s.input_set == name)].skill_vs_persistence.iloc[0])
                compare.append({"scale": scale, "stage": dataset.stage, "horizon_days": h, "input_set": name,
                                "skill_SHAP_top": pick(skill), "skill_GRA_top": pick(gra),
                                "SHAP_top_features": ", ".join(names), "GRA_top_features": ", ".join(gra_names)})
        rows.append(strong.assign(scale=scale, stage=dataset.stage, output=OUTPUT[dataset.stage],
                                  top_features=", ".join(names)))
        summaries[f"{scale} | stage {dataset.stage}"] = {
            "top_features": names,
            **{f"H{r.horizon_days}": {"best_single_day": r.best_single_day, "most_needed_day": r.most_needed_day,
                                      "best_set": r.best_set, "best_skill": round(r.best_skill, 3),
                                      "skill_AR": round(r.skill_AR, 3)} for r in strong.itertuples()},
        }
        print(f"{label}: lagged r, rolling forecasts, day ablation and weights written", flush=True)
    summary = pd.concat(rows, ignore_index=True)
    first = ["scale", "stage", "output", "horizon_days"]
    summary = summary[first + [c for c in summary.columns if c not in first]]
    Path(output).mkdir(parents=True, exist_ok=True)
    summary.to_csv(Path(output) / "strongest_day_summary.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(compare).to_csv(Path(output) / "ranking_comparison.csv", index=False, encoding="utf-8-sig")
    summary_chart(summary, Path(output) / "strongest_day_summary.png")
    Path(artifacts).mkdir(parents=True, exist_ok=True)
    (Path(artifacts) / "ranked_forecast.json").write_text(json.dumps(summaries, indent=2, ensure_ascii=False))
    return summaries
