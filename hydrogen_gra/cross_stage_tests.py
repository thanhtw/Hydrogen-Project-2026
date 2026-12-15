"""Is the stage-1 → stage-2 link real, or a shared operating schedule?

Both reactors went through the same operating periods (feed, pH, HRT
changes). A stage-1 signal can therefore "predict" MPR only because it tells
the model which period a day belongs to. These tests separate the two:

1. Period relation    whole-run vs per-period correlation of S1 HPR and
                      S1 H₂ content with MPR (Simpson's-paradox check).
2. Decomposition      every stage-1 signal, lags 0–3: whole-run r, r inside
                      periods (period means removed), r of the period means,
                      and the share of MPR variance the periods explain (η²).
3. Placebo shift      shuffled-CV R² of S1 features + HPR (RF) compared with
                      the same model fed stage-1 rows circularly shifted by
                      ≥ 7 days (keeps each series' time structure, breaks the
                      day pairing), and with the period label or day number
                      as the only input.
4. Period hold-out    leave-one-operating-period-out R² and per-period MAE.
5. Within periods     shuffled-CV R² (Ridge α = 10, RF) on period-demeaned
                      data, with a placebo: stage-1 rows rolled inside each
                      period (200 draws).
6. Granger-type tests nested OLS F-tests, MPR(t+1) on MPR(t), MPR(t−1)
                      ± a stage-1 signal L = 1–5 days before the target,
                      with and without period dummies; the reverse direction
                      (MPR → HPR), impossible in a feed-forward process, is
                      the negative control. Holm correction over the 5 leads.
7. Energy by period   H₂ and CH₄ energy (LHV 10.8 and 35.8 kJ/L) per period,
                      with what stage 1 passes on (outlet sugar and COD).

Missing cells are filled by the project's preprocessing step first; the
energy table uses measured days only (period means)."""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import r2_score
from sklearn.model_selection import KFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

LAGS = (0, 1, 2, 3)
LEADS = (1, 2, 3, 4, 5)
MIN_SHIFT = 7
WITHIN_DRAWS = 200
LHV_KJ_PER_L = {"H2": 10.8, "CH4": 35.8}
PERIOD_COLORS = ["#7A7A7A", "#B07AA1", "#4E79A7", "#59A14F", "#E15759", "#F28E2B", "#9C755F"]


def periods_of(days, cfg):
    """Operating-period name of each (stage-2) day."""
    out = pd.Series("", index=days.index, dtype=object)
    for name, start, end, _ in cfg.periods:
        out[days.between(start, end)] = name
    return out


def _demean(frame, period):
    return frame - frame.groupby(period).transform("mean")


def _ridge():
    return make_pipeline(StandardScaler(), Ridge(alpha=10.0))


def _forest():
    return RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=1)


def _cv_r2(make, X, y, repeats):
    return float(np.mean([
        r2_score(y, cross_val_predict(make(), X, y, cv=KFold(5, shuffle=True, random_state=r)))
        for r in range(repeats)
    ]))


# 1–2 ------------------------------------------------------------------------

def decomposition(tables, columns, cfg):
    """Whole-run, within-period and between-period r of each stage-1 signal."""
    rows = []
    for lag, table in tables.items():
        period = periods_of(table.cultivation_day, cfg)
        y = table["MPR"]
        eta = 1 - (_demean(y, period) ** 2).sum() / ((y - y.mean()) ** 2).sum()
        means = table[[*columns, "MPR"]].groupby(period).mean()
        for c in columns:
            within = _demean(table[c], period).corr(_demean(y, period))
            rows.append({
                "input": c, "lag_days": lag, "days": len(table),
                "whole_run_r": float(table[c].corr(y)),
                "within_period_r": float(within),
                "between_period_r": float(means[c].corr(means["MPR"])),
                "periods": len(means),
                "MPR_variance_explained_by_period": float(eta),
                "sign_reverses_within_periods": bool(np.sign(within) != np.sign(table[c].corr(y))),
            })
    return pd.DataFrame(rows)


def period_relation(tables, cfg, inputs=("S1 HPR", "S1 H₂ content"), lags=(0, 3)):
    rows = []
    for lag in lags:
        table = tables[lag]
        period = periods_of(table.cultivation_day, cfg)
        for c in inputs:
            if c not in table:
                continue
            for name, part in table.groupby(period, sort=False):
                slope = np.polyfit(part[c], part.MPR, 1)[0] if len(part) >= 3 and part[c].std() > 0 else np.nan
                rows.append({"input": c, "lag_days": lag, "period": name, "days": len(part),
                             "r": float(part[c].corr(part.MPR)) if len(part) >= 3 else np.nan,
                             "slope_MPR_per_unit": float(slope)})
            rows.append({"input": c, "lag_days": lag, "period": "Whole run", "days": len(table),
                         "r": float(table[c].corr(table.MPR)),
                         "slope_MPR_per_unit": float(np.polyfit(table[c], table.MPR, 1)[0])})
    return pd.DataFrame(rows)


def period_relation_chart(tables, cfg, path, title, inputs=("S1 HPR", "S1 H₂ content"), lag=0):
    table = tables[lag]
    period = periods_of(table.cultivation_day, cfg)
    inputs = [c for c in inputs if c in table]
    fig, axes = plt.subplots(1, len(inputs), figsize=(5.4 * len(inputs), 4.4), sharey=True)
    axes = np.atleast_1d(axes)
    order = [p[0] for p in cfg.periods if (period == p[0]).any()]
    for ax, c in zip(axes, inputs):
        for i, name in enumerate(order):
            part = table[period == name]
            color = PERIOD_COLORS[i % len(PERIOD_COLORS)]
            ax.scatter(part[c], part.MPR, s=22, color=color, label=name, alpha=0.85)
            if len(part) >= 4 and part[c].std() > 0:
                k, b = np.polyfit(part[c], part.MPR, 1)
                xs = np.linspace(part[c].min(), part[c].max(), 2)
                ax.plot(xs, k * xs + b, color=color, lw=1.8)
        k, b = np.polyfit(table[c], table.MPR, 1)
        xs = np.linspace(table[c].min(), table[c].max(), 2)
        ax.plot(xs, k * xs + b, color="black", lw=2.2, ls="--", label="Whole run")
        r = table[c].corr(table.MPR)
        within = _demean(table[c], period).corr(_demean(table.MPR, period))
        ax.set_title(f"{c}: whole-run r = {r:+.2f}, within periods r = {within:+.2f}", fontsize=9)
        unit = "L/L/d" if c.endswith("HPR") else "%"
        ax.set_xlabel(f"{c} on day t − {lag} ({unit})" if lag else f"{c} on day t ({unit})")
        ax.grid(color="#DDDDDD", lw=0.6)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("MPR on day t (L/L/d)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=4, frameon=False, fontsize=8)
    fig.suptitle(title, fontsize=11)
    fig.tight_layout(rect=(0, 0.13, 1, 0.94))
    fig.savefig(path, dpi=220)
    plt.close(fig)


def decomposition_chart(table, path, title, lags=(0, 3)):
    fig, axes = plt.subplots(1, len(lags), figsize=(5.2 * len(lags), 0.34 * table.input.nunique() + 1.8),
                             sharey=True)
    axes = np.atleast_1d(axes)
    order = (table[table.lag_days == lags[0]].assign(a=lambda f: f.whole_run_r.abs())
             .sort_values("a").input.tolist())
    for ax, lag in zip(axes, lags):
        part = table[table.lag_days == lag].set_index("input").reindex(order)
        ys = np.arange(len(part))
        for y, (w, v) in enumerate(zip(part.whole_run_r, part.within_period_r)):
            ax.plot([w, v], [y, y], color="#BBBBBB", lw=1.5, zorder=1)
        ax.scatter(part.whole_run_r, ys, color="#2F4B9A", s=30, label="Whole run", zorder=2)
        ax.scatter(part.within_period_r, ys, color="#E15759", s=30, label="Within periods", zorder=3)
        ax.axvline(0, color="#777777", lw=0.8)
        ax.set_xlim(-1, 1)
        ax.set_yticks(ys, order)
        ax.set_xlabel("Pearson r with MPR on day t")
        ax.set_title(f"Stage-1 signal on day t − {lag}", fontsize=10)
        ax.grid(axis="x", color="#DDDDDD", lw=0.6)
    eta = table.MPR_variance_explained_by_period.iloc[0]
    fig.suptitle(f"{title}\n(operating periods alone explain {100 * eta:.0f} % of MPR variance)", fontsize=10)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=2, frameon=False, fontsize=8)
    fig.tight_layout(rect=(0, 0.05, 1, 0.93))
    fig.savefig(path, dpi=220)
    plt.close(fig)


# 3 --------------------------------------------------------------------------

def placebo_shift(table, columns, cfg, repeats=3):
    """Observed shuffled-CV R² vs stage-1 rows circularly shifted ≥ MIN_SHIFT days."""
    y = table.MPR.to_numpy(float)
    X = table[columns].to_numpy(float)
    n = len(y)
    period = periods_of(table.cultivation_day, cfg)
    rows = [
        {"input": "S1 features + HPR (aligned days)", "shift_days": 0,
         "CV_R2": _cv_r2(_forest, X, y, repeats)},
        {"input": "Operating-period label only", "shift_days": 0,
         "CV_R2": _cv_r2(_forest, pd.get_dummies(period, dtype=float).to_numpy(), y, repeats)},
        {"input": "Day number only", "shift_days": 0,
         "CV_R2": _cv_r2(_forest, table[["cultivation_day"]].to_numpy(float), y, repeats)},
    ]
    step = 1 if n < 40 else 2
    for shift in range(MIN_SHIFT, n - MIN_SHIFT + 1, step):
        index = (np.arange(n) + shift) % n
        rows.append({"input": "S1 features + HPR (shifted)", "shift_days": shift,
                     "CV_R2": _cv_r2(_forest, X[index], y, 1)})
    out = pd.DataFrame(rows)
    null = out[out.input.str.endswith("(shifted)")].CV_R2
    observed = out.CV_R2.iloc[0]
    out.attrs["summary"] = {
        "observed": float(observed), "null_mean": float(null.mean()),
        "null_95": float(null.quantile(0.95)), "null_draws": int(len(null)),
        "p": float(((null >= observed).sum() + 1) / (len(null) + 1)),
    }
    return out


def placebo_chart(table, path, title):
    s = table.attrs["summary"]
    null = table[table.input.str.endswith("(shifted)")].CV_R2
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    ax.hist(null, bins=min(15, max(5, len(null) // 3)), color="#BBBBBB", edgecolor="white",
            label=f"S1 rows shifted ≥ {MIN_SHIFT} days ({len(null)} shifts)")
    marks = [("S1 features + HPR (aligned days)", "#8A4F1D", "-"),
             ("Operating-period label only", "#257F99", "--"),
             ("Day number only", "#2F4B9A", ":")]
    for name, color, style in marks:
        v = table.loc[table.input == name, "CV_R2"].iloc[0]
        ax.axvline(v, color=color, lw=2.2, ls=style, label=f"{name}: {v:.2f}")
    ax.set_xlabel("Shuffled 5-fold CV R² of RF for MPR")
    ax.set_ylabel("Number of shifts")
    ax.set_title(f"{title}\nobserved {s['observed']:.2f} vs shifted mean {s['null_mean']:.2f}, "
                 f"95th pct {s['null_95']:.2f} (p = {s['p']:.2f})", fontsize=10)
    ax.legend(fontsize=8, frameon=False, loc="upper left")
    ax.grid(axis="x", color="#DDDDDD", lw=0.6)
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)


# 4 --------------------------------------------------------------------------

def period_holdout(table, sets, cfg, names=("S1 HPR", "S1 features + HPR", "S2 features", "S2 + S1")):
    """Leave one operating period out; R² over all held-out days, MAE per period."""
    y = table.MPR.to_numpy(float)
    period = periods_of(table.cultivation_day, cfg)
    rows = []
    for name in names:
        X = table[sets[name]].to_numpy(float)
        for model, make in [("Ridge", _ridge), ("RF", _forest)]:
            prediction = np.empty_like(y)
            for p in period.unique():
                test = (period == p).to_numpy()
                prediction[test] = make().fit(X[~test], y[~test]).predict(X[test])
            row = {"input_set": name, "model": model, "pooled_R2": float(r2_score(y, prediction))}
            for p in period.unique():
                test = (period == p).to_numpy()
                row[f"MAE | {p}"] = float(np.abs(prediction[test] - y[test]).mean())
            rows.append(row)
    baseline = np.empty_like(y)
    for p in period.unique():
        test = (period == p).to_numpy()
        baseline[test] = y[~test].mean()
    row = {"input_set": "Mean of other periods", "model": "—", "pooled_R2": float(r2_score(y, baseline))}
    for p in period.unique():
        test = (period == p).to_numpy()
        row[f"MAE | {p}"] = float(np.abs(baseline[test] - y[test]).mean())
    rows.append(row)
    return pd.DataFrame(rows)


def holdout_chart(table, cfg, path, title):
    best = table.loc[table.groupby("input_set", sort=False).pooled_R2.idxmax()]
    cols = [c for c in table if c.startswith("MAE | ")]
    periods = [c.split(" | ", 1)[1] for c in cols]
    short = [cfg.short.get(p, p).replace("\n", " ") for p in periods]
    colors = {"S1 HPR": "#E8B04B", "S1 features + HPR": "#8A4F1D", "S2 features": "#257F99",
              "S2 + S1": "#2F4B9A", "Mean of other periods": "#BBBBBB"}
    fig, ax = plt.subplots(figsize=(max(7.5, 1.35 * len(cols) + 2), 4.3))
    width = 0.8 / len(best)
    for i, r in enumerate(best.itertuples()):
        values = [table.loc[r.Index, c] for c in cols]
        label = f"{r.input_set} ({r.model}, R² {r.pooled_R2:+.2f})" if r.model != "—" else \
            f"{r.input_set} (R² {r.pooled_R2:+.2f})"
        ax.bar(np.arange(len(cols)) + (i - (len(best) - 1) / 2) * width, values, width,
               color=colors.get(r.input_set, "#999999"), label=label)
    ax.set_xticks(np.arange(len(cols)), short, fontsize=8)
    ax.set_ylabel("MAE of MPR on the held-out period (L/L/d)")
    ax.set_xlabel("Held-out operating period (model trained on all other periods)")
    ax.set_title(title, fontsize=10)
    ax.legend(fontsize=7.5, frameon=False, ncol=2)
    ax.grid(axis="y", color="#DDDDDD", lw=0.6)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)


# 5 --------------------------------------------------------------------------

def within_period(tables, sets_by_lag, cfg, names=("S1 HPR", "S1 features + HPR", "S2 features", "S2 + S1"),
                  draws=WITHIN_DRAWS, seed=0):
    """CV R² on period-demeaned data, with a roll-inside-period placebo (Ridge)."""
    rng = np.random.default_rng(seed)
    rows = []
    for lag, table in tables.items():
        period = periods_of(table.cultivation_day, cfg)
        y = _demean(table.MPR, period).to_numpy(float)
        groups = [np.flatnonzero((period == p).to_numpy()) for p in period.unique()]
        rolls = []
        for _ in range(draws):
            index = np.arange(len(y))
            for g in groups:
                if len(g) > 3:
                    index[g] = np.roll(g, rng.integers(1, len(g)))
            rolls.append(index)
        for name in names:
            X = _demean(table[sets_by_lag[lag][name]], period).to_numpy(float)
            ridge = _cv_r2(_ridge, X, y, 5)
            null = np.array([_cv_r2(_ridge, X[i], y, 1) for i in rolls])
            rows.append({
                "lag_days": lag, "input_set": name, "days": len(y),
                "ridge_CV_R2": ridge, "RF_CV_R2": _cv_r2(_forest, X, y, 3),
                "placebo_mean": float(null.mean()), "placebo_95": float(np.quantile(null, 0.95)),
                "placebo_p": float(((null >= ridge).sum() + 1) / (draws + 1)),
            })
    return pd.DataFrame(rows)


def within_coefficients(table, columns, cfg):
    period = periods_of(table.cultivation_day, cfg)
    X = _demean(table[columns], period)
    y = _demean(table.MPR, period)
    model = _ridge().fit(X.to_numpy(float), y.to_numpy(float))
    out = pd.DataFrame({
        "input": columns,
        "ridge_coef_L_per_L_per_day_per_SD": model[-1].coef_,
        "within_period_r": [X[c].corr(y) for c in columns],
    })
    return out.reindex(out.ridge_coef_L_per_L_per_day_per_SD.abs().sort_values(ascending=False).index) \
        .reset_index(drop=True)


def within_chart(table, path, title):
    colors = {"S1 HPR": "#E8B04B", "S1 features + HPR": "#8A4F1D", "S2 features": "#257F99", "S2 + S1": "#2F4B9A"}
    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    for name, part in table.groupby("input_set", sort=False):
        part = part.sort_values("lag_days")
        ax.plot(part.lag_days, part.ridge_CV_R2, marker="o", lw=2, color=colors[name], label=name)
        if name == "S1 features + HPR":
            ax.fill_between(part.lag_days, -1, part.placebo_95, color=colors[name], alpha=0.12,
                            label="S1 features + HPR: placebo ≤ 95th pct")
    ax.axhline(0, color="#777777", lw=0.8)
    low = min(-0.3, float(table.ridge_CV_R2.min()) - 0.1)
    ax.set_ylim(max(low, -1), max(0.6, float(table.ridge_CV_R2.max()) + 0.1))
    ax.set_xticks(sorted(table.lag_days.unique()))
    ax.set_xlabel("Stage-1 lag (days before the stage-2 day)")
    ax.set_ylabel("CV R² of MPR deviation from its period mean")
    ax.set_title(title, fontsize=10)
    ax.legend(fontsize=8, frameon=False, ncol=2)
    ax.grid(color="#DDDDDD", lw=0.6)
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)


# 6 --------------------------------------------------------------------------

def _ols_rss(X, y):
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    residual = y - X @ beta
    return float(residual @ residual), beta


def _holm(p):
    p = np.asarray(p, float)
    order = np.argsort(p)
    adjusted = np.empty_like(p)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(p) - rank) * p[i]))
        adjusted[i] = running
    return adjusted


def granger(series, cfg, tests=(("S1 HPR", "MPR"), ("S1 H₂ content", "MPR"), ("MPR", "S1 HPR"))):
    """Nested OLS F-tests: target(t+1) on its own two lags ± driver(t + 1 − lead)."""
    series = series.sort_values("cultivation_day").reset_index(drop=True)
    period = periods_of(series.cultivation_day, cfg)
    rows = []
    for driver, target in tests:
        for adjusted in (False, True):
            family = []
            for lead in LEADS:
                frame = pd.DataFrame({
                    "y": series[target].shift(-1),
                    "own0": series[target], "own1": series[target].shift(1),
                    "x": series[driver].shift(lead - 1),
                    "period": period.shift(-1),
                }).dropna()
                base = [np.ones(len(frame)), frame.own0, frame.own1]
                if adjusted:
                    dummies = pd.get_dummies(frame.period, drop_first=True, dtype=float)
                    base += [dummies[c] for c in dummies]
                X0 = np.column_stack(base)
                X1 = np.column_stack([*base, frame.x])
                y = frame.y.to_numpy(float)
                rss0, _ = _ols_rss(X0, y)
                rss1, beta = _ols_rss(X1, y)
                dof = len(y) - X1.shape[1]
                F = (rss0 - rss1) / (rss1 / dof)
                tss = ((y - y.mean()) ** 2).sum()
                family.append({
                    "direction": f"{driver} → {target}", "period_adjusted": adjusted,
                    "lead_days": lead, "days": len(y),
                    "coefficient_per_unit": float(beta[-1]),
                    "coefficient_per_SD": float(beta[-1] * frame.x.std()),
                    "delta_R2": float((rss0 - rss1) / tss), "F": float(F),
                    "p": float(stats.f.sf(F, 1, dof)),
                })
            for row, p in zip(family, _holm([r["p"] for r in family])):
                row["p_Holm"] = float(p)
            rows.extend(family)
    return pd.DataFrame(rows)


def granger_chart(table, path, title):
    colors = {"S1 HPR → MPR": "#8A4F1D", "S1 H₂ content → MPR": "#E15759", "MPR → S1 HPR": "#7A7A7A"}
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.0), sharey=True)
    for ax, adjusted in zip(axes, (False, True)):
        part = table[table.period_adjusted == adjusted]
        for name, g in part.groupby("direction", sort=False):
            style = ":" if name.startswith("MPR") else "-"
            ax.plot(g.lead_days, g.p, marker="o", lw=2, ls=style, color=colors.get(name, "#333333"),
                    label=name + (" (negative control)" if name.startswith("MPR") else ""))
        ax.axhline(0.05, color="black", lw=0.8, ls="--")
        ax.set_yscale("log")
        ax.set_ylim(1e-4, 1.2)
        ax.set_xticks(LEADS)
        ax.set_xlabel("Lead: days between the driver value and the target day")
        ax.set_title("Period-adjusted (period dummies)" if adjusted else "Not adjusted for period", fontsize=10)
        ax.grid(color="#DDDDDD", lw=0.6)
    axes[0].set_ylabel("F-test p (log scale; dashed = 0.05)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False, fontsize=8)
    fig.suptitle(title, fontsize=11)
    fig.tight_layout(rect=(0, 0.08, 1, 0.94))
    fig.savefig(path, dpi=220)
    plt.close(fig)


# 7 --------------------------------------------------------------------------

def energy_by_period(daily, cfg):
    v1, v2 = cfg.volumes_L
    columns = [c for c in ("HPR", "MPR", "S1 Outlet sugar", "S1 Outlet COD", "S2 COD removal") if c in daily]
    out = daily.groupby("Period", sort=False)[columns].mean()
    out.insert(0, "days", daily.groupby("Period", sort=False).size())
    out["H2_energy_kJ_per_d"] = out.HPR * v1 * LHV_KJ_PER_L["H2"]
    out["CH4_energy_kJ_per_d"] = out.MPR * v2 * LHV_KJ_PER_L["CH4"]
    out["total_energy_kJ_per_d"] = out.H2_energy_kJ_per_d + out.CH4_energy_kJ_per_d
    out["total_kJ_per_L_reactor_per_d"] = out.total_energy_kJ_per_d / (v1 + v2)
    out["H2_share_of_energy_percent"] = 100 * out.H2_energy_kJ_per_d / out.total_energy_kJ_per_d
    order = [p[0] for p in cfg.periods if p[0] in out.index]
    return out.reindex(order).reset_index().rename(columns={"index": "Period"})


def energy_chart(table, cfg, path, title):
    labels = [cfg.short.get(p, p).replace("\n", " ") for p in table.Period]
    v = sum(cfg.volumes_L)
    h2 = table.H2_energy_kJ_per_d / v
    ch4 = table.CH4_energy_kJ_per_d / v
    fig, ax = plt.subplots(figsize=(max(6.5, 1.1 * len(table) + 2), 4.2))
    x = np.arange(len(table))
    ax.bar(x, h2, color="#E8B04B", label="H₂ from stage 1")
    ax.bar(x, ch4, bottom=h2, color="#257F99", label="CH₄ from stage 2")
    for i, (a, b) in enumerate(zip(h2, ch4)):
        ax.text(i, a + b, f"{a + b:.0f}", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x, labels, fontsize=8)
    ax.set_ylabel("Energy, kJ per L of total reactor volume per day")
    ax.set_title(title, fontsize=10)
    ax.legend(fontsize=8, frameon=False)
    ax.grid(axis="y", color="#DDDDDD", lw=0.6)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)


# ---------------------------------------------------------------------------

def run_tests(aligned, first, second, cfg, daily, folder, label):
    """Write every test of this module for one scale; return a summary dict."""
    folder = Path(folder)
    tables, sets_by_lag = {}, {}
    for lag in LAGS:
        tables[lag], sets_by_lag[lag] = aligned(first, second, lag)
    columns = sets_by_lag[0]["S1 features + HPR"]

    decomposition_table = decomposition(tables, columns, cfg)
    decomposition_table.to_csv(folder / "period_decomposition.csv", index=False, encoding="utf-8-sig")
    decomposition_chart(decomposition_table, folder / "period_decomposition.png",
                        f"{label}: stage-1 signals vs MPR, whole run and within operating periods")

    relation = period_relation(tables, cfg)
    relation.to_csv(folder / "period_relation.csv", index=False, encoding="utf-8-sig")
    period_relation_chart(tables, cfg, folder / "period_relation.png",
                          f"{label}: stage-1 output and H₂ content vs same-day MPR, by operating period")

    placebo = placebo_shift(tables[0], columns, cfg)
    placebo.to_csv(folder / "placebo_shift.csv", index=False, encoding="utf-8-sig")
    placebo_chart(placebo, folder / "placebo_shift.png", f"{label}: is the shuffled-CV R² day-specific?")

    holdout = period_holdout(tables[0], sets_by_lag[0], cfg)
    holdout.to_csv(folder / "period_holdout.csv", index=False, encoding="utf-8-sig")
    holdout_chart(holdout, cfg, folder / "period_holdout.png",
                  f"{label}: predicting MPR in an operating period the model has not seen")

    within = within_period(tables, sets_by_lag, cfg)
    within.to_csv(folder / "within_period.csv", index=False, encoding="utf-8-sig")
    within_chart(within, folder / "within_period_r2.png",
                 f"{label}: day-to-day MPR inside operating periods (Ridge, period means removed)")
    coefficients = within_coefficients(tables[0], columns, cfg)
    coefficients.to_csv(folder / "within_period_coefficients.csv", index=False, encoding="utf-8-sig")

    tests = granger(tables[0][["cultivation_day", "MPR", "S1 HPR", "S1 H₂ content"]], cfg)
    tests.to_csv(folder / "granger_tests.csv", index=False, encoding="utf-8-sig")
    granger_chart(tests, folder / "granger_tests.png",
                  f"{label}: does a stage-1 signal add to MPR's own past for next-day MPR?")

    energy = energy_by_period(daily, cfg)
    energy.to_csv(folder / "energy_by_period.csv", index=False, encoding="utf-8-sig")
    energy_chart(energy, cfg, folder / "energy_by_period.png",
                 f"{label}: energy from both stages per operating period (LHV)")

    lag0 = decomposition_table[decomposition_table.lag_days == 0].set_index("input")
    best_within = within[within.input_set == "S1 features + HPR"].sort_values("ridge_CV_R2").iloc[-1]
    return {
        "MPR_variance_explained_by_period": round(float(lag0.MPR_variance_explained_by_period.iloc[0]), 3),
        "lag0_whole_vs_within_r": {c: [round(float(r.whole_run_r), 2), round(float(r.within_period_r), 2)]
                                   for c, r in lag0.iterrows()},
        "placebo_shift": {k: round(v, 3) for k, v in placebo.attrs["summary"].items()},
        "period_holdout_R2": {f"{r.input_set} | {r.model}": round(float(r.pooled_R2), 3)
                              for r in holdout.itertuples()},
        "within_period_best_S1": {"lag": int(best_within.lag_days),
                                  "ridge_CV_R2": round(float(best_within.ridge_CV_R2), 3),
                                  "placebo_p": round(float(best_within.placebo_p), 3)},
        "granger_min_p_Holm": {f"{d} | adjusted={a}": round(float(g.p_Holm.min()), 3)
                               for (d, a), g in tests.groupby(["direction", "period_adjusted"])},
    }
