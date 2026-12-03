"""CSV exports use the exact scores plotted in the paper-style tables."""

from pathlib import Path
import pandas as pd
from .models import MODEL_NAMES


def export_sweep_tables(records, ordered, folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    rows = pd.DataFrame(records)
    for metric in ["R2", "MSE"]:
        table = rows.pivot(index="k", columns="model", values=metric).reindex(
            columns=MODEL_NAMES
        )
        table.index.name = "Feature count"
        table.columns.name = None
        table.to_csv(folder / (metric.lower() + "_table.csv"), encoding="utf-8-sig")
    # Explicit prefix membership makes each feature-count experiment reproducible.
    long = rows.copy().rename(columns={"k": "Feature count"})
    long["ranked_input_names"] = long.ranked_input_names.map(
        lambda names: "; ".join(names)
    )
    long["ranked_input_keys"] = long.ranked_input_keys.map(
        lambda names: "; ".join(names)
    )
    long["model_input_keys"] = long.model_input_keys.map(lambda names: "; ".join(names))
    long.to_csv(folder / "feature_count_metrics.csv", index=False, encoding="utf-8-sig")
    from .names import chart_feature_name

    pd.DataFrame(
        {
            "Rank": range(1, len(ordered) + 1),
            "Feature": [chart_feature_name(f) for f in ordered],
            "Source column": ordered,
        }
    ).to_csv(folder / "feature_order.csv", index=False, encoding="utf-8-sig")
    return [
        "r2_table.csv",
        "mse_table.csv",
        "feature_count_metrics.csv",
        "feature_order.csv",
    ]
