"""Retrospective benchmark of the supplied Wang et al. (2024) main-text method.

This is not a forecast or untouched holdout assessment: data-wide interpolation,
scaling and GRA use the retained series before the paper's random 80/20 split.
Missing supplementary settings and project-specific choices are recorded.
"""

from dataclasses import dataclass
from pathlib import Path
import hashlib
import json
from importlib.metadata import version
import numpy as np
import pandas as pd
import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import shap
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler
from sklearn.svm import SVR
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.neighbors import KNeighborsRegressor
from xgboost import XGBRegressor
from .core import load_datasets, gra
from .evaluation import score
from .models import MODEL_NAMES
from .names import feature_name, label_name, dataset_name
from .figures import save, COLORS, MARKERS


def paper_model(name):
    """KNN k=5 is reported; other settings are transparent project choices."""
    return {
        "SVM": lambda: SVR(),
        "DT": lambda: DecisionTreeRegressor(random_state=42),
        "RF": lambda: RandomForestRegressor(
            n_estimators=100, random_state=42, n_jobs=1
        ),
        "XGBoost": lambda: XGBRegressor(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.3,
            objective="reg:squarederror",
            random_state=42,
            n_jobs=1,
        ),
        "KNN": lambda: KNeighborsRegressor(n_neighbors=5, weights="uniform"),
    }[name]()


@dataclass
class PaperPredictor:
    feature_scaler: object
    label_scaler: object
    regressor: object

    def predict(self, X):
        scaled = self.feature_scaler.transform(X)
        if hasattr(self.regressor, "feature_names_in_"):
            scaled = pd.DataFrame(scaled, columns=self.regressor.feature_names_in_)
        prediction = self.regressor.predict(scaled)
        return self.label_scaler.inverse_transform(
            np.asarray(prediction).reshape(-1, 1)
        ).ravel()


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


def paper_plots(
    frame, features, label, rank, curves, predictions, test, folder, explanations
):
    target = label_name(label)
    quantity = target.replace(" (L/L/day)", "")
    title = dataset_name(frame.attrs["sheet"])
    footer = "Random 80/20 retrospective benchmark; data-wide GRA/scaling. Test curves are descriptive, not independent selection."
    rows = rank.iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, max(5, len(features) * 0.42)))
    ax.barh(
        [feature_name(f) for f in rows.index],
        rows.grey_grade,
        color=plt.cm.Greens(np.linspace(0.4, 0.9, len(rows))),
    )
    for i, v in enumerate(rows.grey_grade):
        ax.text(v + 0.01, i, f"{v:.3f}", va="center")
    ax.set(
        xlim=(0, 1.08),
        title=f"Grey relational ranking: {target}\n{title}",
        xlabel="Grey relational grade (min–max then sequence-mean preprocessing; ξ = 0.5)",
    )
    ax.grid(axis="x")
    save(fig, folder, "gra_ranking")
    for metric, ylabel in [
        ("MSE", "Normalized " + quantity + " MSE (dimensionless)"),
        ("R2", quantity + " R² (dimensionless)"),
    ]:
        fig, ax = plt.subplots(figsize=(10, 5))
        for name in MODEL_NAMES:
            part = curves[curves.model.eq(name)]
            ax.plot(
                part.k,
                part[metric],
                color=COLORS[name],
                marker=MARKERS[name],
                label=name,
            )
        ax.set(
            title=f"{ylabel} vs number of inputs\n{title}",
            xlabel="Number of inputs added in grey relational ranking order",
            ylabel=ylabel,
        )
        ax.legend()
        ax.grid()
        fig.text(0.06, -0.035, footer, fontsize=8)
        save(fig, folder, metric.lower() + "_vs_feature_count")
    all_features = curves[curves.k.eq(len(rank))]
    fig, ax = plt.subplots(figsize=(11, 3.5))
    ax.axis("off")
    table = ax.table(
        cellText=[
            [r.model, r.k, f"{r.MSE:.5f}", f"{r.physical_MSE:.5f}", f"{r.R2:.4f}"]
            for r in all_features.itertuples()
        ],
        colLabels=["Model", "Input count", "Normalized MSE", "MSE (L/L/day)²", "R²"],
        loc="center",
        cellLoc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 1.6)
    for (r, _), cell in table.get_celld().items():
        cell.set_edgecolor("white")
        cell.set_facecolor("#028090" if r == 0 else ("#F1F5F9" if r % 2 else "white"))
        if r == 0:
            cell.set_text_props(color="white", weight="bold")
    ax.set_title(f"All-input model comparison: {target}\n{title}")
    fig.text(0.06, -0.02, footer, fontsize=8)
    save(fig, folder, "model_comparison")
    y = frame[label].to_numpy()
    for name in MODEL_NAMES:
        predicted = predictions[name]
        fig, ax = plt.subplots(figsize=(7, 5.5))
        ax.scatter(y[test], predicted[test], s=30, color="#70A7CF")
        lo = min(y[test].min(), predicted[test].min())
        hi = max(y[test].max(), predicted[test].max())
        ax.plot([lo, hi], [lo, hi], "r--", label="Ideal prediction")
        ax.set(
            title=f"{name}: {target}\n{title} — random test observations",
            xlabel="Measured " + target,
            ylabel="Predicted " + target,
        )
        ax.legend()
        ax.grid()
        save(fig, folder, name + "_predicted_vs_measured")
        fig, ax = plt.subplots(figsize=(11, 4.7))
        for j, (_, run) in enumerate(frame.groupby("run_id", sort=False)):
            inds = run.index.to_numpy()
            x = run.cultivation_day.to_numpy()
            ax.plot(
                x,
                y[inds],
                color="blue",
                lw=1,
                label="Experimental " + target if j == 0 else None,
            )
            ax.fill_between(x, y[inds], 0, color="blue", alpha=0.25)
            ax.plot(
                x,
                predicted[inds],
                color="red",
                lw=1,
                label=name + " predicted " + target if j == 0 else None,
            )
        ax.set(
            title=f"{name}: {target}\n{title} — full retained series, training and test included",
            xlabel="Cultivation time (day)",
            ylabel=target,
        )
        ax.legend(fontsize=8)
        ax.grid()
        fig.text(
            0.06,
            -0.035,
            "Random-split fitted series; this is not a future-time forecast.",
            fontsize=9,
        )
        save(fig, folder, name + "_production_timeline")
    # One chart per feature, analogous to the paper's univariate Fig. 4.
    for f in features:
        fig, ax = plt.subplots(figsize=(7, 5))
        x = frame[f].to_numpy()
        ax.scatter(x, y, s=24, color="#70A7CF", alpha=0.8)
        if np.ptp(x) > 0:
            xx = np.array([x.min(), x.max()])
            ax.plot(xx, np.polyval(np.polyfit(x, y, 1), xx), color="red", lw=1)
        ax.set(
            xlabel=feature_name(f),
            ylabel=target,
            title=f"{feature_name(f)} versus {target}\n{title}",
        )
        ax.grid()
        save(fig, folder, "univariate_" + f.split(":")[0])
    if explanations is not None:
        values, data = explanations
        plt.figure()
        shap.summary_plot(
            values,
            data,
            feature_names=[feature_name(f) for f in features],
            max_display=len(features),
            show=False,
            plot_size=(11, max(5, len(features) * 0.42)),
            cmap="RdBu_r",
            rng=42,
        )
        fig = plt.gcf()
        ax = plt.gca()
        ax.set_title(
            f"Random Forest Shapley analysis: {target}\n{title} — retained observations"
        )
        ax.set_xlabel("SHAP contribution to " + target)
        fig.text(
            0.05,
            -0.04,
            "Project choice: explain the all-input RF; the paper does not identify its SHAP estimator.",
            fontsize=8,
        )
        save(fig, folder, "shap_random_forest")


def run_paper(data, output, artifacts, explanations=True):
    pdf = Path("Example-paper/1-s2.0-S0360319924015404-main.pdf")
    for title, (original, features, label) in load_datasets(data).items():
        slug = title.lower().replace(" ", "_").replace("(", "").replace(")", "")
        folder = Path(output) / "paper_benchmark" / slug
        internal = Path(artifacts) / "paper_benchmark" / slug
        internal.mkdir(parents=True, exist_ok=True)
        frame, missing = interpolate_features(original, features)
        frame.attrs["sheet"] = title
        rank, _, _, _ = gra(frame[features], frame[label], normalization="minmax_mean")
        usable = rank.index.tolist()
        xscaler = MinMaxScaler().fit(frame[usable])
        yscaler = MinMaxScaler().fit(frame[[label]])
        X = pd.DataFrame(xscaler.transform(frame[usable]), columns=usable)
        yn = yscaler.transform(frame[[label]]).ravel()
        train, test = train_test_split(
            np.arange(len(frame)), test_size=0.2, random_state=42, shuffle=True
        )
        records = []
        predictions = {}
        rf_values = None
        for name in MODEL_NAMES:
            for k in range(1, len(usable) + 1):
                columns = usable[:k]
                estimator = paper_model(name).fit(X.iloc[train][columns], yn[train])
                predn = estimator.predict(X[columns])
                pred = yscaler.inverse_transform(predn.reshape(-1, 1)).ravel()
                records.append(
                    {
                        "model": name,
                        "k": k,
                        **score(yn[test], predn[test]),
                        "physical_MSE": score(frame[label].iloc[test], pred[test])[
                            "MSE"
                        ],
                        "features": columns,
                    }
                )
                if k == len(usable):
                    predictions[name] = pred
                    wrapped = PaperPredictor(xscaler, yscaler, estimator)
                    joblib.dump(
                        {
                            "estimator": wrapped,
                            "features": usable,
                            "label": label,
                            "sheet": title,
                            "mode": "paper_benchmark",
                            "purpose": "Retrospective random-split benchmark, not a forecast",
                        },
                        internal / (name + "_all_inputs.joblib"),
                    )
                    if name == "RF" and explanations:
                        explainer = shap.TreeExplainer(estimator)
                        vals = explainer.shap_values(X)
                        np.testing.assert_allclose(
                            float(np.asarray(explainer.expected_value).item())
                            + vals.sum(axis=1),
                            predn,
                            atol=1e-6,
                        )
                        # Inverse target scaling makes contribution units explicit.
                        physical = vals / yscaler.scale_[0]
                        rf_values = (physical, frame[usable].to_numpy())
        curves = pd.DataFrame(records)
        all_features = curves[curves.k.eq(len(usable))]
        best = all_features.loc[all_features.MSE.idxmin()]
        metadata = {
            "protocol": "paper_benchmark",
            "reference": "Wang et al. 2024, DOI 10.1016/j.ijhydene.2024.04.242",
            "reference_pdf_sha256": hashlib.sha256(pdf.read_bytes()).hexdigest()
            if pdf.exists()
            else None,
            "data_sha256": hashlib.sha256(Path(data).read_bytes()).hexdigest(),
            "dataset": title,
            "label": label,
            "display_label": label_name(label),
            "target_definition": original.attrs["target_metadata"],
            "missing_data": missing,
            "train_excel_rows": frame.iloc[train].excel_row.astype(int).tolist(),
            "test_excel_rows": frame.iloc[test].excel_row.astype(int).tolist(),
            "split": "Random 80/20, seed 42 (seed is a project choice)",
            "GRA": "Min-max then per-sequence mean division; xi=0.5; global delta extrema; average coefficients",
            "preprocessing_scope": "Full retained data before random split; retrospective paper-order benchmark; not leakage-free forecasting",
            "normalization_interpretation": "Section 2.1 min-max followed by section 2.2.2 mean preprocessing; author code not supplied",
            "label_normalization": "Project interpretation of 0–1 plotted production; normalized and physical MSE both recorded",
            "ranking": [
                {
                    "feature": f,
                    "display_name": feature_name(f),
                    "grade": float(rank.loc[f, "grey_grade"]),
                }
                for f in usable
            ],
            "feature_count_curves": records,
            "all_input_metrics": all_features.to_dict(orient="records"),
            "descriptive_best_all_input_model": best.model,
            "model_selection_warning": "Curves and descriptive winner reuse this random test set; no independent selected-model validation claim",
            "model_parameters": {m: paper_model(m).get_params() for m in MODEL_NAMES},
            "unreported_paper_settings": "Random seed; most hyperparameters; exact SHAP estimator/background; split/preprocessing code; supplementary data absent",
            "versions": {
                p: version(p)
                for p in ["numpy", "pandas", "scikit-learn", "xgboost", "shap"]
            },
        }
        (internal / "evaluation.json").write_text(
            json.dumps(metadata, indent=2, default=str)
        )
        # Keep names/order aligned with the fitted RF feature matrix.
        paper_plots(
            frame, usable, label, rank, curves, predictions, test, folder, rf_values
        )
        print(
            f"Paper benchmark | {title} | {label_name(label)} | retained {len(frame)}/{len(original)} | descriptive all-input winner {best.model}, R2={best.R2:.4f}",
            flush=True,
        )
