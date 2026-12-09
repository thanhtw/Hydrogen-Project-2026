"""SHAP contributions in physical MPR units for the validation-chosen coupled model."""

import numpy as np
import pandas as pd
from .coupled_plots import save


def explain_coupled(evaluation, folder, configuration="stage2_both", prefix="coupled_shap"):
    import shap
    import matplotlib.pyplot as plt

    row = evaluation.selected[evaluation.selected.configuration.eq(configuration)].iloc[
        0
    ]
    key = row.prediction_column
    estimator = evaluation.fitted[key]
    columns = evaluation.feature_sets[key]
    frame = evaluation.dataset.frame
    pipeline = estimator.regressor_
    background = pipeline[:-1].transform(frame.iloc[: evaluation.split][columns])
    inputs = pipeline[:-1].transform(frame.iloc[evaluation.split :][columns])
    model = pipeline[-1]
    if row.model == "Ridge":
        explanation = shap.LinearExplainer(model, background)(inputs)
    else:
        explanation = shap.TreeExplainer(model)(inputs)
    scale = float(estimator.transformer_.scale_[0])
    mean = float(estimator.transformer_.mean_[0])
    values = np.asarray(explanation.values) * scale
    base = (
        np.broadcast_to(np.asarray(explanation.base_values).reshape(-1), (len(inputs),))
        * scale
        + mean
    )
    predicted = estimator.predict(frame.iloc[evaluation.split :][columns])
    np.testing.assert_allclose(
        base + values.sum(axis=1), predicted, atol=2e-5, rtol=2e-4
    )
    explanation = shap.Explanation(
        values=values,
        base_values=base,
        data=frame.iloc[evaluation.split :][columns].to_numpy(),
        feature_names=columns,
    )
    shap.plots.beeswarm(explanation, max_display=min(16, len(columns)), show=False)
    plt.gca().set_title("Coupled Methane prediction: " + row.model)
    plt.gca().set_xlabel("SHAP value in Methane production rate units")
    save(plt.gcf(), folder, prefix + "_beeswarm")
    importance = pd.DataFrame(
        {"feature": columns, "mean_absolute_SHAP": np.abs(values).mean(axis=0)}
    ).sort_values("mean_absolute_SHAP", ascending=False)
    shown = importance.head(16).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 7))
    ax.barh(shown.feature, shown.mean_absolute_SHAP, color="#257F99")
    ax.set(
        title="Coupled Methane prediction: feature importance",
        xlabel="Mean absolute SHAP value",
    )
    save(fig, folder, prefix + "_importance")
    importance.to_csv(folder / (prefix + "_importance.csv"), index=False)
    contributions = pd.DataFrame(values, columns=columns)
    contributions.insert(
        0, "target_day", frame.target_day.iloc[evaluation.split :].to_numpy()
    )
    contributions.insert(1, "base_value", base)
    contributions.to_csv(folder / (prefix + "_values.csv"), index=False)
    return key
