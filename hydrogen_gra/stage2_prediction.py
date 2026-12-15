"""How does stage-2 output (MPR) relate to the measured signals, and how can it
be predicted in practice?

1. Relationship  every stage-2 signal (online sensors and assays) and every
                 stage-1 signal (lag 0 and 1 day, including what stage 1 passes
                 on: outlet sugar and COD) against MPR: whole-run r, r within
                 operating periods (period means removed), r of period means.
                 Measured days only (no interpolation).
2. Forecast      rolling-origin evaluation over the run: at the end of each day
                 t (from day START on), every model is refitted on the days
                 whose target is already known and forecasts MPR on day t + H,
                 H = 1, 2, 3. Only online signals known on day t are used, so
                 nothing is interpolated and nothing comes from the future.
                 Input sets:
                   Persistence     MPR(t + H) = MPR(t)
                   AR              MPR(t), MPR(t−1), MPR(t−2)
                   AR + S2         + stage-2 online sensors on day t
                   AR + S1         + stage-1 online signals and HPR on t, t−1
                   AR + S1 dev     + the same, as deviations from their trailing
                                     7-day mean (the within-period signal, causal)
                   AR + S2 + S1 dev, AR + S2 + S1
                 Ridge (α = 10, standardised inputs) for every set, Random Forest
                 for AR + S2. Skill = 1 − MSE / MSE(persistence), with a 95 %
                 moving-block bootstrap interval (3-day blocks).
3. Interval      80 % prediction interval = ± the 80th percentile of the
                 model's own earlier absolute errors (≥ 10 of them);
                 coverage and width on later days.
4. Equation      the recommended set (best mean skill over the horizons) refitted
                 on all days for H = 1, written out in raw units.
"""

from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .sensor_design import available_scales, daily_table

HORIZONS = (1, 2, 3)
START = {"lab_scale": 30, "pilot_scale": 12}
TRAILING = 7
BLOCK = 3
BOOTSTRAP = 1000
S2_ONLINE = ("S2 pH", "S2 ORP", "S2 CH₄ content", "S2 H₂ content", "S2 CO₂ content")
S1_ONLINE = ("HPR", "S1 H₂ content", "S1 CO₂ content", "S1 pH", "S1 ORP")
S2_ASSAY = ("S2 COD removal", "S2 Sugar removal")
S1_PASSED = ("S1 Outlet sugar", "S1 Outlet COD")
SET_COLORS = {
    "Persistence": "#7A7A7A", "AR": "#B07AA1", "AR + S2": "#257F99", "AR + S2 (RF)": "#76B7B2",
    "AR + S1": "#E8B04B", "AR + S1 dev": "#B9772A", "AR + S2 + S1 dev": "#2F4B9A", "AR + S2 + S1": "#8A4F1D",
}


def _demean(series, period):
    return series - series.groupby(period).transform("mean")


# 1 --------------------------------------------------------------------------

def relationship(daily):
    """Whole-run, within-period and between-period r of each signal with MPR."""
    rows = []
    candidates = [(c, 0, "Stage 2") for c in (*S2_ONLINE, *S2_ASSAY) if c in daily]
    for lag in (0, 1):
        candidates += [(c, lag, "Stage 1") for c in (*S1_ONLINE, *S1_PASSED) if c in daily]
    for column, lag, stage in candidates:
        frame = pd.DataFrame({"x": daily[column].shift(lag), "y": daily.MPR, "P": daily.Period}).dropna()
        if len(frame) < 8:
            continue
        means = frame.groupby("P")[["x", "y"]].mean()
        within = _demean(frame.x, frame.P).corr(_demean(frame.y, frame.P))
        whole = frame.x.corr(frame.y)
        rows.append({
            "signal": column if column != "HPR" else "S1 HPR", "stage": stage, "lag_days": lag,
            "measured_days": len(frame), "whole_run_r": float(whole), "within_period_r": float(within),
            "between_period_r": float(means.x.corr(means.y)) if len(means) > 2 else np.nan,
            "same_sign": bool(np.sign(whole) == np.sign(within)),
        })
    return pd.DataFrame(rows)


def relationship_chart(table, path, title):
    table = table.assign(label=[f"{s} (t − {l})" if l else s for s, l in zip(table.signal, table.lag_days)])
    table = table.assign(order=table.stage.eq("Stage 1").astype(int) * 10 - table.within_period_r.abs())
    table = table.sort_values("order", ascending=False).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(8.2, 0.33 * len(table) + 1.6))
    ys = np.arange(len(table))
    for y, (w, v) in enumerate(zip(table.whole_run_r, table.within_period_r)):
        ax.plot([w, v], [y, y], color="#BBBBBB", lw=1.5, zorder=1)
    ax.scatter(table.whole_run_r, ys, color="#2F4B9A", s=30, label="Whole run", zorder=2)
    ax.scatter(table.within_period_r, ys, color="#E15759", s=30, label="Within operating periods", zorder=3)
    stage1 = int((table.stage == "Stage 1").sum())
    if 0 < stage1 < len(table):
        ax.axhline(stage1 - 0.5, color="#555555", lw=0.8, ls="--")
    ax.axvline(0, color="#777777", lw=0.8)
    ax.set_yticks(ys, table.label, fontsize=8.5)
    ax.set_xlim(-1, 1)
    ax.set_xlabel("Pearson r with MPR on day t (measured days only)")
    ax.set_title(title, fontsize=10)
    ax.legend(fontsize=8, frameon=False, loc="lower right")
    ax.grid(axis="x", color="#DDDDDD", lw=0.6)
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)


# 2 --------------------------------------------------------------------------

def design(daily):
    """Lagged online inputs known at the end of day t."""
    t = daily.sort_values("day").reset_index(drop=True)
    X = pd.DataFrame({"MPR(t)": t.MPR, "MPR(t−1)": t.MPR.shift(1), "MPR(t−2)": t.MPR.shift(2)})
    s2 = [c for c in S2_ONLINE if c in t]
    s1 = [c for c in S1_ONLINE if c in t]
    for c in s2:
        X[f"{c}(t)"] = t[c]
    raw, dev = [], []
    for c in s1:
        name = "S1 HPR" if c == "HPR" else c
        X[f"{name}(t)"], X[f"{name}(t−1)"] = t[c], t[c].shift(1)
        deviation = t[c] - t[c].rolling(TRAILING, min_periods=4).mean()
        X[f"{name} dev(t)"], X[f"{name} dev(t−1)"] = deviation, deviation.shift(1)
        raw += [f"{name}(t)", f"{name}(t−1)"]
        dev += [f"{name} dev(t)", f"{name} dev(t−1)"]
    ar = ["MPR(t)", "MPR(t−1)", "MPR(t−2)"]
    s2 = [f"{c}(t)" for c in s2]
    sets = {
        "AR": (ar, "Ridge"), "AR + S2": (ar + s2, "Ridge"), "AR + S2 (RF)": (ar + s2, "RF"),
        "AR + S1": (ar + raw, "Ridge"), "AR + S1 dev": (ar + dev, "Ridge"),
        "AR + S2 + S1 dev": (ar + s2 + dev, "Ridge"), "AR + S2 + S1": (ar + s2 + raw, "Ridge"),
    }
    return t, X, sets


def _model(kind):
    if kind == "RF":
        return RandomForestRegressor(n_estimators=100, max_depth=4, min_samples_leaf=3, random_state=42, n_jobs=1)
    return make_pipeline(StandardScaler(), Ridge(alpha=10.0))


def rolling_forecasts(daily, start):
    t, X, sets = design(daily)
    rows = []
    for horizon in HORIZONS:
        y = t.MPR.shift(-horizon)
        for origin in range(start, len(t) - horizon):
            known = np.arange(0, origin - horizon + 1)
            row = {"horizon_days": horizon, "origin_day": int(t.day[origin]),
                   "target_day": int(t.day[origin + horizon]), "period": t.Period[origin + horizon],
                   "measured": float(y[origin]), "Persistence": float(t.MPR[origin])}
            for name, (columns, kind) in sets.items():
                train = X.loc[known, columns].join(y[known].rename("y")).dropna()
                model = _model(kind).fit(train[columns], train.y)
                x = X.loc[[origin], columns].fillna(train[columns].median())
                row[name] = float(model.predict(x)[0])
            rows.append(row)
    return pd.DataFrame(rows).dropna(subset=["measured"]), sets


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
                "horizon_days": horizon, "input_set": name, "forecasts": len(y),
                "MSE": float(err.mean()), "MAE": float(np.abs(part[name] - part.measured).mean()),
                "R2": float(1 - err.sum() / ((y - y.mean()) ** 2).sum()),
                "skill_vs_persistence": float(1 - err.mean() / base.mean()),
                "skill_CI_low": float(np.quantile(boot, 0.025)), "skill_CI_high": float(np.quantile(boot, 0.975)),
            })
    return pd.DataFrame(rows)


def intervals(forecasts, name, level=0.8, minimum=10):
    """± quantile of the model's own earlier absolute errors (targets already seen)."""
    rows = []
    for horizon, part in forecasts.groupby("horizon_days"):
        part = part.sort_values("origin_day").reset_index(drop=True)
        error = (part[name] - part.measured).abs()
        for i, r in part.iterrows():
            past = error[part.target_day <= r.origin_day]
            if len(past) < minimum:
                continue
            half = float(np.quantile(past, level))
            rows.append({"horizon_days": horizon, "target_day": r.target_day, "forecast": r[name],
                         "lower": r[name] - half, "upper": r[name] + half, "measured": r.measured,
                         "inside": bool(abs(r[name] - r.measured) <= half), "width": 2 * half})
    return pd.DataFrame(rows)


def period_errors(forecasts, names, horizon=1):
    part = forecasts[forecasts.horizon_days == horizon]
    rows = [{"period": p, "days": len(g), **{f"MAE {n}": float((g[n] - g.measured).abs().mean())
                                              for n in ["Persistence", *names]}}
            for p, g in part.groupby("period", sort=False)]
    return pd.DataFrame(rows)


def equation(daily, columns):
    """Ridge on all days for H = 1, in standardised and raw units."""
    t, X, _ = design(daily)
    frame = X[columns].join(t.MPR.shift(-1).rename("y")).dropna()
    model = _model("Ridge").fit(frame[columns], frame.y)
    scaler, ridge = model[0], model[-1]
    raw = ridge.coef_ / scaler.scale_
    intercept = float(ridge.intercept_ - (raw * scaler.mean_).sum())
    out = pd.DataFrame({"input": columns, "coef_per_SD_L_per_L_per_day": ridge.coef_,
                        "coef_raw_units": raw, "input_mean": scaler.mean_, "input_SD": scaler.scale_})
    out = out.reindex(out.coef_per_SD_L_per_L_per_day.abs().sort_values(ascending=False).index)
    return out.reset_index(drop=True), intercept, len(frame)


# charts ---------------------------------------------------------------------

def skill_chart(table, path, title, highlight):
    fig, ax = plt.subplots(figsize=(7.6, 4.3))
    for name, part in table[table.input_set != "Persistence"].groupby("input_set", sort=False):
        part = part.sort_values("horizon_days")
        bold = name == highlight
        ax.plot(part.horizon_days, 100 * part.skill_vs_persistence, marker="o", lw=3 if bold else 1.6,
                color=SET_COLORS.get(name, "#333333"), label=name, zorder=3 if bold else 2)
        if bold:
            ax.fill_between(part.horizon_days, 100 * part.skill_CI_low, 100 * part.skill_CI_high,
                            color=SET_COLORS.get(name, "#333333"), alpha=0.15, label=f"{name}: 95 % interval")
    ax.axhline(0, color="black", lw=0.9, ls="--")
    ax.set_xticks(HORIZONS, [f"{h} day{'s' if h > 1 else ''} ahead" for h in HORIZONS])
    low = max(-100, float(100 * table.skill_vs_persistence.min()) - 5)
    ax.set_ylim(low, max(40, float(100 * table.skill_CI_high.max()) + 5))
    ax.set_ylabel("Skill vs persistence (%)")
    ax.set_title(title, fontsize=10)
    ax.legend(fontsize=7.5, frameon=False, ncol=2, loc="lower left")
    ax.grid(color="#DDDDDD", lw=0.6)
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)


def timeline_chart(forecasts, band, cfg, path, title, name):
    part = forecasts[forecasts.horizon_days == 1].sort_values("target_day")
    b = band[band.horizon_days == 1]
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.fill_between(b.target_day, b.lower, b.upper, color=SET_COLORS[name], alpha=0.18, label=f"{name}: 80 % interval")
    ax.plot(part.target_day, part.measured, color="black", lw=1.8, marker="o", ms=3, label="Measured MPR")
    ax.plot(part.target_day, part.Persistence, color=SET_COLORS["Persistence"], lw=1.2, ls="--", label="Persistence")
    ax.plot(part.target_day, part[name], color=SET_COLORS[name], lw=2, label=f"{name} (Ridge)")
    for p, start, end, _ in cfg.periods:
        if end >= part.target_day.min():
            ax.axvline(start - 0.5, color="#BBBBBB", lw=0.8)
            ax.text(max(start, part.target_day.min()), ax.get_ylim()[1], cfg.short.get(p, p).replace("\n", " "),
                    fontsize=7, va="top", color="#555555")
    ax.set_xlabel("Target day")
    ax.set_ylabel("MPR (L/L/d)")
    ax.set_title(title, fontsize=10)
    ax.legend(fontsize=8, frameon=False, loc="lower right")
    ax.grid(color="#DDDDDD", lw=0.6)
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)


def equation_chart(table, path, title):
    table = table.iloc[::-1]
    fig, ax = plt.subplots(figsize=(7.2, 0.4 * len(table) + 1.4))
    colors = ["#257F99" if v > 0 else "#E15759" for v in table.coef_per_SD_L_per_L_per_day]
    ax.barh(table.input, table.coef_per_SD_L_per_L_per_day, color=colors)
    for y, v in enumerate(table.coef_per_SD_L_per_L_per_day):
        ax.text(v, y, f" {v:+.3f} ", va="center", ha="left" if v > 0 else "right", fontsize=8)
    ax.axvline(0, color="#555555", lw=0.8)
    ax.set_xlabel("Ridge coefficient: L/L/d of MPR(t + 1) per 1 SD of the input")
    ax.set_title(title, fontsize=10)
    span = float(table.coef_per_SD_L_per_L_per_day.abs().max()) * 1.35
    ax.set_xlim(-span, span)
    ax.grid(axis="x", color="#DDDDDD", lw=0.6)
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)


# ---------------------------------------------------------------------------

def run(source, output, artifacts):
    summaries = {}
    for cfg in available_scales(source):
        folder = Path(output) / cfg.key
        folder.mkdir(parents=True, exist_ok=True)
        label = "Lab scale" if cfg.key == "lab_scale" else "Pilot scale"
        daily = daily_table(source, cfg)[0].sort_values("day").reset_index(drop=True)

        rel = relationship(daily)
        rel.to_csv(folder / "mpr_relationship.csv", index=False, encoding="utf-8-sig")
        relationship_chart(rel, folder / "mpr_relationship.png",
                           f"{label}: what MPR moves with (stage 2 above, stage 1 below the line)")

        forecasts, sets = rolling_forecasts(daily, START[cfg.key])
        forecasts.to_csv(folder / "rolling_forecasts.csv", index=False, encoding="utf-8-sig")
        table = score(forecasts, list(sets))
        table.to_csv(folder / "forecast_skill.csv", index=False, encoding="utf-8-sig")
        ridge = [n for n, (_, kind) in sets.items() if kind == "Ridge"]
        mean_skill = table[table.input_set.isin(ridge)].groupby("input_set").skill_vs_persistence.mean()
        best = mean_skill.idxmax() if mean_skill.max() > 0 else "Persistence"
        shown = best if best != "Persistence" else "AR + S2"
        skill_chart(table, folder / "forecast_skill.png",
                    f"{label}: rolling-origin MPR forecasts ({len(forecasts) // len(HORIZONS)} per horizon); > 0 = beats 'tomorrow = today'",
                    shown)

        band = intervals(forecasts, shown)
        band.to_csv(folder / "forecast_intervals.csv", index=False, encoding="utf-8-sig")
        timeline_chart(forecasts, band, cfg, folder / "forecast_timeline.png",
                       f"{label}: next-day MPR forecast, refitted every day on the days already known", shown)
        errors = period_errors(forecasts, ["AR", shown])
        errors.to_csv(folder / "forecast_period_errors.csv", index=False, encoding="utf-8-sig")

        coefficients, intercept, days = equation(daily, sets[shown][0])
        coefficients.to_csv(folder / "forecast_equation.csv", index=False, encoding="utf-8-sig")
        equation_chart(coefficients, folder / "forecast_equation.png",
                       f"{label}: next-day MPR equation ({shown}, Ridge, {days} days; intercept {intercept:.3f})")

        coverage = band.groupby("horizon_days").agg(coverage=("inside", "mean"), width=("width", "mean"))
        summaries[cfg.key] = {
            "recommended_set": best, "shown_set": shown, "equation_intercept": round(intercept, 4),
            "skill_by_horizon": {f"{r.input_set} | H{r.horizon_days}": round(r.skill_vs_persistence, 3)
                                 for r in table.itertuples()},
            "interval_80_coverage": {int(h): round(float(r.coverage), 2) for h, r in coverage.iterrows()},
            "interval_80_mean_width": {int(h): round(float(r.width), 3) for h, r in coverage.iterrows()},
        }
        print(f"{label}: relationship, rolling forecasts (best {best}), intervals and equation written", flush=True)
    Path(artifacts).mkdir(parents=True, exist_ok=True)
    (Path(artifacts) / "stage2_prediction.json").write_text(json.dumps(summaries, indent=2, ensure_ascii=False))
    return summaries
